"""Render the game's 12x12 4bpp font (entry 0, sections 0x12/0x13) as a labelled check sheet.

    python -X utf8 tools/font_sheet.py OUT.png [ENTRY0.bin]    needs work/fad (tools/fad.py extract work/fad)
Prints the character list in glyph order.
"""
import struct
import sys

from PIL import Image

d = open(sys.argv[2] if len(sys.argv) > 2 else "work/fad/000.bin", "rb").read()
sec = {}
for i in range(struct.unpack_from("<I", d)[0] // 12):
    off, typ, size = struct.unpack_from("<3I", d, i * 12)
    if size:
        sec[typ] = d[off:off + size]
glyphs, codes = sec[0x12], sec[0x13]
n = len(glyphs) // 72
chars = [codes[i:i + 2].decode("cp932", "replace") for i in range(0, len(codes), 2)]
print(n, "glyphs", len(chars), "codes")
print("".join(chars))
COLS = 32
im = Image.new("L", (COLS * 13, (n // COLS + 1) * 13), 60)
for g in range(n):
    for y in range(12):
        for x in range(12):
            b = glyphs[g * 72 + y * 6 + x // 2]
            v = b >> 4 if x & 1 else b & 15
            im.putpixel((g % COLS * 13 + x, g // COLS * 13 + y), v * 17)
im.resize((im.width * 2, im.height * 2), 0).save(sys.argv[1])
