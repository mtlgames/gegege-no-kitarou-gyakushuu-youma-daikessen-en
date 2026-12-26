# Playtest findings

Five agent playtesters (docs/playtester-brief.md), 2026-12-26; their sessions were deleted after the release. Each line is
fixed or waived with the reason. No blocker, overflow, garbled glyph or wrong name was found.

- [x] credits "The End" - text - the sound of his sandals still lettered in Japanese down the grass (a missed survey row,
  122_0) - fixed: "Clip clop", and the yellow ゲ marks on the path as "Ge" (`tools/gfx.py` end_picture)
- [x] 030.08 / 031.08 - wording - "Still, I'd say there'll be peace here, too." had nothing to attach to - fixed
- [x] 059.04 - wording - "A yokai made by human hands, he is..." read like Yoda - fixed
- [x] encyclopedia - text - the page's letterbox cut the E of "Encyclopedia" on the vertical sign - fixed (the Japanese
  sign is cut there too; the English now sits lower)
- [x] load screen - wording - the plaque says "Save" above "no data" - waived: one picture serves the hub's Save and the
  load screen, as the original's きろく ("record") does
- [x] lake signposts in Japanese - waived: scenery drawings (D9)

Found by reading the script with each line's speaker (`tools/speakers.py`, reviewed by codex), before the playtest:

- [x] 055.09 - wording - Medama-Oyaji's line read as a villain's ("Think I'm a joke, do ya...?") - fixed
- [x] 037.08 - wording - "let's go home ... teacup bath" included Kitaro in his father's bath - fixed
- [x] 062.06 - wording - "They almost had us." did not say who - fixed

## What no playtester reached

The boss dialogues of the Forest, Haunted Mansion, Diamond Cave (Wanyudo) and Underground Cave (Yagyo-san) stages lie
past platforming that neither the warp nor a playtester got through, and Backbeard's defeat lines need the fight won.
Those lines were seen alone in their own boxes (tour, dot by dot) and read in the story pass; Wanyudo's and Yagyo-san's
also with their speakers. Kitaro's friends list, the Medama-Oyaji, Sunakake, Nurikabe, Ittan and Neko pages were in
the tour, not the playtest.
