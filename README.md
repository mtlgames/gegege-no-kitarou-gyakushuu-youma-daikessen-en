# GeGeGe no Kitaro: Gyakushuu! Youma Daikessen English translation

Unofficial English fan translation of **ゲゲゲの鬼太郎 逆襲！妖魔大血戦** (GeGeGe no Kitarou: Gyakushuu! Youma Daikessen,
"Counterattack! The Great Yokai Battle"; PlayStation, Konami, 2003, SLPM-87286): the source text and tools that build
the patch.

**Just want to play?** Download the patch from [Releases](../../releases) and follow its README. This repository holds
no game data you can play; you need your own dump of the Japanese game.

**Found a bug?** [Report it](../../issues/new/choose): untranslated text, typos, overflow, crashes. Attaching a savestate
helps most.

## Translation status

| Part | Status |
|---|---|
| Dialogue and narration | Translated |
| Menus, encyclopedia, system messages | Translated |
| Title screen, logos, map labels, names, credits drawn as pictures | Translated |
| Name entry | The game has none |
| Voices and songs | Japanese |
| Signs that are part of the scenery drawings | Japanese |

Tested in PCSX-Redux with a Japanese BIOS; not tested on a real console. Known issues: faint smudges where Japanese was
removed from some credit pictures and the title's moon; see [Issues](../../issues).

## What's here

| Path | What it is |
|---|---|
| `script/` | Every text block: original Japanese and English. Translation fixes go here. |
| `glossary.md` | Binding names, terms and style rules. |
| `tools/`, `src/`, `build.py` | Build chain: extract, redraw, insert, check, release. |
| `tests/` | Test suite; needs the dump. |
| `docs/re/` | Reverse-engineering notes. |
| `docs/decisions.md`, `docs/status.md`, `docs/status.json` | Rulings with their reasons; current progress; each phase's check and whether it passed. |
| `docs/fonts.md` | Fonts used and their licences. |
| `AGENTS.md` | Instructions for coding agents (`CLAUDE.md` points to it). |

## Base disc

| | |
|---|---|
| File | `GeGeGe no Kitarou - Gyakushuu! Youma Daikessen (Japan).bin` (one data track, [Redump](http://redump.org/) layout) |
| Size | 136,686,480 bytes |
| CRC32 | `0C5ECE5B` |
| MD5 | `b52cd0642c87150c2df41fff33945e0e` |
| SHA-1 | `ff7bdfa9adff33289cfe5ebd36149161235c4224` |

## Build your own patched disc

Needs Python 3.12+ with Pillow and numpy, the `translate-retro-game` skill for some checks, and your own dump.

```sh
git clone https://github.com/mtlgames/gegege-no-kitarou-gyakushuu-youma-daikessen-en
cd gegege-no-kitarou-gyakushuu-youma-daikessen-en
# copy your .bin and .cue to rom/ (the build refuses any other dump, see rom.sha1)
python -X utf8 tools/skill.py fetch_emu.py mkpsxiso
python -X utf8 tools/skill.py fetch_emu.py armips
python -X utf8 build.py          # -> build/kitarou_en.cue + .bin
python -X utf8 tools/check.py    # tests + text lint
```

## Support

If you enjoy this translation, you can support my work on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/minhnhattonthat)

## Licence

Tools and English translation: MIT. The original Japanese text in `script/` belongs to the game's rights holders and is
included only so the translation can be checked against it. GeGeGe no Kitarou is (c) Mizuki Productions; the game is
(c) 2003 Konami and Konami Computer Entertainment Japan; this project is not affiliated with them. Do not share patched
discs.

The translation was made with extensive AI assistance (Claude by Anthropic). Corrections are very welcome.
