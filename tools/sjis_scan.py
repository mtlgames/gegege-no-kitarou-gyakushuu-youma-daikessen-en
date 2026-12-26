"""List Shift-JIS runs with kana in a file: sjis_scan.py FILE [--all]. Prints offset and text."""
import re
import sys

PAT = re.compile(rb"(?:[\x81-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]|[\x20-\x7e\n]){2,}")


def scan(data):
    for m in PAT.finditer(data):
        try:
            s = m.group().decode("cp932")
        except UnicodeDecodeError:
            continue
        kana = sum(0x3041 <= ord(c) <= 0x30FE for c in s)
        if kana >= 3 and kana * 3 >= len(s):
            yield m.start(), s


if __name__ == "__main__":
    rows = list(scan(open(sys.argv[1], "rb").read()))
    print(sys.argv[1], len(rows))
    step = 1 if "--all" in sys.argv else max(1, len(rows) // 25)
    for off, s in rows[::step]:
        print(f"{off:#x}\t{s!r}")
