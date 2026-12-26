# Debug tool: screen states, warp, string viewer, saves

Verified = `python -X utf8 tools/debug/check.py` exercises it (37 scenes, 3 edited saves, 567 strings).

## Screen state (verified)
- `u16` at 0x800E94AC; the main loop (0x8002C030..) calls `table[state]` each frame, table at 0x800E2234.
  A stage's loader writes 0 back (a stub) once its tasks run.
- `set_state(a0)` = 0x8002CBE0. New Game asks for 32. `warp.lua` hooks it and swaps the argument, so the game does its
  own New Game set-up first. Needs `emu.py --debugger`.
- 4 logos, 5 title, 6 credits, 7-27 stages, 28 hub, 29-31 second areas of 15/16/19, 32 prologue, 33 encyclopedia,
  34 ending house. Names and proof flags: `tools/debug/scene_list.lua`, `scenes.tsv`.
- Loader 0x8003217C keeps the entry it loaded at 0x800E9434 (the scenes' proof flag); CD status 0x800F7A98, 5 = done.
- States 29-31 wait for that status from the area before them: poke 5 with the state (`late` in the scene list).
  `castle_roof` then draws some stale sprites (the jump skips the area's clean-up). 30 (second area of state 16) has no
  scene: its shot is identical to the first area's. None of the three has text of its own.
- Story-flag byte array: 0x800E95B8. Byte 2 >= 3 makes state 9 load entry 30 (same text as 31) with no boss.
- There is no game-over screen: death fades back to the hub. Start pauses in a stage.

## Dialogue box and string viewer (verified)
| Function | Use |
|---|---|
| 0x800B6230 `(slot, id)` | clear the slot and draw string `id` of the loaded text section |
| 0x800B6174 `()` | create the dialogue and name sprites (stages with no intro dialogue have none yet) |
| 0x800B629C `(slot, x<<16, y<<16)` | place them; stages use slot 0 at (0x28, 0xC0) |

Slot 0 = dialogue text, slot 1 = speaker name. `viewer.lua` points the main loop's `jal 0x800240B8` (at 0x8002C08C) at
a stub in free RAM (0x800FFFE0) that calls these, then the original. After patching code in RAM call
`PCSX.invalidateCache()`; writing `pc` from a breakpoint does nothing.

## Memory card save (verified: the game loads `save.py` output, and rejects a bad checksum)
File `BISLPM-87286KITA_BD`, one block. In the block: magic u32 0xCCCCDDDD at 0x200, three slots of 0x3C bytes at
0x204, u32 at 0x2B8 = XOR of all words 0..0x2B8 with the magic word counted as zero. The slots are the RAM at
0x800F7B08 (load: 0x8006B480).

| Slot bytes | Restored to | Meaning |
|---|---|---|
| 0x00 | 0x800E945C | play time in frames (verified on the load screen) |
| 0x04, 0x08 | 0x800E942C, 0x800E9440 | times defeated, yokai beaten (verified on the results screen, which shows up to 99 and 999) |
| 0x0C u16 | 0x800E9498 | high byte (0x800E9499) = chosen friend: 0 Sunakake, 1 Konaki, 2 Nurikabe, 3 Ittan, 4 Neko, 5 Nezumi, 0xFF none; 6 hangs the game. Low byte unknown |
| 0x0E-0x25 | 0x800E95B8 + 0x00-0x17 | story flags; the first 15 = 3 open the whole map |
| 0x26-0x2E | 0x800E95F8 | the 9 letters: 1 = arrived, 3 = its stage is done |
| 0x2F-0x37 | 0x800E9658 | order of the letters in the mailbox: 0 Young Monk, 1 Mountaineers, 2 Mansion's Owner, 3 Girl, 4 Hunter, 5 Coal Miner, 6 Village Children, 7 Villager, 8 Woodcutter |
| 0x38, 0x39 | 0x800E94C0, 0x800E9474 | difficulty (the life bar starts at (3 - it) * 5); unknown |
| 0x3B | | 1 = slot in use |

## QA tour (verified: `python -X utf8 tools/tour.py`, 60 scenes and 580 strings, about a minute)
`tools/tour.py` boots every scene of its table cold and writes sheets to `work/qa/tour` (`--jp`: the same frames of the
original to `work/qa/tour_jp`), logs for `textcover.py` to `work/qa/cover`, and `build/strings.tsv`. Every string is also shown
alone in its own box and compared with `script/` dot by dot. Its Lua scripts, all after `warp.lua`:
- `textlog.lua`: `DRAW <frame> <id> <slot> <section checksum>` from the text routine 0x80033758.
- `boss.lua`: GOD refills the life, KILL ends the fight so the victory dialogue plays (works for Tantanbo in the
  prologue, Moryo, Kaminari, Gashadokuro, Rafflesia and Dracula; not for Frankenstein, Backbeard or the ice cave), NAMES shows the 16 boss names.
- `tour.lua`: CUT shoots each line of dialogue; FORCE makes a sprite show each frame of a list (map labels, stamps, help).
- `boxview.lua`: any string of any section in its own box, on the letter screen (it closes itself after 500 frames).

Timing: the warp is at frame 3165; `warp.lua`'s own presses run on, so the keys in THEN start at frame 3736. Leave 200 frames
between a menu's change and the next press: shorter gaps lost presses in some runs.

| Address | What |
|---|---|
| 0x800E9425 u8 | boss of the status bar; name frame = table 0x800201A4[it] (16, 18, 20-29, 32-35); 0 = none |
| 0x800E94DC, 0x800E9420 s32 | boss HP as the bar shows it, and its maximum. The real HP is s16 +0x1C of the boss's object; HP 0 with u16 +0x58 = 1 (hit) kills it |
| 0x800E950A s16 | power left of the chosen friend; maximum in table 0x800E4640 |
| 0x800E93F0 s16 | Kitaro's life, 10 = full on Normal; at 0 the game asks for state 28 |
| 0x800E93D0 = 2, letters 0 and 1 = 3 | at the house: "Our friends have come running", then "Friends" can be chosen in the menu |
| 0x800E94A4, 0x800E94A8 | camera limits |

Sprite objects: 320 of 0xB4 bytes at 0x800E9884, the current one's address at 0x800E94C4. +2 u16 section type, +4 flags
(bit 0 hidden), +0x0B u8 frame, +0x20 / +0x24 x / y (px << 16), +0x44 u16 group, +0x5C its routine.
Status bar (type 0xD) group 2: 16-21 friend tiles, 22 empty, 26 locked, 57 Tsurube-Bi (Underground Cave), 33 pause, 39-54 boss
names. The routine at 0x80034A70 sets the friend tile again each frame, so poke 0x800E9499, not the frame.
