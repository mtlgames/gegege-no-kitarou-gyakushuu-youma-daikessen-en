# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| `fonts/ark12.txt` | Ark Pixel Font by TakWolf, 12 px proportional, Latin, 2026.11.10 (https://github.com/TakWolf/ark-pixel-font) | SIL OFL 1.1 (`fonts/ark-pixel-OFL.txt`) | yes, as rendered glyphs; keep the licence text in the release README | all text drawn by the game's text engine | baked to dots (copied from the owner's kaitou-ranma-miyabi-en, `tools/bake_font.py` there); `tools/entext.py` narrows the space to 4 px |
| `fonts/CaveatBrush.ttf` | Caveat Brush (Google Fonts, ofl/caveatbrush) | SIL OFL 1.1 (`fonts/CaveatBrush-OFL.txt`) | yes, as drawn pixels; licence text in the release | labels, menus, names, credits (`tools/gfx.py`) | none; condensed when drawn |
| `fonts/PTSansNarrow-Bold.ttf` | PT Sans Narrow Bold by ParaType (Google Fonts, ofl/ptsansnarrow) | SIL OFL 1.1 (`fonts/PTSansNarrow-OFL.txt`) | yes, as drawn pixels; licence text in the release | helper tiles, "Mizuki Pro" (`tools/gfx.py`) | none; condensed when drawn |
| `fonts/Shojumaru-Regular.ttf` | Shojumaru by Astigmatic (Google Fonts, ofl/shojumaru) | SIL OFL 1.1 (`fonts/Shojumaru-OFL.txt`) | yes, as drawn pixels; licence text in the release | title logo (`tools/gfx.py`) | none; condensed when drawn |
