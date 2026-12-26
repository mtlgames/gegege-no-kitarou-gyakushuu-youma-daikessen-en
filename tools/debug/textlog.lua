-- Log every string the game draws, wherever it draws it. Needs emu.py --debugger. Append after warp.lua.
--   DRAW <frame> <id> <slot> <checksum of the loaded text section> <caller>
-- tools/tour.py turns the checksum into the archive entry and writes the TEXT lines textcover.py reads.
local DRAWER = 0x80033758   -- (string id, slot): the only way in (docs/re/text.md)
local TEXT = 0x801AB000     -- text section: u32 offsets, first / 4 = string count
local function reg(n) return tonumber(PCSX.getRegisters().GPR.n[n]) % 0x100000000 end

-- Sum of byte * (position % 251 + 1) over the offset table and all strings but the last (its end is not in the table).
local function checksum()
  local m, base = PCSX.getMemPtr(), TEXT % 0x200000
  local function u32(o) return m[base + o] + m[base + o + 1] * 256 + m[base + o + 2] * 65536 end
  local first = u32(0)
  if first < 4 or first > 0x400 then return 0 end
  local sum = 0
  for i = 0, u32(first - 4) - 1 do sum = (sum + m[base + i] * (i % 251 + 1)) % 0x1000000 end
  return sum
end

L.on_exec(DRAWER, function()
  L.log(string.format("DRAW %d %d %d %06X %08X", L.frame, reg("a0") % 0x10000, reg("a1") % 0x10000, checksum(), reg("ra")))
end)
