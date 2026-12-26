-- Playtest cheat for the stages whose boss boss.lua cannot kill: the stage's first dialogue runs on into its victory
-- lines, so they show in their own scene. Per frame only, so it works in play.py too:
--   python -X utf8 tools/skill.py play.py SESSION a --state S --script tools/debug/alldialogue.lua
-- The dialogue player's struct is at 0x800FA2F8: +0 records, +4 index, +8 first, +0xC count. A record is 20 bytes
-- (speaker name id, string id, ..) in the EXE. The records wanted are copied into free RAM at 0x800FF000.
local STRUCT, BUFFER, SIZE = 0x800FA2F8, 0x800FF000, 20
local PLAN = {   -- first record table of the stage -> {table, records} to play instead
  [0x800E4F28] = { { 0x800E4F28, 6 }, { 0x800E48C4, 4 } },   -- Ice Cave (its victory lines sit after the snow's)
  [0x800E5034] = { { 0x800E5034, 10 } },                     -- Hundredfoot Village
  [0x800E4914] = { { 0x800E4914, 15 } },                     -- Yokai Castle
  [0x800E58C8] = { { 0x800E58C8, 5 } },                      -- Frankenstein
}

L.on_frame(function()
  local m = PCSX.getMemPtr()
  local at = function(a) return a % 0x200000 end
  local function word(a)
    a = at(a)
    return m[a] + 256 * m[a + 1] + 65536 * m[a + 2] + 16777216 * m[a + 3]
  end
  local function put(a, v)
    a = at(a)
    for i = 0, 3 do m[a + i] = math.floor(v / 256 ^ i) % 256 end
  end
  local parts = PLAN[word(STRUCT)]
  if not parts or word(STRUCT + 8) ~= 0 or word(STRUCT + 4) ~= 0 then return end
  local n = 0
  for _, part in ipairs(parts) do
    for i = 0, part[2] * SIZE - 1 do m[at(BUFFER) + n * SIZE + i] = m[at(part[1]) + i] end
    n = n + part[2]
  end
  L.log(string.format("ALLDIALOGUE %08X: %d lines", word(STRUCT), n))
  put(STRUCT, BUFFER)
  put(STRUCT + 12, n)
end)
