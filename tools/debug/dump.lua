-- Dump main RAM and VRAM at frame DUMP_AT (default 30): ram.bin, and vram.vram.bin from the driver. For tools/debug/prims.py.
L.on_frame(function(n)
  if n == (DUMP_AT or 30) then
    L.dump_ram("ram.bin")
    L.dump_ppu("vram")
    L.shot("dump.png")
  elseif n == (DUMP_AT or 30) + 4 then
    L.stop()
  end
end)
