-- Debug warp: cold boot -> title -> New Game, then redirect the game's own screen change to any screen state.
--   python -X utf8 tools/skill.py emu.py <cue> --out work/qa/warp --script tools/debug/warp.lua --var "SCENE='hub'"
--       --debugger --frames 4600 --shot-every 300
-- Options: STATE=N warps to a raw state number; BYTES="addr=val addr=val" (hex) pokes applied at the warp;
-- THEN="circle 4 - 60" presses after it; LATE={frame, "addr=val"} pokes at that frame. A scene in scene_list.lua may
-- carry the same fields. RE notes: docs/re/debug.md. scene_states.py passes SCENE_FLAG/SCENE_VAL.
local SET_STATE = 0x8002CBE0   -- void set_state(u16 a0): the only writer of the screen state besides "clear to 0"
local NEW_GAME = 32            -- the state New Game asks for (prologue)
local SCENES = dofile(ROOT .. "tools/debug/scene_list.lua")

local function peek(a) return PCSX.getMemPtr()[a % 0x200000] end
local function poke(a, v) PCSX.getMemPtr()[a % 0x200000] = v end

local target = STATE
if not target and SCENE and SCENE ~= "" then
  local s = SCENES[SCENE]
  if not s then error("warp.lua: no scene " .. tostring(SCENE)) end
  target, BYTES, THEN, LATE = s.state, BYTES or s.bytes, THEN or s.keys, LATE or s.late
end
local function pokes(list)   -- "addr=val addr=val", hex
  for a, v in string.gmatch(list or "", "(%x+)=(%x+)") do poke(tonumber(a, 16), tonumber(v, 16)) end
end

-- Cold boot to New Game (same presses as tools/routes/boot.txt, stopping at the title menu choice).
for _, step in ipairs({ { "-", 1900 }, { "start", 4 }, { "-", 100 }, { "start", 4 }, { "-", 100 }, { "start", 4 },
    { "-", 100 }, { "start", 4 }, { "-", 100 }, { "start", 4 }, { "-", 400 }, { "start", 4 }, { "-", 400 },
    { "circle", 4 }, { "-", 300 }, { "circle", 4 }, { "-", 300 }, { "circle", 4 } }) do
  if target then L.press(step[1], step[2]) end
end

local warped = target == nil
L.on_exec(SET_STATE, function()
  local r = PCSX.getRegisters()
  local a0 = tonumber(r.GPR.n.a0) % 0x10000
  L.log(string.format("frame %d set_state %d", L.frame, a0))
  if not warped and a0 == NEW_GAME then
    r.GPR.n.a0 = target
    pokes(BYTES)
    for button, frames in string.gmatch(THEN or "","(%S+) (%d+)") do L.press(button, tonumber(frames)) end
    warped = true
    L.log(string.format("WARP %s -> state %d frame %d", tostring(SCENE), target, L.frame))
  end
end)

local last
L.on_frame(function(n)
  if LATE and warped and n == LATE[1] then pokes(LATE[2]) end   -- a second jump, once the first area is loaded
  if SCENE_FLAG and n % 500 == 0 then L.log(string.format("flag %02X frame %d", peek(SCENE_FLAG), n)) end
  if SCENE_FLAG then
    local ok = warped and peek(SCENE_FLAG) == SCENE_VAL
    if ok ~= last then
      L.log((ok and "SCENE_OK " or "SCENE_FAIL ") .. (SCENE or "-") .. " frame " .. n)
      last = ok
    end
  end
end)
