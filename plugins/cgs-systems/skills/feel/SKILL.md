---
name: feel
description: "Game feel: camera follow, screen shake, hit pause, easing, forgiving controls."
argument-hint: "[action that feels flat]"
---

# Game feel

Arguments: $ARGUMENTS

Feel is feedback within one or two frames of the press. Add one thing at a time and compare.

| Lever | Starting values |
|---|---|
| Camera follow | frame-rate independent: `lerp(a, b, 1 - exp(-8 * delta))`, small dead zone, look ahead in the walk direction |
| Screen shake | shake = trauma squared, trauma decays about 1 per second, noise instead of random |
| Hit pause | 40-100 ms on a heavy hit |
| Squash and stretch | 10-20 %, back within 150 ms |
| Easing | ease-out for response, never linear for UI |
| Forgiveness | coyote time and jump buffer (`cgs-systems:input`) |

Offer a screen shake and flash setting; keep effects readable.

Camera shake in Godot 4 (put it on a `Camera2D`):

```gdscript
extends Camera2D

@export var max_offset := Vector2(24, 18)
@export var decay := 1.2

var trauma := 0.0
var time := 0.0
var noise := FastNoiseLite.new()


func add_trauma(amount: float) -> void:
	trauma = minf(trauma + amount, 1.0)


func _ready() -> void:
	noise.frequency = 0.9


func _process(delta: float) -> void:
	time += delta * 20.0
	trauma = maxf(trauma - decay * delta, 0.0)
	var shake := trauma * trauma
	offset = max_offset * shake * Vector2(noise.get_noise_2d(time, 0.0), noise.get_noise_2d(0.0, time))
```
