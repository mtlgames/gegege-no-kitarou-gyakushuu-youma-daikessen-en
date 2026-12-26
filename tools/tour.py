"""QA tour: every string, cutscene, menu and picture with lettering, from cold boots, as sheets for the reviewers.

    python -X utf8 tools/tour.py [SCENE ..] [--jp] [--jobs 10] [--list]

Runs build/kitarou_en.cue into work/qa/tour (--jp: the original disc into work/qa/tour_jp, the reviewers' twin sheets)
and writes the text log for textcover.py under work/qa/cover (English only). Exit 1 if a scene fails or, in English, if a
string on screen differs from script/ dot by dot. A scene is a line of SCENES: how to get there, and which frames to keep.
Keys: "BUTTON FRAMES" pairs pressed after the warp; "!" takes a shot. Notes: docs/re/debug.md.
"""
import argparse
import glob
import os
import re
import shutil
import struct
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

from PIL import Image, ImageChops, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path += [os.path.join(ROOT, "tools"), os.path.join(ROOT, "tools", "debug")]
import disc  # noqa: E402
import entext  # noqa: E402
import fad  # noqa: E402
import gametext  # noqa: E402

EN, JP = "build/kitarou_en.cue", "rom/GeGeGe no Kitarou - Gyakushuu! Youma Daikessen (Japan).cue"
KEYS_FROM = 3736      # frame of the first key: warp.lua's own presses end here
WARP = 3165           # frame of the warp
LETTER_BOX = 4700     # the letter's dialogue box is up and waits (scene hub_letter)
# text group -> where the game puts the box, and the slot it draws into (docs/re/text.md)
BOXES = {"dialogue": (86, 180, 0), "name": (10, 180, 1), "title": (40, 192, 0), "message": (40, 180, 0),
         "caption": (70, 180, 0)}   # really at y 112, on a black screen: scene ending_house


def flags(base, values):
    return " ".join(f"{base + i:X}={v:X}" for i, v in enumerate(values))


STAGES = flags(0x800E95B8, [3] * 15) + " " + flags(0x800E95F8, [3] * 9)   # every stage open or done
JOINED = "800E95F8=3 800E95F9=3 800E93D0=2"                               # the friends have just come
# play time (frames), times defeated, yokai beaten: 99:59:59, 999, 999
COUNTS = flags(0x800E945C, (359999 * 60).to_bytes(4, "little")) + " 800E942C=E7 800E942D=3 800E9440=E7 800E9441=3"
MENU = "- 700 cross 4 - 300 "                                            # letters -> the hub's menu
TITLE = "- 500 start 4 - 300 "
LOAD = "- 500 start 4 - 900 down 4 - 100 circle 4 - 900 "                 # the title waits for the memory card
SAVE = MENU + "down 4 - 60 down 4 - 60 circle 4 - 300 "
CARD = "work/saves/{}.mcd"


def letters(*kinds):
    return flags(0x800E95F8, [1] * 9) + " " + flags(0x800E9658, list(kinds) + [kinds[-1]] * (9 - len(kinds)))


def body(row, parts):
    """Encyclopedia: open friend number `row`, shoot its page, then the text of every body part (closed once its voice
    has ended; one round more than parts, since a very long voice swallows a press)."""
    move = "down 4 - 40 " * row
    return "- 600 " + move + "circle 4 - 400 ! " + "circle 4 - 300 circle 4 - 160 ! - 800 circle 4 - 300 down 4 - 100 " * (parts + 1)


