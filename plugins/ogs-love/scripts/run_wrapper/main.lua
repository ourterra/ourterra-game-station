-- check_project.py copies the project, renames its main.lua to ogs_game_main.lua and puts
-- this file in its place: run for a fixed number of frames and report the first error.
local limit = tonumber(os.getenv("OGS_FRAMES") or "") or 180

local function fail(message)
  print("OGS_ERROR:" .. tostring(message))
  print(debug.traceback())
  io.stdout:flush()
  os.exit(1)
end

love.errorhandler = fail
require("ogs_game_main")
love.errorhandler = fail -- the project may have set its own

local frames = 0
local update = love.update
love.update = function(dt)
  if update then update(dt) end
  frames = frames + 1
  if frames >= limit then
    print("OGS_RAN:" .. frames)
    love.event.quit(0)
  end
end
