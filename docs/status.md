# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 5. Engine spike and marker build, not started. `build.py` rebuilds the disc with no edits.
- **Done:** 0 Setup. 1 Recon (`docs/re/`, `tests/test_recon.py`). 2 Debug tool: `tools/debug/check.py` passes (37 scenes
  from a cold boot, 3 edited memory cards load, 567 strings of 23 text sections shown in the dialogue box; section 030
  is a byte copy of 031); notes in `docs/re/debug.md`. 3 Identity build: `tests/test_identity.py` (the built disc has the
  dump's SHA-1; boot smoke ok). 4 Extract: `script/*.json`, 582 strings (24 sections + 2 EXE), `tests/test_extract.py`.
- **Next:** Latin font and VWF in place of 0x80033818/0x80033794 (`docs/re/text.md`), a marker build of `script/`
  (`gametext.pack_section`, `encode` is the original encoding only), box widths measured in-game, `docs/boxes.tsv` and
  the `boxes.py` check in `status.json`. When `build.py` starts inserting, the identity test must build with that step
  off.
- **For phase 5:** a grown `DATA.FAD` moves `KITA.STR` and `OUTDAT.BIN` to later sectors: confirm in the emulator that
  the game finds them by name (XA voice still plays), or keep the archive's size.
- **For phase 5:** the viewer (`viewall.py --rom build/...`) is the marker-build tour. Its stub sits at 0x800FFFE0 and
  calls game functions by address: update `viewer.lua` if the engine work moves them or uses that free run.
- **Resume points:** `work/states/<scene>.*` (regen with `check.py`); title menu needs circle, not cross.
- **Open questions for phases 4-5:** limit of the text buffer (0x801AB000, probably 0x2000); who draws the
  modified-console warning; sprite rectangles behind the graphics labels; how the menus use `slot`.
- **Not verified:** keyboard input in the PCSX-Redux GUI (unattended run; scripted input passes `--selfcheck`).
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. D9 in `docs/decisions.md` (scenery signs stay Japanese) is a default you can overrule.
