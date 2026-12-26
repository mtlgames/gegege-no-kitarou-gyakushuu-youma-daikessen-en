"""The built disc against the dump: nothing is written outside what the translation owns.

    python -X utf8 tools/romcheck.py             build into build/check and compare
    python -X utf8 tools/romcheck.py --boxes     print the changed box of every changed frame (to write the list below)

disc:     the same files; only the EXE and DATA.FAD differ (every other sector, the licence area too, byte for byte)
EXE:      differences only in the archive index, the code src/text.asm assembles, and the two translated strings
          (skill romdiff.py); nothing outside the replaced drawer jumps or points into it
archive:  the same entries and sections; only text (same string count), the font, images and sprite tables differ
pictures: docs/gfx_rects.tsv names every sprite frame that carries Japanese. Any other frame renders and reads as
          before; a listed frame changes, only inside its rectangles; no image pixel changes outside a listed cell
"""
import argparse
import os
import struct
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(ROOT, "tools"))
sys.path.insert(0, ROOT)  # ahead of the PyPA "build" package, if installed
import numpy as np  # noqa: E402

import build  # noqa: E402
import disc  # noqa: E402
import entext  # noqa: E402
import fad  # noqa: E402
import gfx  # noqa: E402
import sprites  # noqa: E402
from skill import SKILL  # noqa: E402

sys.path.append(os.path.join(SKILL, "scripts"))
import romdiff  # noqa: E402

RECTS = os.path.join(ROOT, "docs", "gfx_rects.tsv")
CHANGED_FILES = {fad.EXE_NAME, fad.FAD_NAME}
# The drawer src/text.asm replaces, and the one call into it that it rewrites
DRAWER, CALL = (0x80033794, 0x8003393C), 0x8003377C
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


def asm_ranges(size):
    """Offsets src/text.asm writes: whatever changes when it is assembled over all 00 or over all FF."""
    out = set()
    for fill in (b"\0", b"\xff"):
        with tempfile.TemporaryDirectory() as tree:
            build.write(os.path.join(tree, fad.EXE_NAME), fill * size)
            build.assemble(tree)
            data = np.frombuffer(build.read(os.path.join(tree, fad.EXE_NAME)), np.uint8)
            if len(data) != size:
                raise ValueError("src/text.asm changes the EXE's size")
            out |= set(np.nonzero(data != fill[0])[0].tolist())
    return out


def into_drawer(exe):
    """Jumps, branches and pointers from outside the replaced drawer to an address inside it."""
    low, high = DRAWER
    out = []
    for off in range(0x800, len(exe) - 3, 4):
        at, word = fad.EXE_BASE + off, struct.unpack_from("<I", exe, off)[0]
        if low <= at < high or at == CALL:
            continue
        targets = [word]
        op = word >> 26
        if at < CODE_END and op in (2, 3):
            targets.append(0x80000000 | (word & 0x3FFFFFF) << 2)
        if at < CODE_END and op in (1, 4, 5, 6, 7):
            targets.append(at + 4 + 4 * (((word & 0xFFFF) ^ 0x8000) - 0x8000))
        out += [f"EXE: {at:#x} reaches {t:#x}, inside the replaced drawer" for t in targets if low < t < high]
    return out


def check_exe(old, new):
    allowed = asm_ranges(len(old))
    spans = [(fad.INDEX, fad.INDEX_END - fad.INDEX), (entext.WARNING_RECORD, 8)] + \
        [(addr, size) for addr, size, _, _ in entext.EXE_STRINGS.values()]
    for addr, size in spans:
        allowed |= set(range(addr - fad.EXE_BASE, addr - fad.EXE_BASE + size))
    errors, _ = romdiff.check(old, new, allowed, [])
    errors = [f"EXE: {e}" for e in errors]
    if len(new) != len(old):
        errors.append("EXE: size changed")
    if [d for _, _, d in fad.index(old)] != [d for _, _, d in fad.index(new)]:
        errors.append("EXE: an archive entry's load address changed")
    return errors + into_drawer(old)


def check_archive(old, new):
    if len(old) != len(new):
        return ["archive: entry count changed"]
    errors = []
    for i, (a, b) in enumerate(zip(old, new)):
        if [t for t, _ in a] != [t for t, _ in b]:
            errors.append(f"entry {i}: section list changed")
            continue
        for j, ((typ, x), (_, y)) in enumerate(zip(a, b)):
            if x == y:
                continue
            if typ == fad.T_TEXT:
                if len(fad.strings(x)) != len(fad.strings(y)):
                    errors.append(f"entry {i}: {len(fad.strings(y))} strings, the original has {len(fad.strings(x))}")
            elif typ == fad.T_IMAGE:
                if len(x) != len(y) or x[:8] != y[:8]:
                    errors.append(f"entry {i} section {j}: image size or VRAM position changed")
            elif not (typ == fad.T_FONT and i == 0 or typ == sprites.T_SPRITES or (typ, i) == (gfx.T_HUD, 3)):
                errors.append(f"entry {i} section {j} (type {typ:#x}) changed")
            elif typ != fad.T_FONT and len(x) != len(y):
                errors.append(f"entry {i} section {j}: sprite table size changed")
    return errors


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
    (x, y), size = (np.frombuffer(a[3][0][1], np.uint8) for a in (old, new)), 16
    cells = list(rects)
    allowed = np.zeros(len(x), bool)
    page = sprites.Vram([old[0]]).indices((gfx.HUD & 15) * 256, 0, 256, 256, 4)
    was, now = [], []
    for at, name, *_ in gfx.BOSSES:
        allowed[at:at + size] = True
        was.append(sprites.RECORD.unpack_from(x, at)[2:6])
        now.append((name, sprites.RECORD.unpack_from(y, at)[2:6]))
    if (x != y)[~allowed].any():
        errors.append("entry 3: a status bar record that is no boss name changed")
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


def archive_of(exe, data):
    return [fad.unpack_entry(e) for e in fad.entries(exe, data)]


def boxes():
    old = sprites.load()
    new = gfx.apply([list(e) for e in old])
    for entry, name, moved, pixels in changes(old, new, {})[0]:
        if pixels:
            xs, ys = [p[0] for p in pixels], [p[1] for p in pixels]
            print(entry, name, f"{min(xs)},{min(ys)},{max(xs) - min(xs) + 1},{max(ys) - min(ys) + 1}")
        else:
            print(entry, name, "moved")


def check():
    """Every problem found, after a fresh build."""
    cue = build.build(os.path.join(ROOT, "build", "check"))
    image = cue[:-4] + ".bin"
    old_exe, new_exe = disc.read_file(fad.EXE_NAME), disc.read_file(fad.EXE_NAME, image)
    old = archive_of(old_exe, disc.read_file(fad.FAD_NAME))
    new = archive_of(new_exe, disc.read_file(fad.FAD_NAME, image))
    return check_disc(image) + check_exe(old_exe, new_exe) + check_archive(old, new) + check_pictures(old, new)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--boxes", action="store_true")
    if ap.parse_args().boxes:
        boxes()
        return 0
    errors = check()
    print("\n".join(errors) if errors else "the build writes only what the translation owns")
    return bool(errors)


if __name__ == "__main__":
    sys.exit(main())
