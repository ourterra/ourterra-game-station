//go:build !js

package main

import "gemrun/game"

// Only the browser build shows the game state to tests.
func publish(*game.Round) {}
