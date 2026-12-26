# Skill gotchas

One line each: the reference file it belongs in, then the fact.

- `pipeline.md` §Recon: a character missing from the font's code list may be the original's own bug (here 準備, 序章 draw as blanks); list the misses before doubting the decoder.
- `platform-ps1.md`: a `.STR` file can be XA audio only; count subheader submode bytes (0x64 audio, 0x02 video) over the raw dump before planning FMV work.
- `setup.md`: image names with spaces and `!` are awkward in nested quoting (doctor.py --smoke); a small `tools/smoke.py` avoids it.
