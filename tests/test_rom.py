"""The built disc holds the translation and nothing else (tools/romcheck.py), and the check does see a bad one."""
import os
import struct
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(ROOT, "tools"))
sys.path.insert(0, ROOT)  # ahead of the PyPA "build" package, if installed
import entext  # noqa: E402
import fad  # noqa: E402
import gfx  # noqa: E402
import romcheck  # noqa: E402


def put(data, at, new):
    return data[:at] + new + data[at + len(new):]


class Rom(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        context = romcheck.built()
        cls.build = context.__enter__()
        cls.addClassCleanup(context.__exit__, None, None, None)

    def changed(self, entry, typ, edit):
        """The built archive with `edit` applied to one section."""
        out = [list(e) for e in self.build.new]
        j = next(j for j, (t, _) in enumerate(out[entry]) if t == typ)
        out[entry][j] = typ, edit(out[entry][j][1])
        return out

    def test_build(self):
        self.assertEqual(romcheck.check(self.build), [])

    def test_a_missing_table_is_seen(self):
        original = next(d for t, d in self.build.old[68] if t == fad.T_TEXT)
        errors = romcheck.check_text(self.changed(68, fad.T_TEXT, lambda _: original))
        self.assertTrue(errors and all(e.startswith("text 068") for e in errors), errors)

    def test_swapped_offsets_are_seen(self):
        swapped = self.changed(68, fad.T_TEXT, lambda d: d[4:8] + d[:4] + d[8:])
        self.assertTrue(romcheck.check_text(swapped))
        swapped = self.changed(68, fad.T_TEXT, lambda d: put(d, 4, d[8:12] + d[4:8]))
        self.assertIn("068.01", "\n".join(romcheck.check_text(swapped)))

    def test_stray_sprite_writes_are_seen(self):
        # a group pointer of a table no redraw touches, and the texture page of one boss name
        for entry, typ, at, new in ((26, 5, 0, b"\0\0\0\0"), (3, gfx.T_HUD, 0xA750, b"\x0c\0")):
            errors = romcheck.check_archive(self.build.old, self.changed(entry, typ, lambda d: put(d, at, new)))
            self.assertIn(f"entry {entry} section", "\n".join(errors))

    def test_stray_pixels_are_seen(self):
        new = [list(e) for e in self.build.new]
        # one halfword at the far corner of three pictures: the status bar, the title and a body chart
        for entry, section in ((0, 1), (24, 0), (78, 0)):
            typ, data = new[entry][section]
            _, _, w, h = struct.unpack_from("<4H", data)
            at = 8 + 2 * (w * h - 1)
            new[entry][section] = typ, put(data, at, bytes([data[at] ^ 0x11]))
        errors = "\n".join(romcheck.check_pictures(self.build.old, new))
        for seen in ("image 000_1", "image 024_0", "image 078_0"):
            self.assertIn(seen, errors)

    def check_exe(self, exe):
        return "\n".join(romcheck.check_exe(self.build.old_exe, exe, self.build.new))

    def test_stray_exe_writes_are_seen(self):
        at = romcheck.build.DRAWER[1] - fad.EXE_BASE + 8  # just past the replaced drawer
        exe = self.build.new_exe
        self.assertTrue(self.check_exe(put(exe, at, bytes([exe[at] ^ 1]))))

    def test_a_stale_warning_pointer_is_seen(self):
        record = entext.WARNING_RECORD - fad.EXE_BASE
        errors = self.check_exe(put(self.build.new_exe, record + 4, struct.pack("<I", entext.WARNING_ORIGINAL[2])))
        self.assertIn("warning record", errors)
        self.assertIn(f"{entext.WARNING_ORIGINAL[2]:#x}", errors)


if __name__ == "__main__":
    unittest.main()
