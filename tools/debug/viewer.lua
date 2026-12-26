-- String viewer: page every string of the loaded text section through the game's own dialogue box (slot 0).
-- Append after warp.lua on a scene whose dialogue box is up at START and stays up while paging:
--   emu.py <cue> --script tools/debug/warp.lua --script tools/debug/viewer.lua --var "SCENE='electric'" --debugger
--        --frames 9000 --var START=3850 [--var FIRST=0]
-- Logs "VIEW <id> frame <n>" and shoots v<id>.png for every string, then stops. docs/re/debug.md.
-- How: a stub in free RAM calls show(slot 0, id) (clear, then draw) and then the function the main loop wanted; the
-- main loop's jal is pointed at it while paging.
local SHOW = 0x800B6230      -- void show(u16 slot, u16 id): the dialogue box's own clear + draw
local CALL_SITE = 0x8002C08C -- main loop: jal FRAME_FN, once per iteration
local FRAME_FN = 0x800240B8
local STUB = 0x800FFFE0      -- inside the zero run at 0x800FFFDE (docs/re/archive.md)
local FLAG = 0x80100060      -- same run, past the stub
local MAKE_BOX = 0x800B6174  -- creates the dialogue and name sprites
local PLACE_BOX = 0x800B629C -- (slot, x << 16, y << 16)
local TEXT = 0x801AB000      -- text section: u32 offsets, first / 4 = string count
local STEP = 12              -- frames per string
local start = START or 4000
local id = FIRST or 0

local function at(a) return a % 0x200000 end
local function w32(a, v)
  local m = PCSX.getMemPtr()
  for i = 0, 3 do m[at(a) + i] = math.floor(v / 256 ^ i) % 256 end
end
local function u32(a)
  local m, o = PCSX.getMemPtr(), at(a)
  return m[o] + m[o + 1] * 256 + m[o + 2] * 65536 + m[o + 3] * 16777216
end
local function jal(a) return 0x0C000000 + math.floor((a % 0x10000000) / 4) end

local function show(n)
  local code = {
    0x27BDFFE8,            -- addiu sp, sp, -24
    0xAFBF0010,            -- sw ra, 16(sp)
    0x3C088010,            -- lui t0, 0x8010
    0x8D090060,            -- lw t1, 0x60(t0)     the "box made" flag (FLAG)
    0,
    0x15200005,            -- bnez t1, +5 (to "place")
    0,
    0x24090001,            -- li t1, 1
    0xAD090060,            -- sw t1, 0x60(t0)
    jal(MAKE_BOX),         -- a stage whose intro has no dialogue has no text sprites: make them
    0,
    0x24040000,            -- place: li a0, 0 (every time: a cutscene running behind the viewer moves the box)
    0x3C050028,            -- lui a1, 0x28
    jal(PLACE_BOX),
    0x3C0600C0,            -- lui a2, 0xc0 (delay slot): the place every stage gives the dialogue box
    0x24040000,            -- show: li a0, 0 (slot)
    jal(SHOW),
    0x24050000 + n,        -- li a1, n (delay slot)
    jal(FRAME_FN),
    0,
    0x8FBF0010,            -- lw ra, 16(sp)
    0,
    0x03E00008,            -- jr ra
    0x27BD0018,            -- addiu sp, sp, 24
  }
  for i, v in ipairs(code) do w32(STUB + 4 * (i - 1), v) end
  w32(CALL_SITE, jal(STUB))
  PCSX.invalidateCache()   -- the CPU's instruction cache still holds the old call and stub
end

L.on_frame(function(n)
  if n < start then return end
  local phase = (n - start) % STEP
  if n == start then w32(FLAG, 0) end
  if n == start then L.log(string.format("SECTION %d strings", math.floor(u32(TEXT) / 4))) end
  if phase == 0 then
    if id >= math.floor(u32(TEXT) / 4) then
      w32(CALL_SITE, jal(FRAME_FN))
      L.stop()
    else
      show(id)
    end
  elseif phase == STEP - 2 then
    L.shot(string.format("v%03d.png", id))
    L.log(string.format("VIEW %d frame %d", id, n))
    id = id + 1
  end
end)
