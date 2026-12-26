# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 8. QA in the emulator: not started.
- **Done:** 0 Setup. 1 Recon (`docs/re/`). 2 Debug tool (`tools/debug/check.py`, 37 scenes; `docs/re/debug.md`).
  3 Identity build. 4 Extract (`script/*.json`, 582 strings). 5 Engine and marker build (`tools/debug/marker.py`; the
  marker build keeps the original pictures). 6 Translate: `tools/phase6.py` passes (script lint, text fit, story pass of
  11 chapters by codex, all 43 survey rows redrawn by `tools/gfx.py`). codex also reviewed the redraws: no Critical, all
  Important fixed; the Minors left are listed below. 7 Insert, fit, check: `tools/phase7.py` passes (`check.py`,
  `phase6.py`, box gate, `romcheck.py --scan`; `docs/polish.md` ticked). The boss bar now reads "Vampire Dracula"
  (new cell at u56 v216 of page 0xD, seen in the fight). The phase 7 review's 4 Important and 2 Minor findings are
  fixed: built text walked string by string, sprite tables and EXE writes checked byte for byte
  (`docs/gfx_records.tsv`), lint and fit in the hook's check, box gate and Japanese scan in phase 7, `romdiff.py`
  vendored. The second review's one Important finding is fixed: the disc check compares every section but text and font
  with a fresh redraw of the dump (a lost credit picture or an empty boss name now fails). Not yet re-reviewed.
- **Seen in the emulator with this text and these pictures:** title, menu, options, house menu, letter, map (2 of 15 place
  labels), save, encyclopedia list and page, pause, boss names Kaminari, Tantanbo, Gashadokuro and Vampire Dracula, castle banner,
  prologue, start and end of the credits, results with one stamp.
- **Next (phase 8):** QA in the emulator: smoke, `docs/boxes.tsv`-backed text checks, routes through every scene with
  contact sheets, `work/qa/manifest.tsv` + verdicts by codex (`vqa.py`), every graphics-text row seen in a zoomed
  cold-boot shot.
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
