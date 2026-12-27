package game

import "testing"

const step = 1.0 / 60

// play runs the round for some seconds; without a direction the autopilot steers.
func play(r *Round, seconds float64, direction ...float64) {
	for range int(seconds / step) {
		if len(direction) == 2 {
			r.Step(step, direction[0], direction[1])
		} else {
			dx, dy := r.Autopilot()
			r.Step(step, dx, dy)
		}
	}
}

func TestRound(t *testing.T) {
	config := DefaultConfig()
	config.RoundSeconds = 3
	round := NewRound(config)
	play(round, 2)
	if round.Score == 0 {
		t.Error("the autopilot should collect gems")
	}
	play(round, 2)
	if !round.Finished() {
		t.Error("the time should end the round")
	}
	score := round.Score
	play(round, 1)
	if round.Score != score {
		t.Error("a finished round must not change")
	}
	round.Restart()
	if round.Score != 0 || round.TimeLeft != 3 || len(round.Gems) != 5 {
		t.Errorf("restart: score %d, time %v, gems %d", round.Score, round.TimeLeft, len(round.Gems))
	}
}

func TestSameSeedSameRound(t *testing.T) {
	config := DefaultConfig()
	first, second := NewRound(config), NewRound(config)
	play(first, 5)
	play(second, 5)
	if first.Score != second.Score || first.Gems[0] != second.Gems[0] {
		t.Error("the same seed should give the same round")
	}
}

func TestPlayerStaysInside(t *testing.T) {
	round := NewRound(DefaultConfig())
	play(round, 10, 5, 5)
	if round.Player.X != 800-16 || round.Player.Y != 600-16 {
		t.Errorf("player at %v", round.Player)
	}
}
