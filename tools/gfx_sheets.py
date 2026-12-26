"""Labelled contact sheets of the sweep's distinct images, each at its guessed depth.

    python -X utf8 tools/gfx_sheets.py SWEEPDIR OUTPREFIX [SCALE=0.6] [ENTRY ...]
"""
import sys

from PIL import Image, ImageDraw

src, prefix = sys.argv[1:3]
scale = float(sys.argv[3]) if len(sys.argv) > 3 else 0.6
only = set(sys.argv[4:])
W, H = 1560, 1500
sheets, cur, x, y, rowh = [], None, 0, H, 0
for line in open(src + "/index.tsv", encoding="utf-8").read().split("\n")[1:-1]:
    entry, sec, off, vx, vy, w, h, sha, dup, depth = line.split("\t")
    if dup != "-" or (only and entry not in only):
        continue
    im = Image.open(f"{src}/{entry}_{sec}_{depth}.png")
    im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
    im = im.crop((0, 0, min(im.width, W), im.height))
    if x + im.width > W:
        x, y, rowh = 0, y + rowh, 0
    if y + im.height + 14 > H:
        cur = Image.new("L", (W, H), 0)
        sheets.append(cur)
        x = y = rowh = 0
    cur.paste(im, (x, y + 14))
    ImageDraw.Draw(cur).text((x + 2, y + 1), f"{entry}_{sec} {vx},{vy} {depth}bpp", fill=255)
    x += im.width + 6
    rowh = max(rowh, im.height + 16)
for i, s in enumerate(sheets):
    s.save(f"{prefix}{i:02d}.png")
print(len(sheets), "sheets")
