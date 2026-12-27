-- Game rules only: no Defold API here, so plain LuaJIT can test them.
local rules = {}

rules.defaults = {
  width = 800,
  height = 600,
  player_speed = 260,
  player_size = 32,
  gem_size = 18,
  gem_count = 5,
  round_seconds = 45,
  seed = 7,
}

-- Park-Miller generator: the same seed gives the same round on every system.
local function new_random(seed)
  local state = seed % 2147483647
  if state <= 0 then state = state + 2147483646 end
  return function()
    state = (state * 48271) % 2147483647
    return (state - 1) / 2147483646
  end
end

local Round = {}
Round.__index = Round

function rules.new_round(config)
  local merged = {}
  for key, value in pairs(rules.defaults) do merged[key] = value end
  for key, value in pairs(config or {}) do merged[key] = value end
  local round = setmetatable({ config = merged, random = new_random(merged.seed) }, Round)
  round:restart()
  return round
end

function Round:restart()
  self.score = 0
  self.time_left = self.config.round_seconds
  self.x, self.y = self.config.width / 2, self.config.height / 2
  self.gems = {}
  for i = 1, self.config.gem_count do
    self.gems[i] = self:free_spot()
  end
end

function Round:finished()
  return self.time_left <= 0
end

function Round:free_spot()
  local c = self.config
  local margin = c.gem_size
  local spot
  for _ = 1, 16 do
    spot = {
      x = margin + self.random() * (c.width - 2 * margin),
      y = margin + self.random() * (c.height - 2 * margin),
    }
    local dx, dy = spot.x - self.x, spot.y - self.y
    if dx * dx + dy * dy > (c.player_size * 4) ^ 2 then break end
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
  local half = c.player_size / 2
  self.x = math.min(math.max(self.x + dx * c.player_speed * dt, half), c.width - half)
  self.y = math.min(math.max(self.y + dy * c.player_speed * dt, half), c.height - half)
  local reach = (c.player_size + c.gem_size) / 2
  for i, gem in ipairs(self.gems) do
    if math.abs(gem.x - self.x) < reach and math.abs(gem.y - self.y) < reach then
      self.score = self.score + 1
      self.gems[i] = self:free_spot()
    end
  end
  self.time_left = math.max(0, self.time_left - dt)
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
