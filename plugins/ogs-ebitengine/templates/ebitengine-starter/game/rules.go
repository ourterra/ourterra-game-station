// Package game holds the rules. It does not import Ebitengine, so `go test ./game` runs anywhere.
package game

import "math"

// Config sets the arena and the round.
type Config struct {
	Width, Height       float64
	PlayerSpeed         float64
	PlayerSize, GemSize float64
	GemCount            int
	RoundSeconds        float64
	Seed                int64
}

// DefaultConfig is the round the starter plays.
func DefaultConfig() Config {
	return Config{
		Width: 800, Height: 600,
		PlayerSpeed: 260, PlayerSize: 32, GemSize: 18,
		GemCount: 5, RoundSeconds: 45, Seed: 7,
	}
}

// Point is a position in arena units.
type Point struct{ X, Y float64 }

// Round is one game.
type Round struct {
	Config   Config
	Score    int
	TimeLeft float64
	Player   Point
	Gems     []Point
	state    int64
}

// NewRound starts a round. The same seed gives the same round on every system.
func NewRound(config Config) *Round {
	state := config.Seed % 2147483647
	if state <= 0 {
		state += 2147483646
	}
	round := &Round{Config: config, state: state}
	round.Restart()
	return round
}

// random is the Park-Miller generator; it returns a number from 0 to 1.
func (r *Round) random() float64 {
	r.state = r.state * 48271 % 2147483647
	return float64(r.state-1) / 2147483646
}

// Restart resets score, time, player and gems.
func (r *Round) Restart() {
	r.Score = 0
	r.TimeLeft = r.Config.RoundSeconds
	r.Player = Point{r.Config.Width / 2, r.Config.Height / 2}
	r.Gems = r.Gems[:0]
	for range r.Config.GemCount {
		r.Gems = append(r.Gems, r.freeSpot())
	}
}

// Finished reports whether the time is over.
func (r *Round) Finished() bool { return r.TimeLeft <= 0 }

func (r *Round) freeSpot() Point {
	c := r.Config
	var spot Point
	for range 16 {
		spot = Point{
			c.GemSize + r.random()*(c.Width-2*c.GemSize),
			c.GemSize + r.random()*(c.Height-2*c.GemSize),
		}
		if math.Hypot(spot.X-r.Player.X, spot.Y-r.Player.Y) > c.PlayerSize*4 {
			break
		}
	}
	return spot
}

// Step advances by dt seconds toward (dx, dy), a direction of length 0..1.
func (r *Round) Step(dt, dx, dy float64) {
	if r.Finished() {
		return
	}
	if length := math.Hypot(dx, dy); length > 1 {
		dx, dy = dx/length, dy/length
	}
	c := r.Config
	half := c.PlayerSize / 2
	r.Player.X = math.Min(math.Max(r.Player.X+dx*c.PlayerSpeed*dt, half), c.Width-half)
	r.Player.Y = math.Min(math.Max(r.Player.Y+dy*c.PlayerSpeed*dt, half), c.Height-half)
	reach := (c.PlayerSize + c.GemSize) / 2
	for i, gem := range r.Gems {
		if math.Abs(gem.X-r.Player.X) < reach && math.Abs(gem.Y-r.Player.Y) < reach {
			r.Score++
			r.Gems[i] = r.freeSpot()
		}
	}
	r.TimeLeft = math.Max(0, r.TimeLeft-dt)
}

// Autopilot points toward the nearest gem. The self-test run and the tests use it.
func (r *Round) Autopilot() (float64, float64) {
	bestX, bestY, best := 0.0, 0.0, math.Inf(1)
	for _, gem := range r.Gems {
		dx, dy := gem.X-r.Player.X, gem.Y-r.Player.Y
		if d := dx*dx + dy*dy; d < best {
			bestX, bestY, best = dx, dy, d
		}
	}
	length := math.Hypot(bestX, bestY)
	if length == 0 {
		return 0, 0
	}
	return bestX / length, bestY / length
}
