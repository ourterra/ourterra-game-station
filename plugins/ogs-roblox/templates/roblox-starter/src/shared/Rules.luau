--!strict
-- Game rules without Roblox APIs, so they run in tests: lune run tests/rules

export type Round = {
	timeLeft: number,
	scores: { [number]: number },
}

local Rules = {}

Rules.ROUND_SECONDS = 90
Rules.BREAK_SECONDS = 5
Rules.GEMS = 20
Rules.ARENA_HALF = 56

function Rules.newRound(seconds: number?): Round
	return { timeLeft = seconds or Rules.ROUND_SECONDS, scores = {} }
end

-- Adds points for a player while the round runs and returns the player's score.
function Rules.collect(round: Round, userId: number, points: number): number
	local score = round.scores[userId] or 0
	if round.timeLeft > 0 and points > 0 then
		score += points
		round.scores[userId] = score
	end
	return score
end

-- Advances the clock. True only on the step in which the round ends.
function Rules.tick(round: Round, dt: number): boolean
	if round.timeLeft <= 0 then
		return false
	end
	round.timeLeft = math.max(0, round.timeLeft - dt)
	return round.timeLeft == 0
end

-- The player with the most points, or nil for a tie or a round without points.
function Rules.winner(round: Round): number?
	local best: number? = nil
	local bestScore = 0
	local tied = false
	for userId, score in round.scores do
		if score > bestScore then
			best, bestScore, tied = userId, score, false
		elseif score == bestScore and score > 0 then
			tied = true
		end
	end
	return if tied then nil else best
end

-- A point on the arena floor from two random numbers between 0 and 1.
function Rules.spot(a: number, b: number): (number, number)
	return (a * 2 - 1) * Rules.ARENA_HALF, (b * 2 - 1) * Rules.ARENA_HALF
end

return Rules
