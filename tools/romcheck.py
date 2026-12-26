"""The built disc against the dump and the script: all of the translation is there and nothing else is written.

    python -X utf8 tools/romcheck.py             build into a temporary folder under build/ and compare
    python -X utf8 tools/romcheck.py --scan      then look for Japanese left in the built EXE and text (needs the skill)
    python -X utf8 tools/romcheck.py --boxes     print the changed box of every changed frame (for docs/gfx_rects.tsv)
    python -X utf8 tools/romcheck.py --records   print the sprite table writes (the body of docs/gfx_records.tsv)

disc:     the same files; only the EXE and DATA.FAD differ (every other sector, the licence area too, byte for byte)
text:     every text section, walked string by string, and every offset are what script/ encodes to
EXE:      each write is listed with its original and new bytes (tools/romdiff.py): the archive index, what src/text.asm
          assembles, the warning record and the two translated strings. Nothing outside the replaced drawer reaches into
          it, and only the two warning records point into the warning's room
archive:  the same entries and sections, packed with nothing in between. Byte for byte the original, except text, the
          font, image pixels, the sprite table writes of docs/gfx_records.tsv and the boss name records (gfx.BOSSES)
pictures: docs/gfx_rects.tsv names every sprite frame that carries Japanese. Any other frame renders and reads as
          before; a listed frame changes, only inside its rectangles; no image pixel changes outside a listed cell
redraws:  every section but text and font equals a fresh tools/gfx.py redraw of the dump
"""
import argparse
import contextlib
import os
import struct
import subprocess
import sys
import tempfile
from types import SimpleNamespace

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(ROOT, "tools"))
sys.path.insert(0, ROOT)  # ahead of the PyPA "build" package, if installed
import numpy as np  # noqa: E402

import build  # noqa: E402
import disc  # noqa: E402
import entext  # noqa: E402
import fad  # noqa: E402
import gametext  # noqa: E402
import gfx  # noqa: E402
import romdiff  # noqa: E402
import sprites  # noqa: E402

RECTS = os.path.join(ROOT, "docs", "gfx_rects.tsv")
RECORDS = os.path.join(ROOT, "docs", "gfx_records.tsv")
KNOWN_RUNS = os.path.join(ROOT, "docs", "jp_known.txt")
CHANGED_FILES = {fad.EXE_NAME, fad.FAD_NAME}
CODE_END = 0x800E0000  # the EXE's data tables start above this
# VRAM sets the redraws load -> the entry whose sprite table they read
SETS = [((0, e), e) for e in (23, 24, 55, 68, 69, 77, 97)] + [((0, 77, e), 77) for e in range(78, 86)] + \
       [((0, 97, e), 97) for e in range(98, 122)] + [((0, 97, 123), 123)]


