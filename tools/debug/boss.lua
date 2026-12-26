-- Boss fights (docs/re/debug.md). Append after warp.lua.
--   --var KILL=5600       from this frame on, the boss on screen takes a deadly hit
--   --var GOD=3300        from this frame on, refill Kitaro's life every frame
--   --var NAMES=4200     from this frame on, show the 16 names of the boss bar in turn, 40 frames each: n<index>.png
-- Logs "BOSS <index> hp <n>" when the boss changes and at every 20th of its hit points.
local INDEX = 0x800E9425    -- u8: which boss; 0 = none (bar and name hidden). The name's frame = table 0x800201A4[index]
local HP = 0x800E94DC       -- s32: the bar's copy of the boss object's hit points; the maximum is at 0x800E9420
local OBJECTS, OBJECT_SIZE, OBJECT_COUNT = 0x800E9884, 0xB4, 320
local OBJECT_HP, OBJECT_HIT = 0x1C, 0x58   -- s16 hit points; u16 1 = was hit this frame
local BOSSES = { 16, 18, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 32, 33, 34, 35 }
local HOLD = 40
local LIFE = 0x800E93F0     -- s16: Kitaro's life

local function at(a) return a % 0x200000 end
local last, lastlife
local full = 0
L.on_frame(function(n)
  local m = PCSX.getMemPtr()
  local hp = m[at(HP)] + 256 * m[at(HP) + 1]
  if KILL and n >= KILL and m[at(INDEX)] ~= 0 and hp > 0 and hp < 0x8000 then
    for i = 0, OBJECT_COUNT - 1 do
      local o = at(OBJECTS) + i * OBJECT_SIZE
      if m[o] ~= 0 and m[o + OBJECT_HP] + 256 * m[o + OBJECT_HP + 1] == hp then
        m[o + OBJECT_HP], m[o + OBJECT_HP + 1] = 0, 0
        m[o + OBJECT_HIT], m[o + OBJECT_HIT + 1] = 1, 0
        L.log(string.format("KILL object %08X hp %d frame %d", OBJECTS + i * OBJECT_SIZE, hp, n))
      end
    end
  end
  local life = m[at(LIFE)] + 256 * m[at(LIFE) + 1]
  if life ~= lastlife then L.log(string.format("LIFE %d frame %d", life, n)) end
  lastlife = life
  if GOD and n >= GOD and life < 0x8000 then
    full = math.max(full, life)
    if life > 0 then m[at(LIFE)], m[at(LIFE) + 1] = full % 256, math.floor(full / 256) end
  end
  if NAMES and n >= NAMES then
    local index = BOSSES[math.floor((n - NAMES) / HOLD) + 1]
    if index then
      m[at(INDEX)] = index
      if (n - NAMES) % HOLD == HOLD - 5 then L.shot(string.format("n%02d.png", index)) end
    end
  end
  local now = string.format("BOSS %d hp %d", m[at(INDEX)], hp - hp % 20)
  if now ~= last then L.log(now .. " frame " .. n) end
  last = now
end)
