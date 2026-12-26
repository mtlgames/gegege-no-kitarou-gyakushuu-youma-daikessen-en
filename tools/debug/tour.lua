-- Shots for tools/tour.py. Append after warp.lua (and textlog.lua for CUT).
--   --var CUT=36     shoot c<n>_<id>.png that many frames after each string the game draws into slot 0 (dialogue, titles)
--   --var "FORCE={from=4500, group=6, frames={41,42}}"
--        from that frame on, make every sprite object of the group that shows one of `frames` show each of them in turn,
--        30 game frames each: x<frame>.png. The picture, palette and place are the game's own records. bar=1: the
--        status bar's sprites (section type 0xD) instead of the scene's. at={x,y}: and put them there (stage px).
local HOLD = 30
-- sprite objects: u16 section type at 0x02, u8 frame at 0x0B, u16 group at 0x44 (docs/re/debug.md)
local OBJECTS, SIZE, COUNT = 0x0E9884, 0xB4, 320
local pending = {}
local swap = {}
for _, f in ipairs(FORCE and FORCE.frames or {}) do swap[f] = true end

if CUT then
  local count = 0
  L.on_exec(0x80033758, function()
    local r = PCSX.getRegisters().GPR.n
    local id, slot = tonumber(r.a0) % 0x10000, tonumber(r.a1) % 0x10000
    if slot ~= 0 then return end
    count = count + 1
    pending[#pending + 1] = { L.frame + CUT, string.format("c%03d_%02d.png", count, id) }
  end)
end

L.on_frame(function(n)
  for i = #pending, 1, -1 do
    if n >= pending[i][1] then L.shot(pending[i][2]); table.remove(pending, i) end
  end
  if FORCE and n >= FORCE.from then
    local k = math.floor((n - FORCE.from) / HOLD) + 1
    local want = FORCE.frames[k]
    if not want then return end
    local m, seen = PCSX.getMemPtr(), 0
    for i = 0, COUNT - 1 do
      local o = OBJECTS + i * SIZE
      local frame = m[o + 0x0B]
      if m[o] ~= 0 and swap[frame] and m[o + 0x44] == FORCE.group and m[o + 0x45] == 0
          and (m[o + 2] == 13) == (FORCE.bar == 1) then
        m[o + 0x0B] = want
        for k, v in ipairs(FORCE.at or {}) do
          m[o + 0x1E + k * 4], m[o + 0x1F + k * 4] = v % 256, math.floor(v / 256)
        end
        seen = seen + 1
      end
    end
    if (n - FORCE.from) % HOLD == HOLD - 3 then
      L.log(string.format("FORCE frame %d on %d objects", want, seen))
      L.shot(string.format("x%02d.png", want))
    end
  end
end)
