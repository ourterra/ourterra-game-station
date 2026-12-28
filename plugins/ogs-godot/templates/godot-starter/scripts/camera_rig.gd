class_name CameraRig
extends Node3D
## Third-person camera on a spring arm: mouse, right stick, or a drag on the right half of a touch
## screen. The arm gets shorter when something stands between the camera and the player.

const MOUSE_RADIANS: float = 0.0025
const TOUCH_RADIANS: float = 0.006
const STICK_RADIANS: float = 2.8
const PITCH_LIMITS: Vector2 = Vector2(-1.2, 0.35)

@export var target: Player
@export var height: float = 1.3
@export var follow_speed: float = 14.0

var yaw: float = 0.0
var pitch: float = -0.42
## Turns slowly around the target, for the title screen.
var orbit: bool = true

var _shake: float = 0.0
var _look_finger: int = -1
var _noise := FastNoiseLite.new()

@onready var _arm: SpringArm3D = $SpringArm3D
@onready var _camera: Camera3D = $SpringArm3D/Camera3D


func _ready() -> void:
	_noise.frequency = 0.9
	# The camera follows in _process, so it must not be interpolated a second time.
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF


func _unhandled_input(event: InputEvent) -> void:
	if orbit:
		return
	if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		_look((event as InputEventMouseMotion).screen_relative * MOUSE_RADIANS)
	elif event is InputEventScreenTouch:
		var touch := event as InputEventScreenTouch
		if touch.pressed and _look_finger == -1 and touch.position.x > get_viewport().get_visible_rect().size.x * 0.45:
			_look_finger = touch.index
		elif not touch.pressed and touch.index == _look_finger:
			_look_finger = -1
	elif event is InputEventScreenDrag and (event as InputEventScreenDrag).index == _look_finger:
		_look((event as InputEventScreenDrag).relative * TOUCH_RADIANS)


func _process(delta: float) -> void:
	if orbit:
		yaw += 0.12 * delta
	else:
		_look(Input.get_vector("look_left", "look_right", "look_up", "look_down") * STICK_RADIANS * delta)
	if target != null:
		target.view_yaw = yaw
		var wanted: Vector3 = target.get_global_transform_interpolated().origin + Vector3.UP * height
		global_position = global_position.lerp(wanted, 1.0 - exp(-follow_speed * delta))
	rotation = Vector3(0.0, yaw, 0.0)
	_arm.rotation = Vector3(pitch, 0.0, 0.0)
	_shake = maxf(_shake - 1.6 * delta, 0.0)
	var time: float = Time.get_ticks_msec() * 0.03
	var strength: float = _shake * _shake * 0.35
	_camera.h_offset = _noise.get_noise_2d(time, 0.0) * strength
	_camera.v_offset = _noise.get_noise_2d(0.0, time) * strength


func shake(amount: float) -> void:
	if Settings.value("screen_shake"):
		_shake = minf(_shake + amount, 1.0)


func snap_behind_target() -> void:
	yaw = target.rotation.y
	global_position = target.global_position + Vector3.UP * height


func _look(turn: Vector2) -> void:
	var speed: float = Settings.value("look_speed")
	yaw = wrapf(yaw - turn.x * speed, -PI, PI)
	pitch = clampf(pitch - turn.y * speed * (-1.0 if Settings.value("invert_y") else 1.0), PITCH_LIMITS.x, PITCH_LIMITS.y)
