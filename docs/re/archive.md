# Disc and DATA.FAD

## Disc (one MODE2/2352 track)
| File | Size | Content |
|---|---|---|
| `SLPM_872.86` | 827,392 | PS-X EXE, loads 0x80020000-0x800E9800, entry 0x800C6820. All game code; no overlays seen in the archive |
| `DATA.FAD` | 21,334,016 | everything else: images, text, maps, sound banks. **No compression** |
| `KITA.STR` | 77,779,456 | XA audio only (Form 2 audio sectors, file 1, 16 channels). No video sectors, so no FMV to subtitle (verified: subheader count over the disc) |
| `OUTDAT.BIN` | 28,311,552 | first 64 KB are zeros and no kana text anywhere in it; padding (guess) |

## Index (verified: `test_index_covers_archive`)
In the EXE at 0x800E234C..0x800E2754: 129 entries of `{u16 sector, u16 sector count, u32 RAM destination}`, sectors
relative to `DATA.FAD`, back to back with no gaps. 0x800E27BC holds the pointer to it, 0x800E27C0 the one for the
`KITA.STR` list (0x800E2754). File names are at 0x800E27C4, 0x68 bytes each.
Loaders: 0x800320C4 and 0x8003217C, `(file, entry)`. Growing an entry means moving later sectors and editing the index.

Most entries load at 0x8011E800. The biggest is entry 67 (258 sectors, 0x81000 bytes, ends 0x8019F800, exactly where
the font starts): **an entry at 0x8011E800 may not exceed 258 sectors**.

## Entry format (verified: `test_sections_are_contiguous`)
Table of 12-byte records `{u32 offset, u32 type, u32 size}`, ended by an all-zero record, then the sections back to
back, zero padding to the sector end. The section loader is 0x80032E04: type with the top bit set = copy to that RAM
address, else handler `table[type & 0xFF]` (table at 0x8002007C).

| Type | Content | Goes to |
|---|---|---|
| 0x00 | image: `u16 x, y, w, h` VRAM rect + raw pixels (4bpp or 8bpp) | VRAM (verified: `test_images_have_vram_rect`) |
| 0x12 | font glyphs | 0x8019F800 (verified) |
| 0x13 | font character codes | 0x8001F000 (verified) |
| 0x14 | text | 0x801AB000 (verified) |
| 0x01, 0x03, 0x0D, 0x15, 0x17, 0x1C / 0x02, 0x04, 0x0E.., 0x18, 0x1D | sound bank header / body (guess: `pBAV` header, zero-led ADPCM body) | SPU |
| 0x05-0x08, 0x0A, 0x11 | sprite, map and object data (guess) | |
| 0x80010000, 0x80012800 | palettes (BGR555) | that RAM address |

## Rebuild (verified: `tests/test_identity.py`)
`build.py`: `dumpsxiso` (relative `-x`), `fad.unpack_entry`/`pack_entry`/`pack` (rewrites the EXE index), `mkpsxiso`.
With no edits the image has the dump's SHA-1. Every entry is exactly as many sectors as its sections need, with zero
padding and no gaps. `fad.pack` refuses an entry over 258 sectors and a text section over 0x2000 bytes. `DATA.FAD`
may change size: the game looks its files up by name at boot (verified: `marker.py` compares the voice file's position in
RAM, 0x800E282C + 0x50, with the built image, whose archive is shorter).

## RAM map (from the loader, plus one dump in the first dialogue)
| Range | Use |
|---|---|
| 0x8001F000-0x8001F800 | font codes (0x4E0 used) |
| 0x8011E800-0x8019F800 | entry load buffer |
| 0x8019F800-0x801AB000 | original font: 0xB130 used of 0xB800. English build: font, then the text bitmaps (`text.md`) |
| 0x801AB000-0x801AD000 | text section: largest original 0x1654, limit 0x2000 (verified: the type 8 loader at 0x80032800 writes from 0x801AD000, and no code builds an address in between) |

Free-space candidates, zero in that one dump and not yet proven: 0x800FFFDE (0xA022), 0x801E1EFF (0xD101),
0x801F089F (0xF13D, holds the stack at the top). Trap-fill before use.
