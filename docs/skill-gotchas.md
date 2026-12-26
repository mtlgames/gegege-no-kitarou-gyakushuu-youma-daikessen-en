# Skill gotchas

One line each: the reference file it belongs in, then the fact.

- `pipeline.md` §Recon: a character missing from the font's code list may be the original's own bug (here 準備, 序章 draw as blanks); list the misses before doubting the decoder.
- `platform-ps1.md`: a `.STR` file can be XA audio only; count subheader submode bytes (0x64 audio, 0x02 video) over the raw dump before planning FMV work.
- `platform-ps1.md`: PCSX-Redux ignores a `pc` written from a Lua breakpoint; to call a game function, poke a stub into free RAM, point a main-loop `jal` at it and call `PCSX.invalidateCache()` (without it the old instructions run).
- `emulator-qa.md` §Debug tool: `--var KEYS=...` is refused (driver global); a string viewer also needs the box sprites made on stages that have no intro dialogue.
- `pipeline.md` §Checks: a harness may run checks with an invalid Windows stdin handle; `subprocess.run(capture_output=True)` in that top process (a test calling the build in-process) raises WinError 6, so pass `stdin=subprocess.DEVNULL`.
- `setup.md`: image names with spaces and `!` are awkward in nested quoting (doctor.py --smoke); a small `tools/smoke.py` avoids it.
