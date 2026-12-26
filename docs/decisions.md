# Decisions

The user's rulings on scope, style and trade-offs, newest last. Read before asking the user anything; if a later
decision replaces one, mark the old one "replaced by D<n>" instead of deleting it. Binding term spellings live in
`glossary.md`; this file holds the why.

D1-D8 are the owner's standing answers for the unattended runs (given in the run prompt, 2026-12-26).

| # | Date | Question | Options offered | Decision and reason |
|---|---|---|---|---|
| D1 | 2026-12-26 | Honorifics and name order | keep (-san), drop; JP or Western order | Keep honorifics; Western order, given name first |
| D2 | 2026-12-26 | Romanization source for names | official, earlier patch, Hepburn | Official English names where they exist, else an earlier fan patch, else Hepburn without macrons |
| D3 | 2026-12-26 | Credits | stay Japanese, translate | English |
| D4 | 2026-12-26 | Abbreviations | engine work first (default), abbreviate | Not asked: skill default, full names and engine work first |
| D5 | 2026-12-26 | Graphics text left in Japanese | none (default), list | Translate all of it; the Japanese logo stays only if it has no official English version |
| D6 | 2026-12-26 | Specs and plans | need approval, pre-approved | Pre-approved; go through every checkpoint |
| D7 | 2026-12-26 | Existing saves or states | - | None; build the debug tool |
| D8 | 2026-12-26 | Review agent | claude, codex, opencode, antigravity | codex, through `review_agent.py` / `vqa.py` |
| D9 | 2026-12-26 | Scenery writing (shop signs in credit art, gravestones) | redraw, leave | Agent's default: leave, it is part of the drawing. The owner can overrule |
| D10 | 2026-12-26 | English title | translated subtitle, romanised subtitle | Agent's default: "GeGeGe no Kitaro / Counterattack! / The Great Yokai Battle"; no official English title was found, so the logo is redrawn (D5). The owner can overrule |
| D11 | 2026-12-26 | Pun place names | literal, romaji, English pun | Agent's default: 樹怪 Spookwood, 百足村 Hundredfoot Village. The owner can overrule |
| D12 | 2026-12-26 | Staff names without a confirmed reading | leave in Japanese, most likely reading | Agent's default: most likely reading, because credits are English (D3); listed under "Waiting on the user" in `docs/status.md` |
| D13 | 2026-12-26 | Helper tiles in the status bar (one kanji, 18 px) | keep the kanji, short names | Agent's default: start of the name (Nuri, Ittan, Suna, Kona, Nezu, Neko, and Tsuru for 火 = Tsurube-Bi); a full name does not fit, and the plaques show it in full |
| D14 | 2026-12-27 | Publish v1.0 | - | Owner: publish, then clean up. Repo made public, release v1.0 on GitHub |
