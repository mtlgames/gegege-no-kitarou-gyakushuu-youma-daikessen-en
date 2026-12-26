-- Show the modified-console warning, which the game only draws when its disc check fails. Needs emu.py --debugger.
--   emu.py <cue> --script tools/debug/warp.lua --script tools/debug/warning.lua --var STATE=5 --debugger --frames 3700
-- At frame START the main loop's per-frame call goes to the warning's own drawing function instead (docs/re/text.md).
local CALL_SITE = 0x8002C08C -- main loop: jal, once per iteration (see viewer.lua)
local WARNING = 0x800C7544   -- void show_warning(void)
local start = START or 3500

L.on_frame(function(n)
  if n ~= start then return end
  local m, v = PCSX.getMemPtr(), 0x0C000000 + math.floor((WARNING % 0x10000000) / 4)
  for i = 0, 3 do m[CALL_SITE % 0x200000 + i] = math.floor(v / 256 ^ i) % 256 end
  PCSX.invalidateCache()
  L.log("WARNING shown at frame " .. n)
end)