# name: (state, options). keys, bytes (pokes at the warp), sav, frames, every (shoot every N frames, keep the still ones),
# cut (mash through the dialogue, shoot every string), mash, vars, crop.
CUT = {"cut": True, "mash": 40}
SCENES = {
    # front end
    "boot": (None, {"every": 60, "frames": 2100}),
    "title": (5, {"keys": TITLE + "! " + "down 4 - 60 ! " * 3}),
    "options": (5, {"keys": TITLE + "down 4 - 60 down 4 - 60 circle 4 - 500 ! right 4 - 60 ! down 4 - 60 right 4 - 60 ! "
                    "down 4 - 60 right 4 - 60 ! left 4 - 60 left 4 - 60 ! down 4 - 60 !"}),
    # hub
    "hub": (28, {"bytes": STAGES, "keys": MENU + "! " + "down 4 - 60 ! " * 3}),
    **{f"letters_{i + 1}": (28, {"bytes": letters(*kinds), "keys": "- 700 ! circle 4 - 250 ! circle 4 - 350 !"})
       for i, kinds in enumerate([(0, 1, 2, 3), (4, 5, 6, 7), (8, 7, 6, 5)])},
    "map": (28, {"bytes": STAGES, "keys": MENU + "down 4 - 60 circle 4 - 1300", "vars": {
        "FORCE": "{from=4950, group=6, frames={41,42,43,44,45,46,47,48,49,50,51,52,53,54,58}}"}}),
    "friends": (28, {"bytes": JOINED, "keys": "- 900 circle 4 - 900 up 4 - 180 ! circle 4 - 500 ! " + "right 4 - 150 ! " * 5}),
    "tutorial": (28, {"bytes": JOINED,"cut": True, "keys": "- 900 cross 4 - 400"}),
    "save_new": (28, {"keys": SAVE + "! circle 4 - 200 ! circle 4 - 400 ! circle 4 - 200 !"}),
    "save_over": (28, {"sav": "case_max_counts", "keys": SAVE + "circle 4 - 300 ! circle 4 - 300 ! left 4 - 200 ! circle 8 - 400 !"}),
    "load": (5, {"sav": "case_three_slots", "keys": LOAD + "! circle 4 - 300 ! circle 4 - 200 ! down 4 - 200 ! down 4 - 200 !"}),
    "load_max": (5, {"sav": "case_max_counts", "keys": LOAD + "circle 4 - 300 ! circle 4 - 60 ! - 300 !"}),
    "load_none": (5, {"keys": LOAD + "! circle 4 - 300 !"}),
    # encyclopedia: friends in the order of the list, with their number of body parts
    "ency": (33, {"keys": "- 200 ! - 400 ! " + "down 4 - 40 ! " * 7}),
    **{f"ency_{name}": (33, {"keys": body(row, parts)}) for row, (name, parts) in enumerate(
        [("kitaro", 7), ("medama", 8), ("sunakake", 4), ("konaki", 5), ("nurikabe", 6), ("ittan", 5), ("neko", 3),
         ("nezumi", 8)])},
    # stages: intro dialogue, then the fight; KILL ends it so the victory dialogue plays
    "prologue": (32, {**CUT, "frames": 12400, "vars": {"GOD": "3300", "KILL": "10900"}}),
    "kaminari": (9, {**CUT, "frames": 7000, "vars": {"GOD": "3300", "KILL": "5600"}}),
    "gashadokuro": (11, {**CUT, "frames": 7800, "vars": {"GOD": "3300", "KILL": "5600"}}),
    "snow_mountain": (12, {**CUT, "frames": 5200}),
    "ice_cave": (13, {**CUT, "frames": 6700}),
    "village": (17, {**CUT, "frames": 7500}),
    "youkai_castle": (19, {**CUT, "frames": 9400, "vars": {"GOD": "3300"}}),
    "frankenstein": (21, {**CUT, "frames": 5000}),
    "rafflesia": (23, {**CUT, "frames": 6400, "vars": {"GOD": "3300", "KILL": "5600"}}),
    "dracula": (25, {**CUT, "frames": 8000, "vars": {"GOD": "3300", "KILL": "6500"}}),
    "backbeard_path": (26, {**CUT, "frames": 4600}),
    "backbeard": (27, {**CUT, "frames": 5000}),
    "ending_house": (34, {**CUT, "frames": 9000}),
    **{name: (state, {"cut": True, "frames": 3700}) for name, state in
       [("forest", 8), ("haunted_house", 10), ("graveyard_2", 14), ("wanyudo_lake", 15), ("underground", 16),
        ("forest_2", 18), ("castle_hall", 20)]},
    "graveyard": (7, {"cut": True, "frames": 7500, "vars": {"GOD": "3300", "KILL": "3400"},
                      "keys": "right 56 right+cross 14 " * 60}),
    # status bar
    "boss_names": (9, {"mash": 40, "vars": {"NAMES": "5800", "GOD": "3300"}, "frames": 6460}),
    **{f"helper_{i}": (7, {"bytes": f"800E9498=0 800E9499={i}", "keys": "- 500 !"}) for i in range(6)},   # 6 hangs the game
    "helper_lamp": (16, {"keys": "- 300 cross 4 - 500 !"}),
    # the banner outside the castle, shown on a door's sprite (frame 3 of the same group)
    "castle_banner": (19, {"vars": {
        "LATE": "{5400, '800F7A98=5 800E94AC=1F'}", "FORCE": "{from=6100, group=1, at={150,1296}, frames={3,0,1,2}}"}, "frames": 6220}),
    "button_help": (32, {"mash": 40, "vars": {"FORCE": "{from=10700, group=2, frames={0,1,2,3}}", "GOD": "3300"},
                         "frames": 10840}),
    "pause": (7, {"keys": "- 600 start 4 - 100 !"}),
    # the modified-console warning, forced
    "warning": (5, {"script": "tools/debug/warning.lua", "shots": [3595], "frames": 3600}),
    # ending; the results screen after it with high counts, then each stamp and each difficulty
    "credits": (6, {"every": 60, "frames": 15600}),
    "results": (6, {"bytes": COUNTS, "frames": 16700, "vars": {"FORCE": "{from=16600, group=2, frames={16,17,18}}"}}),
    "results_level": (6, {"bytes": COUNTS, "frames": 16700, "vars": {"FORCE": "{from=16600, group=2, frames={2,3,4}}"}}),
}


