"""Sprite frames of DATA.FAD entries (section type 5), drawn from a model of VRAM. Format: docs/re/graphics.md.

    python -X utf8 tools/sprites.py list ENTRY               every record: group, frame, rect, palette, position
    python -X utf8 tools/sprites.py sheet ENTRY.. --out PNG  every frame of the last entry, labelled group.frame
                                                             (the entries are loaded in order, after entry 0)
    python -X utf8 tools/sprites.py atlas ENTRY.. --page 0x17 --out PNG    a texture page with every rect outlined
    python -X utf8 tools/sprites.py image ENTRY.. --rect X,Y,W,H --bpp 4 --clut 7840 --out PNG    a piece of VRAM
"""
import argparse
import os
import struct
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import disc  # noqa: E402
import fad  # noqa: E402

T_SPRITES = 5
PALETTE_ROW0 = 480                       # RAM 0x80010000 is uploaded to VRAM (0, 480), 512 bytes a row
RECORD = struct.Struct("<6H2h")          # tpage, clut, u, v, w, h, x, y
# Groups drawn with 256 colours although their records say 16: the game sets the depth itself (seen, not in the data)
DEEP = {23: {0, 1}, 24: {1, 2, 4}, 68: {2, 3, 4}, 69: {1}, 97: {2, 3}}


def load(blobs=None):
    """[[(type, bytes)]] of every entry of the original archive."""
    exe = disc.read_file(fad.EXE_NAME)
    return [fad.unpack_entry(e) for e in fad.entries(exe, disc.read_file(fad.FAD_NAME))]


def frames(section, deep=()):
    """{(group, frame): [(offset of the record in the section, record)]}; groups in `deep` get the 256-colour bit."""
    def table(at):  # u32 offsets from the section start, up to a zero or the first thing they point at
        found = []
        while not found or at + 4 * len(found) < min(found):
            off = struct.unpack_from("<I", section, at + 4 * len(found))[0]
            if off == 0:
                break
            found.append(off)
        return found

    out = {}
    for g, base in enumerate(table(0)):
        for f, off in enumerate(table(base)):
            records, at = [], off
            while at + 16 <= len(section) and struct.unpack_from("<H", section, at)[0] != 0xFFFF:
                record = RECORD.unpack_from(section, at)
                records.append((at, (record[0] | 0x80, *record[1:]) if g in deep else record))
                at += 16
            out[g, f] = records
    return out


