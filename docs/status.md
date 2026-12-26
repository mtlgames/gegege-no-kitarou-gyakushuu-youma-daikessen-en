# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 2. Debug tool, not started. No build yet.
- **Done:** 0 Setup (emulator, BIOS, tools, hooks, doctor green). 1 Recon: archive, text, font, draw code and the full
  graphics survey are in `docs/re/`, proven by `tests/test_recon.py`. No earlier English patch turned up in a web search.
- **Next:** warp by stage. Leads: the loaders 0x800320C4 / 0x8003217C take `(file, archive entry)`, so trace their
  callers for the stage variable; stages are entries 026-069, encyclopedia 077-085, house 087-096, credits 097-121.
  Then the string viewer: call 0x80033758 `(string id, slot)`.
- **Resume points:** `tools/routes/boot.txt` reaches the first dialogue from a cold boot. Title menu needs circle, not cross.
- **Open questions for phases 2-5:** limit of the text buffer (0x801AB000, probably 0x2000); who draws the
  modified-console warning; sprite rectangles behind the graphics labels; how the menus use `slot`.
- **Not verified:** keyboard input in the PCSX-Redux GUI (unattended run; scripted input passes `--selfcheck`).
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. D9 in `docs/decisions.md` (scenery signs stay Japanese) is a default you can overrule.
