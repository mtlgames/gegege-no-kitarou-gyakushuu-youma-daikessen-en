# Skill gotchas

One line each: the reference file it belongs in, then the fact.

- `pipeline.md` §Recon: a character missing from the font's code list may be the original's own bug (here 準備, 序章 draw as blanks); list the misses before doubting the decoder.
- `platform-ps1.md`: a `.STR` file can be XA audio only; count subheader submode bytes (0x64 audio, 0x02 video) over the raw dump before planning FMV work.
- `platform-ps1.md`: PCSX-Redux ignores a `pc` written from a Lua breakpoint; to call a game function, poke a stub into free RAM, point a main-loop `jal` at it and call `PCSX.invalidateCache()` (without it the old instructions run).
- `emulator-qa.md` §Debug tool: `--var KEYS=...` is refused (driver global); a string viewer also needs the box sprites made on stages that have no intro dialogue.
- `pipeline.md` §Checks: a harness may run checks with an invalid Windows stdin handle; `subprocess.run(capture_output=True)` in that top process (a test calling the build in-process) raises WinError 6, so pass `stdin=subprocess.DEVNULL`.
- `platform-ps1.md`: libcd's modified-console warning has a Japanese and an English record; the English one reads its font from a US BIOS address, so on a Japanese game write full-width Shift-JIS into the Japanese record instead of pointing it at the English text.
- `pipeline.md` §Marker: set-x codes let a marker put its "|" on the exact last column in a few bytes, so 90-string sections still fit their buffer; comparing screenshots with the font dot by dot then replaces reading the sheets.
- `emulator-qa.md` §Debug tool: a menu route with 100 frames before the next press missed it in 1 run of 3 of the same build; leave 200 after a screen change.
- `setup.md`: image names with spaces and `!` are awkward in nested quoting (doctor.py --smoke); a small `tools/smoke.py` avoids it.
- `graphics.md` §Edit and re-import: labels cropped to their ink sit at different heights when they share a line ("Letter from" + "a Young Monk"); crop to the font's capital-to-descender box instead.
- `pipeline.md` §Checks: `jp_left.py --slots` over full-width English (BIOS-font strings) reports it as kanji, read one byte out of step; add `--dbcs`.
- `platform-ps1.md`: sprite records can say 4 bpp while the code draws the group at 8 bpp; if a sheet shows noise, render the group at the other depth before doubting the offsets.
- `emulator-qa.md` §Visual QA: a sheet clean-up by `scene_*.png` also deletes the sheets of `scene_2` and `scene_max`; match `_\d+\.png` and compare the EN and JP file lists before the review.
- `emulator-qa.md` §Debug tool: a poked index past its table hung the game and the emulator run waited 5 minutes for its timeout; look the range up in the disassembly before sweeping values.
- `graphics.md` §Survey: draw every menu label with the cursor on it; flames at the ends of a board covered the first letter of the longer English names, and no unselected shot shows that.
- `emulator-qa.md` §Hooks: swapping the frame number in the sprite objects shows every label of a group (15 map places, stamps, control help) in one short run instead of playing to each.
- `translation.md`: script files with no speaker field let wrong-voice lines pass the translator, reviewer and story pass; the game draws the name next to each line, so pair the name and line DRAW calls (or read the dialogue records) and review the script with speakers.
- `graphics.md` §Survey: hand-lettered sound words inside an illustration (and marks that look like decoration) were missed by the sweep; zoom every full-screen picture, endings included.
- `emulator-qa.md` §Debug tool: PCSX-Redux `L.dump_ram` / `L.write_file` paths are relative to `--out`; a repo-relative path fails with no error.
