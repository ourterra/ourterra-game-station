class_name RoundRules
extends RefCounted
## The rules of one round. No nodes and no input, so tests can run them directly.

const ROUND_SECONDS: float = 60.0
const MAX_HEARTS: int = 3
const POINTS: int = 10
## Another firefly within this time raises the combo, which multiplies the points.
const COMBO_SECONDS: float = 3.0
const MAX_COMBO: int = 5

var score: int = 0
var collected: int = 0
var combo: int = 0
var hearts: int = MAX_HEARTS
var time_left: float = ROUND_SECONDS
var combo_left: float = 0.0


func tick(delta: float) -> void:
	if is_over():
		return
	time_left = maxf(time_left - delta, 0.0)
	combo_left = maxf(combo_left - delta, 0.0)
	if combo_left == 0.0:
		combo = 0


## Returns the points for this firefly.
func collect() -> int:
	if is_over():
		return 0
	combo = mini(combo + 1, MAX_COMBO)
	combo_left = COMBO_SECONDS
	collected += 1
	var points: int = POINTS * combo
	score += points
	return points


func hurt() -> void:
	if is_over():
		return
	hearts -= 1
	combo = 0
	combo_left = 0.0


func is_over() -> bool:
	return hearts <= 0 or time_left <= 0.0
