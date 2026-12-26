-- Log where the game found the voice file: the BCD minute:second:frame it reads KITA.STR from, every 500 frames.
-- marker.py compares it with the file's place in the built image.
local POS = 0x800E282C + 0x50   -- CdlFILE.pos of KITA.STR, filled by the game's own file search (docs/re/archive.md)
L.on_frame(function(n)
  if n % 500 ~= 0 then return end
  local m, o = PCSX.getMemPtr(), POS % 0x200000
  L.log(string.format("VOICE %02X:%02X:%02X", m[o], m[o + 1], m[o + 2]))
end)
