# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 3. Identity build, not started. No build yet.
- **Done:** 0 Setup. 1 Recon (`docs/re/`, `tests/test_recon.py`). 2 Debug tool: `tools/debug/check.py` passes (37 scenes
  from a cold boot, 3 edited memory cards load, 567 strings of 23 text sections shown in the dialogue box); notes in
  `docs/re/debug.md`.
- **Next:** unpack and repack `DATA.FAD` and the disc with no edits, byte-identical, as a test (`mkpsxiso` is in
  `tools/`; disc layout dump in `work/disc/`). `build.py` writes `build/kitarou_en.cue`.
- **For phase 5:** the viewer (`viewall.py --rom build/...`) is the marker-build tour. Its stub sits at 0x800FFFE0 and
  calls game functions by address: update `viewer.lua` if the engine work moves them or uses that free run.
- **Resume points:** `work/states/<scene>.*` (regen with `check.py`); title menu needs circle, not cross.
- **Open questions for phases 4-5:** limit of the text buffer (0x801AB000, probably 0x2000); who draws the
  modified-console warning; sprite rectangles behind the graphics labels; how the menus use `slot`.
- **Not verified:** keyboard input in the PCSX-Redux GUI (unattended run; scripted input passes `--selfcheck`).
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. D9 in `docs/decisions.md` (scenery signs stay Japanese) is a default you can overrule.
