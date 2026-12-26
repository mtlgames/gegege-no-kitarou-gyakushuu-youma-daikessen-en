"""The debug tool's one check (docs/re/debug.md): every scene from a cold boot, edited saves load, every string shows.

    python -X utf8 tools/debug/check.py [--rom CUE] [--jobs 8]

1. The game writes a memory card itself (warp to the hub's save screen).  2. save.py makes edited copies.
3. scene_states.py regen: every scene of scenes.tsv, then each copy loaded through title > Continue; the edited byte
   must reach the game's own flag array.  4. viewall.py: every string of every text section in the dialogue box.
"""
import argparse
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CUE = "rom/GeGeGe no Kitarou - Gyakushuu! Youma Daikessen (Japan).cue"
SAVE_KEYS = ("- 700 cross 4 - 200 down 4 - 30 down 4 - 30 circle 4 - 200 circle 4 - 400 circle 4 - 200 up 4 - 30 "
             "circle 4 - 600")   # hub menu > record > slot 1 > overwrite "yes"
LOAD_ROUTE = ("1900 -;4 start;100 -;4 start;100 -;4 start;100 -;4 start;100 -;4 start;400 -;4 start;400 -;"
              "4 down;100 -;4 circle;300 -;4 circle;300 -;4 circle;300 -;4 up;60 -;4 circle;300 -;4 circle;600 -")
# every case sets story flag 0x17 (slot byte 0x25) to 7; the game copies it to 0x800E95CF on load
FLAG, FLAG_ADDR = "25=7", "800E95CF=7"
CASES = {"one_hour": ["--time", "3600"],
         "max_counts": ["--time", "359999", "--a", "999", "--b", "999"],
         "three_slots": ["--copy-to", "3"]}


def run(*cmd):
    print(">", " ".join(cmd), flush=True)
    return subprocess.run([sys.executable, "-X", "utf8", *cmd], cwd=ROOT).returncode


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rom", default=CUE)
    ap.add_argument("--jobs", default="8")
    args = ap.parse_args()
    os.chdir(ROOT)
    saves = "work/saves"
    shutil.rmtree(saves, ignore_errors=True)
    os.makedirs(saves)
    if run("tools/skill.py", "emu.py", args.rom, "--out", "work/qa/makesave", "--script", "tools/debug/warp.lua",
           "--var", "STATE=28", "--var", f"THEN='{SAVE_KEYS}'", "--debugger", "--frames", "6000"):
        return 1
    base = f"{saves}/base.mcd"
    shutil.copy("work/qa/makesave/memcard1.mcd", base)
    for name, edits in CASES.items():
        if run("tools/debug/save.py", base, f"{saves}/case_{name}.mcd", "--flag", FLAG, *edits):
            return 1
    failed = run("tools/skill.py", "scene_states.py", "regen", "tools/debug/scenes.tsv", "--rom", args.rom,
                 "--warp", "tools/debug/warp.lua", "--out", "work/states", "--jobs", args.jobs, "--debugger",
                 "--sav-cases", f"{saves}/case_*.mcd", "--sav-route", LOAD_ROUTE, "--sav-flag", FLAG_ADDR)
    failed |= run("tools/debug/viewall.py", "--rom", args.rom, "--jobs", args.jobs)
    return failed


if __name__ == "__main__":
    sys.exit(main())