def parse_keys(keys):
    """(keys without "!", [shot frames])"""
    steps, shots, at = [], [], KEYS_FROM
    tokens = iter(keys.split())
    for token in tokens:
        if token == "!":
            shots.append(at - 3)
        else:
            frames = next(tokens)
            steps += [token, frames]
            at += int(frames)
    return " ".join(steps), shots, at


def emu(args):
    return subprocess.run([sys.executable, "-X", "utf8", "tools/skill.py", "emu.py", *args], stdin=subprocess.DEVNULL,
                          capture_output=True, text=True, encoding="utf-8", errors="replace").returncode


def run(rom, out, name):
    """Play one scene; returns an error or None."""
    state, o = SCENES[name]
    keys, shots, end = parse_keys(o.get("keys", ""))
    shots += o.get("shots", [])
    args = [rom, "--out", out, "--debugger", "--frames", str(o.get("frames", end + 5))]
    if state is not None:
        args += ["--script", "tools/debug/warp.lua", "--var", f"STATE={state}", "--var", f"THEN='{keys}'",
                 "--var", f"BYTES='{o.get('bytes', '')}'"]
    args += ["--script", "tools/debug/textlog.lua", "--script", "tools/debug/tour.lua"]
    if {"GOD", "KILL", "NAMES"} & set(o.get("vars", {})):
        args += ["--script", "tools/debug/boss.lua"]
    if "script" in o:
        args += ["--script", o["script"]]
    for key, value in o.get("vars", {}).items():
        args += ["--var", f"{key}={value}"]
    if o.get("cut"):
        args += ["--var", "CUT=36"]
    if "mash" in o:
        args += ["--mash", str(o["mash"]), "--mash-key", "cross"]
    if "sav" in o:
        args += ["--sav", CARD.format(o["sav"])]
    if "every" in o:
        args += ["--shot-every", str(o["every"])]
    elif shots:
        args += ["--shots", ",".join(map(str, shots))]
    code = emu(args)
    return f"{name}: emulator exit {code} ({out}/log.txt)" if code else None


# ---- which frames go on the sheets
def still_frames(paths):
    """Frames equal to the one before (nothing moves or fades) and unlike the last one kept."""
    kept, last, before = [], None, None
    for p in paths:
        image = Image.open(p).convert("L").resize((160, 120))
        if image.getextrema()[1] > 60 and before and differ(image, before) < 0.01 and (last is None or differ(image, last) > 0.01):
            kept.append(p)
            last = image
        before = image
    return kept


def differ(a, b):
    histogram = ImageChops.difference(a, b).histogram()
    return sum(histogram[24:]) / (a.width * a.height)


def pick(out, name):
    """[(label, path)] in order"""
    o = SCENES[name][1]
    if o.get("cut"):
        return [(os.path.basename(p)[:-4], p) for p in sorted(glob.glob(f"{out}/c*.png"))]
    if "NAMES" in o.get("vars", {}):
        return [(os.path.basename(p)[:-4], p) for p in sorted(glob.glob(f"{out}/n[0-9]*.png"))]
    if "FORCE" in o.get("vars", {}):
        return [(os.path.basename(p)[:-4], p) for p in sorted(glob.glob(f"{out}/x*.png"))]
    paths = sorted(glob.glob(f"{out}/f0*.png"))
    return [(os.path.basename(p)[:-4], p) for p in (still_frames(paths) if "every" in o else paths)]


