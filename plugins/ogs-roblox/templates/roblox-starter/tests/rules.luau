--!strict
-- Run with: lune run tests/rules
local Rules = require("../src/shared/Rules")

local round = Rules.newRound(10)
assert(Rules.collect(round, 1, 1) == 1, "the first gem counts")
assert(Rules.collect(round, 1, 1) == 2, "gems add up")
assert(Rules.collect(round, 2, -5) == 0, "no negative points")
assert(Rules.winner(round) == 1, "the only scorer wins")

Rules.collect(round, 2, 2)
assert(Rules.winner(round) == nil, "a tie has no winner")

assert(not Rules.tick(round, 4), "the round is still running")
assert(Rules.tick(round, 100), "the round ends once")
assert(not Rules.tick(round, 1), "and not a second time")
assert(round.timeLeft == 0, "the clock stops at zero")
assert(Rules.collect(round, 1, 1) == 2, "no points after the end")

local x, z = Rules.spot(0, 1)
assert(x == -Rules.ARENA_HALF and z == Rules.ARENA_HALF, "spots stay on the arena")

assert(Rules.winner(Rules.newRound()) == nil, "an empty round has no winner")
print("rules: all checks passed")
