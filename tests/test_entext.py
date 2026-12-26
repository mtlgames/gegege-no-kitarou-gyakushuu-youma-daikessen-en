"""English text: encoder, font, box checks, and the EXE changed only where it should be (tools/entext.py, src/text.asm)."""
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(ROOT, "tools"))
sys.path.insert(0, ROOT)  # ahead of the PyPA "build" package, if installed
import build  # noqa: E402
import disc  # noqa: E402
import entext  # noqa: E402
import fad  # noqa: E402
import gametext  # noqa: E402

# RAM ranges the build may change in the EXE (besides the archive index)
CODE = [(0x8003377C, 0x80033780), (0x80033794, 0x8003393C)]
STRINGS = [(0x800232F8, 0x80023388), (0x800E4B04, 0x800E4B44), (0x800E5F24, 0x800E5F2C)]


class Entext(unittest.TestCase):
    def test_font(self):
        self.assertEqual(entext.CODES["A"], ord("A"))
        self.assertEqual(entext.CODES["~"], ord("~"))
        self.assertLess(max(entext.CODES.values()), 0x100)
        section = entext.font_section()
        self.assertEqual(len(section), entext.RECORD * len(entext.FONT))
        self.assertLess(0x8019F800 + len(section), 0x801A0800, "the font reaches the bitmaps (BUFFERS in text.asm)")
        for char, (width, rows) in entext.FONT.items():
            self.assertLessEqual(max(row.bit_length() for row in rows), max(width, 12), char)

    def test_encode(self):
        self.assertEqual(entext.encode("Ab[n]c", "dialogue"), b"Ab\nc")
        self.assertEqual(entext.encode("[x=10]A", "message"), b"\x01\x0aA")  # 10 is also the new-line byte
        half = entext.width("Title") // 2
        self.assertEqual(entext.encode("[c]Title", "title"), bytes((1, 120 - half)) + b"Title")
        for text, group in (("[c]A", "dialogue"), ("鬼", "dialogue"), ("[x=0]A", "message")):
            with self.assertRaises(ValueError):
                entext.encode(text, group)

    def test_problems(self):
        self.assertFalse(entext.problems("Father!", "dialogue"))
        self.assertTrue(entext.problems("W" * 60, "dialogue"))
        self.assertTrue(entext.problems("a[n]b[n]c[n]d", "dialogue"))
        self.assertTrue(entext.problems("鬼", "dialogue"))
        prompt = {"id": "068.55", "jp": "データをセーブしますか？[n][n][n]　はい　いいえ"}
        button = {"id": entext.BUTTON_HELP, "jp": ""}
        self.assertTrue(entext.problems("a[n]b[n]c", "dialogue", button))
        self.assertFalse(entext.problems("{0}a[n]b[n]{0}c".format(entext.ICON), "dialogue", button))
        self.assertTrue(entext.problems("Save?[n][n][n]Yes No", "message", prompt))
        self.assertFalse(entext.problems("Save?[n][n][n]" + entext.choice_line(), "message", prompt))
        self.assertTrue(entext.problems("X" * 18, "warning"))
        self.assertTrue(entext.problems("X" * 33, "save_title"))

    def test_markers_fit(self):
        files = gametext.load()
        for markers in (False, True):
            self.assertEqual(len(entext.sections(files, markers)), len(files) - 1)  # all but exe.json

    def test_every_glyph_in_the_torture_lines(self):
        shown = set("".join(entext.torture()).replace("[n]", ""))
        self.assertEqual(set(entext.FONT) - shown, set())

    def test_exe_changes_only_in_place(self):
        original = disc.read_file(fad.EXE_NAME)
        patched = entext.patch_exe(original, gametext.load())
        with tempfile.TemporaryDirectory() as tree:
            path = os.path.join(tree, fad.EXE_NAME)
            build.write(path, patched)
            build.assemble(tree)
            patched = build.read(path)
        self.assertEqual(len(patched), len(original))
        allowed = CODE + STRINGS
        stray = [hex(i + fad.EXE_BASE) for i, (a, b) in enumerate(zip(original, patched))
                 if a != b and not any(lo <= i + fad.EXE_BASE < hi for lo, hi in allowed)]
        self.assertEqual(stray, [])
        for lo, hi in CODE:
            self.assertNotEqual(patched[lo - fad.EXE_BASE:hi - fad.EXE_BASE], original[lo - fad.EXE_BASE:hi - fad.EXE_BASE])


if __name__ == "__main__":
    unittest.main()
