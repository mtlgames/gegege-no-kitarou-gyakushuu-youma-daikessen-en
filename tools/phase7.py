"""Phase 7 check: the build holds all text and graphics, writes nothing else, and docs/polish.md is fully ticked.

tools/check.py is the check the pre-commit hook runs too (script lint, text fit, the tests with the disc comparison).
This adds what needs the skill or local QA files: tools/phase6.py (story pass, redraws), the box gate over the English
export (the measured boxes of docs/boxes.tsv with their shots) and the scan for Japanese left in a fresh build
(tools/romcheck.py --scan). The steps run at the same time. Exit 1 on any failure.
"""
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def start(*cmd):
    return subprocess.Popen([sys.executable, "-X", "utf8", *cmd], cwd=ROOT, stdin=subprocess.DEVNULL,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                            errors="replace")


def main():
    with tempfile.TemporaryDirectory() as folder:
        export = os.path.join(folder, "text.tsv")
        written = start("tools/entext.py", "export", export)
        output = written.communicate()[0]
        if written.returncode:
            sys.exit(f"the text export failed:\n{output}")
        steps = {
            "check": ["tools/check.py"],
            "phase 6": ["tools/phase6.py"],
            "box gate": ["tools/skill.py", "boxes.py", export, "docs/boxes.tsv", "--root", ROOT],
            "disc and Japanese left": ["tools/romcheck.py", "--scan"],
        }
        running = {name: start(*cmd) for name, cmd in steps.items()}
        failed = False
        for name, process in running.items():
            output = process.communicate()[0]
            print(f"== {name}: {'FAIL' if process.returncode else 'ok'}\n{output.strip()}")
            failed |= process.returncode != 0
    with open(os.path.join(ROOT, "docs", "polish.md"), encoding="utf-8") as f:
        open_items = [line.strip() for line in f if re.match(r"\s*- \[ \]", line)]
    print(f"== docs/polish.md: {len(open_items)} unticked", *open_items, sep="\n")
    sys.exit(bool(failed or open_items))


if __name__ == "__main__":
    main()