def sectors(path):
    """{name: the files' sectors without sync and address} plus the system area, of a raw image."""
    with open(path, "rb") as f:
        out = {}
        for name, (lba, size) in [("<system area>", (0, 16 * 2048))] + list(disc.files(f).items()):
            if name.strip("\x00\x01"):
                f.seek(lba * 2352)
                raw = f.read((size + 2047) // 2048 * 2352)
                out[name] = b"".join(raw[i + 16:i + 2352] for i in range(0, len(raw), 2352))
        return out


def check_disc(path):
    old, new = sectors(disc.dump_path()), sectors(path)
    if old.keys() != new.keys():
        return [f"disc files differ: {sorted(old)} / {sorted(new)}"]
    return [f"disc: {name} differs" for name in old if name not in CHANGED_FILES and old[name] != new[name]]


# text
def check_string_table(entry, built, want):
    """Walk a built text section: its offset table, then each string against the section the script encodes to."""
    expected = fad.strings(want)
    if len(built) < 4 or struct.unpack_from("<I", built)[0] != 4 * len(expected) or len(built) < 4 * len(expected):
        return [f"text {entry:03}: not a table of {len(expected)} strings"]
    errors = []
    for k, (at, (want_at, raw)) in enumerate(zip(struct.unpack_from(f"<{len(expected)}I", built), expected)):
        end = built.find(b"\0", at) if at < len(built) else -1
        if at != want_at:
            errors.append(f"text {entry:03}.{k:02}: offset {at:#x}, expected {want_at:#x}")
        elif end < 0 or built[at:end] != raw:
            errors.append(f"text {entry:03}.{k:02}: not the script's English")
    if not errors and built != want:
        errors.append(f"text {entry:03}: bytes outside the strings differ")
    return errors


def check_text(new):
    """Every text section of the built archive, changed or not, holds the script's English."""
    files = gametext.load()
    english = gametext.english(files)
    errors = [f"text {e['id']}: no English" for entries in files.values() for e in entries if e["id"] not in english]
    want = entext.sections(files)
    for i, secs in enumerate(new):
        built = [data for typ, data in secs if typ == fad.T_TEXT]
        if len(built) != (i in want):
            errors.append(f"text {i:03}: {len(built)} text sections, the script has {int(i in want)}")
        elif built:
            errors += check_string_table(i, built[0], want[i])
    return errors + [f"text {i:03}: no such archive entry" for i in want if i >= len(new)]


# EXE
def exe_writes(old, new_entries):
    """[(offset, original bytes, new bytes, writer)]: everything the build may write into the EXE."""
    def write(addr, data, writer):
        at = addr - fad.EXE_BASE
        return at, old[at:at + len(data)], data, writer

    with tempfile.TemporaryDirectory() as tree:
        build.write(os.path.join(tree, fad.EXE_NAME), old)
        build.assemble(tree)
        asm = build.read(os.path.join(tree, fad.EXE_NAME))
    low, high = build.DRAWER
    packed = fad.pack(old, [fad.pack_entry(e) for e in new_entries])[0]
    writes = [write(fad.INDEX, packed[fad.INDEX - fad.EXE_BASE:fad.INDEX_END - fad.EXE_BASE], "archive index"),
              (build.CALL - fad.EXE_BASE, struct.pack("<I", build.ORIGINAL_CALL),
               struct.pack("<I", 3 << 26 | (low & 0xFFFFFFF) >> 2), "call to draw_text"),
              write(low, asm[low - fad.EXE_BASE:high - fad.EXE_BASE], "draw_text"),
              (entext.WARNING_RECORD - fad.EXE_BASE, struct.pack("<HHI", *entext.WARNING_ORIGINAL),
               struct.pack("<HHI", *entext.WARNING_CORNER, entext.EXE_STRINGS["exe.8002334c"][0]), "warning record")]
    texts = entext.texts(gametext.load())
    writes += [write(addr, entext.exe_bytes(texts[key][1]).ljust(size, b"\0"), key)
               for key, (addr, size, _, _) in entext.EXE_STRINGS.items()]
    return writes


def readers(exe, low, high):
    """{(address, target)}: data words and lui + load/add pairs that reach into low..high."""
    out = set()
    words = struct.unpack_from(f"<{(len(exe) - 0x800) // 4}I", exe, 0x800)
    for i, word in enumerate(words):
        at = fad.EXE_BASE + 0x800 + 4 * i
        if low <= word < high:
            out.add((at, word))
        if word >> 26 != 0x0F:  # lui
            continue
        register, upper = word >> 16 & 31, (word & 0xFFFF) << 16
        for k, later in enumerate(words[i + 1:i + 12], 1):
            op, imm = later >> 26, later & 0xFFFF
            if later >> 21 & 31 == register and op in (8, 9, 13, 32, 33, 34, 35, 36, 37, 38, 40, 41, 43):
                target = upper + (imm if op == 13 else (imm ^ 0x8000) - 0x8000)
                if low <= target < high:
                    out.add((at + 4 * k, target))
    return out


def into_drawer(exe):
    """Jumps, branches and pointers from outside the replaced drawer to an address inside it."""
    low, high = build.DRAWER
    out = []
    for off in range(0x800, len(exe) - 3, 4):
        at, word = fad.EXE_BASE + off, struct.unpack_from("<I", exe, off)[0]
        if low <= at < high or at == build.CALL:
            continue
        targets = [word]
        op = word >> 26
        if at < CODE_END and op in (2, 3):
            targets.append(0x80000000 | (word & 0x3FFFFFF) << 2)
        if at < CODE_END and op in (1, 4, 5, 6, 7):
            targets.append(at + 4 + 4 * (((word & 0xFFFF) ^ 0x8000) - 0x8000))
        out += [f"EXE: {at:#x} reaches {t:#x}, inside the replaced drawer" for t in targets if low < t < high]
    return out


def check_exe(old, new, new_entries):
    errors, _ = romdiff.check(old, new, set(), exe_writes(old, new_entries))
    errors = [f"EXE: {e}" for e in errors]
    if len(new) != len(old):
        errors.append("EXE: size changed")
    if [d for _, _, d in fad.index(old)] != [d for _, _, d in fad.index(new)]:
        errors.append("EXE: an archive entry's load address changed")
    address, size = entext.EXE_STRINGS["exe.8002334c"][:2]
    found = readers(new, address, address + size)
    if found != entext.WARNING_READERS:
        errors.append("EXE: pointers into the warning's room are " +
                      ", ".join(f"{a:#x} -> {t:#x}" for a, t in sorted(found)))
    return errors + into_drawer(old)


# archive
def record_writes():
    """{(entry, section): [(offset, original bytes, new bytes)]} of docs/gfx_records.tsv."""
    out = {}
    with open(RECORDS, encoding="utf-8") as f:
        for line in f:
            if line.strip() and not line.startswith("#"):
                entry, section, at, was, now = line.rstrip("\n").split("\t")
                out.setdefault((int(entry), int(section)), []).append(
                    (int(at, 16), bytes.fromhex(was), bytes.fromhex(now)))
    return out


def apply_records(data, writes, where):
    """(data with the listed writes applied, errors)."""
    out, errors, end = bytearray(data), [], 0
    for at, was, now in sorted(writes):
        if at < end or len(was) != len(now) or data[at:at + len(was)] != was:
            errors.append(f"{where}: the write at {at:#x} of docs/gfx_records.tsv overlaps or misses the original bytes")
        else:
            out[at:at + len(now)] = now
        end = at + len(was)
    return bytes(out), errors


def boss_table(data):
    """Entry 3's status bar records with each boss name on its new cell: same page and palette, same right edge."""
    out = bytearray(data)
    for at, _, u, v, w, h in gfx.BOSSES:
        _, clut, _, _, was_w, _, was_x, _ = sprites.RECORD.unpack_from(data, at)
        sprites.RECORD.pack_into(out, at, gfx.HUD, clut, u, v, w, h, was_x + was_w - w, 67)
    return bytes(out)


def difference(where, got, want):
    if got == want:
        return []
    at = next((i for i, (a, b) in enumerate(zip(got, want)) if a != b), min(len(got), len(want)))
    return [f"{where}: not the expected bytes, first at {at:#x}"]


def check_archive(old, new):
    if len(old) != len(new):
        return ["archive: entry count changed"]
    errors, listed = [], record_writes()
    for i, (a, b) in enumerate(zip(old, new)):
        if [t for t, _ in a] != [t for t, _ in b]:
            errors.append(f"entry {i}: section list changed")
            continue
        for j, ((typ, x), (_, y)) in enumerate(zip(a, b)):
            where = f"entry {i} section {j} (type {typ:#x})"
            if typ == fad.T_TEXT:  # check_text
                continue
            if typ == fad.T_IMAGE:  # its pixels: check_pictures
                pixels = 8 + 2 * int(np.prod(struct.unpack_from("<2H", x, 4))) if len(x) > 8 else len(x)
                if len(x) != len(y) or x[:8] != y[:8] or x[pixels:] != y[pixels:]:
                    errors.append(f"{where}: image size, VRAM position or trailing bytes changed")
                continue
            want = x
            if typ == fad.T_FONT and i == 0:
                want = entext.font_section()
            elif typ == sprites.T_SPRITES:
                want, bad = apply_records(x, listed.pop((i, j), []), where)
                errors += bad
            elif (typ, i) == (gfx.T_HUD, 3):
                want = boss_table(x)
            errors += difference(where, y, want)
    return errors + [f"docs/gfx_records.tsv: entry {i} section {j} is no sprite table" for i, j in sorted(listed)]


def check_container(exe, data, entries):
    """Nothing hides between or after the sections: packing what was read gives the same archive."""
    packed = fad.pack(exe, [fad.pack_entry(e) for e in entries])
    return [] if packed == (exe, data) else ["archive: bytes outside the sections, or an index that skips some"]


def record_rows():
    old = sprites.load()
    new = gfx.apply([list(e) for e in old])
    for i, (a, b) in enumerate(zip(old, new)):
        for j, ((typ, x), (_, y)) in enumerate(zip(a, b)):
            if typ != sprites.T_SPRITES or x == y:
                continue
            at = 0
            while at < len(x):
                if x[at:at + 2] == y[at:at + 2]:
                    at += 2
                    continue
                end = at
                while x[end:end + 2] != y[end:end + 2]:
                    end += 2
                yield f"{i}\t{j}\t{at:#x}\t{x[at:end].hex()}\t{y[at:end].hex()}"
                at = end


# pictures
def rect_list():
    """{(entry, "group.frame"): [(x, y, w, h)]} and the HUD rectangles; no rectangle = the whole frame."""
    frames, hud = {}, []
    with open(RECTS, encoding="utf-8") as f:
        for line in f:
            if not line.strip() or line.startswith("#"):
                continue
            entry, names, rects = (line.rstrip("\n").split("\t") + ["", ""])[:3]
            boxes = [tuple(map(int, r.split(","))) for r in rects.split()]
            if entry == "hud":
                hud += boxes
                continue
            if names == "image":    # a picture the code draws, with no sprite record: VRAM halfwords of the entry
                frames[int(entry), "image"] = boxes
                continue
            for name in names.split():
                group, _, span = name.partition(".")
                first, _, last = span.partition("-")
                for frame in range(int(first), int(last or first) + 1):
                    frames[int(entry), f"{group}.{frame}"] = boxes
    return frames, hud


def drawable(records):
    return [r for _, r in records if r[4] and r[5] and r[4] <= 256 and r[5] <= 256 and r[0] >> 7 & 3 < 2]


def cell_mask(mask, record):
    """Mark the VRAM halfwords of a record's cell."""
    tpage, _, u, v, w, h = record[:6]
    per = {0: 4, 1: 2}[tpage >> 7 & 3]
    x, y = (tpage & 15) * 64, (tpage >> 4 & 1) * 256 + v
    mask[y:y + h, x + u // per:x + -(-(u + w) // per)] = True


def changes(old, new, listed):
    """For every frame of every set that reads or renders differently: (entry, name, records moved, boxes of the
    changed pixels | None), and the VRAM halfwords the listed frames cover, per image entry."""
    out, covered = [], {}
    for ids, table in SETS:
        before = sprites.Vram([old[i] for i in ids])
        after = sprites.Vram([new[i] for i in ids])
        data = [next(d for t, d in a[table] if t == sprites.T_SPRITES) for a in (old, new)]
        deep = sprites.DEEP.get(table, ())
        a, b = (sprites.frames(d, deep) for d in data)
        mask = np.zeros((512, 1024), bool)
        for key in a:
            name = f"{key[0]}.{key[1]}"
            x, y = drawable(a[key]), drawable(b.get(key, []))
            if (table, name) in listed:
                for r in x + y:
                    cell_mask(mask, r)
            moved = [r for _, r in a[key]] != [r for _, r in b.get(key, [])]
            pictures = [before.picture(*r[:6]) for r in x]
            if not moved:
                if all(np.array_equal(p, after.picture(*r[:6])) for p, r in zip(pictures, x)):
                    continue
                out.append((table, name, False, diff_box(x, before, after)))
            else:
                out.append((table, name, True, None))
        for i in ids:
            covered.setdefault(i, np.zeros((512, 1024), bool))
            covered[i] |= mask
    return out, covered


def diff_box(records, before, after):
    """Changed pixels of a frame as (x, y) in the frame's picture."""
    x0, y0 = min(r[6] for r in records), min(r[7] for r in records)
    out = set()
    for r in records:
        ys, xs = np.nonzero((before.picture(*r[:6]) != after.picture(*r[:6])).any(2))
        out |= set(zip((xs + r[6] - x0).tolist(), (ys + r[7] - y0).tolist()))
    return out


def image_changes(old, new):
    """(entry, section, VRAM y, x of every changed halfword) per changed image."""
    for i, (a, b) in enumerate(zip(old, new)):
        for j, ((typ, x), (_, y)) in enumerate(zip(a, b)):
            if typ != fad.T_IMAGE or x == y:
                continue
            left, top, w, h = struct.unpack_from("<4H", x)
            ys, xs = np.nonzero(np.frombuffer(x, "<u2", w * h, 8).reshape(h, w) !=
                                np.frombuffer(y, "<u2", w * h, 8).reshape(h, w))
            yield i, j, ys + top, xs + left


def check_hud(old, new, rects):
    """The status bar is drawn by code: its changes stay in the listed rectangles of page 0xD and in the boss cells."""
    errors = []
    (x, y) = (a[3][0][1] for a in (old, new))
    cells = list(rects)
    page = sprites.Vram([old[0]]).indices((gfx.HUD & 15) * 256, 0, 256, 256, 4)
    was = [sprites.RECORD.unpack_from(x, at)[2:6] for at, *_ in gfx.BOSSES]
    now = [(name, sprites.RECORD.unpack_from(y, at)[2:6]) for at, name, *_ in gfx.BOSSES]
    free = page == 0
    for u, v, w, h in was:
        free[v:v + h, u:u + w] = True
    errors += [f"HUD: the new cell of {name} covers another picture" for name, (u, v, w, h) in now
               if not free[v:v + h, u:u + w].all()]
    cells += was + [c for _, c in now]
    after = sprites.Vram([new[0]]).indices((gfx.HUD & 15) * 256, 0, 256, 256, 4)
    changed = page != after
    for u, v, w, h in rects:
        if not changed[v:v + h, u:u + w].any():
            errors.append(f"HUD: nothing changed in {u},{v},{w},{h}")
    for u, v, w, h in cells:
        changed[v:v + h, u:u + w] = False
    if changed.any():
        v, u = np.argwhere(changed)[0]
        errors.append(f"HUD: {int(changed.sum())} pixels changed outside the rectangles, first at {u},{v}")
    mask = np.zeros((512, 1024), bool)
    for u, v, w, h in cells:
        cell_mask(mask, (gfx.HUD, 0, u, v, w, h))
    return errors, mask


def check_pictures(old, new):
    listed, hud = rect_list()
    found, covered = changes(old, new, listed)
    errors, hud_mask = check_hud(old, new, hud)
    covered[0] |= hud_mask
    seen = set()
    for (entry, name), rects in listed.items():
        if name == "image":
            seen.add((entry, name))
            mask = covered.setdefault(entry, np.zeros((512, 1024), bool))
            for x, y, w, h in rects:
                mask[y:y + h, x:x + w] = True
    for entry, name, moved, pixels in found:
        key = entry, name
        if key not in listed:
            errors.append(f"frame {name} of entry {entry} changed and is not in docs/gfx_rects.tsv")
            continue
        seen.add(key)
        rects = listed[key]
        if rects and moved:
            errors.append(f"frame {name} of entry {entry}: records changed, so its rectangles mean nothing")
        elif rects:
            outside = [p for p in pixels if not any(x <= p[0] < x + w and y <= p[1] < y + h for x, y, w, h in rects)]
            if outside:
                errors.append(f"frame {name} of entry {entry}: {len(outside)} pixels changed outside its rectangles, "
                              f"e.g. {min(outside)}")
            errors += [f"frame {name} of entry {entry}: nothing changed in {x},{y},{w},{h}" for x, y, w, h in rects
                       if not any(x <= i < x + w and y <= j < y + h for i, j in pixels)]
    errors += [f"frame {n} of entry {e} is listed and unchanged" for e, n in sorted(set(listed) - seen)]
    for i, j, ys, xs in image_changes(old, new):
        stray = ~covered.get(i, np.zeros((512, 1024), bool))[ys, xs]
        if stray.any():
            errors.append(f"image {i:03}_{j}: {int(stray.sum())} halfwords changed outside every listed cell, first at "
                          f"VRAM {xs[stray][0]},{ys[stray][0]}")
    return errors


def check_redraws(old, new):
    """Every section but text and font is what tools/gfx.py makes of the clean dump: a picture or record the build
    lost or damaged shows even inside a listed rectangle or a frame shared by many pictures."""
    want = gfx.apply([list(e) for e in old])
    errors = []
    for i, (a, b) in enumerate(zip(want, new)):
        for j, ((typ, x), (_, y)) in enumerate(zip(a, b)):
            if typ not in (fad.T_TEXT, fad.T_FONT) and x != y:
                kind = "image" if typ == fad.T_IMAGE else "section"
                errors.append(f"{kind} {i:03}_{j}: not the redraw of the original")
    return errors


def archive_of(exe, data):
    return [fad.unpack_entry(e) for e in fad.entries(exe, data)]


@contextlib.contextmanager
def built():
    """A fresh build in a folder of this run's own, and the two files of it and of the dump."""
    os.makedirs(os.path.join(ROOT, "build"), exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="check-", dir=os.path.join(ROOT, "build")) as out:
        image = build.build(out)[:-4] + ".bin"
        old_exe, new_exe = disc.read_file(fad.EXE_NAME), disc.read_file(fad.EXE_NAME, image)
        new_data = disc.read_file(fad.FAD_NAME, image)
        yield SimpleNamespace(image=image, old_exe=old_exe, new_exe=new_exe, new_data=new_data,
                              old=archive_of(old_exe, disc.read_file(fad.FAD_NAME)),
                              new=archive_of(new_exe, new_data))


def check(b):
    """Every problem found in a build."""
    return check_disc(b.image) + check_text(b.new) + check_exe(b.old_exe, b.new_exe, b.new) + \
        check_container(b.new_exe, b.new_data, b.new) + check_archive(b.old, b.new) + check_pictures(b.old, b.new) + \
        check_redraws(b.old, b.new)


def scan(b):
    """jp_left.py over the built EXE (whole, and its two strings) and every string of every text table. True if clean."""
    from skill import SKILL  # a QA tool of the skill: only --scan needs it

    def jp_left(path, *options):
        done = subprocess.run([sys.executable, "-X", "utf8", os.path.join(SKILL, "scripts", "jp_left.py"), path,
                               "--sjis", *options], stdin=subprocess.DEVNULL, capture_output=True, text=True,
                              encoding="utf-8", errors="replace")
        print((done.stdout + done.stderr).strip())
        return done.returncode == 0

    exact = ["--kanji-runs", "--min", "1", "--slots"]  # inside a string any Japanese character is a miss
    with tempfile.TemporaryDirectory() as folder:
        def put(name, data):
            path = os.path.join(folder, name)
            build.write(path, data.encode() if isinstance(data, str) else data)
            return path

        slots, ranges, start = [], [], 0
        for entry, (sector, count, _) in zip(b.new, fad.index(b.new_exe)):
            start = sector * fad.SECTOR
            for offset, typ, size in fad.sections(b.new_data[start:start + count * fad.SECTOR]):
                if typ == fad.T_TEXT:
                    at = start + offset
                    ranges.append(f"{at:x}-{at + size - 1:x}")
                    slots += [f"0 {at + o:x}" for o, _ in fad.strings(b.new_data[at:at + size])]
        targets = [t for a, t in sorted(entext.WARNING_READERS)][:1] + [entext.EXE_STRINGS["exe.800e4b04"][0]]
        exe = put("exe", b.new_exe)
        results = [
            jp_left(exe, "--known", KNOWN_RUNS),
            # --dbcs: both are full-width letters, which read one byte out of step look like kanji
            jp_left(exe, *exact, put("exe.slots", "".join(f"0 {t - fad.EXE_BASE:x}\n" for t in targets)), "--dbcs"),
            jp_left(put("data", b.new_data), *exact, put("data.slots", "\n".join(slots)),
                    "--ranges", put("data.ranges", "\n".join(ranges))),
        ]
    print(f"scanned {len(slots)} archive strings and {len(targets)} EXE strings")
    return all(results)


def boxes():
    old = sprites.load()
    new = gfx.apply([list(e) for e in old])
    for entry, name, moved, pixels in changes(old, new, {})[0]:
        if pixels:
            xs, ys = [p[0] for p in pixels], [p[1] for p in pixels]
            print(entry, name, f"{min(xs)},{min(ys)},{max(xs) - min(xs) + 1},{max(ys) - min(ys) + 1}")
        else:
            print(entry, name, "moved")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--boxes", action="store_true")
    ap.add_argument("--records", action="store_true")
    ap.add_argument("--scan", action="store_true")
    args = ap.parse_args()
    if args.boxes:
        boxes()
        return 0
    if args.records:
        print("\n".join(record_rows()))
        return 0
    with built() as b:
        errors = check(b)
        print("\n".join(errors) if errors else "the build holds the translation and writes nothing else")
        clean = not args.scan or scan(b)
    return int(bool(errors) or not clean)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
