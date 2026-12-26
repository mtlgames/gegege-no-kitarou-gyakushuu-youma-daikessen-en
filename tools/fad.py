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
LOAD_BUFFER, ENTRY_MAX = 0x8011E800, 258  # sectors; the font starts right after
TEXT_MAX = 0x2000  # text goes to 0x801AB000 and the type 8 loader (0x80032800) writes from 0x801AD000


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


def unpack_entry(entry):
    """[(type or RAM address, bytes)] of an entry's sections."""
    return [(typ, entry[off:off + size]) for off, typ, size in sections(entry)]


def pack_entry(secs):
    """Inverse of unpack_entry: section table, zero record, sections back to back, zero-padded to a sector."""
    pos = (len(secs) + 1) * 12
    table, body = bytearray(), bytearray()
    for typ, data in secs:
        if typ == T_TEXT and len(data) > TEXT_MAX:
            raise ValueError(f"text section is {len(data):#x} bytes, limit {TEXT_MAX:#x} (docs/re/archive.md)")
        table += struct.pack("<3I", pos, typ, len(data))
        body += data
        pos += len(data)
    out = bytes(table) + bytes(12) + bytes(body)
    return out + bytes(-len(out) % SECTOR)


def pack(exe, blobs):
    """(EXE with the index rewritten, DATA.FAD) for the entries in index order; destinations are kept."""
    if len(blobs) != len(index(exe)):
        raise ValueError(f"{len(blobs)} entries, the index has {len(index(exe))}")
    new_exe, at = bytearray(exe), 0
    for i, ((_, _, dest), blob) in enumerate(zip(index(exe), blobs)):
        if len(blob) % SECTOR:
            raise ValueError(f"entry {i}: not a whole number of sectors")
        count = len(blob) // SECTOR
        if dest == LOAD_BUFFER and count > ENTRY_MAX:
            raise ValueError(f"entry {i}: {count} sectors, limit {ENTRY_MAX} (it would overwrite the font)")
        struct.pack_into("<HHI", new_exe, INDEX - EXE_BASE + i * 8, at, count, dest)
        at += count
    return bytes(new_exe), b"".join(blobs)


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
