-- Rules tests. Run from the project folder: luajit tests/test_rules.lua
package.path = "./?.lua;" .. package.path
local rules = require("game.rules")

local STEP = 1 / 60
local failures = 0

local function expect(condition, what)
  if not condition then
    failures = failures + 1
    io.stderr:write("FAIL: " .. what .. "\n")
  end
end

local function play(round, seconds, dx, dy)
  for _ = 1, math.floor(seconds / STEP) do
    if dx then round:step(STEP, dx, dy) else round:step(STEP, rules.autopilot(round)) end
  end
end

local round = rules.newRound({ roundSeconds = 3 })
play(round, 2)
expect(round.score > 0, "autopilot collects gems")
play(round, 2)
expect(round:finished(), "time ends the round")
local score = round.score
play(round, 1)
expect(round.score == score, "a finished round does not change")
round:restart()
expect(round.score == 0 and round.timeLeft == 3 and #round.gems == 5, "restart resets the round")

local first, second = rules.newRound({ seed = 3 }), rules.newRound({ seed = 3 })
play(first, 5)
play(second, 5)
expect(first.score == second.score and first.gems[1].x == second.gems[1].x, "same seed, same round")

local walls = rules.newRound()
play(walls, 10, 5, 5)
expect(walls.x == 800 - 16 and walls.y == 600 - 16, "the player stays inside the arena")

print(("%d failure(s)"):format(failures))
os.exit(failures == 0 and 0 or 1)
