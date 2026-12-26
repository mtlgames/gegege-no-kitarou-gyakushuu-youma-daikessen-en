# Text

`python -X utf8 tools/fad.py strings` prints all 580 strings (24 text sections). Many repeat: each stage carries its
own copy of the speaker names and the helper lines.

## Format (verified: `test_text_sections_fully_covered`)
Section type 0x14: a table of `u32` offsets from the section start (first offset / 4 = number of strings), then
NUL-terminated **Shift-JIS**, two bytes per character, each string padded to 4 bytes. Strings are addressed by index,
so the repacker can move and grow them freely within the section budget (`archive.md`).
Only control code: `0A 0A` = new line (the drawer tests one byte and skips two). No other codes.

| Entry | Strings | What |
|---|---|---|
| 026-066 (20 entries), 067 | 7-22 each | stage and boss dialogue, speaker names |
| 068 | 90 | map/house hub: story letters, friends' help, rumours, memory card messages |
| 069 | 37 | prologue |
| 077 | 96 | yokai encyclopedia: body parts in 【】 and descriptions |
| 087 | 67 | opening and ending narration/dialogue at Kitarou's house |

Widest original line: 21 characters (068.58, save screen); dialogue is at most 19 x 3 lines, 4 on card messages.

## Font (verified: rendered with `tools/font_sheet.py`, and found at 0x8019F800 in RAM)
Entry 0: section 0x12 = 630 glyphs, 12x12, 4bpp, 72 bytes, low nibble first; section 0x13 = Shift-JIS codes in glyph
order. Has full-width digits and only the letters L and R: **no Latin alphabet**, it must be added. An all-English build
can replace every glyph.
A code missing from the list draws glyph 0 (blank). The original has this bug itself: 準備 in entries 028, 040, 053 and
058 (string 2) and 序章 (069.35) show as spaces.

## Extraction (verified: `tests/test_extract.py`)
`tools/gametext.py dump` writes `script/NNN.json` (one per text section, ids `NNN.SS`) and `script/exe.json`: 582
strings, 442 distinct. A repeated string carries `same` (first id with that Japanese); give it English only to differ.
`[n]` is a line break, `[XX]` a raw byte. The test proves: every string roundtrips, repacking each section's `jp` gives
the original bytes, and a scan of the EXE, every non-bitmap section and `OUTDAT.BIN` finds no other Japanese run.
It cannot see text built from code (glyph codes as immediates) or drawn in images: the phase-5 marker build and
`graphics.md` cover those.

## Drawing (verified: disassembly, single call chain)
- 0x80033758 `(string id, slot)`: string = 0x801AB000 + table[id]. 68 call sites; the only way in.
- 0x80033818 `(string, slot)`: walks the characters, linear search in the code list, column and row counters.
- 0x80033794 `(glyph, column, row, slot)`: LoadImage of one glyph to VRAM x = 512 + column*3 (12 px),
  y = slot*64 + row*12. 5 rows per slot. The finished block is then shown as sprites.

Text is pre-rendered into VRAM, not drawn per character, so a VWF only has to replace 0x80033818/0x80033794: compose a
line in RAM and upload it once. The VRAM block starts at x=512 and stage images start at x=576 in most stages: 64
halfwords = **256 px per line at 4bpp**, and the sprite that shows a slot may be narrower. Measure both in phase 5.

## Strings outside DATA.FAD
| RAM address | Text | Note |
|---|---|---|
| 0x8002334C, 0x8002335F, 0x80023374 | 強制終了しました。/ 本体が改造されている / おそれがあります。 | modified-console warning, next to its English twin at 0x800232F8. Its drawing path is not traced |
| 0x800E4B04 | ゲゲゲの鬼太郎　逆襲！妖魔大血戦 | memory card save title (Shift-JIS, the BIOS card manager shows it) |

Scan used: runs of Shift-JIS kana/kanji ending in a control byte over the whole EXE. `OUTDAT.BIN` has none.
