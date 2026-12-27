-- Game rules only: no love.* here, so plain LuaJIT can test them.
local rules = {}

rules.defaults = {
  width = 800,
  height = 600,
  playerSpeed = 260,
  playerSize = 32,
  gemSize = 18,
  gemCount = 5,
  roundSeconds = 45,
  seed = 7,
}

-- Park-Miller generator: the same seed gives the same round on every system.
local function newRandom(seed)
  local state = seed % 2147483647
  if state <= 0 then state = state + 2147483646 end
  return function()
    state = (state * 48271) % 2147483647
    return (state - 1) / 2147483646
  end
end

local Round = {}
Round.__index = Round

function rules.newRound(config)
  local merged = {}
  for key, value in pairs(rules.defaults) do merged[key] = value end
  for key, value in pairs(config or {}) do merged[key] = value end
  local round = setmetatable({ config = merged, random = newRandom(merged.seed) }, Round)
  round:restart()
  return round
end

function Round:restart()
  self.score = 0
  self.timeLeft = self.config.roundSeconds
  self.x, self.y = self.config.width / 2, self.config.height / 2
  self.gems = {}
  for i = 1, self.config.gemCount do
    self.gems[i] = self:freeSpot()
  end
end

function Round:finished()
  return self.timeLeft <= 0
end

function Round:freeSpot()
  local c = self.config
  local margin = c.gemSize
  local spot
  for _ = 1, 16 do
    spot = {
      x = margin + self.random() * (c.width - 2 * margin),
      y = margin + self.random() * (c.height - 2 * margin),
    }
    local dx, dy = spot.x - self.x, spot.y - self.y
    if dx * dx + dy * dy > (c.playerSize * 4) ^ 2 then break end
  end
  return spot
end

-- Advance by dt seconds toward (dx, dy), a direction of length 0..1.
function Round:step(dt, dx, dy)
  if self:finished() then return end
  dx, dy = dx or 0, dy or 0
  local length = math.sqrt(dx * dx + dy * dy)
  if length > 1 then dx, dy = dx / length, dy / length end
  local c = self.config
  local half = c.playerSize / 2
  self.x = math.min(math.max(self.x + dx * c.playerSpeed * dt, half), c.width - half)
  self.y = math.min(math.max(self.y + dy * c.playerSpeed * dt, half), c.height - half)
  local reach = (c.playerSize + c.gemSize) / 2
  for i, gem in ipairs(self.gems) do
    if math.abs(gem.x - self.x) < reach and math.abs(gem.y - self.y) < reach then
      self.score = self.score + 1
      self.gems[i] = self:freeSpot()
    end
  end
  self.timeLeft = math.max(0, self.timeLeft - dt)
end

-- Direction toward the nearest gem. Used by the self-play run and the tests.
function rules.autopilot(round)
  local bestX, bestY, best = 0, 0, math.huge
  for _, gem in ipairs(round.gems) do
    local dx, dy = gem.x - round.x, gem.y - round.y
    local d = dx * dx + dy * dy
    if d < best then bestX, bestY, best = dx, dy, d end
  end
  local length = math.sqrt(bestX * bestX + bestY * bestY)
  if length == 0 then return 0, 0 end
  return bestX / length, bestY / length
end

return rules
