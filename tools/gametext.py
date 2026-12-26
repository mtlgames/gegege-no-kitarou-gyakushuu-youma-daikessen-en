"""The game's text: codec, text-section packer and the dump into script/. Formats: docs/re/text.md.

    python -X utf8 tools/gametext.py dump            write the missing script/*.json files from rom/
    python -X utf8 tools/gametext.py dump --force    rewrite jp/same in all of them, keeping en/status/notes

script/NNN.json holds the text section of DATA.FAD entry NNN, ids "NNN.SS" (string index); script/exe.json the two
Japanese strings of the EXE, ids "exe.ADDRESS" with "max" = bytes available. "same" names the first entry with the
identical Japanese: an empty "en" there means "use that entry's English" (english()).
In jp/en, "[n]" is a line break and "[XX]" a raw byte.
"""
import argparse
import json
import os
import re
import struct
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import disc  # noqa: E402
import fad  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "script")
NEWLINE = "[n]"
SECTION_BREAK, EXE_BREAK = b"\n\n", b"\n"  # the text drawer skips two bytes; the EXE's warning uses one
# RAM address: bytes available, terminator included (the zeros up to the next datum)
EXE_STRINGS = {
    0x8002334C: 0x80023388 - 0x8002334C,  # modified-console warning (its English twin sits just before it)
    0x800E4B04: 64,                       # memory card save title: the 64-byte field of the "SC" header at 0x800E4B00
}
_ESCAPE = re.compile(r"\[n\]|\[([0-9A-F]{2})\]|.", re.S)


def decode(raw, newline=SECTION_BREAK):
    """Game bytes (no terminator) -> script text."""
    out, i = [], 0
    while i < len(raw):
        if raw.startswith(newline, i):
            out.append(NEWLINE)
            i += len(newline)
            continue
        pair = raw[i:i + 2]
        try:
            char = pair.decode("cp932")
        except UnicodeDecodeError:
            char = ""
        # only characters that encode back to the same two bytes; "[" is the escape marker
        if len(pair) == 2 and len(char) == 1 and char.encode("cp932") == pair:
            out.append(char)
            i += 2
        else:
            out.append(f"[{raw[i]:02X}]")
            i += 1
    return "".join(out)


def encode(text, newline=SECTION_BREAK):
    """Inverse of decode: Shift-JIS as the original game reads it (no terminator)."""
    out = bytearray()
    for m in _ESCAPE.finditer(text):
        if m[0] == NEWLINE:
            out += newline
        elif m[1]:
            out.append(int(m[1], 16))
        else:
            pair = m[0].encode("cp932")
            if len(pair) != 2:
                raise ValueError(f"{m[0]!r} is not a two-byte character: {text!r}")
            out += pair
    return bytes(out)


def pack_section(raws):
    """A text section from its raw strings: u32 offset table, then NUL-terminated strings padded to 4 bytes."""
    pos, table, body = 4 * len(raws), bytearray(), bytearray()
    for raw in raws:
        table += struct.pack("<I", pos + len(body))
        body += raw + bytes(4 - len(raw) % 4)
    return bytes(table + body)


def source(exe=None, data=None):
    """{script file name: [entry]} read from the original disc."""
    exe = exe or disc.read_file(fad.EXE_NAME)
    data = data or disc.read_file(fad.FAD_NAME)
    files = {}
    for i, _, section in fad.text_sections(fad.entries(exe, data)):
        files[f"{i:03d}"] = [{"id": f"{i:03d}.{k:02d}", "jp": decode(raw)}
                             for k, (_, raw) in enumerate(fad.strings(section))]
    files["exe"] = []
    for addr, size in EXE_STRINGS.items():
        off = addr - fad.EXE_BASE
        raw = exe[off:exe.index(b"\0", off)]
        files["exe"].append({"id": f"exe.{addr:08x}", "max": size, "jp": decode(raw, EXE_BREAK)})
    first = {}
    for entries in files.values():
        for e in entries:
            if e["jp"] in first:
                e["same"] = first[e["jp"]]
            else:
                first[e["jp"]] = e["id"]
    return files


def path_of(name):
    return os.path.join(SCRIPT, name + ".json")


def load():
    """{script file name: [entry]} from script/."""
    out = {}
    for name in sorted(os.listdir(SCRIPT)):
        if name.endswith(".json"):
            with open(os.path.join(SCRIPT, name), encoding="utf-8") as f:
                out[name[:-5]] = json.load(f)
    return out


def english(files):
    """{id: English} with "same" entries filled from their first occurrence; untranslated ids are left out."""
    by_id = {e["id"]: e for entries in files.values() for e in entries}
    out = {}
    for key, e in by_id.items():
        en = e.get("en") or by_id.get(e.get("same"), {}).get("en")
        if en:
            out[key] = en
    return out


def dump(force=False):
    os.makedirs(SCRIPT, exist_ok=True)
    written = 0
    for name, entries in source().items():
        path = path_of(name)
        old = {}
        if os.path.exists(path):
            if not force:
                continue
            with open(path, encoding="utf-8") as f:
                old = {e["id"]: e for e in json.load(f)}
        for e in entries:
            prev = old.get(e["id"], {})
            e["en"] = prev.get("en", "")
            e.update({k: v for k, v in prev.items() if k not in ("id", "jp", "en", "same", "max")})
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(entries, f, ensure_ascii=False, indent=1)
            f.write("\n")
        written += 1
    print(f"{written} files written to {SCRIPT}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["dump"])
    ap.add_argument("--force", action="store_true")
    dump(ap.parse_args().force)
