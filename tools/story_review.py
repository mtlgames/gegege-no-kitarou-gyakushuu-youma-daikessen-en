"""Story pass through the review agent (docs/decisions.md D8): one read-only reviewer per chapter that has no current verdict.

    python -X utf8 tools/story_review.py [CHAPTER ..]    chapters by file stem; default: every one qa_gate.py lists as open
    python -X utf8 tools/story_review.py check           no review: exit 1 unless the reviewed chapters are the current
                                                         script and every one has a passing verdict (part of phase6.py)

Rewrites the chapter files, runs the reviewer on each (4 at a time) and records its verdict with qa_gate.py; Minors go to
docs/polish.md. Reports: work/qa/story/reports/. Exit 1 if a step or a chapter failed to run or has an open issue.
"""
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "work/qa/story"
INPUTS = ["docs/synopsis.md", "docs/style-reference.md", "glossary.md"]
GATE = ("tools/skill.py", "qa_gate.py")


def run(*cmd, **kw):
    kw = {"stdin": subprocess.DEVNULL, **kw} if "input" not in kw else kw
    return subprocess.run([sys.executable, "-X", "utf8", *cmd], cwd=ROOT, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", **kw)


def must(*cmd):
    """The output of a step the rest depends on; stops here when it fails."""
    done = run(*cmd)
    if done.returncode:
        sys.exit(f"FAILED ({done.returncode}): {' '.join(cmd)}\n{done.stdout}{done.stderr}")
    return done.stdout


def read(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return f.read()


def texts(folder):
    """{file name: bytes} of a folder's chapter files; {} when it doesn't exist."""
    found = {}
    for name in sorted(os.listdir(folder)) if os.path.isdir(folder) else ():
        if name.endswith(".txt"):
            with open(os.path.join(folder, name), "rb") as f:
                found[name] = f.read()
    return found


def outdated():
    """What differs between the current script's chapters and the saved, reviewed ones (and the manifest's list)."""
    with tempfile.TemporaryDirectory() as folder:
        must("tools/batches.py", "chapters", "--out", folder)
        now = texts(folder)
    saved = texts(os.path.join(ROOT, BASE, "chapters"))
    manifest = os.path.join(ROOT, BASE, "manifest.tsv")
    listed = {row.split("\t")[0] + ".txt" for row in read(manifest).splitlines()} if os.path.exists(manifest) else set()
    bad = []
    for name in sorted({*now, *saved, *listed}):
        if name not in now:
            bad.append(f"{name}: no longer a chapter of the script")
        elif name not in saved or name not in listed:
            bad.append(f"{name}: never reviewed")
        elif now[name] != saved[name]:
            bad.append(f"{name}: the script changed after the review")
    return bad


def check():
    bad = outdated()
    print("\n".join(bad + ["run tools/story_review.py"] if bad else ["the chapters match the script"]))
    done = run(*GATE, "check", f"{BASE}/manifest.tsv", f"{BASE}/verdicts", "--polish", "docs/polish.md")
    print((done.stdout + done.stderr).strip())
    return int(bool(bad or done.returncode))


def review(name):
    prompt = read("docs/story-reviewer-brief.md") + "\nYou cannot open files: everything you need is below.\n"
    for path in INPUTS + [f"{BASE}/chapters/{name}.txt"]:
        prompt += f"\n===== {path}\n{read(path)}"
    report = f"{BASE}/reports/{name}.md"
    done = run("tools/skill.py", "review_agent.py", "codex", "--out", report, input=prompt)
    if done.returncode:
        return name, 1, done.stdout[-500:] + done.stderr[-500:]
    done = run(*GATE, "verdict", report, f"{BASE}/verdicts/{name}.tsv", "--polish", "docs/polish.md")
    return name, done.returncode, done.stdout + done.stderr


def main(names):
    if names == ["check"]:
        return check()
    for folder in ("reports", "verdicts"):
        os.makedirs(os.path.join(ROOT, BASE, folder), exist_ok=True)
    print(must("tools/batches.py", "chapters").strip())
    print(must(*GATE, "init", f"{BASE}/manifest.tsv", f"{BASE}/chapters", "--glob", "*.txt").strip())
    if bad := outdated():  # a chapter file left over from an older synopsis
        sys.exit("\n".join(bad))
    if not names:
        todo = must(*GATE, "todo", f"{BASE}/manifest.tsv", f"{BASE}/verdicts", "--size", "1")
        names = [n[:-4] for n in texts(os.path.join(ROOT, BASE, "chapters")) if n in todo]
    print("reviewing", names)
    with ThreadPoolExecutor(4) as pool:
        results = list(pool.map(review, names))
    for name, code, out in results:
        print(f"{name}: exit {code} {out.strip()}")
    return int(any(code for _, code, _ in results))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
