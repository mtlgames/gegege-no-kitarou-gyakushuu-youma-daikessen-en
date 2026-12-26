# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 7. Insert, fit, check: not started, though the build already inserts all text and all redrawn graphics.
- **Done:** 0 Setup. 1 Recon (`docs/re/`). 2 Debug tool (`tools/debug/check.py`, 37 scenes; `docs/re/debug.md`).
  3 Identity build. 4 Extract (`script/*.json`, 582 strings). 5 Engine and marker build (`tools/debug/marker.py`; the
  marker build keeps the original pictures). 6 Translate: `tools/phase6.py` passes (script lint, text fit, story pass of
  11 chapters by codex, all 43 survey rows redrawn by `tools/gfx.py`). codex also reviewed the redraws: no Critical, all
  Important fixed; the Minors left are listed below.
- **Seen in the emulator with this text and these pictures:** title, menu, options, house menu, letter, map (2 of 15 place
  labels), save, encyclopedia list and page, pause, boss names Kaminari, Tantanbo and Gashadokuro, castle banner,
  prologue, start and end of the credits, results with one stamp.
- **Next (phase 7):** the one-command check: `batches.py lint`, control codes, `romdiff.py` with the allowed ranges,
  `docs/polish.md` fully ticked, `gfx.py check`. Set it as the phase's `check` in `docs/status.json`.
  Left from the phase 6 review (its Critical and Important findings are fixed):
  - `gfx.py check` only proves that a row's bytes changed. Add the rectangle check of `docs/graphics-brief.md`: per image,
    the text rects, no changed pixel outside them (`rectcover.py --new`), every label inside them changed; compare
    sprites one by one where cells moved.
  - Boss bar: "Dracula" should be "Vampire Dracula" (吸血鬼ドラキュラ; add the full form to the glossary). It needs a
    106 x 19 px cell; the cells `hud()` clears are full. Blank in the original image: u 56-255, v 216-255 of page 0xD;
    check in the emulator that the game never writes there, then move the cell.
- **For phase 8, not seen in the emulator yet:** the prologue's control help (069_0), helper plaques and status-bar
  tiles, the seal at boot, the other boss names, place labels, letter senders, encyclopedia pages, credits and stamps.
  Tutorial at the house: `STATE=28`, `BYTES='800E95F8=3 800E95F9=3 800E93D0=2'`, `THEN='- 900 cross 4 - 200 cross 4 -
  200 cross 4'`. All map places: bytes 800E95B8-C6 and 800E95F8-9600 = 3.
- **Any change to `script/`** needs `python -X utf8 tools/story_review.py` again: `story_review.py check` (part of
  `phase6.py`) rebuilds the chapters and fails while the reviewed ones differ from the script.
- **Resume points:** `work/states/<scene>.*` (regen with `check.py`); title menu needs circle, not cross.
- **Not verified:** keyboard input in the PCSX-Redux GUI (unattended run; scripted input passes `--selfcheck`). The save
  title in the console's own memory card screen (only its size is checked). The text engine on real hardware.
- **Open bugs:** none known. Accepted Minors of the graphics review: faint vertical smudges where the credits' Japanese was
  removed (100-103, 106, 107, 110, 111, 116, 117) and on the title's moon; plaque names break over lines
  ("Neko-/Musu-/me", "Konaki/-Jijii"); the dots of "Konaki-Jijii" touch its button's edge.
- **Waiting on the user (nothing blocks the work):**
  - Defaults you can overrule, in `docs/decisions.md`: D9 scenery signs stay Japanese, D10 English title, D11 pun place
    names, D13 short helper tiles.
  - Staff name readings are the most likely ones, not confirmed by a source. Least certain: Takehiro Hasu (蓮岳大), Takeshi
    Maeda (前田剛), Taneko (種子), Makoto Saenma (佐縁馬真), Hisatomo Tanaka (田中寿知), Yoshihiko Nakamura (中村圭彦).
    Confirmed: the eight main voice actors.
