-- Scene name -> screen state (docs/re/debug.md). state: what the game's set_state gets instead of New Game's 32.
-- keys: presses after the warp; late: {frame, "addr=val"} pokes once the first area is up. Each scene's proof flag
-- and run length are in scenes.tsv (entry number of the text/stage loaded last, at 0x800E9434).
local hub_menu = "- 700 cross 4 - 200 "            -- the hub opens on the post list; cross backs out to its menu
local title = "- 500 start 4 - 200 "               -- title screen -> title menu
return {
  -- front end
  title          = { state = 5 },
  title_menu     = { state = 5, keys = title },
  title_options  = { state = 5, keys = title .. "down 4 - 30 down 4 - 30 circle 4 - 100" },
  -- hub (Kitarou's house): post, map, save screen
  hub            = { state = 28 },
  hub_letter     = { state = 28, keys = "- 700 circle 4 - 200" },
  hub_map        = { state = 28, keys = hub_menu .. "down 4 - 30 circle 4 - 100" },
  hub_save       = { state = 28, keys = hub_menu .. "down 4 - 30 down 4 - 30 circle 4 - 200 circle 4 - 100" },
  -- encyclopedia: the list of friends and one body page
  ency_list      = { state = 33 },
  ency_page      = { state = 33, keys = "- 500 circle 4 - 200 circle 4 - 200" },
  -- story
  prologue       = { state = 32 },
  graveyard      = { state = 7 },
  forest         = { state = 8 },
  kaminari       = { state = 9 },
  haunted_house  = { state = 10 },
  gashadokuro    = { state = 11 },
  snow_mountain  = { state = 12 },
  ice_cave       = { state = 13 },
  graveyard_2    = { state = 14 },
  wanyudo_lake   = { state = 15 },
  lake_boat      = { state = 15, late = { 4000, "800E95C0=2 800F7A98=5 800E94AC=1D" } },  -- second area of the lake
  underground    = { state = 16 },
  village        = { state = 17 },
  forest_2       = { state = 18 },
  youkai_castle  = { state = 19 },
  castle_roof    = { state = 19, late = { 5400, "800F7A98=5 800E94AC=1F" } },            -- second area of the castle
  castle_hall    = { state = 20 },
  frankenstein   = { state = 21 },
  castle_wall    = { state = 22 },
  rafflesia      = { state = 23 },
  mummies        = { state = 24 },
  dracula        = { state = 25 },
  backbeard_path = { state = 26 },
  backbeard      = { state = 27 },
  pause          = { state = 7, keys = "- 1000 start 4 - 100" },
  -- ending
  ending_house   = { state = 34 },
  credits        = { state = 6 },
  credits_end    = { state = 6 },
}
