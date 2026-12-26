"""DATA.FAD archive and text sections. Formats: docs/re/archive.md, docs/re/text.md.

    python -X utf8 tools/fad.py list              index, sections per entry
    python -X utf8 tools/fad.py strings           every string of every text section
    python -X utf8 tools/fad.py extract OUTDIR    one file per entry
"""
import os
import struct
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import disc  # noqa: E402

EXE_NAME, FAD_NAME = "SLPM_872.86", "DATA.FAD"
EXE_BASE = 0x8001F800  # RAM address of EXE file offset 0
INDEX, INDEX_END = 0x800E234C, 0x800E2754
SECTOR = 2048
T_IMAGE, T_FONT, T_CODES, T_TEXT = 0x00, 0x12, 0x13, 0x14


def index(exe):
    """[(sector, sector count, RAM destination)] for each archive entry."""
    return [struct.unpack_from("<HHI", exe, a - EXE_BASE) for a in range(INDEX, INDEX_END, 8)]


def entries(exe, fad):
    return [fad[s * SECTOR:(s + n) * SECTOR] for s, n, _ in index(exe)]


def sections(entry):
    """[(offset, type or RAM address, size)], up to the all-zero terminator."""
    out = []
    while True:
        rec = struct.unpack_from("<3I", entry, len(out) * 12)
        if rec == (0, 0, 0):
            return out
        out.append(rec)


def strings(section):
    """Raw strings of a text section: a u32 offset table, then NUL-terminated Shift-JIS."""
    count = struct.unpack_from("<I", section)[0] // 4
    offs = struct.unpack_from(f"<{count}I", section)
    return [(o, section[o:section.index(b"\0", o)]) for o in offs]


def text_sections(blobs):
    for i, blob in enumerate(blobs):
        for off, typ, size in sections(blob):
            if typ == T_TEXT:
                yield i, off, blob[off:off + size]


def main():
    exe, fad = disc.read_file(EXE_NAME), disc.read_file(FAD_NAME)
    blobs = entries(exe, fad)
    cmd = sys.argv[1]
    if cmd == "extract":
        os.makedirs(sys.argv[2], exist_ok=True)
        for i, blob in enumerate(blobs):
            with open(f"{sys.argv[2]}/{i:03d}.bin", "wb") as f:
                f.write(blob)
    elif cmd == "list":
        for i, (sec, cnt, dest) in enumerate(index(exe)):
            secs = " ".join(f"{t:x}:{s:x}" for _, t, s in sections(blobs[i]))
            print(f"{i:3d} sector {sec:5d} count {cnt:4d} dest {dest:#x}  {secs}")
    elif cmd == "strings":
        for i, off, sec in text_sections(blobs):
            for k, (o, raw) in enumerate(strings(sec)):
                print(f"{i:03d}.{k:02d}\t{off + o:#x}\t{raw.decode('cp932')!r}")


if __name__ == "__main__":
    main()
