class_name PlayerModel
extends Node3D
## Moves the simple body in code: swing, lean, squash and stretch. Replace the children of this
## node with your own rigged model and drive its AnimationTree from show_motion().

var blinking: bool = false:
	set(on):
		blinking = on
		if not on:
			visible = true

var _phase: float = 0.0
var _squash: float = 0.0
var _squash_speed: float = 0.0
var _was_on_floor: bool = true

@onready var _body: Node3D = $Body
@onready var _left_foot: Node3D = $LeftFoot
@onready var _right_foot: Node3D = $RightFoot
@onready var _left_arm: Node3D = $Body/LeftArm
@onready var _right_arm: Node3D = $Body/RightArm
@onready var _feet_rest: float = _left_foot.position.y


func show_motion(velocity: Vector3, on_floor: bool, top_speed: float, delta: float) -> void:
	var pace: float = clampf(Vector2(velocity.x, velocity.z).length() / top_speed, 0.0, 1.0)
	_phase += delta * (4.0 + 11.0 * pace)
	var swing: float = sin(_phase) * pace
	if on_floor:
		_left_foot.position = Vector3(_left_foot.position.x, _feet_rest + maxf(cos(_phase), 0.0) * 0.16 * pace, swing * 0.28)
		_right_foot.position = Vector3(_right_foot.position.x, _feet_rest + maxf(-cos(_phase), 0.0) * 0.16 * pace, -swing * 0.28)
	else:
		_left_foot.position.z = lerpf(_left_foot.position.z, 0.16, 12.0 * delta)
		_right_foot.position.z = lerpf(_right_foot.position.z, -0.12, 12.0 * delta)
	_left_arm.rotation.x = -swing * 0.9 if on_floor else lerpf(_left_arm.rotation.x, -2.4, 10.0 * delta)
	_right_arm.rotation.x = swing * 0.9 if on_floor else lerpf(_right_arm.rotation.x, -2.4, 10.0 * delta)
	_body.rotation.x = lerpf(_body.rotation.x, -0.16 * pace, 10.0 * delta)
	_body.position.y = absf(sin(_phase)) * 0.05 * pace + sin(_phase * 0.5) * 0.012

	# A damped spring: take-off stretches the body, landing squashes it.
	if on_floor and not _was_on_floor:
		_squash_speed = -5.0
	elif not on_floor and _was_on_floor and velocity.y > 1.0:
		_squash_speed = 4.0
	_was_on_floor = on_floor
	_squash_speed += (-220.0 * _squash - 18.0 * _squash_speed) * delta
	_squash = clampf(_squash + _squash_speed * delta, -0.35, 0.35)
	scale = Vector3(1.0 - _squash * 0.5, 1.0 + _squash, 1.0 - _squash * 0.5)
	if blinking:
		visible = fmod(Time.get_ticks_msec() / 1000.0, 0.16) < 0.1
