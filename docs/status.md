# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** done. v1.0 published 2026-12-27 (public repo, tag `v1.0`, zip SHA-1 `8209385885649163d78034c2e32257dd4d8bda10`):
  https://github.com/mtlgames/gegege-no-kitarou-gyakushuu-youma-daikessen-en/releases/tag/v1.0
- **Cleaned after publishing** (`tools/clean.py --yes`): `build/`, most of `work/` and the emulator, armips and xdelta3
  downloads are gone. Before working again: `skill.py fetch_emu.py` for `pcsx`, `armips` and `xdelta3`, then `build.py`.
  Kept: `rom/`, `release/`, `tools/bios/`, `work/states/`, the QA verdicts and the sheets they cover.
- **Done:** 0 Setup. 1 Recon (`docs/re/`). 2 Debug tool. 3 Identity build. 4 Extract (582 strings). 5 Engine and marker
  build. 6 Translate. 7 Insert, fit, check (`tools/phase7.py`). 8 QA tour (`tools/phase8.py`). 9 Release
  (`tools/release.py --version 1.0`; zip README `docs/release/README.md`, page shots `docs/screenshots/`).
- **Phase 9 found and fixed** (`docs/bugs.md`): five agent playtesters and a codex review of the script with each
  line's speaker (`tools/speakers.py`; the script files record none): six wordings, the "Encyclopedia" sign cut by
  the letterbox, and the Japanese sound words in the last picture (survey row 122_0, missed by the phase 1 sweep).
- **Not seen in its scene by anyone:** the boss dialogues of the Forest, Haunted Mansion, Diamond Cave and Underground
  Cave stages, and Backbeard's defeat lines (seen alone in their boxes and reviewed). Nobody has played the game
  through by hand.
- **After any change to the build:** `tools/tour.py` and `tools/tour.py --jp`, then
  `skill.py qa_gate.py init work/qa/manifest.tsv work/qa/tour --glob "*.png" --build build/kitarou_en.bin`,
  `skill.py qa_gate.py todo work/qa/manifest.tsv work/qa/verdicts --out-dir work/qa/chunks` (move the old folder away),
  `skill.py vqa.py codex work/qa/chunks/chunk_*.txt --verdicts work/qa/verdicts --brief docs/visual-qa-brief.md --glossary
  glossary.md --jp work/qa/tour_jp --jobs 6 --passes 2`, then `tools/phase8.py`. Unchanged sheets keep their verdicts.
- **Any change to `script/`** needs `python -X utf8 tools/story_review.py` again (`story_review.py check` in
  `phase6.py` fails otherwise).
- **Cheats for playing to a dialogue:** `tools/debug/boss.lua` (GOD, KILL) and `tools/debug/alldialogue.lua` (victory
  lines where KILL cannot win).
- **Resume points:** `work/states/<scene>.*` (regen with `check.py`); title menu needs circle, not cross.
- **Not verified:** keyboard input in the PCSX-Redux GUI (unattended run; scripted input passes `--selfcheck`). The save
  title in the console's own memory card screen (only its size is checked). The text engine on real hardware.
  A save made on the Japanese disc loads in the English one (checked).
- **Open bugs:** none known. Accepted Minors of the graphics review: faint vertical smudges where the credits' Japanese
  was removed (100-103, 106, 107, 110, 111, 116, 117) and on the title's moon; plaque names break over lines
  ("Neko-/Musu-/me", "Konaki/-Jijii"); the dots of "Konaki-Jijii" touch its button's edge.
- **Waiting on the user (nothing blocks the work):**
  - Defaults you can overrule, in `docs/decisions.md`: D9 scenery signs stay Japanese, D10 English title, D11 pun place
    names, D13 short helper tiles.
  - Staff name readings are the most likely ones, not confirmed by a source. Least certain: Takehiro Hasu (蓮岳大), Takeshi
    Maeda (前田剛), Taneko (種子), Makoto Saenma (佐縁馬真), Hisatomo Tanaka (田中寿知), Yoshihiko Nakamura (中村圭彦).
    Confirmed: the eight main voice actors.
