"""One-command check: the dump's hash, the script lint, the text fit and every test in tests/. Exit 1 on any failure.
The pre-commit hook and tools/phase7.py both run this, so a check added here is in both.
Each step runs in its own process, all at the same time: no two may write to the same place.
"""
import glob
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TESTS = sorted(os.path.relpath(p, ROOT).replace(os.sep, "/") for p in glob.glob(os.path.join(ROOT, "tests", "test_*.py")))
STEPS = [["tools/check_rom.py"], ["tools/batches.py", "lint"], ["tools/entext.py", "check"],
         *(["-m", "unittest", path] for path in TESTS)]


def main():
    if not TESTS:
        sys.exit("CHECK FAILED: no tests found")
    running = [(" ".join(a for a in step if a not in ("-m", "unittest")), subprocess.Popen([sys.executable, "-X", "utf8", *step], cwd=ROOT, stdin=subprocess.DEVNULL,
                                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                                           encoding="utf-8", errors="replace")) for step in STEPS]
    failed = []
    for name, process in running:
        output = process.communicate()[0]
        print(f"== {name}\n{output.strip()}")
        if process.returncode:
            failed.append(name)
    print("CHECK FAILED: " + "; ".join(failed) if failed else "CHECK OK")
    sys.exit(bool(failed))


if __name__ == "__main__":
    main()
