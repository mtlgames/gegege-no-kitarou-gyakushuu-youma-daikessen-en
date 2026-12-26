"""Story pass through the review agent (docs/decisions.md D8): one read-only reviewer per chapter that has no current verdict.

    python -X utf8 tools/story_review.py [CHAPTER ..]    chapters by file stem; default: every one qa_gate.py lists as open

Rewrites the chapter files, runs the reviewer on each (4 at a time) and records its verdict with qa_gate.py; Minors go to
docs/polish.md. Reports: work/qa/story/reports/. Exit 1 if a chapter failed to run or has an open issue.
"""
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "work/qa/story"
INPUTS = ["docs/synopsis.md", "docs/style-reference.md", "glossary.md"]


def run(*cmd, **kw):
    kw = {"stdin": subprocess.DEVNULL, **kw} if "input" not in kw else kw
    return subprocess.run([sys.executable, "-X", "utf8", *cmd], cwd=ROOT, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", **kw)


def read(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return f.read()


def review(name):
    prompt = read("docs/story-reviewer-brief.md") + "\nYou cannot open files: everything you need is below.\n"
    for path in INPUTS + [f"{BASE}/chapters/{name}.txt"]:
        prompt += f"\n===== {path}\n{read(path)}"
    report = f"{BASE}/reports/{name}.md"
    done = run("tools/skill.py", "review_agent.py", "codex", "--out", report, input=prompt)
    if done.returncode:
        return name, 1, done.stdout[-500:] + done.stderr[-500:]
    done = run("tools/skill.py", "qa_gate.py", "verdict", report, f"{BASE}/verdicts/{name}.tsv", "--polish", "docs/polish.md")
    return name, done.returncode, done.stdout + done.stderr


def main():
    for folder in ("reports", "verdicts"):
        os.makedirs(os.path.join(ROOT, BASE, folder), exist_ok=True)
    print(run("tools/batches.py", "chapters").stdout.strip())
    gate = ("tools/skill.py", "qa_gate.py")
    print(run(*gate, "init", f"{BASE}/manifest.tsv", f"{BASE}/chapters", "--glob", "*.txt").stdout.strip())
    names = sys.argv[1:]
    if not names:
        todo = run(*gate, "todo", f"{BASE}/manifest.tsv", f"{BASE}/verdicts", "--size", "1").stdout
        names = sorted(n[:-4] for n in os.listdir(os.path.join(ROOT, BASE, "chapters")) if n in todo)
    print("reviewing", names)
    with ThreadPoolExecutor(4) as pool:
        results = list(pool.map(review, names))
    for name, code, out in results:
        print(f"{name}: exit {code} {out.strip()}")
    return int(any(code for _, code, _ in results))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
