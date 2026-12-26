"""English text: font, widths, encoder, boxes and marker lines. Engine: src/text.asm; formats: docs/re/text.md.

    python -X utf8 tools/entext.py check           every English string fits its box and section
    python -X utf8 tools/entext.py export OUT.tsv  "id, group, jp, en" for boxes.py (marker lines where untranslated)
    python -X utf8 tools/entext.py widths OUT.tsv  "char, px"
    python -X utf8 tools/entext.py wrap IN.tsv OUT.tsv   break the over-wide lines of "id, English" rows (for `batches.py fix`)

Tags in "en": [n] new line, [c] at the start of a line centres it on the box's centre, [x=NN] moves to NN px from the
box's left edge (choices). exe.json strings are drawn by the BIOS font: plain text, turned into full-width letters.
"""
import argparse
import os
import re
import struct
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import fad  # noqa: E402
import gametext  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_FILE = os.path.join(ROOT, "fonts", "ark12.txt")
ROWS, RECORD = 12, 32
SPACE = 4  # px; the font's own space is 6, wide next to its 6 px letters
END, SET_X, NEWLINE = 0x00, 0x01, 0x0A
TAG = re.compile(r"\[n\]|\[c\]|\[x=(\d+)\]|\[|.", re.S)

# group -> line width in px, lines, centre in px from the left edge (None: never centred). Measured in the marker build:
# docs/boxes.tsv has the shot of each; docs/re/text.md the box positions.
GROUPS = {
    "dialogue": (230, 3, None),  # box at x 86 (cutscenes, hub, encyclopedia) or 40 (hints during play)
    "name": (74, 2, None),       # box at x 10; the dialogue starts 76 px further right
    "title": (240, 1, 120),      # stage name under the picture, box at x 40
    "message": (240, 4, 120),    # memory card messages, box at x 40
    "caption": (180, 1, 90),     # "time passes" on a black screen, box at x 70
}
CAPTIONS = {"087.00", "087.10", "087.51"}  # one per ending route, all drawn by 0x8002BED0
NAMES = {
    "鬼太郎", "目玉の親父", "モウリョウ", "砂かけ婆", "一反木綿", "子泣き爺", "ぬりかべ", "猫娘", "ねずみ男", "カミナリ",
    "白山坊", "雪ん子", "雪男", "雪女", "輪入道", "夜行さん", "大ムカデ", "たんたん坊", "かまいたち", "二口女", "ラグレシア",
    "ドラキュラ", "バックベアード", "バック[n]ベアード", "山田", "村人", "？？？", "アナウンサー",
}
BUTTON_HELP = "068.89"  # the game lays its triangle button over the first 12 px of lines 1 and 3
ICON = "[x=14]"         # so those two lines start here
MESSAGES = range(55, 80)  # section 068
# EXE strings: id -> (address, bytes with terminator, letters per line, lines). The warning moves to the start of its
# unused English twin (that one is for another console region) and takes the room of both.
EXE_STRINGS = {
    "exe.8002334c": (0x800232F8, 0x80023388 - 0x800232F8, 17, 4),
    "exe.800e4b04": (0x800E4B04, 64, 32, 1),
}
WARNING_RECORD = 0x800E5F24  # u16 x, u16 y, u32 string
WARNING_CORNER = 16, 84      # letters are 17 px apart, lines 18
WARNING_ORIGINAL = 80, 92, 0x8002334C  # the record as the dump has it
# Everything that points into the warning's room once it is patched: the record above and the English twin's own
WARNING_READERS = {(0x800E5F28, 0x800232F8), (0x800E5F34, 0x800232F8)}
TORTURE = ("026.00", "026.01")  # the marker build shows every glyph in these two, instead of the marker line


