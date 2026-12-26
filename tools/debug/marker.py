"""Marker tour: every string and every text box of the marker build, compared dot by dot with the font.

    python -X utf8 tools/debug/marker.py [--jobs 8]

1. Builds build/marker (every string = its id and a bar on the last character the box allows).  2. In parallel: each
kind of box in its own scene, and viewall.py over every text section.  3. A string passes when a screenshot has one
colour on all of its dots and that colour nowhere else inside its text area.  4. The box shots go to work/qa/shots/,
and boxes.py checks docs/boxes.tsv against them. Exit 0 only if all of it passes.
"""
import argparse
import glob
import os
import shutil
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(os.path.join(ROOT, "tools"))
sys.path.append(os.path.join(ROOT, "tools", "debug"))
import disc  # noqa: E402
import entext  # noqa: E402
import gametext  # noqa: E402
import viewall  # noqa: E402

CUE = "build/marker/kitarou_en.cue"
SHOTS = "work/qa/shots"
CARD = "work/saves/base.mcd"  # a card with a save in slot 1, written by the game (tools/debug/check.py)
OVERWRITE = ("- 700 cross 4 - 200 down 4 - 40 down 4 - 40 circle 4 - 250 circle 4 - 400 circle 4 - 200 circle 4 - 250 "
             "right 4 - 60")  # hub menu > record > slot 1 > "overwrite?"
PART = "- 500 circle 4 - 200 circle 4 - 300 circle 4 - 200 circle 4 - 200"  # first friend > first body part
VIEW = (40, 192)  # where viewer.lua puts the box
SCENE_BOXES = [(86, 180), (70, 112)]  # a cutscene running behind the viewer shows the same text in its own box too
ENDING = 87  # text section of the ending house
# scene, its emu.py arguments, frames, [(shot name, string id, box corner)]
SCENES = [
    ("cutscene", ["--var", "SCENE='kaminari'", "--script", "tools/debug/voicepos.lua"], 4300,
     [("title", "031.12", (40, 192)), ("dialogue", "031.02", (86, 180)), ("name", "031.10", (10, 180))]),
    ("caption", ["--var", "SCENE='ending_house'"], 3500, [("caption", "087.00", (70, 112))]),
    ("encyclopedia", ["--var", "STATE=33", "--var", f"THEN='{PART}'"], 5200,
     [("encyclopedia", "077.03", (86, 180)), ("encyclopedia_name", "077.94", (10, 180))]),
    ("letter", ["--var", "SCENE='hub_letter'"], 4700, [("letter", "068.00", (86, 180))]),
    ("message", ["--var", "STATE=28", "--var", f"THEN='{OVERWRITE}'", "--sav", CARD], 5900,
     [("message", "068.56", (40, 180)), ("choice", "068.66", (40, 180))]),
]


def matches(path, dots, corner, also=(), hidden=0.0, noise=0.02):
    """True if the shot shows exactly these dots at the corner (and maybe the same ones at the corners in also).

    hidden: the share of the dots something drawn over the text may cover. noise: background dots of the text's colour,
    as a share of the text's."""
    image = Image.open(path).convert("RGB")
    x0, y0 = corner
    ink = {(x + x0, y + y0) for x, y in dots}
    pixels = image.load()
    colour, count = Counter(pixels[p] for p in ink).most_common(1)[0]
    if count < len(ink) * (1 - hidden) or sum(colour) < 300:
        return False
    xs, ys = [p[0] for p in ink], [p[1] for p in ink]
    known = ink | {(x + cx, y + cy) for cx, cy in also for x, y in dots}
    stray = sum(pixels[x, y] == colour and (x, y) not in known
                for x in range(min(xs), max(xs) + 1) for y in range(min(ys), max(ys) + 1))
    return stray <= len(ink) * noise


def warning_scene():
    """The modified-console warning, forced on screen: the bar at the end of each line is there."""
    out = "work/qa/marker/warning"
    shutil.rmtree(out, ignore_errors=True)
    emu(out, 3600, "--script", "tools/debug/warning.lua", "--var", "STATE=5")
    path = f"{out}/final.png"
    if not os.path.exists(path):
        return [f"warning: no shot ({out})"]
    image = Image.open(path).convert("L")
    _, _, chars, lines = entext.EXE_STRINGS["exe.8002334c"]
    x, y = entext.WARNING_CORNER
    left = x + (chars - 1) * 17
    for i in range(lines):
        if image.crop((left, y + i * 18, left + 16, y + i * 18 + 16)).getextrema()[1] < 200:
            return [f"warning: line {i + 1} has no bar ({path})"]
    shutil.copy(path, f"{SHOTS}/box_warning.png")
    return []


