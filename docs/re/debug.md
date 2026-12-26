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
| 0x04, 0x08 | 0x800E942C, 0x800E9440 | counters (guess: deaths, yokai beaten) |
| 0x0C u16 | 0x800E9498 | 0xFFFF in a new game (guess: a bitmask) |
| 0x0E-0x25 | 0x800E95B8 + 0x00-0x17 | story flags |
| 0x26-0x2E | 0x800E95F8 | 9 flags (guess) |
| 0x2F-0x37 | 0x800E9658 | 9 flags (guess) |
| 0x38, 0x39 | 0x800E94C0, 0x800E9474 | unknown |
| 0x3B | | 1 = slot in use |
