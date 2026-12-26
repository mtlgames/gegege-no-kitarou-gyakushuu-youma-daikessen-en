"""Compact MIPS listing of a RAM range of the original EXE (no nops, short lines).

    python -X utf8 tools/mdis.py 800B6174 800B6340 [--exe FILE]
"""
import argparse
import os
import sys

import capstone

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import disc  # noqa: E402
import fad  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("start", type=lambda s: int(s, 16))
ap.add_argument("end", type=lambda s: int(s, 16))
ap.add_argument("--exe", help="a patched EXE instead of the one in rom/")
args = ap.parse_args()
if args.exe:
    with open(args.exe, "rb") as f:
        code = f.read()
else:
    code = disc.read_file(fad.EXE_NAME)
md = capstone.Cs(capstone.CS_ARCH_MIPS, capstone.CS_MODE_MIPS32 | capstone.CS_MODE_LITTLE_ENDIAN)
md.skipdata = True
for i in md.disasm(code[args.start - fad.EXE_BASE:args.end - fad.EXE_BASE], args.start):
    if i.mnemonic != "nop":
        print(f"{i.address & 0xFFFFFF:06x} {i.mnemonic} {i.op_str}".replace("$", "").replace(", ", ","))
