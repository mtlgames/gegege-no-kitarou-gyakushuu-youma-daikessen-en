"""Identity: unpack and repack with no edits gives back the original bytes. Keep green forever.

The disc is built with the edits off (edits=False).
"""
import hashlib
import os
import shutil
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(ROOT, "tools"))
sys.path.insert(0, ROOT)  # ahead of the PyPA "build" package, if installed
import build  # noqa: E402
import disc  # noqa: E402
import fad  # noqa: E402


class Identity(unittest.TestCase):
    def test_archive_repacks(self):
        exe, data = disc.read_file(fad.EXE_NAME), disc.read_file(fad.FAD_NAME)
        blobs = [fad.pack_entry(fad.unpack_entry(e)) for e in fad.entries(exe, data)]
        new_exe, new_data = fad.pack(exe, blobs)
        self.assertTrue(new_data == data, "DATA.FAD differs")
        self.assertTrue(new_exe == exe, "EXE differs")

    def test_disc_rebuilds(self):
        os.makedirs(os.path.join(ROOT, "build"), exist_ok=True)
        out = tempfile.mkdtemp(prefix="identity-", dir=os.path.join(ROOT, "build"))  # two runs may overlap
        self.addCleanup(shutil.rmtree, out, ignore_errors=True)
        cue = build.build(out, edits=False)
        with open(cue[:-4] + ".bin", "rb") as f:
            got = hashlib.file_digest(f, "sha1").hexdigest()
        with open(disc.dump_path(), "rb") as f:
            want = hashlib.file_digest(f, "sha1").hexdigest()
        self.assertEqual(got, want)

    def test_pack_rejects_oversize(self):
        with self.assertRaises(ValueError):
            fad.pack_entry([(fad.T_TEXT, bytes(fad.TEXT_MAX + 1))])


if __name__ == "__main__":
    unittest.main()
