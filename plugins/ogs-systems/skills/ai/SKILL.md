---
name: ai
description: "Game AI: state machines, behaviour trees, utility scoring, perception, debugging."
argument-hint: "[enemy or NPC]"
---

# Game AI

Arguments: $ARGUMENTS

Good game AI is readable, not clever: the player must see why the enemy did something.
Write the behaviour as a short list of rules first, then choose:

| Need | Use |
|---|---|
| Up to about five modes with clear switches | state machine (`ogs-systems:patterns`) |
| Many tasks with priorities and interrupts | behaviour tree |
| Several options that compete (needs, tactics) | utility scoring |
| Plans of several steps with changing goals | GOAP, only when the others fail |

| Engine | Tools |
|---|---|
| Godot 4 | no built-in behaviour tree; LimboAI (MIT, trees and hierarchical state machines, 1.9 needs Godot 4.8) |
| Unity 6 | Behavior package (`com.unity.behavior`, supported, little new development) |
| Unreal 5 | Behavior Tree with Blackboard, StateTree, EQS, AI Perception |
| Web | own code; `yuka` offers steering but has had no release for years |

Rules that keep it fair and fast:

- Perception is explicit: sight cone, range, a ray for walls, hearing as events. No reading
  the player's state through walls.
- Give reaction time (0.2-0.5 s) and tell the player: a sound or pose before an attack.
- Spread the work: each agent thinks 5-10 times a second, not every frame, staggered.
- Debug view from day one: current state, target, last seen position, chosen path.

Utility scoring in GDScript:

```gdscript
extends Node

## Each option: {"name": StringName, "score": Callable returning 0..1}.
var options: Array[Dictionary] = []
var current: StringName = &""


func choose() -> StringName:
	var best := current
	var best_score := 0.0
	for option in options:
		var score: float = option["score"].call()
		# Small bonus for the running option, so the agent does not flicker.
		if option["name"] == current:
			score += 0.1
		if score > best_score:
			best = option["name"]
			best_score = score
	current = best
	return current
```

Test each rule in a small arena scene, then watch ten minutes of unscripted play.
