"""Static sweep of DATA.FAD's image sections (type 0: rect x,y,w,h + pixels) for Japanese drawn as graphics.

    python -X utf8 tools/gfx_sweep.py OUTDIR    needs work/fad (tools/fad.py extract work/fad)
Writes one greyscale PNG per distinct image at 4bpp and 8bpp, and OUTDIR/index.tsv
(entry, section, offset, rect, sha1, duplicate-of, guessed depth).
"""
import glob
import hashlib
import os
import struct
import sys

import numpy as np
from PIL import Image

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
seen = {}
rows = ["entry\tsection\toffset\tx\ty\tw\th\tsha1\tdup_of\tdepth"]


def smooth(a):
    """Mean absolute neighbour difference, normalised: the right depth is the smoother picture."""
    a = a.astype(np.int32)
    return np.abs(np.diff(a, axis=1)).mean() / (a.std() + 1e-6)


for path in sorted(glob.glob("work/fad/*.bin")):
    d = open(path, "rb").read()
    entry = path[-7:-4]
    for i in range(struct.unpack_from("<I", d)[0] // 12):
        off, typ, size = struct.unpack_from("<3I", d, i * 12)
        if typ != 0 or size <= 8:
            continue
        x, y, w, h = struct.unpack_from("<4H", d, off)
        if w * h * 2 + 8 != size:
            print("odd section", entry, i, size, (x, y, w, h))
            continue
        pix = d[off + 8:off + size]
        sha = hashlib.sha1(pix).hexdigest()[:10]
        dup = seen.get(sha, "")
        a = np.frombuffer(pix, np.uint8).reshape(h, w * 2)
        a4 = np.stack([a & 15, a >> 4], axis=2).reshape(h, w * 4)
        depth = 4 if smooth(a4) < smooth(a) else 8
        rows.append("\t".join(map(str, (entry, i, hex(off), x, y, w, h, sha, dup or "-", depth))))
        if dup:
            continue
        seen[sha] = f"{entry}_{i}"
        Image.fromarray((a4 * 17).astype(np.uint8)).save(f"{out}/{entry}_{i}_4.png")
        Image.fromarray(a).save(f"{out}/{entry}_{i}_8.png")
with open(out + "/index.tsv", "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(rows) + "\n")
print("distinct", len(seen), "sections", len(rows) - 1)