class Vram:
    """1024 x 512 halfwords with the images and palettes of the loaded entries."""

    def __init__(self, entries):
        self.mem = np.zeros((512, 1024), np.uint16)
        for secs in entries:
            for typ, data in secs:
                if typ == fad.T_IMAGE and len(data) > 8:
                    x, y, w, h = struct.unpack_from("<4H", data)
                    self.mem[y:y + h, x:x + w] = np.frombuffer(data, "<u2", w * h, 8).reshape(h, w)
                elif typ & 0x80000000:
                    at = (typ - 0x80010000) // 512
                    rows = np.frombuffer(data, "<u2").reshape(-1, 256)
                    self.mem[PALETTE_ROW0 + at:PALETTE_ROW0 + at + len(rows), :256] = rows

    def indices(self, x, y, w, h, bpp):
        """Palette indices of w x h px whose left edge is px x of the halfword grid (x in px of this depth)."""
        row = self.mem[y:y + h].view(np.uint8).reshape(h, 2048)
        if bpp == 4:
            row = np.stack([row & 15, row >> 4], axis=2).reshape(h, 4096)
        return row[:, x:x + w]

    def palette(self, clut, bpp):
        x, y = (clut & 63) * 16, clut >> 6 & 511
        raw = self.mem[y, x:x + (1 << bpp)]
        rgb = np.stack([raw & 31, raw >> 5 & 31, raw >> 10 & 31], axis=1).astype(np.uint8)
        rgba = np.concatenate([(rgb << 3) | (rgb >> 2), np.full((len(raw), 1), 255, np.uint8)], axis=1)
        rgba[raw == 0, 3] = 0
        return rgba

    def picture(self, tpage, clut, u, v, w, h):
        """RGBA pixels of one sprite record."""
        bpp = {0: 4, 1: 8}[tpage >> 7 & 3]
        x = (tpage & 15) * 64 * (16 // bpp) + u
        return self.palette(clut, bpp)[self.indices(x, (tpage >> 4 & 1) * 256 + v, w, h, bpp)]


def sheet(entries, last, path, width=1600, zoom=1, deep=(), only=None):
    vram = Vram(entries)
    tiles = []
    section = next(d for t, d in last if t == T_SPRITES)
    for (g, f), records in frames(section, deep).items():
        if only and g not in only:
            continue
        records = [r for _, r in records if r[4] and r[5] and r[4] <= 256 and r[5] <= 256 and r[0] >> 7 & 3 < 2]
        if not records:
            continue
        x0, y0 = min(r[6] for r in records), min(r[7] for r in records)
        x1, y1 = max(r[6] + r[4] for r in records), max(r[7] + r[5] for r in records)
        img = Image.new("RGBA", (min(x1 - x0, 640), min(y1 - y0, 512)), (90, 60, 110, 255))
        for r in reversed(records):          # the first record is the front one
            pic = Image.fromarray(vram.picture(*r[:6]), "RGBA")
            img.alpha_composite(pic, (min(r[6] - x0, img.width - 1), min(r[7] - y0, img.height - 1)))
        tiles.append((f"{g}.{f}", img))
    x = y = tall = 0
    places = []
    for name, img in tiles:
        w, h = max(img.width, 30) + 4, img.height + 14
        if x + w > width:
            x, y, tall = 0, y + tall, 0
        places.append((x, y))
        x, tall = x + w, max(tall, h)
    out = Image.new("RGB", (width, y + tall), (30, 30, 30))
    draw = ImageDraw.Draw(out)
    for (name, img), (x, y) in zip(tiles, places):
        draw.text((x, y), name, fill=(255, 255, 0))
        out.paste(img.convert("RGB"), (x, y + 12))
    out.resize((out.width * zoom, out.height * zoom), Image.NEAREST).save(path)
    print(path, out.size, len(tiles), "frames")


def atlas(entries, last, page, path, zoom):
    """One 4bpp texture page: pixels no frame uses in grey, the rest in their own palette with the rect outlined."""
    vram = Vram(entries)
    x, y = (page & 15) * 256, (page >> 4) * 256
    grey = vram.indices(x, y, 256, 256, 4) * 17
    out = Image.fromarray(np.stack([grey, grey, grey, np.full_like(grey, 255)], axis=2), "RGBA")
    rects = {}
    for t, data in last:
        if t == T_SPRITES:
            for key, records in frames(data).items():
                for _, r in records:
                    if r[0] & 31 == page and r[4] <= 256:
                        rects.setdefault(tuple(r[1:6]), key)
    for (clut, u, v, w, h), _ in rects.items():
        back = Image.new("RGBA", (min(w, 256 - u), min(h, 256 - v)), (90, 60, 110, 255))
        back.alpha_composite(Image.fromarray(vram.picture(page, clut, u, v, back.width, back.height), "RGBA"))
        out.paste(back, (u, v))
    out = out.resize((256 * zoom, 256 * zoom), Image.NEAREST)
    draw = ImageDraw.Draw(out)
    for (_, u, v, w, h), (g, f) in rects.items():
        draw.rectangle((u * zoom, v * zoom, (u + w) * zoom - 1, (v + h) * zoom - 1), outline=(255, 0, 0))
        draw.text((u * zoom + 2, v * zoom + 1), f"{g}.{f}", fill=(255, 255, 0))
    out.convert("RGB").save(path)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["list", "sheet", "atlas", "image"])
    ap.add_argument("--page", type=lambda s: int(s, 0), help="atlas: texture page, x / 64 + 16 for the lower half")
    ap.add_argument("entries", nargs="+", type=int)
    ap.add_argument("--groups", help="sheet: only these groups, e.g. 2,3")
    ap.add_argument("--out")
    ap.add_argument("--rect")
    ap.add_argument("--bpp", type=int, default=4)
    ap.add_argument("--clut", default="7840")
    ap.add_argument("--width", type=int, default=1600)
    ap.add_argument("--zoom", type=int, default=1)
    args = ap.parse_args()
    archive = load()
    loaded = [archive[0]] + [archive[i] for i in args.entries]
    if args.command == "list":
        section = next(d for t, d in loaded[-1] if t == T_SPRITES)
        for (g, f), records in frames(section).items():
            for at, (tpage, clut, *rest) in records:
                print(f"{g}.{f}\t{at:#x}\ttpage {tpage:#x} clut {clut:#x} uvwh {rest[:4]} at {rest[4:]}")
    elif args.command == "sheet":
        only = {int(g) for g in args.groups.split(",")} if args.groups else None
        sheet(loaded, loaded[-1], args.out, args.width, args.zoom, DEEP.get(args.entries[-1], ()), only)
    elif args.command == "atlas":
        atlas(loaded, loaded[-1], args.page, args.out, args.zoom)
    else:
        x, y, w, h = map(int, args.rect.split(","))
        vram = Vram(loaded)
        pic = vram.palette(int(args.clut, 16), args.bpp)[vram.indices(x, y, w, h, args.bpp)]
        img = Image.fromarray(pic, "RGBA")
        back = Image.new("RGBA", img.size, (90, 60, 110, 255))
        back.alpha_composite(img)
        back.convert("RGB").resize((w * args.zoom, h * args.zoom), Image.NEAREST).save(args.out)


if __name__ == "__main__":
    main()
