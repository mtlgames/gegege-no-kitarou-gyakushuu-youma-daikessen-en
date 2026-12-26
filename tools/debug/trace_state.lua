-- Log every screen-state change and archive load (docs/re/debug.md). Needs emu.py --debugger.
local function reg(n) return tonumber(PCSX.getRegisters().GPR.n[n]) % 0x10000 end
L.on_exec(0x8002CBE0, function() L.log(string.format("frame %d state %d", L.frame, reg("a0"))) end)
L.on_exec(0x8003217C, function() L.log(string.format("frame %d load entry %d", L.frame, reg("a1"))) end)
L.on_exec(0x800320C4, function() L.log(string.format("frame %d load2 entry %d", L.frame, reg("a1"))) end)
