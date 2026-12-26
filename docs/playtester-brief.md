# Playtester brief - GeGeGe no Kitaro (PS1)

You play a translated build turn by turn and report what a player would trip over. Play only: no edits to the repo,
no git, no subagents. The moment you find an issue, append its checklist line (format under Report) to
`SESSION/report.md` with your file-write tool; at the end return the whole report as your final message. Write the
report file even when it has no issues. Read files in parts; do not read the repo's script or docs beyond this brief
and `glossary.md` (names).

## The loop (run from the repo root)
```
python -X utf8 tools/skill.py play.py SESSION --rom build/kitarou_en.cue --state work/playtest/states/NAME.sstate [--script .. --var ..]   # once
python -X utf8 tools/skill.py play.py SESSION circle                      # one press
python -X utf8 tools/skill.py play.py SESSION cross cross cross --gap 150 --every 60   # dialogue: pages + sheets
python -X utf8 tools/skill.py play.py SESSION "right*45"                  # walk
python -X utf8 tools/skill.py play.py SESSION --wait 300                  # wait
python -X utf8 tools/skill.py play.py SESSION --back 2                    # undo
```
Each call prints PNG paths. Read the PNG, then decide the next press; never read it in the same batch as the call
that makes it. Do not start a new session on the build from a cold boot unless your goal says so (it takes 3000
frames to reach the title: `--wait 3000`).

## Controls
- Menus confirm with circle; cross goes back. Dialogue advances with cross (circle also works).
- In a stage: d-pad walks, cross jumps, circle/square/triangle attack, start pauses.
- A stage state starts just before its first dialogue: wait 60-120 frames first.

## Cheats (stage sessions only, given at session start)
`--script tools/debug/boss.lua --script tools/debug/alldialogue.lua --var GOD=0 --var KILL=240`
GOD keeps Kitaro alive. KILL: a boss on screen takes a deadly hit during any step longer than 240 frames (so
`--wait 500` ends a boss fight; short presses don't). Frankenstein, Backbeard, the Ice Cave pair and a few others
do not die from it: alldialogue.lua then plays the stage's victory lines right after its intro (Ice Cave,
Hundredfoot Village, Yokai Castle, Frankenstein), so seeing victory lines before the fight is expected, not a bug.
A speaker or line order that seems odd because of this is expected too.

## Watch for (each shot)
- Japanese left on screen; garbage or missing glyphs; text clipped by or spilling out of its box; a line cut
  mid-word, a page ending mid-sentence, an empty box where text belongs.
- English that reads wrong: typos, a name that differs from the glossary, a menu label that doesn't say what the
  option does, a line whose speaker would not say it, an answer that doesn't fit the question.
- Freezes, black screens, a cursor that doesn't move, input that does nothing.

## Known, not to report
Signs and writing that are part of scenery drawings stay Japanese. The status-bar helper tiles show short names
("Nuri", "Ittan", "Suna", "Kona", "Nezu", "Neko", "Tsuru"). Faint vertical smudges in the credits and on the title's
moon. Names on the small plaques break over lines with a hyphen.

## Report
### Route
What you reached, steps used, last step number.
### Issues
Most severe first, one line each, or "none":
`- [ ] step NNNN - severity - screen - what is wrong - "quoted text as shown"`
severity: blocker (freeze, can't progress), text (Japanese, overflow, garbage, wrong name), wording (reads badly,
misleading).
### Notes
Controls and screens learned.