FONT = ImageFont.load_default()


def sheets(rows, base, crop, per_sheet):
    """One column of frames at 2x, each with its label above, per_sheet to a page: base_1.png ..."""
    x, y, w, h = crop
    for old in glob.glob(f"{base}_*.png"):
        if re.fullmatch(r"_\d+\.png", old[len(base):]):     # not those of a scene whose name starts the same
            os.remove(old)
    os.makedirs(os.path.dirname(base), exist_ok=True)
    for page in range(0, len(rows), per_sheet):
        part = rows[page:page + per_sheet]
        sheet = Image.new("RGB", (w * 2, (h * 2 + 14) * len(part)), (70, 40, 90))
        draw = ImageDraw.Draw(sheet)
        for i, (label, path) in enumerate(part):
            top = i * (h * 2 + 14)
            draw.text((2, top + 1), label, fill=(255, 255, 0), font=FONT)
            if path and os.path.exists(path):
                shot = Image.open(path).convert("RGB")
                shot = shot if shot.size == (320, 240) else shot.resize((320, 240))
                sheet.paste(shot.crop((x, y, x + w, y + h)).resize((w * 2, h * 2), Image.NEAREST), (0, top + 14))
        sheet.save(f"{base}_{page // per_sheet + 1}.png")


# ---- the strings
def text_sections(rom):
    """{archive entry: section bytes} of the image itself."""
    exe, data = disc.read_file(fad.EXE_NAME, rom[:-4] + ".bin"), disc.read_file(fad.FAD_NAME, rom[:-4] + ".bin")
    return {i: sec for i, _, sec in fad.text_sections(fad.entries(exe, data))}


def checksum(section):
    """textlog.lua's sum: offset table and all strings but the last."""
    end = struct.unpack_from("<I", section, struct.unpack_from("<I", section)[0] - 4)[0]
    return sum(b * (i % 251 + 1) for i, b in enumerate(section[:end])) % 0x1000000


def view_items(script):
    """[(id, group)] of every string, and the ids that are the first with their text (only these go on the sheets)."""
    items, seen = [], {}
    for name, entries in sorted(script.items()):
        for e in entries:
            group = entext.group_of(e)
            if group in BOXES:
                seen.setdefault((group, e["jp"], e["en"]), e["id"])
                items.append((e["id"], group))
    return items, set(seen.values())


def write_strings(script, path):
    """textcover.py's list: every id with the number its TEXT line has (the EXE's strings: their address)."""
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for name, entries in sorted(script.items()):
            for e in entries:
                index = int(e["id"][4:], 16) if name == "exe" else int(name) << 16 | int(e["id"][4:])
                f.write(f"{e['id']}\t{index:X}\n")


def view(rom, out, part, items, sections):
    """Every string alone in its own box (tools/debug/boxview.lua)."""
    os.makedirs(out, exist_ok=True)
    entries = sorted({int(k[:3]) for k, _ in items})
    with open(f"{out}/plan.lua", "w", encoding="utf-8") as f:
        f.write("return { sections = {\n" + "".join(f'  [{e}] = "{sections[e].hex()}",\n' for e in entries) + "}, items = {\n")
        for key, group in items:
            x, y, slot = BOXES[group]
            f.write(f'  {{ "v{key}.png", {int(key[:3])}, {int(key[4:])}, {slot}, {x}, {y} }},\n')
        f.write("} }\n")
    code = emu([rom, "--out", out, "--debugger", "--script", "tools/debug/warp.lua", "--script", "tools/debug/textlog.lua",
                "--script", "tools/debug/boxview.lua", "--var", "SCENE='hub_letter'", "--var", f"PLAN='{out}/plan.lua'",
                "--var", f"START={LETTER_BOX}", "--frames", str(LETTER_BOX + 12 * len(items) + 40)])
    missing = [k for k, _ in items if not os.path.exists(f"{out}/v{k}.png")]
    return f"view_{part}: emulator exit {code}, {len(missing)} strings not shown {missing[:5]}" if code or missing else None


def wrong_dots(path, text, group):
    """None if the shot shows exactly this English text in the group's box, else what differs."""
    x0, y0, _ = BOXES[group]
    ink = {(x + x0, y + y0) for x, y in entext.dots(text, group)}
    pixels = Image.open(path).convert("RGB").load()
    lost = sum(sum(pixels[p]) < 300 for p in ink)
    width, lines, _ = entext.GROUPS[group]
    extra = sum(sum(pixels[x, y]) >= 300 and (x, y) not in ink
                for x in range(x0, x0 + width) for y in range(y0, y0 + lines * entext.ROWS))
    return f"{lost} dots missing, {extra} extra" if lost or extra else None


