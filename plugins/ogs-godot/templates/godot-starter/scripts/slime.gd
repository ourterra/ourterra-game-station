class_name Slime
extends CharacterBody3D
## Hops around its spot and after the player when they come close. Jumping on it squashes it.

signal stomped(slime: Slime)
signal touched_player(slime: Slime)

enum State { ROAM, CHASE, FLAT }

@export var sight: float = 5.5
@export var roam_radius: float = 4.0
@export var hop_speed: float = 3.1
@export var hop_height: float = 0.8
@export var gravity: float = 18.0
@export var rest_seconds: float = 0.45
@export var flat_seconds: float = 6.0
@export var calm_seconds: float = 2.5

var player: Player
var state: State = State.ROAM

var _home := Vector3.ZERO
var _rest_left: float = 0.0
var _flat_left: float = 0.0
var _calm_left: float = 0.0
var _random := RandomNumberGenerator.new()

@onready var _model: Node3D = $Model
@onready var _touch: Area3D = $Touch


func _physics_process(delta: float) -> void:
	_calm_left = maxf(_calm_left - delta, 0.0)
	if state == State.FLAT:
		_flat_left -= delta
		if _flat_left <= 0.0:
			state = State.ROAM
	else:
		_choose_state()
	if is_on_floor():
		velocity = Vector3.ZERO
		_rest_left -= delta
		if _rest_left <= 0.0 and state != State.FLAT:
			_hop()
	else:
		velocity.y -= gravity * delta
	move_and_slide()
	if global_position.y < -6.0:
		place(_home, _random.randi())
	_show(delta)
	if state != State.FLAT and _touch.overlaps_body(player):
		_meet_player()


func place(spot: Vector3, seed_value: int) -> void:
	_random.seed = seed_value
	_home = spot
	global_position = spot
	velocity = Vector3.ZERO
	state = State.ROAM
	_calm_left = 0.0
	_rest_left = _random.randf_range(0.2, 1.0)
	reset_physics_interpolation()


func _choose_state() -> void:
	var to_player: Vector3 = player.global_position - global_position
	var sees: bool = _calm_left <= 0.0 and player.controls_on and to_player.length() < sight and absf(to_player.y) < 1.5
	state = State.CHASE if sees else State.ROAM


func _hop() -> void:
	var goal: Vector3 = player.global_position
	if state == State.ROAM:
		var angle: float = _random.randf() * TAU
		goal = _home + Vector3(cos(angle), 0.0, sin(angle)) * roam_radius * sqrt(_random.randf())
	var way: Vector3 = goal - global_position
	way.y = 0.0
	if way.length() > 0.2:
		rotation.y = atan2(-way.x, -way.z)
	velocity = way.limit_length(1.0) * hop_speed
	velocity.y = sqrt(2.0 * gravity * hop_height)
	_rest_left = rest_seconds * (0.55 if state == State.CHASE else _random.randf_range(1.0, 2.2))


func _meet_player() -> void:
	var from_above: bool = player.velocity.y < 0.5 and player.global_position.y > global_position.y + 0.35
	if from_above and not player.is_on_floor():
		state = State.FLAT
		_flat_left = flat_seconds
		stomped.emit(self)
	elif _calm_left <= 0.0:
		# Hop back and leave the player alone for a while: one mistake should not end the round.
		_calm_left = calm_seconds
		var away: Vector3 = global_position - player.global_position
		away.y = 0.0
		velocity = away.normalized() * hop_speed + Vector3.UP * 3.0
		touched_player.emit(self)


func _show(delta: float) -> void:
	var stretch: float = clampf(velocity.y * 0.05, -0.25, 0.3)
	var goal := Vector3(1.0 - stretch * 0.5, 1.0 + stretch, 1.0 - stretch * 0.5)
	if state == State.FLAT:
		goal = Vector3(1.35, 0.18, 1.35)
	elif is_on_floor():
		goal = Vector3(1.08, 0.88, 1.08)
	_model.scale = _model.scale.lerp(goal, 1.0 - exp(-16.0 * delta))
