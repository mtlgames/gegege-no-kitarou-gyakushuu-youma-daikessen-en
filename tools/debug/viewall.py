"""Show every string of every text section in the game's own dialogue box (tools/debug/viewer.lua).

    python -X utf8 tools/debug/viewall.py [--rom CUE] [--out work/qa/view] [--jobs 8] [ENTRY ...]

One cold boot per text section, on the scene that loads it. Fails unless every string id of the section was shown and
shot. Each section gets OUT/<entry>/v<id>.png and a contact sheet OUT/<entry>.png.
"""
import argparse
import glob
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(os.path.join(ROOT, "tools"))
import disc  # noqa: E402
import fad  # noqa: E402

CUE = "rom/GeGeGe no Kitarou - Gyakushuu! Youma Daikessen (Japan).cue"
# text section (archive entry) -> scene that loads it. 030 is a byte-identical copy of 031 (tests/test_debug.py).
SCENE = {26: "graveyard", 28: "forest", 31: "kaminari", 32: "haunted_house", 35: "gashadokuro", 36: "snow_mountain",
         37: "ice_cave", 40: "graveyard_2", 41: "wanyudo_lake", 46: "underground", 51: "village", 53: "forest_2",
         55: "youkai_castle", 58: "castle_hall", 59: "frankenstein", 62: "rafflesia", 64: "dracula",
         66: "backbeard_path", 67: "backbeard", 68: "hub", 69: "prologue", 77: "ency_list", 87: "ending_house"}
START, STEP = 3850, 12   # first string's frame and frames per string (viewer.lua)
LATE = {32: 4350, 46: 4350}  # scenes whose own dialogue ends in a fade while the viewer would be running


def counts():
    exe, data = disc.read_file(fad.EXE_NAME), disc.read_file(fad.FAD_NAME)
    return {i: len(fad.strings(sec)) for i, _, sec in fad.text_sections(fad.entries(exe, data))}


def view(args, entry, count):
    out = os.path.join(args.out, f"{entry:03d}")
    start = args.start or LATE.get(entry, START)
    for old in glob.glob(os.path.join(out, "v*.png")):
        os.remove(old)
    r = subprocess.run([sys.executable, "-X", "utf8", "tools/skill.py", "emu.py", args.rom, "--out", out,
                        "--script", "tools/debug/warp.lua", "--script", "tools/debug/viewer.lua",
                        "--var", f"SCENE='{SCENE[entry]}'", "--var", f"START={start}", "--debugger",
                        "--frames", str(start + STEP * count + 60)],
                       cwd=ROOT, stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8",
                       errors="replace")
    log = os.path.join(out, "log.txt")
    text = open(log, encoding="utf-8", errors="replace").read() if os.path.exists(log) else ""
    shots = sorted(glob.glob(os.path.join(out, "v*.png")))
    if r.returncode or f"SECTION {count} strings" not in text or len(shots) != count:
        return f"{entry:03d} ({SCENE[entry]}): exit {r.returncode}, {len(shots)}/{count} shown ({out})"
    sheet = Image.new("RGB", (320 * 5, 240 * ((count + 4) // 5)))
    for k, path in enumerate(shots):
        sheet.paste(Image.open(path).convert("RGB").resize((320, 240)), (k % 5 * 320, k // 5 * 240))
    sheet.save(os.path.join(args.out, f"{entry:03d}.png"))
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rom", default=CUE)
    ap.add_argument("--out", default="work/qa/view")
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--start", type=int, help=f"frame of the first string (default {START}, later for a few scenes)")
    ap.add_argument("entries", nargs="*", type=int)
    args = ap.parse_args()
    os.chdir(ROOT)
    total = counts()
    entries = args.entries or sorted(SCENE)
    with ThreadPoolExecutor(args.jobs) as ex:
        misses = [m for m in ex.map(lambda e: view(args, e, total[e]), entries) if m]
    print(f"{len(entries) - len(misses)}/{len(entries)} sections shown, "
          f"{sum(total[e] for e in entries)} strings -> {args.out}")
    for m in misses:
        print("MISS", m)
    return 1 if misses else 0


if __name__ == "__main__":
    sys.exit(main())