def text_lines(out, by_sum):
    """Append the TEXT lines of textcover.py to the run's log: entry << 16 | id."""
    path = f"{out}/log.txt"
    lines = []
    with open(path, encoding="utf-8", errors="replace") as f:
        for m in re.finditer(r"DRAW (\d+) (\d+) (\d+) ([0-9A-F]{6})", f.read()):
            for entry in by_sum.get(int(m[4], 16), []):
                lines.append(f"TEXT {entry << 16 | int(m[2]):X}\n")
    with open(path, "a", encoding="utf-8") as f:
        f.writelines(sorted(set(lines)))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--jp", action="store_true")
    ap.add_argument("--jobs", type=int, default=10)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("scenes", nargs="*", help='scene names, or "view" for the strings (default: all)')
    args = ap.parse_args()
    os.chdir(ROOT)
    if args.list:
        print("view", *SCENES)
        return 0
    rom, tour, runs = (JP, "work/qa/tour_jp", "work/qa/runs_jp") if args.jp else (EN, "work/qa/tour", "work/qa/cover")
    print("image:", rom)
    unknown = set(args.scenes) - set(SCENES) - {"view"}
    if unknown:
        sys.exit(f"unknown scenes: {sorted(unknown)}")
    if not os.path.exists(CARD.format("case_max_counts")):
        sys.exit("work/saves/case_*.mcd are missing: run tools/debug/check.py once")
    names = [n for n in SCENES if not args.scenes or n in args.scenes]
    script = gametext.load()
    sections = text_sections(rom)
    by_sum = {}
    for entry, section in sections.items():
        by_sum.setdefault(checksum(section), []).append(entry)
    items, first = view_items(script) if not args.scenes or "view" in args.scenes else ([], set())
    if not args.jp:
        write_strings(script, "build/strings.tsv")
    size = 40    # the letter closes by itself after about 500 frames
    parts = [items[i:i + size] for i in range(0, len(items), size)]
    outs = [f"{runs}/{n}" for n in names] + [f"{runs}/view_{i}" for i in range(len(parts))]
    for out in outs:
        shutil.rmtree(out, ignore_errors=True)
    with ThreadPoolExecutor(args.jobs) as ex:
        jobs = [ex.submit(run, rom, f"{runs}/{n}", n) for n in sorted(names, key=lambda n: -SCENES[n][1].get("frames", 0))]
        jobs += [ex.submit(view, rom, f"{runs}/view_{i}", i, part, sections) for i, part in enumerate(parts)]
        errors = [e for job in jobs for e in [job.result()] if e]

    for out in outs:
        if os.path.exists(f"{out}/log.txt"):
            text_lines(out, by_sum)
    if not args.scenes:
        shutil.rmtree(tour, ignore_errors=True)
    os.makedirs(tour, exist_ok=True)
    for n in names:
        rows = pick(f"{runs}/{n}", n)
        if args.jp and os.path.exists(f"work/qa/cover/{n}"):     # the same rows as the English sheet
            rows = [(label, f"{runs}/{n}/{os.path.basename(p)}") for label, p in pick(f"work/qa/cover/{n}", n)]
        if not rows:
            errors.append(f"{n}: no shot")
            continue
        cut = SCENES[n][1].get("cut")
        sheets(rows, f"{tour}/{n}", (0, 140, 320, 100) if cut else (0, 0, 320, 240), 7 if cut else 3)
    if items:
        english = entext.texts(script)
        for group in BOXES:
            rows = [(k, f"{runs}/view_{i}/v{k}.png") for i, part in enumerate(parts) for k, g in part if g == group]
            sheets([r for r in rows if r[0] in first], f"{tour}/text_{group}", (0, 172, 320, 68), 10)
            if not args.jp:
                for key, path in rows:
                    wrong = os.path.exists(path) and wrong_dots(path, english[key][1], group)
                    if wrong:
                        errors.append(f"{key}: {wrong} ({path})")
    print(f"{len(names)} scenes, {len(items)} strings, {len(glob.glob(tour + '/*.png'))} sheets in {tour}, {len(errors)} errors")
    for e in errors:
        print("ERROR", e)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
