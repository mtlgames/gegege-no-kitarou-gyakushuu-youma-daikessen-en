-- Show any string of any text section in the game's own box, alone on black. Append after warp.lua on scene hub_letter,
-- whose dialogue box waits for a button. Needs --debugger (warp.lua). Driven by tools/tour.py:
--   --var PLAN='[[work/.../plan.lua]]' --var START=4700
-- plan.lua returns { sections = { [entry] = "hex" }, items = { { "shot.png", entry, id, slot, x, y }, .. } }.
-- The section is copied to where the game loads text, then the box's own functions place and draw the string.
local plan = dofile(ROOT .. PLAN)
local SHOW, PLACE = 0x800B6230, 0x800B629C   -- (slot, id) clear and draw; (slot, x << 16, y << 16)
local CALL_SITE, FRAME_FN = 0x8002C08C, 0x800240B8   -- main loop: jal FRAME_FN, once per iteration (viewer.lua)
local STUB = 0x800FFFE0                      -- free RAM (docs/re/archive.md)
local TEXT = 0x801AB000
local STEP, AWAY = 12, 0x1E0                 -- frames per string; a y below the screen
local k, loaded = 0, nil

local function at(a) return a % 0x200000 end
local function w32(a, v)
  local m = PCSX.getMemPtr()
  for i = 0, 3 do m[at(a) + i] = math.floor(v / 256 ^ i) % 256 end
end
local function jal(a) return 0x0C000000 + math.floor((a % 0x10000000) / 4) end

local function load(entry)
  local m, hex = PCSX.getMemPtr(), plan.sections[entry]
  for i = 1, #hex, 2 do m[at(TEXT) + (i - 1) / 2] = tonumber(hex:sub(i, i + 1), 16) end
end

local function show(slot, id, x, y)
  local code = { 0x27BDFFE8, 0xAFBF0010 }    -- addiu sp, sp, -24; sw ra, 16(sp)
  local function call(fn, a0, a1, a2)        -- a1 and a2 are lui immediates for PLACE, a1 a plain number for SHOW
    code[#code + 1] = 0x24040000 + a0
    code[#code + 1] = a2 and 0x3C050000 + a1 or 0x24050000 + a1
    code[#code + 1] = jal(fn)
    code[#code + 1] = a2 and 0x3C060000 + a2 or 0
  end
  call(PLACE, slot, x, y)
  call(PLACE, 1 - slot, 0, AWAY)
  call(SHOW, slot, id)
  for _, v in ipairs({ jal(FRAME_FN), 0, 0x8FBF0010, 0, 0x03E00008, 0x27BD0018 }) do code[#code + 1] = v end
  for i, v in ipairs(code) do w32(STUB + 4 * (i - 1), v) end
  w32(CALL_SITE, jal(STUB))
  PCSX.invalidateCache()
end

-- The letter shows both slots with sprites of its own, which PLACE does not know: find them by where they are.
local own = {}
local function find_own()
  local m = PCSX.getMemPtr()
  for i = 0, 319 do
    local o = 0x0E9884 + i * 0xB4
    if m[o] ~= 0 and m[o + 0x26] == 180 and m[o + 0x27] == 0 and m[o + 0x23] == 0 then
      if m[o + 0x22] == 86 then own[0] = o elseif m[o + 0x22] == 10 then own[1] = o end
    end
  end
  L.log(string.format("BOXVIEW sprites %X %X", own[0] or 0, own[1] or 0))
end

L.on_frame(function(n)
  if n < START then return end
  if n == START then find_own() end
  local now = plan.items[k]
  if now then
    for slot, o in pairs(own) do
      w32(0x80000000 + o + 0x20, (slot == now[4] and now[5] or 0) * 0x10000)
      w32(0x80000000 + o + 0x24, (slot == now[4] and now[6] or AWAY) * 0x10000)
    end
  end
  local phase = (n - START) % STEP
  if phase == 0 then
    k = k + 1
    local item = plan.items[k]
    if not item then L.log("BOXVIEW done " .. (k - 1)); L.stop(); return end
    if loaded ~= item[2] then load(item[2]); loaded = item[2] end
    show(item[4], item[3], item[5], item[6])
  elseif phase == STEP - 2 and plan.items[k] then
    L.shot(plan.items[k][1])
  end
end)
