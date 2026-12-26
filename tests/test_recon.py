"""Proves the recon findings in docs/re/ against the original dump."""
import os
import re
import struct
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(ROOT, "tools"))
import disc  # noqa: E402
import fad  # noqa: E402


class Recon(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exe, cls.fad = disc.read_file(fad.EXE_NAME), disc.read_file(fad.FAD_NAME)
        cls.blobs = fad.entries(cls.exe, cls.fad)
        cls.texts = list(fad.text_sections(cls.blobs))
        first = {t: cls.blobs[0][o:o + s] for o, t, s in fad.sections(cls.blobs[0])}
        cls.font, cls.codes = first[fad.T_FONT], first[fad.T_CODES]

    def test_index_covers_archive(self):
        pos = 0
        for sec, count, _ in fad.index(self.exe):
            self.assertEqual(sec, pos)
            pos += count
        self.assertEqual(pos * fad.SECTOR, len(self.fad))

    def test_sections_are_contiguous(self):
        for i, blob in enumerate(self.blobs):
            secs = fad.sections(blob)
            pos = (len(secs) + 1) * 12
            for off, _, size in secs:
                self.assertEqual(off, pos, f"entry {i}")
                pos += size
            self.assertFalse(any(blob[pos:]), f"entry {i}: data after the last section")

    def test_images_have_vram_rect(self):
        for blob in self.blobs:
            for off, typ, size in fad.sections(blob):
                if typ == fad.T_IMAGE:
                    x, y, w, h = struct.unpack_from("<4H", blob, off)
                    self.assertEqual(w * h * 2 + 8, size)
                    self.assertTrue(x + w <= 1024 and y + h <= 512)

    def test_text_sections_fully_covered(self):
        self.assertEqual(len(self.texts), 24)
        for i, _, sec in self.texts:
            pos = struct.unpack_from("<I", sec)[0]
            for off, raw in sorted(set(fad.strings(sec))):
                self.assertEqual(off, pos, f"entry {i}: gap before {off:#x}")
                pos = (off + len(raw) + 1 + 3) & ~3
            self.assertFalse(any(sec[pos:]), f"entry {i}: data after the last string")

    def test_every_character_is_in_the_font(self):
        codes = {self.codes[i:i + 2] for i in range(0, len(self.codes), 2)}
        self.assertGreaterEqual(len(self.font) // 72, len(self.codes) // 2)
        missing = set()
        for _, _, sec in self.texts:
            for _, raw in fad.strings(sec):
                pairs = {raw[p:p + 2] for p in range(0, len(raw), 2)}
                missing |= pairs - codes - {b"\n\n"}
        # The original's own bug: these four draw as blanks (docs/re/text.md).
        self.assertEqual({p.decode("cp932") for p in missing}, set("準備序章"))

    def test_survey_lists_every_text_image(self):
        """Each entry the static sweep found Japanese in has a row in the graphics survey."""
        with open(os.path.join(ROOT, "docs", "re", "graphics.md"), encoding="utf-8") as f:
            doc = f.read()
        rows = set(re.findall(r"^\| (\d{3})_\d", doc, re.M))
        want = [0, 23, 24, 55, 68, 69, *range(77, 86), *range(97, 122),
                122]    # the sound words in the last picture: the sweep missed them, a playtester did not
        self.assertEqual(rows, {f"{n:03d}" for n in want})


if __name__ == "__main__":
    unittest.main()