def voice_file():
    """The game's own file search must find KITA.STR where the built image has it (DATA.FAD's size changed)."""
    with open(CUE[:-4] + ".bin", "rb") as f:
        sector = disc.files(f)["KITA.STR"][0] + 150
    want = f"VOICE {sector // 4500:02d}:{sector // 75 % 60:02d}:{sector % 75:02d}"
    with open("work/qa/marker/cutscene/log.txt", encoding="utf-8", errors="replace") as f:
        found = [line.strip() for line in f if "VOICE" in line]
    return [] if found and found[-1].endswith(want) else [f"KITA.STR is at {want}, the game has {found[-1:]}"]


def emu(out, frames, *args):
    subprocess.run([sys.executable, "-X", "utf8", "tools/skill.py", "emu.py", CUE, "--out", out, "--script",
                    "tools/debug/warp.lua", *args, "--debugger", "--frames", str(frames), "--shot-every", "20"],
                   stdin=subprocess.DEVNULL, capture_output=True)


def run_scene(name, args, frames, wanted, dots):
    out = f"work/qa/marker/{name}"
    shutil.rmtree(out, ignore_errors=True)
    emu(out, frames, *args)
    shots =sorted(glob.glob(f"{out}/f*.png"))
    misses = []
    for shot, key, corner in wanted:
        hit = next((s for s in reversed(shots) if matches(s, dots[key], corner)), None)
        if hit:
            shutil.copy(hit, f"{SHOTS}/box_{shot}.png")
        else:
            misses.append(f"{name}: {key} is not at {corner} in any of {len(shots)} shots ({out})")
    return misses


def run_views(jobs, dots):
    """Every string in the viewer. The ending house fades in and out all along, so it is viewed twice at once, 500 frames
    apart; any other string caught in a fade gets one later try."""
    def view(name, sections, start=None):
        """({id: shot} of the strings that differ from the font, [error])"""
        out = f"work/qa/marker/{name}"
        shutil.rmtree(out, ignore_errors=True)
        done = subprocess.run([sys.executable, "-X", "utf8", "tools/debug/viewall.py", "--rom", CUE, "--out", out,
                               "--jobs", jobs, *(["--start", str(start)] if start else []), *map(str, sections)],
                              stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8",
                              errors="replace")
        if done.returncode:
            return {}, [f"viewall.py failed:\n{done.stdout}{done.stderr}"]
        bad = {}
        for path in sorted(glob.glob(f"{out}/*/v*.png")):
            folder, name = os.path.split(path)
            key = f"{os.path.basename(folder)}.{int(name[1:4]):02d}"
            # the stage's gauges cover some dots, and its art has white dots of its own
            if not matches(path, dots[key], VIEW, SCENE_BOXES, hidden=0.15, noise=0.1):
                bad[key] = path
        return bad, []

    with ThreadPoolExecutor(2) as ex:
        first = ex.submit(view, "view", sorted(viewall.SCENE))
        again = ex.submit(view, "view_ending", [ENDING], viewall.START + 500)
        bad, errors = first.result()
        bad_again, errors_again = again.result()
    errors += errors_again
    bad = {k: p for k, p in bad.items() if not k.startswith(f"{ENDING:03d}.") or k in bad_again}
    if bad and not errors:
        still, errors = view("view_later", sorted({int(k[:3]) for k in bad}), viewall.START + 1100)
        bad = {k: p for k, p in bad.items() if k in still}
    return errors + [f"{key}: the shot differs from the font ({path})" for key, path in bad.items()]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--jobs", default="8", help="viewer runs at once (emu.py queues past the machine's limit)")
    args = ap.parse_args()
    os.chdir(ROOT)
    if not os.path.isfile(CARD):
        sys.exit(f"{CARD} is missing: run tools/debug/check.py once")
    if subprocess.run([sys.executable, "-X", "utf8", "build.py", "--marker"], stdin=subprocess.DEVNULL).returncode:
        return 1
    strings = entext.texts(gametext.load(), markers=True)
    dots = {key: entext.dots(text, group) for key, (group, text) in strings.items() if group in entext.GROUPS}
    os.makedirs(SHOTS, exist_ok=True)
    for old in glob.glob(f"{SHOTS}/box_*.png"):
        os.remove(old)
    with ThreadPoolExecutor(len(SCENES) + 2) as ex:
        jobs = [ex.submit(run_scene, *scene, dots) for scene in SCENES]
        jobs += [ex.submit(warning_scene), ex.submit(run_views, args.jobs, dots)]
        misses = [m for job in jobs for m in job.result()]
    misses += voice_file()
    print(f"{len(dots)} strings, {sum(len(s[3]) for s in SCENES)} box shots, {len(misses)} misses")
    for m in misses:
        print("MISS", m)
    text = "work/qa/marker/text.tsv"
    if subprocess.run([sys.executable, "-X", "utf8", "tools/entext.py", "export", text]).returncode:
        return 1
    gate = subprocess.run([sys.executable, "-X", "utf8", "tools/skill.py", "boxes.py", text, "docs/boxes.tsv"])
    return 1 if misses or gate.returncode else 0


if __name__ == "__main__":
    sys.exit(main())
