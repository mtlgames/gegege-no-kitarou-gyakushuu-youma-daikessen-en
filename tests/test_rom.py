"""The built disc writes only what the translation owns (tools/romcheck.py), and the check does see a bad write."""
import os
import struct
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(ROOT, "tools"))
sys.path.insert(0, ROOT)  # ahead of the PyPA "build" package, if installed
import disc  # noqa: E402
import fad  # noqa: E402
import gfx  # noqa: E402
import romcheck  # noqa: E402
import sprites  # noqa: E402


class Rom(unittest.TestCase):
    def test_build(self):
        self.assertEqual(romcheck.check(), [])

    def test_stray_writes_are_seen(self):
        old = sprites.load()
        new = gfx.apply([list(e) for e in old])
        # one halfword at the far corner of three pictures: the status bar, the title and a body chart
        for entry, section in ((0, 1), (24, 0), (78, 0)):
            typ, data = new[entry][section]
            _, _, w, h = struct.unpack_from("<4H", data)
            at = 8 + 2 * (w * h - 1)
            new[entry][section] = typ, data[:at] + bytes([data[at] ^ 0x11]) + data[at + 1:]
        errors = "\n".join(romcheck.check_pictures(old, new))
        for seen in ("image 000_1", "image 024_0", "image 078_0"):
            self.assertIn(seen, errors)

        exe = disc.read_file(fad.EXE_NAME)
        at = romcheck.DRAWER[1] - fad.EXE_BASE + 8  # just past the replaced drawer
        self.assertTrue(romcheck.check_exe(exe, exe[:at] + bytes([exe[at] ^ 1]) + exe[at + 1:]))


if __name__ == "__main__":
    unittest.main()
