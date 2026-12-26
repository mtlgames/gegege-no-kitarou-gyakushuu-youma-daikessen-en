"""Phase 7 check: the build holds all text and graphics, writes nothing else, and docs/polish.md is fully ticked.

tools/phase6.py covers script lint (control codes too), text fit, the story pass and the redraws; tools/romcheck.py
builds the disc and compares it with the dump. The two run at the same time. Exit 1 on any failure.
"""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STEPS = ("tools/phase6.py", "tools/romcheck.py")


def main():
    running = {name: subprocess.Popen([sys.executable, "-X", "utf8", name], cwd=ROOT, stdin=subprocess.DEVNULL,
                                      stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                                      errors="replace") for name in STEPS}
    failed = False
    for name, process in running.items():
        output = process.communicate()[0]
        print(f"== {name}\n{output.strip()}")
        failed |= process.returncode != 0
    with open(os.path.join(ROOT, "docs", "polish.md"), encoding="utf-8") as f:
        open_items = [line.strip() for line in f if re.match(r"\s*- \[ \]", line)]
    print(f"== docs/polish.md: {len(open_items)} unticked", *open_items, sep="\n")
    sys.exit(bool(failed or open_items))


if __name__ == "__main__":
    main()
