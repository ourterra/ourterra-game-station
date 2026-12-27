-- Gem Run: collect as many gems as you can before the time runs out.
--   love .
--   love . --autoplay --frames=600 --screenshot   (self-test; PNG goes to the save folder)
local rules = require("game.rules")

local STEP = 1 / 60
local round, font, options
local lag, frame = 0, 0

local function parseOptions(arguments)
  local result = { autoplay = false, frames = 0, screenshot = false }
  for _, value in ipairs(arguments) do
    if value == "--autoplay" then result.autoplay = true end
    if value == "--screenshot" then result.screenshot = true end
    local frames = value:match("^%-%-frames=(%d+)$")
    if frames then result.frames = tonumber(frames) end
  end
  return result
end

-- The 800x600 arena is scaled and centred in any window or phone screen.
local function view()
  local width, height = love.graphics.getDimensions()
  local scale = math.min(width / round.config.width, height / round.config.height)
  return scale, (width - round.config.width * scale) / 2, (height - round.config.height * scale) / 2
end

local function toArena(x, y)
  local scale, left, top = view()
  return (x - left) / scale, (y - top) / scale
end

local function readIntent()
  if options.autoplay then return rules.autopilot(round) end
  local down = love.keyboard.isDown
  local dx = (down("d", "right") and 1 or 0) - (down("a", "left") and 1 or 0)
  local dy = (down("s", "down") and 1 or 0) - (down("w", "up") and 1 or 0)
  for _, joystick in ipairs(love.joystick.getJoysticks()) do
    if joystick:isGamepad() then
      local x, y = joystick:getGamepadAxis("leftx"), joystick:getGamepadAxis("lefty")
      if x * x + y * y > 0.04 then dx, dy = dx + x, dy + y end
    end
  end
  if love.mouse.isDown(1) then -- also covers a held finger on phones
    local px, py = toArena(love.mouse.getPosition())
    local ox, oy = px - round.x, py - round.y
    local distance = math.sqrt(ox * ox + oy * oy)
    if distance > 8 then dx, dy = ox / distance, oy / distance end
  end
  return dx, dy
end

local function playAgain()
  if round:finished() then round:restart() end
end

function love.load(arguments)
  options = parseOptions(arguments or {})
  round = rules.newRound()
  font = love.graphics.newFont(20)
end

function love.update(dt)
  if options.frames > 0 then dt = STEP end -- fixed time in self-tests
  lag = math.min(lag + dt, 0.25)
  while lag >= STEP do
    round:step(STEP, readIntent())
    lag = lag - STEP
  end
end

function love.draw()
  local scale, left, top = view()
  love.graphics.push()
  love.graphics.translate(left, top)
  love.graphics.scale(scale)
  local c = round.config
  love.graphics.setColor(0.09, 0.11, 0.16)
  love.graphics.rectangle("fill", 0, 0, c.width, c.height)
  love.graphics.setColor(1, 0.8, 0.25)
  for _, gem in ipairs(round.gems) do
    love.graphics.rectangle("fill", gem.x - c.gemSize / 2, gem.y - c.gemSize / 2, c.gemSize, c.gemSize)
  end
  love.graphics.setColor(0.35, 0.75, 1)
  love.graphics.rectangle("fill", round.x - c.playerSize / 2, round.y - c.playerSize / 2,
    c.playerSize, c.playerSize)
  love.graphics.setColor(1, 1, 1)
  local label = round:finished()
    and ("Time! You got %d gems. Enter, tap or A to play again."):format(round.score)
    or ("Gems %d   Time %d"):format(round.score, math.ceil(round.timeLeft))
  love.graphics.setFont(font)
  love.graphics.printf(label, 0, 12, c.width, "center")
  love.graphics.pop()

  frame = frame + 1
  if options.frames > 0 and frame == options.frames then
    if options.screenshot then
      love.graphics.captureScreenshot("shot.png")
    end
    print(("GEMRUN done: score %d, frames %d"):format(round.score, frame))
  elseif options.frames > 0 and frame > options.frames + 2 then
    love.event.quit(0)
  end
end

function love.keypressed(key)
  if key == "return" or key == "r" then playAgain() end
  if key == "escape" then love.event.quit() end
end

function love.mousepressed()
  playAgain()
end

function love.gamepadpressed(_, button)
  if button == "a" then playAgain() end
end
