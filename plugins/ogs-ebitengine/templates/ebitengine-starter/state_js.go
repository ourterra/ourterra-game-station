//go:build js

package main

import (
	"syscall/js"

	"gemrun/game"
)

var shown *game.Round

// The browser playtest reads window.__game.state().
func init() {
	hook := js.Global().Get("Object").New()
	hook.Set("state", js.FuncOf(func(js.Value, []js.Value) any {
		if shown == nil {
			return nil
		}
		return map[string]any{"score": shown.Score, "x": int(shown.Player.X), "y": int(shown.Player.Y)}
	}))
	js.Global().Set("__game", hook)
}

func publish(round *game.Round) { shown = round }
