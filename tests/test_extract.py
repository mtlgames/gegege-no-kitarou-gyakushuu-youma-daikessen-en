"""Phase 4: every string roundtrips, script/ matches the disc, and no Japanese text is left outside it."""
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(ROOT, "tools"))
import disc  # noqa: E402
import fad  # noqa: E402
import gametext  # noqa: E402

# Two or more double-byte characters, then NUL
RUN = re.compile(rb"(?:(?:[\x81-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc])|\n){2,}(?=\0)")
# Sections of pixels, not scanned: the Japanese drawn in them is the graphics survey's (docs/re/graphics.md)
BITMAPS = {fad.T_IMAGE, fad.T_FONT}
# MIPS code in the EXE that happens to decode
NOT_TEXT = {"田警"}


def japanese_runs(data, font):
    """(offset, string) of every NUL-terminated run that reads as Japanese: two kana, or two Japanese characters
    all in the game's font."""
    for start in (0, 1):
        for m in RUN.finditer(data, start):
            try:
                text = m.group().decode("cp932")
            except UnicodeDecodeError:
                continue
            kana = sum("ぁ" <= c <= "ヺ" for c in text)
            japanese = kana + sum("一" <= c <= "鿿" for c in text)
            in_font = all(c == "\n" or c.encode("cp932") in font for c in text)
            if kana >= 2 or (japanese >= 2 and in_font):
                yield m.start(), text


class Extract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exe, cls.fad = disc.read_file(fad.EXE_NAME), disc.read_file(fad.FAD_NAME)
        cls.blobs = fad.entries(cls.exe, cls.fad)
        cls.sections = {f"{i:03d}": sec for i, _, sec in fad.text_sections(cls.blobs)}
        cls.script = gametext.load()
        codes = next(cls.blobs[0][o:o + s] for o, t, s in fad.sections(cls.blobs[0]) if t == fad.T_CODES)
        cls.font = {codes[i:i + 2] for i in range(0, len(codes), 2)} - {b"\0\0"}

    def test_every_string_roundtrips(self):
        for name, section in self.sections.items():
            for k, (_, raw) in enumerate(fad.strings(section)):
                self.assertEqual(gametext.encode(gametext.decode(raw)), raw, f"{name}.{k:02d}")
        for addr in gametext.EXE_STRINGS:
            off = addr - fad.EXE_BASE
            raw = self.exe[off:self.exe.index(b"\0", off)]
            self.assertEqual(gametext.encode(gametext.decode(raw, gametext.EXE_BREAK), gametext.EXE_BREAK), raw)

    def test_codec_escapes(self):
        for raw in (b"\x82\xa0A\n\n\x87\x90", b"[", b"\n"):
            self.assertEqual(gametext.encode(gametext.decode(raw)), raw)

    def test_script_matches_the_disc(self):
        source = gametext.source(self.exe, self.fad)
        self.assertEqual(set(self.script), set(source))
        for name, entries in source.items():
            have = [{k: v for k, v in e.items() if k in ("id", "jp", "same", "max")} for e in self.script[name]]
            self.assertEqual(have, entries, f"script/{name}.json: python -X utf8 tools/gametext.py dump --force")

    def test_sections_rebuild_from_the_script(self):
        """The script holds every byte of every text section: repacking its jp gives the original back."""
        self.assertEqual(len(self.sections), 24)
        for name, section in self.sections.items():
            packed = gametext.pack_section([gametext.encode(e["jp"]) for e in self.script[name]])
            self.assertEqual(packed, section, name)

    def test_no_japanese_text_outside_the_script(self):
        left = {}
        exe = bytearray(self.exe)
        for addr, size in gametext.EXE_STRINGS.items():
            off = addr - fad.EXE_BASE
            self.assertFalse(any(exe[exe.index(b"\0", off):off + size]), f"{addr:#x}: data inside its slot")
            exe[off:off + size] = bytes(size)
        for off, text in japanese_runs(bytes(exe), self.font):
            left[f"{fad.EXE_NAME} {off + fad.EXE_BASE:#x}"] = text
        for i, blob in enumerate(self.blobs):
            for off, typ, size in fad.sections(blob):
                if typ != fad.T_TEXT and typ not in BITMAPS:
                    for o, text in japanese_runs(blob[off:off + size], self.font):
                        left[f"entry {i} {off + o:#x}"] = text
        for o, text in japanese_runs(disc.read_file("OUTDAT.BIN"), self.font):
            left[f"OUTDAT.BIN {o:#x}"] = text
        self.assertEqual({k: v for k, v in left.items() if v not in NOT_TEXT}, {})


if __name__ == "__main__":
    unittest.main()
