"""Textured GPU primitives in a RAM dump (tools/debug/dump.lua): what each label on screen is cut from.

    python -X utf8 tools/skill.py emu.py CUE --state-in work/states/title_menu.sstate --script tools/debug/dump.lua
           --out work/qa/prims/title_menu --frames 60
    python -X utf8 tools/debug/prims.py work/qa/prims/title_menu/ram.bin [--page 9]

Prints RAM address, screen x,y, texture page, palette, u,v,w,h. Reads every packet in RAM, so the two frame buffers give
each label twice, and packets of earlier frames may still be there.
"""
import argparse
import struct


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ram")
    ap.add_argument("--page", type=int, help="only this texture page (tpage & 31)")
    args = ap.parse_args()
    with open(args.ram, "rb") as f:
        ram = f.read()[:0x200000]
    seen = set()
    for at in range(0, len(ram) - 44, 4):
        length, code = ram[at + 3], ram[at + 7]
        if length == 9 and code & 0xFC == 0x2C:                        # POLY_FT4
            v = struct.unpack_from("<hh4H" "hh2BH" "hh2BH" "hh2BH", ram, at + 8 - 0)[:0] or None
            x0, y0, u0, v0, clut = struct.unpack_from("<hhBBH", ram, at + 8)
            x1, _, u1, _, tpage = struct.unpack_from("<hhBBH", ram, at + 16)
            _, y2, _, v2 = struct.unpack_from("<hhBB", ram, at + 24)
            row = (x0, y0, x1 - x0, y2 - y0, tpage & 0x1FF, clut, u0, v0, u1 - u0, v2 - v0)
        elif length in (4, 5) and code & 0xFC == 0x64:                 # SPRT (page set by a separate packet)
            x0, y0, u0, v0, clut, w, h = struct.unpack_from("<hhBBHHH", ram, at + 8)
            row = (x0, y0, w, h, -1, clut, u0, v0, w, h)
        else:
            continue
        if not (480 <= row[5] >> 6 < 512 and -200 < row[0] < 700 and -200 < row[1] < 500 and row[8] and row[9]):
            continue
        if args.page is not None and row[4] >= 0 and row[4] & 31 != args.page or row in seen:
            continue
        seen.add(row)
        print(f"{at + 0x80000000:#x} {code:#x} at {row[0]},{row[1]} {row[2]}x{row[3]} page {row[4]:#x} "
              f"clut {row[5]:#x} uvwh {row[6:]}")


if __name__ == "__main__":
    main()
