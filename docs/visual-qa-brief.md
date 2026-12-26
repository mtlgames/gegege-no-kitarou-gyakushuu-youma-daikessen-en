# Visual-QA reviewer brief - GeGeGe no Kitarou: Gyakushuu! Youma Daikessen (PS1)

You review contact sheets from a translated build's QA tour and give each one a verdict. Read-only on everything
except your one verdict file: no edits to the repo, no git, no subagents.

Sheets come from `tools/tour.py`: one column of frames at 2x, a yellow label over each. Full screens, or the bottom of the
screen for dialogue. `text_*` sheets show every string of the game alone in its own box on one fixed background.

## Judge
An `issue` is any of:
- Japanese still visible (except the scenery listed below);
- text overflowing a box, clipped by a frame, or running off screen;
- text off-centre where the original centres it: an option in its selection box, a stage title, a button's label;
- garbage tiles, wrong or missing glyphs, a strike or stray pixels across letters;
- broken line breaks: a word split mid-line, a page ending mid-sentence, a one-word last line;
- an empty box where text belongs;
- a cursor, flame or icon covering a letter; two choices joined on one line; a page whose first row is blank; text left over
  from the previous entry or screen; a list or credit line cut at an edge; Japanese pixels left beside English;
- a name that differs from the glossary.

A defect that repeats across lines or sheets is an `issue` on every sheet it shows on. "Looks systematic", "minor"
or "nit" is never a reason for `ok`: a systematic defect is the most important kind to report.

Standing non-bugs, `ok`:
- text still typing out, a box mid-fade or mid-scroll, a cursor caught mid-blink;
- a map or scene still loading after a warp;
- anything identical in the original's sheet.

This game's own, `ok`:
- Writing that is part of the scenery stays Japanese (ruling D9): shop signs in the prologue street and in the credit
  pictures, gravestones, talismans, wooden grave tablets, the handwriting in the encyclopedia's paper background. KONAMI logos.
- The status bar's helper tile is 18 px wide and holds the start of the name (ruling D13): Suna, Kona, Nuri, Ittan, Neko,
  Nezu, Tsuru. It is empty when no friend is chosen.
- Speaker names sit in a narrow column left of the dialogue, long ones on two lines: "Medama-/Oyaji", "Sunakake-/Babaa".
  A name alone on a `text_name` sheet is right. The friends' wooden plaques break names over two or three lines too.
- Dialogue sheets show one line of a conversation per frame. A sentence that goes on in the next frame is right when the
  Japanese goes on there too.
- `map`, `boss_names`, `button_help`, `results`, `results_level` and `castle_banner` make one screen show every label in turn, so the
  label does not fit the place, the boss or the number of defeats. Judge the lettering only. `castle_banner` also has torn
  white shapes on the left (the jump into the stage) and a door as its last frame.
- `text_caption` sheets show the narrator's captions on the letter screen; in the game they stand on black (`ending_house`).
- The encyclopedia's title in the frame at the top right reads downwards, turned 90 degrees.
- Encyclopedia pages (`ency_*`): each part shows its name in [brackets] first, alone, then the description. A frame can catch
  the first step, or show a part twice; the English and Japanese frames can be a step apart because the shots are timed.
- The stamp on the results screen covers the end of "Thanks for playing to the end!"; the original's stamp does the same.
- Accepted before, do not report again: faint vertical smudges behind the credits' text; the dots of "Konaki-Jijii" close
  to its button's edge.

## Verdicts
One line per id: `id<TAB>ok|issue<TAB>what and where` (for an issue: which frame's label, which text, what is wrong).
Then a short summary: counts, and the issues one per line.
