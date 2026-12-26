"""The debug tool's tables against the dump (the emulator run is tools/debug/check.py)."""
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(ROOT, "tools"))
sys.path.append(os.path.join(ROOT, "tools", "debug"))
import disc  # noqa: E402
import fad  # noqa: E402
import save  # noqa: E402
import viewall  # noqa: E402


def read(*path):
    with open(os.path.join(ROOT, *path), encoding="utf-8") as f:
        return f.read()


class DebugTables(unittest.TestCase):
    def test_viewer_covers_every_distinct_text_section(self):
        blobs = fad.entries(disc.read_file(fad.EXE_NAME), disc.read_file(fad.FAD_NAME))
        texts = {i: sec for i, _, sec in fad.text_sections(blobs)}
        self.assertEqual(texts[30], texts[31])                  # why 030 needs no scene of its own
        self.assertEqual(set(viewall.SCENE), set(texts) - {30})

    def test_scene_list_and_proof_flags_agree(self):
        listed = set(re.findall(r"^  (\w+) +=\s*\{ state", read("tools", "debug", "scene_list.lua"), re.M))
        proven = {line.split()[0] for line in read("tools", "debug", "scenes.tsv").splitlines()
                  if line and not line.startswith("#")}
        self.assertEqual(listed, proven)
        self.assertLessEqual(set(viewall.SCENE.values()), listed)

    def test_save_checksum_ignores_magic(self):
        block = bytearray(save.BLOCK)
        block[0x204] = 5
        before = save.checksum(block)
        block[save.MAGIC_AT:save.MAGIC_AT + 4] = save.MAGIC.to_bytes(4, "little")
        self.assertEqual(save.checksum(block), before)
        self.assertEqual(before, 5)


if __name__ == "__main__":
    unittest.main()
