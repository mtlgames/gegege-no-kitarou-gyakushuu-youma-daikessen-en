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
# entry: (record table in the EXE, records). Wanyudo and Yagyo-san wait further in than any warp reaches.
TABLES = {41: (0x800E52E4, 11), 46: (0x800E5194, 13)}
import disc  # noqa: E402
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
    exe = disc.read_file(fad.EXE_NAME)
    for entry, (table, count) in TABLES.items():     # dialogues no run reaches: the EXE's (speaker, line) records
        for n in range(count):
            speaker, line = struct.unpack_from("<II", exe, table - fad.EXE_BASE + n * 20)
            said.setdefault((entry, line), speaker)
    lines = []
    by_id = {e["id"]: e for rows in script.values() for e in rows.values()}
    for entry in sorted(script):
        rows = sorted(k for k in said if k[0] == entry)
        if rows:
            lines.append(f"\n## {entry:03}")
        for _, i in rows:
            e, who = script[entry].get(i), script[entry].get(said[entry, i])
            if e is None or who is None:
                continue
            en = e.get("en") or by_id.get(e.get("same"), {}).get("en", "")     # a repeated string
            name = who.get("en") or by_id.get(who.get("same"), {}).get("en") or who["jp"]
            lines.append(f"[{e['id']}] {name}: {e['jp']}\n    {en}")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"{out}: {len(said)} lines with their speaker")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
