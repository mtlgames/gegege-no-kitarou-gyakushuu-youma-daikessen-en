"""Who says each line: the script in the order the game showed it, each line with the speaker's name, from the DRAW logs.

    python -X utf8 tools/speakers.py OUT.txt LOG_DIR ..

The script files do not record speakers. A stage draws the name (slot 1) and then the line (slot 0), and textlog.lua logs
both, so the logs of tools/tour.py (work/qa/cover) and of any run with textlog.lua and alldialogue.lua pair them.
The file is for a translation review: `[id] speaker: JP` then `EN`. Lines no log showed with a speaker are listed last.
"""
import glob
import os
import re
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path += [os.path.join(ROOT, "tools")]
import fad  # noqa: E402
import gametext  # noqa: E402
import tour  # noqa: E402


def main(out, dirs):
    os.chdir(ROOT)
    by_sum = {}
    for entry, section in tour.text_sections(tour.EN).items():
        by_sum.setdefault(tour.checksum(section), []).append(entry)
    script = {int(name): {int(e["id"].split(".")[1]): e for e in entries}
              for name, entries in gametext.load().items() if name.isdigit()}
    said = {}       # (entry, line id) -> speaker id
    for directory in dirs:
        for path in glob.glob(f"{directory}/**/log.txt", recursive=True):
            if os.path.basename(os.path.dirname(path)).startswith("view_"):    # the string viewer: no speaker
                continue
            name = None
            with open(path, encoding="utf-8", errors="replace") as f:
                draws = re.findall(r"DRAW (\d+) (\d+) (\d+) ([0-9A-F]{6})", f.read())
            names = {frame: int(string) for frame, string, slot, _ in draws if slot == "1"}
            for frame, string, slot, checksum in draws:
                name = names.get(frame, name)   # a new name is drawn in the line's frame, before or after it
                if slot == "0" and name is not None:    # else the one on screen stays
                    for entry in by_sum.get(int(checksum, 16), []):
                        said.setdefault((entry, int(string)), name)
    lines = []
    for entry in sorted(script):
        rows = sorted(k for k in said if k[0] == entry)
        if rows:
            lines.append(f"\n## {entry:03}")
        for _, i in rows:
            e, who = script[entry].get(i), script[entry].get(said[entry, i])
            if e is None or who is None:
                continue
            lines.append(f"[{e['id']}] {who.get('en') or who.get('jp') or '?'}: {e['jp']}\n    {e.get('en', '')}")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"{out}: {len(said)} lines with their speaker")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
