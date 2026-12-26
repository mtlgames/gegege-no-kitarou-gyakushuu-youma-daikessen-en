"""Phase 6 check: the script is translated and lints clean, it fits its boxes, every chapter passed the story review,
and every picture of the survey is redrawn. The parts run at the same time. Exit 1 on any failure.
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STEPS = {
    "script lint": ["tools/batches.py", "lint"],
    "text fit": ["tools/entext.py", "check"],
    "story pass": ["tools/skill.py", "qa_gate.py", "check", "work/qa/story/manifest.tsv", "work/qa/story/verdicts",
                   "--polish", "docs/polish.md"],
    "graphics": ["tools/gfx.py", "check"],
}


def main():
    running = {name: subprocess.Popen([sys.executable, "-X", "utf8", *cmd], cwd=ROOT, stdin=subprocess.DEVNULL,
                                      stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8")
               for name, cmd in STEPS.items()}
    failed = []
    for name, process in running.items():
        output = process.communicate()[0]
        print(f"{'FAIL' if process.returncode else 'ok'}: {name}")
        if process.returncode:
            failed.append(name)
            print(output)
    sys.exit(bool(failed))


if __name__ == "__main__":
    main()
