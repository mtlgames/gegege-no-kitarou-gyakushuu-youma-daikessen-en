-- Log every call of the text drawer (id, slot, caller). Needs emu.py --debugger.
local function reg(n) return tonumber(PCSX.getRegisters().GPR.n[n]) % 0x100000000 end
L.on_exec(0x80033758, function()
  L.log(string.format("frame %d draw id %d slot %d ra %08X", L.frame, reg("a0") % 0x10000, reg("a1") % 0x10000, reg("ra")))
end)
