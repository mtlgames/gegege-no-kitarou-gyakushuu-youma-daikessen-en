"""Boot smoke test through the skill's emu.py: smoke.py [IMAGE.cue]. Exit code is emu.py's (3 = flat screen).

Default image: build/kitarou_en.cue when built, else the original rom/*.cue. The route ends in the first dialogue.
"""
import glob
import os
import subprocess
import sys

from skill import SKILL

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
image = sys.argv[1] if len(sys.argv) > 1 else "build/kitarou_en.cue"
if len(sys.argv) < 2 and not os.path.exists(image):
    image = glob.glob("rom/*.cue")[0]
sys.exit(subprocess.call([sys.executable, "-X", "utf8", os.path.join(str(SKILL), "scripts", "emu.py"), image,
                          "--out", "work/qa/smoke", "--route", "tools/routes/boot.txt", "--smoke"]))