def load_font(path=FONT_FILE):
    """{character: (advance, [12 row bit masks, bit 0 = left])}, in code order from 0x20."""
    glyphs = {}
    with open(path, encoding="utf-8") as f:
        lines = f.read().split("\n")
    for i, line in enumerate(lines):
        if line.startswith("= "):
            char, width = line[2], int(line[4:])
            rows = [sum(1 << x for x, dot in enumerate(row) if dot == "#") for row in lines[i + 1:i + 1 + ROWS]]
            glyphs[char] = (SPACE if char == " " else width, rows)
    return glyphs


FONT = load_font()
CODES = {char: 0x20 + i for i, char in enumerate(FONT)}


def font_section():
    """Section 0x12: 32-byte records, 12 u16 rows then the advance (src/text.asm)."""
    return b"".join(struct.pack(f"<{ROWS}HB7x", *rows, width) for width, rows in FONT.values())


def width(text):
    """Width in px of one line; [x=NN] counts from the box's left edge."""
    x = widest = 0
    for m in TAG.finditer(text):
        if m[1]:
            x = int(m[1])
        elif m[0] != "[c]":
            x += FONT[m[0]][0]
        widest = max(widest, x)
    return widest


def encode(text, group):
    """English with tags -> the bytes src/text.asm reads (no terminator)."""
    centre = GROUPS[group][2]
    out = []
    for line in text.split("[n]"):
        raw = bytearray()
        if line.startswith("[c]"):
            if centre is None:
                raise ValueError(f"[c] in a {group} string: that box has no centre: {text!r}")
            line = line[3:]
            line = f"[x={centre - width(line) // 2}]" + line
        for m in TAG.finditer(line):
            if m[1]:
                x = int(m[1])
                if not 1 <= x <= 255:
                    raise ValueError(f"x {x} is outside 1..255: {text!r}")
                raw += bytes((SET_X, x))
            elif m[0] in CODES:
                raw.append(CODES[m[0]])
            else:
                raise ValueError(f"no glyph for {m[0]!r} in {text!r}")
        out.append(bytes(raw))
    return bytes((NEWLINE,)).join(out)


def choice_line():
    """The last line of a yes/no message: the game's highlight boxes are centred 84 and 174 px from the box's left."""
    yes, no = 84 - (width("Yes") - 1) // 2, 174 - (width("No") - 1) // 2
    return f"[x={yes}]Yes[x={no}]No"


def is_choice(entry):
    return entry["jp"].endswith("いいえ")


def dots(text, group):
    """{(x, y)} of the dots the drawer sets for a tagged string, from the box's top left corner."""
    out = set()
    x = y = 0
    data = iter(encode(text, group))
    glyphs = list(FONT.values())
    for code in data:
        if code == NEWLINE:
            x, y = 0, y + ROWS
        elif code == SET_X:
            x = next(data)
        else:
            advance, rows = glyphs[code - 0x20]
            out |= {(x + dx, y + dy) for dy, row in enumerate(rows) for dx in range(12) if row >> dx & 1}
            x += advance
    return out


def exe_bytes(text):
    """Shift-JIS full-width letters, for the strings the BIOS font draws."""
    out = "".join("　" if c == " " else chr(ord(c) + 0xFEE0) if "!" <= c <= "~" else c
                  for c in text.replace("[n]", "\n"))
    return out.encode("cp932")


def warning_marker():
    _, _, chars, lines = EXE_STRINGS["exe.8002334c"]
    return "[n]".join(f"WARNING LINE {i + 1}".ljust(chars - 1) + "|" for i in range(lines))


