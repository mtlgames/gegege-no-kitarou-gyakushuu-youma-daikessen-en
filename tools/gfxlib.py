"""Drawing kit for the English graphics (tools/gfx.py): edit archive entries through a model of VRAM.

Art       loads entries into VRAM, reads and writes cells by texture page + u, v, edits sprite records, writes back
lettering text -> coverage maps (fill, fill + outline), drawn at 4x and reduced
quantize  RGBA -> palette indices of a label's own palette
"""
import os
import struct

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import fad
import sprites

FONTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fonts")
BRUSH, SIGN, LOGO = "CaveatBrush.ttf", "PTSansNarrow-Bold.ttf", "Shojumaru-Regular.ttf"
SS = 4                                   # supersampling


class Art:
    """The entries `ids` of `archive` ([[(type, bytes)]], changed in place by commit()) loaded into VRAM in that order."""

    def __init__(self, archive, *ids):
        self.archive, self.ids = archive, ids
        self.vram = sprites.Vram([archive[i] for i in ids])
        self.before = self.vram.mem.copy()
        self.owner = np.full(self.before.shape, -1, np.int32)
        self.images = []
        for i in ids:
            for j, (typ, data) in enumerate(archive[i]):
                if typ == fad.T_IMAGE and len(data) > 8:
                    x, y, w, h = struct.unpack_from("<4H", data)
                    self.owner[y:y + h, x:x + w] = len(self.images)
                    self.images.append((i, j, x, y, w, h))
        self.tables = {}                 # (entry, section) -> bytearray being edited

    # cells
    @staticmethod
    def _origin(tpage, u, v):
        bpp = {0: 4, 1: 8}[tpage >> 7 & 3]
        return bpp, (tpage & 15) * 64 * (16 // bpp) + u, (tpage >> 4 & 1) * 256 + v

    def get(self, tpage, u, v, w, h):
        bpp, x, y = self._origin(tpage, u, v)
        return self.vram.indices(x, y, w, h, bpp).copy()

    def put(self, tpage, u, v, idx):
        bpp, x, y = self._origin(tpage, u, v)
        h, w = idx.shape
        if u < 0 or v < 0 or v + h > 256 or u + w > 256:
            raise ValueError(f"cell {u},{v} {w}x{h} leaves the texture page {tpage:#x}")
        rows = self.vram.mem[y:y + h].view(np.uint8).reshape(h, 2048)
        if bpp == 8:
            rows[:, x:x + w] = idx
        else:
            nib = np.stack([rows & 15, rows >> 4], axis=2).reshape(h, 4096)
            nib[:, x:x + w] = idx
            rows[:] = nib[:, 0::2] | nib[:, 1::2] << 4

    def palette(self, clut, bpp=4):
        return self.vram.palette(clut, bpp)

    def rgba(self, tpage, clut, u, v, w, h):
        return self.vram.picture(tpage, clut, u, v, w, h).copy()

    # sprite records
    def table(self, entry, typ=sprites.T_SPRITES):
        j = next(j for j, (t, _) in enumerate(self.archive[entry]) if t == typ)
        return self.tables.setdefault((entry, j), bytearray(self.archive[entry][j][1]))

    def frame(self, entry, group, frame):
        """[(offset, record)] in the original table."""
        data = next(d for t, d in self.archive[entry] if t == sprites.T_SPRITES)
        return sprites.frames(data, sprites.DEEP.get(entry, ()))[group, frame]

    def record(self, entry, at, typ=sprites.T_SPRITES, **new):
        """Change fields of the record at offset `at`: tpage, clut, u, v, w, h, x, y."""
        table = self.table(entry, typ)
        fields = dict(zip(("tpage", "clut", "u", "v", "w", "h", "x", "y"), sprites.RECORD.unpack_from(table, at)))
        sprites.RECORD.pack_into(table, at, *{**fields, **new}.values())

    def set_frame(self, entry, group, frame, records):
        """Replace a frame's records (tpage, clut, u, v, w, h, x, y; front first); never more than it had."""
        old = self.frame(entry, group, frame)
        if not 0 < len(records) <= len(old):
            raise ValueError(f"{entry} {group}.{frame}: {len(records)} records, room for {len(old)}")
        table, at = self.table(entry), old[0][0]
        for n, record in enumerate(records):
            sprites.RECORD.pack_into(table, at + 16 * n, *record)
        if len(records) < len(old):
            struct.pack_into("<H", table, at + 16 * len(records), 0xFFFF)

    def label(self, tpage, clut, u, v, rgba):
        """Draw a picture into a cell."""
        self.put(tpage, u, v, quantize(rgba, self.palette(clut, {0: 4, 1: 8}[tpage >> 7 & 3])))

    # frames made of several records: one picture
    @staticmethod
    def bounds(records):
        return (min(r[6] for r in records), min(r[7] for r in records),
                max(r[6] + r[4] for r in records), max(r[7] + r[5] for r in records))

    def picture(self, records):
        """RGBA picture of a frame."""
        x0, y0, x1, y1 = self.bounds(records)
        out = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
        for r in reversed(records):
            pic = self.rgba(*r[:6])
            part = out[r[7] - y0:r[7] - y0 + r[5], r[6] - x0:r[6] - x0 + r[4]]
            part[pic[..., 3] > 0] = pic[pic[..., 3] > 0]
        return out

    def put_picture(self, records, rgba, **kw):
        """Cut a picture of a frame's size back into its cells."""
        x0, y0, _, _ = self.bounds(records)
        for r in records:
            part = rgba[r[7] - y0:r[7] - y0 + r[5], r[6] - x0:r[6] - x0 + r[4]]
            self.put(r[0], r[2], r[3], quantize(part, self.palette(r[1], {0: 4, 1: 8}[r[0] >> 7 & 3]), **kw))

    def commit(self):
        """Write changed pixels and records back into the archive's sections."""
        changed = self.vram.mem != self.before
        stray = changed & (self.owner < 0)
        if stray.any():
            y, x = np.argwhere(stray)[0]
            raise ValueError(f"pixels drawn outside every image, first at VRAM {x},{y}")
        for n, (i, j, x, y, w, h) in enumerate(self.images):
            mask = changed[y:y + h, x:x + w] & (self.owner[y:y + h, x:x + w] == n)
            if mask.any():
                typ, data = self.archive[i][j]
                pixels = np.frombuffer(data, "<u2", w * h, 8).reshape(h, w).copy()
                pixels[mask] = self.vram.mem[y:y + h, x:x + w][mask]
                self.archive[i][j] = (typ, data[:8] + pixels.tobytes() + data[8 + 2 * w * h:])
        for (i, j), table in self.tables.items():
            self.archive[i][j] = (self.archive[i][j][0], bytes(table))
        self.before = self.vram.mem.copy()


# lettering
def lettering(text, font, size, stroke=0.0, xscale=1.0, spacing=0, align="center", line=False):
    """(fill, ink): float coverage of the letters, and of letters + outline, cropped to the ink. size, stroke in px.
    line: keep the full height from capitals to descenders, so that words side by side share a baseline."""
    f = ImageFont.truetype(os.path.join(FONTS, font), round(size * SS))
    f_stroke = round(stroke * SS)
    pad = f_stroke + 2 * SS
    lines = []
    for words in text.split("\n"):
        size_px = (int(f.getlength(words)) + 2 * pad, int(size * SS * 1.6) + 2 * pad)
        pair = []
        for s in (0, f_stroke):
            img = Image.new("L", size_px)
            ImageDraw.Draw(img).text((pad, pad), words, font=f, fill=255, stroke_width=s)
            pair.append(img)
        lines.append(pair)
    step = int((size + spacing) * SS)
    full_w, full_h = max(p[0].width for p in lines), step * (len(lines) - 1) + lines[0][0].height
    maps = []
    for k in (0, 1):
        canvas = np.zeros((full_h, full_w), np.uint8)
        for n, pair in enumerate(lines):
            a = np.asarray(pair[k])
            x = {"left": 0, "center": (full_w - a.shape[1]) // 2, "right": full_w - a.shape[1]}[align]
            part = canvas[n * step:n * step + a.shape[0], x:x + a.shape[1]]
            np.maximum(part, a, out=part)
        maps.append(canvas)
    ys, xs = np.nonzero(maps[1] > 40)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    if line:
        box = f.getbbox("Tg", stroke_width=f_stroke)
        y0, y1 = pad + int(box[1]), pad + int(box[3])
    out = []
    w = max(1, int(np.ceil((x1 - x0) * xscale / SS)))
    h = max(1, int(np.ceil((y1 - y0) / SS)))
    for m in maps:
        box = Image.new("L", (int(round(w * SS / xscale)), h * SS))
        box.paste(Image.fromarray(m[y0:y1, x0:x1]))
        out.append(np.asarray(box.resize((w, h), Image.BOX if xscale == 1 else Image.LANCZOS), np.float32) / 255)
    return out[0], np.maximum(out[1], out[0])


def fit(text, font, w, h, size, stroke=0.0, narrow=0.72, smallest=6, **kw):
    """The largest lettering up to `size` that fits w x h; condensed down to `narrow` before the letters get smaller."""
    while size >= smallest:
        fill, ink = lettering(text, font, size, stroke, **kw)
        if ink.shape[0] <= h:
            if ink.shape[1] <= w:
                return fill, ink
            scale = (w - 0.5) / ink.shape[1]
            if scale >= narrow:
                fill, ink = lettering(text, font, size, stroke, xscale=scale, **kw)
                if ink.shape[1] <= w and ink.shape[0] <= h:
                    return fill, ink
        size -= 0.5
    raise ValueError(f"{text!r} does not fit {w}x{h}")


def place(maps, w, h, dx=0, dy=0, align="center", valign="center"):
    """Coverage maps centred (or aligned) in a w x h cell."""
    out = []
    for m in maps:
        cell = np.zeros((h, w), np.float32)
        x = {"left": 0, "center": (w - m.shape[1]) // 2, "right": w - m.shape[1]}[align] + dx
        y = {"top": 0, "center": (h - m.shape[0]) // 2, "bottom": h - m.shape[0]}[valign] + dy
        if x < 0 or y < 0 or x + m.shape[1] > w or y + m.shape[0] > h:
            raise ValueError(f"lettering {m.shape[1]}x{m.shape[0]} at {x},{y} leaves the {w}x{h} cell")
        cell[y:y + m.shape[0], x:x + m.shape[1]] = m
        out.append(cell)
    return out


def over(base, maps, color, outline=None, cut=0.5):
    """Lettering on an RGBA base. Where the base is transparent, ink under `cut` coverage stays transparent and the rest
    is opaque (the console has no partial alpha); partial fill coverage mixes with the outline or the base."""
    fill, ink = maps
    out = base.astype(np.float32).copy()
    color = np.broadcast_to(np.asarray(color, np.float32), out.shape[:2] + (3,))
    clear = base[..., 3] == 0
    if outline is not None:
        edge = np.broadcast_to(np.asarray(outline, np.float32), out.shape[:2] + (3,))
        a = np.where(clear, (ink >= cut).astype(np.float32), ink)[..., None]
        out[..., :3] = out[..., :3] * (1 - a) + edge * a
        out[..., 3] = np.where(ink >= cut, 255, out[..., 3])
        clear = clear & (ink < cut)
    a = np.where(clear, (fill >= cut).astype(np.float32), fill)[..., None]
    out[..., :3] = out[..., :3] * (1 - a) + color * a
    out[..., 3] = np.where(fill >= cut, 255, out[..., 3])
    return out.clip(0, 255).astype(np.uint8)


def quantize(rgba, palette):
    """Nearest palette index per pixel; transparent pixels get the palette's transparent entry."""
    solid = np.nonzero(palette[:, 3])[0]
    clear = np.nonzero(palette[:, 3] == 0)[0]
    out = np.zeros(rgba.shape[:2], np.uint8)
    opaque = rgba[..., 3] > 0
    if (~opaque).any():
        if not len(clear):
            raise ValueError("transparent pixels, but the palette has no transparent entry")
        out[~opaque] = clear[0]
    pixels = rgba[opaque][:, :3].astype(np.int32)
    if len(pixels):
        colors, back = np.unique(pixels, axis=0, return_inverse=True)
        weight = np.array([3, 4, 2])
        dist = (((colors[:, None] - palette[solid, :3].astype(np.int32)[None]) ** 2) * weight).sum(2)
        out[opaque] = solid[dist.argmin(1)][back.reshape(-1)]
    return out


# clean backgrounds
def grow(mask, n=1):
    for _ in range(n):
        m = mask.copy()
        m[1:] |= mask[:-1]
        m[:-1] |= mask[1:]
        m[:, 1:] |= mask[:, :-1]
        m[:, :-1] |= mask[:, 1:]
        mask = m
    return mask


def fill_grain(rgba, mask, axis=1, seed=1):
    """Replace masked pixels by a blend of the nearest clean pixels along the grain (axis 1 = left/right), plus the
    texture's own noise."""
    img = rgba[..., :3].astype(np.float32)
    if axis == 0:
        img, mask = img.transpose(1, 0, 2), mask.T
    out = img.copy()
    rng = np.random.RandomState(seed)
    for y in range(img.shape[0]):
        bad = np.nonzero(mask[y])[0]
        good = np.nonzero(~mask[y])[0]
        if not len(bad) or not len(good):
            continue
        for c in range(3):
            out[y, bad, c] = np.interp(bad, good, img[y, good, c])
        noise = np.diff(img[y, good], axis=0)
        noise = noise[np.abs(noise).sum(1) < 60]
        if len(noise):
            out[y, bad] += noise[rng.randint(len(noise), size=len(bad))] * 0.6
    if axis == 0:
        out = out.transpose(1, 0, 2)
    result = rgba.copy()
    result[..., :3] = out.clip(0, 255)
    return result


def fill_smooth(rgba, mask, rounds=400):
    """Diffuse the surroundings (transparency included) into the mask."""
    img = rgba.astype(np.float32)
    img[..., :3] *= img[..., 3:] / 255
    known = ~mask
    value = np.where(known[..., None], img, 0)
    weight = known.astype(np.float32)
    # a first guess from growing averages, then relaxation
    guess, w = value.copy(), weight.copy()
    while (w == 0).any():
        s, n = np.zeros_like(guess), np.zeros_like(w)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            s += np.roll(guess, (dy, dx), (0, 1))
            n += np.roll(w, (dy, dx), (0, 1))
        new = (w == 0) & (n > 0)
        guess[new] = s[new] / n[new][:, None]
        w[new] = 1
    for _ in range(rounds):
        avg = sum(np.roll(guess, s, (0, 1)) for s in ((0, 1), (0, -1), (1, 0), (-1, 0))) / 4
        guess[mask] = avg[mask]
    alpha = guess[..., 3:]
    guess[..., :3] = np.where(alpha > 0, guess[..., :3] * 255 / np.maximum(alpha, 1), 0)
    guess[..., 3] = np.where(guess[..., 3] >= 128, 255, 0)
    out = rgba.copy()
    out[mask] = guess[mask].clip(0, 255)
    return out
