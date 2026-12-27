# GeGeGe no Kitarou: Gyakushuu! Youma Daikessen (PS1, SLPM-87286) English translation

Skill: translate-retro-game (Claude Code: plugin, enabled in .claude/settings.json; other agents: read SKILL.md in the folder `python tools/skill.py` prints). Read it before ROM, text or QA work. `python -X utf8 tools/skill.py <script.py> <args>` runs a skill script from any shell.

## Commands (run from repo root)
- Build:    `python -X utf8 build.py`        -> build/kitarou_en.cue + .bin (checks the dump against `rom.sha1` first; an untranslated string shows as its id)
- Text fit: `python -X utf8 tools/entext.py check` (box widths, lines, glyphs, section sizes). Marker tour, about a minute: `python -X utf8 tools/debug/marker.py` (every string and box in the emulator)
- Check:    `python -X utf8 tools/check.py`  (dump hash, script lint, fit, tests with the disc check; the pre-commit hook and `phase7.py` run this)
- Script:   `python -X utf8 tools/batches.py lint` (glossary, tags, fit; `fix FILE` applies corrections), then `tools/story_review.py` (codex re-reads the chapters that changed). All of phase 6 in one: `tools/phase6.py`
- Graphics: `python -X utf8 tools/gfx.py check` (every row of `docs/re/graphics.md` redrawn), `gfx.py sheet work/gfx/en [NAME ..]` (before/after sheets). Needs Pillow and numpy, as does the build
- Built disc: `python -X utf8 tools/romcheck.py [--scan]` (text, EXE and every byte against dump and script; a redrawn frame needs its row in `docs/gfx_rects.tsv`, a sprite table change new rows in `docs/gfx_records.tsv` from `--records`). Phase 7 in one: `tools/phase7.py`
- Smoke:    `python -X utf8 tools/smoke.py`  (the build if there is one, else the original; route `tools/routes/boot.txt`)
- QA tour:  `python -X utf8 tools/tour.py [SCENE ..] [--jp]` (about a minute: every scene and string from cold boots into `work/qa/tour`, text compared dot by dot). Phase 8 in one: `tools/phase8.py`. After any change to the build: tour, then the review commands in `docs/status.md`
- Warp:     `python -X utf8 tools/skill.py emu.py <cue> --out work/qa/warp --script tools/debug/warp.lua --var "SCENE='hub'" --debugger --frames 4600 --shot-every 300` (scenes: `tools/debug/scenes.tsv`; never ask the user to play to a scene)
- Debug:    `python -X utf8 tools/debug/check.py [--rom CUE]` (all scene states in `work/states/`, edited saves, every string through the dialogue box via `viewall.py`; save editor `tools/debug/save.py`; notes `docs/re/debug.md`)
- Release:  `python -X utf8 tools/release.py --version X.Y` (all gates, patch, re-apply, audit, `release/*.zip`; zip README `docs/release/README.md`; never publish without the user)
- Playtest: `docs/playtester-brief.md`; who says each line `tools/speakers.py`; findings `docs/bugs.md`
- Clean:    `python -X utf8 "$(python tools/skill.py)/scripts/clean.py"` (published projects: lists rebuildable/downloadable files; `--yes` deletes)
- After a clone: `git config core.hooksPath tools/hooks`, then `python -X utf8 tools/skill.py fetch_emu.py <pcsx|psx-bios|mkpsxiso|armips|xdelta3>` for each tool.

## Paths
- Original disc: `rom/*.bin` + `.cue` (gitignored; SHA-1 in `rom.sha1`, checked by `tools/check_rom.py`). Emulator: this repo's own copy in `tools/pcsx/` (PCSX-Redux QA fork qa-3, https://github.com/mtlgames/pcsx-redux/releases/tag/qa-3; gitignored), Japanese BIOS in `tools/bios/`. Savestates: `work/states/`. Proof shots: `work/qa/shots/`; `docs/screenshots/` holds only the 4 project-page images.
- Archive reader: `tools/fad.py list|strings|extract`. Text: `script/*.json` (`tools/gametext.py dump`; `docs/re/text.md`). Glossary: `glossary.md`. RE notes index: `docs/re/README.md`. Fonts and their licences: `docs/fonts.md`.

## Rulings
- Edit source files (.py .lua .asm .tbl .json) only with the file-edit tool; scripts here read and analyse, never `.replace()` and write back.
- Subagents: dispatch the agent types (translator, reviewer, visual-qa, playtester, graphics) shipped by the plugin as `translate-retro-game:<type>` (Claude Code), `.codex/agents/` (Codex) or `.opencode/agents/` (opencode), never general-purpose: their short tool list cuts each agent's start-up context from ~43k to ~9k tokens.
- The user's decisions, with the options and reasons: `docs/decisions.md`. Read it before asking the user anything; add each new ruling there the same session.
- Player bug reports: GitHub issues (`gh issue list --label bug`). Copy the attached save into `work/states/`, reproduce in the emulator, fix, commit with `Fixes #N`, and update `docs/status.md`.
- Game facts that bite: menus confirm with circle; speaker names and helper lines are duplicated in every stage's text section; an archive entry may not exceed 258 sectors, a text section 0x2000 bytes (`docs/re/`).
- Independent slow jobs (tours, sweeps) run in parallel and start from a savestate where they can; emu.py queues for the machine's shared emulator slots.

## Status
`docs/status.md`: done, next, open bugs. `docs/status.json`: each phase's check and whether it passed (rules inside); flip `passes` only after its check exits 0. Update both at the end of every session.
