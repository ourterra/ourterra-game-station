class_name Player
extends CharacterBody3D
## Runs and jumps relative to the camera, with forgiving jumps: a press shortly before landing or
## shortly after leaving a ledge still counts.

signal jumped
signal landed(speed: float)
signal fell

## The sea is a little higher than this.
const FALL_LIMIT: float = -3.8

@export var run_speed: float = 6.5
@export var ground_acceleration: float = 48.0
@export var air_acceleration: float = 20.0
@export var jump_height: float = 2.1
@export var gravity: float = 24.0
@export var fall_gravity_factor: float = 1.45
@export var coyote_seconds: float = 0.1
@export var buffer_seconds: float = 0.12
@export var turn_speed: float = 14.0
@export var safe_seconds: float = 1.4

## Set by the camera, so "forward" means away from it.
var view_yaw: float = 0.0
var controls_on: bool = false

var _coyote_left: float = 0.0
var _buffer_left: float = 0.0
var _safe_left: float = 0.0

@onready var model: PlayerModel = $Model


func _physics_process(delta: float) -> void:
	_safe_left = maxf(_safe_left - delta, 0.0)
	model.blinking = _safe_left > 0.0
	var wish := Vector3.ZERO
	if controls_on:
		var stick: Vector2 = Input.get_vector("move_left", "move_right", "move_forward", "move_back")
		wish = Vector3(stick.x, 0.0, stick.y).rotated(Vector3.UP, view_yaw)
	_run(wish, delta)
	_jump(delta)
	var fall_speed: float = -velocity.y
	var was_on_floor: bool = is_on_floor()
	move_and_slide()
	if is_on_floor() and not was_on_floor and fall_speed > 2.0:
		landed.emit(fall_speed)
	model.show_motion(velocity, is_on_floor(), run_speed, delta)
	if global_position.y < FALL_LIMIT:
		fell.emit()


func _run(wish: Vector3, delta: float) -> void:
	var rate: float = ground_acceleration if is_on_floor() else air_acceleration
	var flat := Vector3(velocity.x, 0.0, velocity.z).move_toward(wish * run_speed, rate * delta)
	velocity.x = flat.x
	velocity.z = flat.z
	if wish.length() > 0.1:
		var target: float = atan2(-wish.x, -wish.z)
		rotation.y = lerp_angle(rotation.y, target, 1.0 - exp(-turn_speed * delta))


func _jump(delta: float) -> void:
	_coyote_left = coyote_seconds if is_on_floor() else maxf(_coyote_left - delta, 0.0)
	_buffer_left = maxf(_buffer_left - delta, 0.0)
	if controls_on and Input.is_action_just_pressed("jump"):
		_buffer_left = buffer_seconds
	if _buffer_left > 0.0 and _coyote_left > 0.0:
		velocity.y = sqrt(2.0 * gravity * jump_height)
		_buffer_left = 0.0
		_coyote_left = 0.0
		jumped.emit()
	elif not is_on_floor():
		# Letting go early gives a small jump.
		if velocity.y > 0.0 and not Input.is_action_pressed("jump"):
			velocity.y -= gravity * delta
		velocity.y -= gravity * (fall_gravity_factor if velocity.y < 0.0 else 1.0) * delta


## Throws the player back and protects them for a moment. Returns false if they were protected.
func hurt(from: Vector3) -> bool:
	if _safe_left > 0.0:
		return false
	_safe_left = safe_seconds
	var away: Vector3 = global_position - from
	away.y = 0.0
	velocity = away.normalized() * 8.0 + Vector3.UP * 6.0
	return true


func bounce() -> void:
	velocity.y = sqrt(2.0 * gravity * jump_height) * 0.8


func place(spot: Vector3) -> void:
	global_position = spot
	velocity = Vector3.ZERO
	reset_physics_interpolation()


func protect() -> void:
	_safe_left = safe_seconds
