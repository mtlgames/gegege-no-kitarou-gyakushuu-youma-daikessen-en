"""Read files out of the raw MODE2/2352 dump (Form 1 files only), without unpacking the disc first."""
import glob
import os
import struct

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def dump_path():
    found = glob.glob(os.path.join(ROOT, "rom", "*.bin"))
    if len(found) != 1:
        raise FileNotFoundError(f"expected exactly one rom/*.bin, found {len(found)}")
    return found[0]


def read_sectors(f, lba, size):
    count = (size + 2047) // 2048
    f.seek(lba * 2352)
    raw = f.read(count * 2352)
    return b"".join(raw[i * 2352 + 24:i * 2352 + 24 + 2048] for i in range(count))[:size]


def files(f):
    """{name: (lba, size)} of the root directory."""
    pvd = read_sectors(f, 16, 2048)
    lba, size = struct.unpack_from("<I", pvd, 158)[0], struct.unpack_from("<I", pvd, 166)[0]
    d = read_sectors(f, lba, size)
    out, p = {}, 0
    while p < len(d):
        n = d[p]
        if n == 0:
            p = (p // 2048 + 1) * 2048
            continue
        name = d[p + 33:p + 33 + d[p + 32]].decode("latin1").split(";")[0]
        out[name] = struct.unpack_from("<I", d, p + 2)[0], struct.unpack_from("<I", d, p + 10)[0]
        p += n
    return out


def read_file(name, path=None):
    with open(path or dump_path(), "rb") as f:
        lba, size = files(f)[name]
        return read_sectors(f, lba, size)
