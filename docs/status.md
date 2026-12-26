# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 6. Translate, not started. No English in `script/` yet: the build shows every string as its id.
- **Done:** 0 Setup. 1 Recon (`docs/re/`, `tests/test_recon.py`). 2 Debug tool: `tools/debug/check.py` passes (37 scenes
  from a cold boot, 3 edited memory cards load, 567 strings of 23 text sections shown in the dialogue box; section 030
  is a byte copy of 031); notes in `docs/re/debug.md`. 3 Identity build: `tests/test_identity.py` (the built disc has the
  dump's SHA-1; boot smoke ok). 4 Extract: `script/*.json`, 582 strings (24 sections + 2 EXE), `tests/test_extract.py`.
  5 Engine and marker build: Ark Pixel 12 px, proportional (`src/text.asm`, `tools/entext.py`); `tools/debug/marker.py`
  passes (567 strings and 9 box shots equal the font dot for dot, the forced warning's bars are there, `boxes.py`
  0 problems, the voice file is found after the archive changed size).
- **Next (phase 6):** `tools/batches.py` from the skill's assets and the briefs (translator, reviewer, story, graphics)
  adapted to `script/*.json`; finish `glossary.md` (places, bosses, terms); translate, review, story pass; redraw the
  graphics rows of `docs/re/graphics.md` in parallel. Give translators the budgets of `docs/re/text.md` (dialogue 3 x 230 px,
  about 38 letters a line) and the tags `[n]`, `[c]`, `[x=NN]`; stage names use `[c]`, yes/no messages end in
  `entext.choice_line()`. `tools/entext.py check` is the fit gate.
- **For phase 6:** speakers are not in the script files. Stages with a cutscene table keep `{name id, text id, ...}`
  records in the EXE (reader 0x80094E7C), others set both ids in code (calls of 0x800B6230, slot 1 = name).
- **For phase 6:** entry 67 already fills its 258 sectors: if its English text section grows past the last sector's
  padding, the build stops with an error.
- **Resume points:** `work/states/<scene>.*` (regen with `check.py`); title menu needs circle, not cross.
- **Open questions:** sprite rectangles behind the graphics labels.
- **Not verified:** keyboard input in the PCSX-Redux GUI (unattended run; scripted input passes `--selfcheck`). The save
  title in the console's own memory card screen (only its size is checked). The text engine on real hardware.
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. D9 in `docs/decisions.md` (scenery signs stay Japanese) is a default you can overrule.
