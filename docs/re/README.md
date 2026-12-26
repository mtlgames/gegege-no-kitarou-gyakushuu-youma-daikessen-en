# Reverse-engineering notes

Mark every finding **verified** (and how) or **guess** (and why). Promote a guess before code depends on it.
Addresses are for the dump in `rom.sha1`. EXE file offset = RAM address - 0x8001F800. `tests/test_recon.py` proves the
format claims on every check.

| File | Covers | State |
|---|---|---|
| [archive.md](archive.md) | disc files, `DATA.FAD` index, section types, RAM map | verified, a few types unnamed |
| [text.md](text.md) | encoding, string tables, font, draw code, EXE strings, budgets | verified; free space is candidates |
| [graphics.md](graphics.md) | every image with Japanese drawn in it | survey complete, sprite records verified, all redrawn |
| [debug.md](debug.md) | screen states, warp, string viewer, save format | verified |
