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

Text is pre-rendered into VRAM, not drawn per character: a slot is 64 halfwords (256 px at 4bpp) x 64 rows at
(512, slot*64), and every text sprite shows 255 x 64 px of it. Slot 0 = text, slot 1 = speaker name.

## English engine (verified: `tools/debug/marker.py`, every string and box dot by dot against the font)
`src/text.asm` replaces both drawers with `draw_text(string, slot)`: it composes the slot's bitmap in RAM and uploads it
once. LoadImage is queued, so each slot keeps its own buffer. `tools/entext.py` holds the font, encoder and box checks.
- Bytes: 0 = end, 0x0A = new line, `01 nn` = set x to nn px, 0x20.. = glyph (ASCII order, then “”‘’…–—é·×○△□→←↑↓♥★♪).
- Tags in `en`: `[n]` new line, `[c]` centre the line (title, message, caption), `[x=NN]` position.
- Font section 0x12 = 32-byte records (12 u16 rows, bit 0 = left; advance at +24) at 0x8019F800; bitmaps at
  0x801A0800-0x801A8800, room the Japanese font used. The code list (section 0x13) is no longer read.
- Untranslated strings are built as marker lines (id, and "|" on the last column the box allows).

| Group (`entext.GROUPS`) | Box | Budget |
|---|---|---|
| dialogue (also letters, encyclopedia) | (86,180) | 3 lines of 230 px; the blinking eye sits at (299,218) |
| name | (10,180) | 2 lines of 74 px |
| title (stage name) | (40,192) | 1 line of 240 px, centred |
| message (068.55-79) | (40,180) | 4 lines of 240 px; yes/no must be `entext.choice_line()` on line 4 (highlight boxes are fixed) |
| caption (087.00, 087.10) | (70,112) | 1 line of 180 px, centred |
| warning | (16,84) | 4 lines of 17 letters |

## Strings outside DATA.FAD
| RAM address | Text | Note |
|---|---|---|
| 0x8002334C, 0x8002335F, 0x80023374 | 強制終了しました。/ 本体が改造されている / おそれがあります。 | modified-console warning, drawn by 0x800C7544 from the record at 0x800E5F20 (`u16 mode; u8 cell width, lines?; u16 x, y; u32 string`) with the BIOS kanji font: Shift-JIS pairs only, 17 px apart, lines 18. The English twin (0x800232F8, record 0x800E5F2C) uses a font address of another console region, so the build writes full-width letters over both. `tools/debug/warning.lua` forces it on screen |
| 0x800E4B04 | ゲゲゲの鬼太郎　逆襲！妖魔大血戦 | memory card save title (Shift-JIS, the BIOS card manager shows it) |

Scan used: runs of Shift-JIS kana/kanji ending in a control byte over the whole EXE. `OUTDAT.BIN` has none.
