"""Memory-card save editor (PS1 .mcd). Format: docs/re/debug.md.

    python -X utf8 tools/debug/save.py BASE.mcd                    print the three slots
    python -X utf8 tools/debug/save.py BASE.mcd OUT.mcd [--slot N] [--time SECONDS] [--a N] [--b N] [--c N]
                                      [--flag I=V ...] [--copy-to N]

BASE is a card the game wrote. --a/--b/--c are the three counters after the play time; --flag sets one byte of the
slot's 0x3C (0x0E.. are the story flags the game restores, see debug.md); --copy-to duplicates the slot.
"""
import argparse
import struct
import sys

NAME = b"BISLPM-87286KITA_BD"
BLOCK = 8192
MAGIC_AT, DATA_AT, CHECK_AT = 0x200, 0x204, 0x2B8   # offsets inside the save's block
SLOT, SLOTS = 0x3C, 3
MAGIC = 0xCCCCDDDD
USED = 0x3B                                          # byte in a slot: 1 = holds a game
FPS = 60                                             # the play time counts frames


def block_of(card):
    for i in range(1, 16):
        frame = card[i * 128:(i + 1) * 128]
        if frame[0] == 0x51 and frame[10:10 + len(NAME)] == NAME:
            return i * BLOCK
    sys.exit("no save of this game on the card")


def checksum(block):
    """XOR of every word before CHECK_AT, the magic word counted as zero."""
    data = bytearray(block[:CHECK_AT])
    data[MAGIC_AT:MAGIC_AT + 4] = bytes(4)
    x = 0
    for (w,) in struct.iter_unpack("<I", data):
        x ^= w
    return x


def check(block):
    assert struct.unpack_from("<I", block, MAGIC_AT)[0] == MAGIC, "no magic word"
    assert struct.unpack_from("<I", block, CHECK_AT)[0] == checksum(block), "bad checksum"


def slot(block, n):
    return block[DATA_AT + (n - 1) * SLOT:DATA_AT + n * SLOT]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("base")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--slot", type=int, default=1, choices=(1, 2, 3))
    ap.add_argument("--time", type=int)
    ap.add_argument("--a", type=int)
    ap.add_argument("--b", type=int)
    ap.add_argument("--c", type=int)
    ap.add_argument("--flag", action="append", default=[], help="I=V: byte I of the slot (hex)")
    ap.add_argument("--copy-to", type=int, choices=(1, 2, 3))
    args = ap.parse_args(argv)
    card = bytearray(open(args.base, "rb").read())
    base = block_of(card)
    block = bytearray(card[base:base + BLOCK])
    check(block)
    if not args.out:
        for n in range(1, SLOTS + 1):
            print(n, slot(block, n).hex(" "))
        return
    s = slot(block, args.slot)
    for off, value in ((0, None if args.time is None else args.time * FPS), (4, args.a), (8, args.b)):
        if value is not None:
            struct.pack_into("<I", s, off, value)
    if args.c is not None:
        struct.pack_into("<H", s, 0x0C, args.c)
    for f in args.flag:
        i, v = (int(x, 16) for x in f.split("="))
        assert 0 <= i < SLOT, f"--flag {f}: byte outside the slot"
        s[i] = v
    at = DATA_AT + (args.slot - 1) * SLOT
    block[at:at + SLOT] = s
    if args.copy_to:
        at = DATA_AT + (args.copy_to - 1) * SLOT
        block[at:at + SLOT] = s
    struct.pack_into("<I", block, CHECK_AT, checksum(block))
    card[base:base + BLOCK] = block
    with open(args.out, "wb") as f:
        f.write(card)


if __name__ == "__main__":
    main()
