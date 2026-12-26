"""Phase 8 check: the build boots, and what the QA tour showed of it was reviewed and is complete.

    python -X utf8 tools/phase8.py

Needs the runs and sheets of tools/tour.py (both `tour.py` and `tour.py --jp`) and codex's verdicts (docs/status.md has the
commands). The build is made again first, so verdicts on another build than the sources give do not count. Then, at the same
time: the boot smoke test; qa_gate.py (every sheet of the tour has a current ok/fixed verdict, docs/polish.md is ticked);
textcover.py (every string was on screen, or docs/text_unshown.tsv says why not); inkbox.py on the yes/no boxes and on every
centred title and caption; and every row of the graphics-text survey (docs/re/graphics.md) has a reviewed sheet that shows it.
Exit 1 on any failure.
"""
import glob
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(ROOT, "tools"))
import entext  # noqa: E402
import gametext  # noqa: E402

GATE = ["work/qa/manifest.tsv", "work/qa/verdicts"]
RUNS = "work/qa/cover"
# the yes/no highlight boxes, in the shots of tour scene save_over: with No chosen (2nd shot) and with Yes (3rd)
CHOICES = [(1, "192,214,44,16"), (2, "102,214,44,16")]
# rows of docs/re/graphics.md -> the tour scenes that show them (credits 098-121: "credits")
SCENES = {
    "000_1": ["pause", "boss_names", "helper_lamp", *(f"helper_{i}" for i in range(6))],
    "023_0": ["boot"], "024_0": ["title"], "024_1": ["boot", "options"], "055_1": ["castle_banner"], "068_0": ["hub"],
    "068_1": ["map", "friends", "hub", "save_over", "load", *(f"letters_{i}" for i in (1, 2, 3))], "069_0": ["button_help"],
    "077_0": ["ency"], "078_0": ["ency_kitaro"], "079_0": ["ency_medama"], "080_0": ["ency_sunakake"],
    "081_0": ["ency_konaki"], "082_0": ["ency_nurikabe"], "083_0": ["ency_ittan"], "084_0": ["ency_neko"],
    "085_0": ["ency_nezumi"], "097_0": ["credits"], "097_1": ["credits", "results", "results_level"],
    **{f"{n:03}_0": ["credits"] for n in range(98, 122)}, "122_0": ["credits"],
}


def run(*cmd):
    """(exit code, output)"""
    p = subprocess.run([sys.executable, "-X", "utf8", *cmd], cwd=ROOT, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    return p.returncode, p.stdout.strip()


def centred():
    """inkbox.py over the yes/no boxes and every title and caption; the strings' boxes are tour.py's."""
    shots = sorted(glob.glob(f"{RUNS}/save_over/f0*.png"))
    if len(shots) < 3:
        return 1, "no shots of tour scene save_over"
    jobs = [(shots[i], rect) for i, rect in CHOICES]
    jobs += [(shots[i], CHOICES[1 - i // 2][1]) for i in (1, 2)]    # and the option that is not chosen, on black
    ids = [e["id"] for entries in gametext.load().values() for e in entries]
    groups = {e["id"]: entext.group_of(e) for entries in gametext.load().values() for e in entries}
    for key in ids:
        if groups[key] in ("title", "caption"):
            found = glob.glob(f"{RUNS}/view_*/v{key}.png")
            if not found:
                return 1, f"no shot of {key}"
            jobs.append((found[0], "40,192,240,12" if groups[key] == "title" else "70,180,180,12"))
    with ThreadPoolExecutor(8) as ex:
        results = list(ex.map(lambda j: (j, run("tools/skill.py", "inkbox.py", *j)), jobs))
    bad = [f"{path} {rect}: {out}" for (path, rect), (code, out) in results if code]
    return bool(bad), "\n".join([f"{len(jobs)} boxes, {len(bad)} off centre", *bad])


def survey():
    """Every row of the graphics-text survey is on a sheet of the manifest (whose verdicts qa_gate.py checks)."""
    with open("docs/re/graphics.md", encoding="utf-8") as f:
        rows = re.findall(r"^\| (\d{3}_\d) \|", f.read(), re.M)
    with open(GATE[0], encoding="utf-8") as f:
        sheets = {re.sub(r"_\d+$", "", line.split("\t")[0]) for line in f if "\t" in line}
    bad = [f"{r}: no scene in tools/phase8.py" for r in rows if r not in SCENES]
    bad += [f"{r}: no sheet of scene {s}" for r in rows for s in SCENES.get(r, []) if s not in sheets]
    return bool(bad or not rows), "\n".join([f"{len(rows)} rows, {len(bad)} not shown", *bad])


def main():
    os.chdir(ROOT)
    code, output = run("build.py")
    if code:
        sys.exit(f"the build failed:\n{output}")
    steps = {
        "smoke": lambda: run("tools/smoke.py"),
        "visual QA": lambda: run("tools/skill.py", "qa_gate.py", "check", *GATE, "--polish", "docs/polish.md"),
        "text coverage": lambda: run("tools/skill.py", "textcover.py", RUNS, "build/strings.tsv", "--waive",
                                     "docs/text_unshown.tsv"),
        "centred boxes": centred,
        "graphics survey": survey,
    }
    with ThreadPoolExecutor(len(steps)) as ex:
        jobs = {name: ex.submit(step) for name, step in steps.items()}
        failed = False
        for name, job in jobs.items():
            code, output = job.result()
            print(f"== {name}: {'FAIL' if code else 'ok'}\n{output}")
            failed |= bool(code)
    sys.exit(failed)


if __name__ == "__main__":
    main()
