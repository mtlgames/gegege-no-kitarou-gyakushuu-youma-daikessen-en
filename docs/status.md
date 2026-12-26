# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 9. Release: not started.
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
  8 QA in the emulator: `tools/phase8.py` passes (smoke; codex verdicts on all 168 sheets of `tools/tour.py`, each beside the
  original's; 580 of 582 strings on screen, 2 waived in `docs/text_unshown.tsv`; 41 centred boxes; all 43 graphics rows seen).
  Fixed on the way: encyclopedia names under the cursor's flames, a cramped "Break time!", the seal's wording, and the
  Tsurube-Bi tile ("Tsuru", was "Fire").
- **What the tour does not show:** nobody has played the stages through. Warps show each stage's start, its dialogue and its
  boss; every other line was checked alone in its box, not in its scene. The victory dialogues of the snow mountain, ice cave,
  Hundredfoot Village, Yokai Castle, Frankenstein and Backbeard were only seen that way. Map labels, stamps, boss names and
  the castle banner were put on screen by swapping sprite frames.
- **Next (phase 9):** `tools/release.py` from the skill's `assets/release.py`, 4 page images in `docs/screenshots/`, README, and
  agent playtesters through every chapter (`play.py`), above all the victory dialogues named above. Build and verify the zip
  only; never publish.
- **After any change to the build:** `tools/tour.py` and `tools/tour.py --jp`, then
  `skill.py qa_gate.py init work/qa/manifest.tsv work/qa/tour --glob "*.png" --build build/kitarou_en.bin`,
  `skill.py qa_gate.py todo work/qa/manifest.tsv work/qa/verdicts --out-dir work/qa/chunks` (empty the folder first),
  `skill.py vqa.py codex work/qa/chunks/chunk_*.txt --verdicts work/qa/verdicts --brief docs/visual-qa-brief.md --glossary
  glossary.md --jp work/qa/tour_jp --jobs 6 --passes 2`, then `tools/phase8.py`. Unchanged sheets keep their verdicts.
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