def patch_exe(exe, files, markers=False):
    """The EXE with its two strings in English."""
    out = bytearray(exe)
    record = struct.unpack_from("<HHI", out, WARNING_RECORD - fad.EXE_BASE)
    if record != WARNING_ORIGINAL:
        raise ValueError(f"the warning record is {record}, expected {WARNING_ORIGINAL}: not the original EXE")
    all_texts = texts(files, markers)
    for key, (addr, size, _, _) in EXE_STRINGS.items():
        group, text = all_texts[key]
        bad = problems(text, group)
        if bad:
            raise ValueError(f"{key}: " + "; ".join(bad))
        out[addr - fad.EXE_BASE:addr - fad.EXE_BASE + size] = exe_bytes(text).ljust(size, b"\0")
    struct.pack_into("<HHI", out, WARNING_RECORD - fad.EXE_BASE, *WARNING_CORNER, EXE_STRINGS["exe.8002334c"][0])
    return bytes(out)


def group_of(entry):
    section, _, index = entry["id"].partition(".")
    jp = entry["jp"]
    if section == "exe":
        return "warning" if entry["id"] == "exe.8002334c" else "save_title"
    if jp in NAMES:
        return "name"
    if entry["id"] in CAPTIONS:
        return "caption"
    if jp.startswith("　") and entry["id"] != BUTTON_HELP:
        return "title"
    if section == "068" and int(index) in MESSAGES:
        return "message"
    return "dialogue"


def problems(text, group, entry=None):
    """Reasons why an English string doesn't fit its box."""
    if group in ("warning", "save_title"):
        _, size, chars, count = EXE_STRINGS["exe.8002334c" if group == "warning" else "exe.800e4b04"]
        lines = text.split("[n]")
        out = [f"{len(line)} letters, the {group} has {chars}: {line}" for line in lines if len(line) > chars]
        if len(lines) > count or len(exe_bytes(text)) > size - (group == "warning"):  # the title field may be full
            out.append(f"{len(lines)} lines, {len(exe_bytes(text))} bytes, the {group} has {count} and {size}")
        return out
    if entry and is_choice(entry) and (text.count("[n]") != 3 or not text.endswith("[n]" + choice_line())):
        return [f"a yes/no message needs {choice_line()} as its 4th line, where the highlight boxes are"]
    px, count, _ = GROUPS[group]
    lines = text.split("[n]")
    if entry and entry["id"] == BUTTON_HELP and [i for i, line in enumerate(lines) if line.startswith(ICON)] != [0, 2]:
        return [f"lines 1 and 3 must start with {ICON}: the game draws the button there"]
    out = [f"{len(lines)} lines, the {group} box has {count}"] if len(lines) > count else []
    for line in lines:
        try:
            if width(line) > px:
                out.append(f"{width(line)} px, the {group} box has {px}: {line}")
        except KeyError as e:
            out.append(f"no glyph for {e}: {line}")
    return out


def marker(entry, group):
    """Stand-in for an untranslated string: its id, and a "|" as the last character the width budget allows, on every line."""
    px, count, _ = GROUPS[group]
    lines = 1 if group == "name" else max(1, min(count, entry["jp"].count("[n]") + 1))
    bar = f"[x={px - FONT['|'][0]}]|"
    out = []
    for i in range(lines):
        text = entry["id"] if i == 0 else ""
        for word in "" if group == "name" else ("The quick", "brown fox", "jumps"):
            if width(f"{text} {word}") < px - FONT["|"][0]:
                text = f"{text} {word}".strip()
        out.append(text + bar)
    if is_choice(entry):
        out[-1] = choice_line()
    if entry["id"] == BUTTON_HELP:
        out = [ICON + entry["id"] + bar, bar, ICON + bar]
    return "[n]".join(out)


def torture():
    """Every glyph of the font, a double space and [c], in lines that fit the dialogue box: [string, string]."""
    lines, px = [""], GROUPS["dialogue"][0]
    for char in "  " + "".join(FONT):
        if width(lines[-1] + char) > px:
            lines.append("")
        lines[-1] += char
    return ["[n]".join(lines[:3]), "[n]".join(lines[3:])]


