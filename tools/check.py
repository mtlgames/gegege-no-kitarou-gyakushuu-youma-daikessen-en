"""One-command check: the dump's hash and every test in tests/. Exit 1 on any failure."""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STEPS = [
    [sys.executable, "-X", "utf8", "tools/check_rom.py"],
    [sys.executable, "-X", "utf8", "-m", "unittest", "discover", "-s", "tests"],
]
failed = [" ".join(s[3:]) for s in STEPS if subprocess.run(s, cwd=ROOT).returncode]
print("CHECK FAILED: " + "; ".join(failed) if failed else "CHECK OK")
sys.exit(bool(failed))