def texts(files, markers=False):
    """{id: (group, text)} the build inserts. markers: marker lines for all; else only for untranslated strings."""
    english = {} if markers else gametext.english(files)
    out = {}
    for entries in files.values():
        for e in entries:
            group = group_of(e)
            if e["id"] in english:
                out[e["id"]] = group, english[e["id"]]
            elif group == "warning":
                out[e["id"]] = group, warning_marker()
            elif group == "save_title":
                out[e["id"]] = group, "Marker save title"
            else:
                out[e["id"]] = group, marker(e, group)
    if markers:
        for key, text in zip(TORTURE, torture()):
            out[key] = "dialogue", text
    return out


def sections(files, markers=False):
    """{archive entry number: text section bytes}"""
    all_texts = texts(files, markers)
    out = {}
    for name, entries in files.items():
        if name == "exe":
            continue
        raws = []
        for e in entries:
            group, text = all_texts[e["id"]]
            bad = problems(text, group, e)
            if bad:
                raise ValueError(f"{e['id']}: " + "; ".join(bad))
            raws.append(encode(text, group))
        section = gametext.pack_section(raws)
        if len(section) > fad.TEXT_MAX:
            raise ValueError(f"section {name}: {len(section):#x} bytes, limit {fad.TEXT_MAX:#x}")
        out[int(name)] = section
    return out


def wrap(text, group):
    """Break each over-wide line into as few lines as it needs, as even as possible. Tags and [n] stay where they are."""
    px = GROUPS[group][0]

    def split(words, count):  # best (widest line, lines) for these words in count lines
        if count == 1:
            return width(" ".join(words)), [" ".join(words)]
        best = None
        for i in range(1, len(words) - count + 2):
            rest, tail = split(words[i:], count - 1)
            got = max(width(" ".join(words[:i])), rest), [" ".join(words[:i])] + tail
            if best is None or got[0] < best[0]:
                best = got
        return best

    out = []
    for line in text.split("[n]"):
        words, count = line.split(" "), 1
        while width(line) > px and count < min(len(words), 6):
            count += 1
            got, lines = split(words, count)
            if got <= px:
                line = "[n]".join(lines)
                break
        out.append(line)
    return "[n]".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["check", "export", "widths", "wrap"])
    ap.add_argument("out", nargs="?")
    ap.add_argument("to", nargs="?")
    args = ap.parse_args()
    files = gametext.load()
    if args.command == "wrap":
        if not args.to:
            ap.error("wrap needs IN.tsv OUT.tsv")
        by_id = {e["id"]: e for entries in files.values() for e in entries}
        with open(args.out, encoding="utf-8") as f:
            rows = [line.rstrip("\n").split("\t", 1) for line in f if line.strip()]
        with open(args.to, "w", encoding="utf-8", newline="\n") as f:
            for key, text in rows:
                group = group_of(by_id[key])
                f.write(f"{key}\t{wrap(text, group) if group in GROUPS else text}\n")
        return 0
    if args.command == "check":
        by_id = {e["id"]: e for entries in files.values() for e in entries}
        bad = [f"{key}: {p}" for key, (group, text) in texts(files).items() for p in problems(text, group, by_id[key])]
        print("\n".join(bad) if bad else f"{len(gametext.english(files))} English strings fit")
        if not bad:
            sections(files)
        return bool(bad)
    if not args.out:
        ap.error(f"{args.command} needs OUT.tsv")
    if args.command == "widths":
        rows = [f"{char}\t{px}" for char, (px, _) in FONT.items()]
    else:
        strings = texts(files)
        rows = []
        for entries in files.values():
            for e in entries:
                group, text = strings[e["id"]]
                if group == "save_title":  # only the console's own memory card screen shows it; check covers its size
                    continue
                plain = re.sub(r"\[c\]|\[x=\d+\]", " ", text)
                rows.append("\t".join((e["id"], group, e["jp"].replace("[n]", "\\n"), plain.replace("[n]", "\\n"))))
    with open(args.out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(rows) + "\n")
    print(f"{len(rows)} rows -> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
