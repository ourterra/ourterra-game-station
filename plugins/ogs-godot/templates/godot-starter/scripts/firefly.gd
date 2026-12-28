class_name Firefly
extends Area3D
## A light to collect. It drifts around its spot and tells its parent when the player touches it.

signal collected(firefly: Firefly)

const DRIFT: float = 0.45

var _home := Vector3.ZERO
var _phase: float = 0.0
var _size: float = 0.0

@onready var _light: Node3D = $Light
@onready var _pool: Node3D = $Pool
@onready var _burst: CPUParticles3D = $Burst


func _ready() -> void:
	body_entered.connect(_on_body_entered)


func _process(delta: float) -> void:
	_phase += delta
	_size = minf(_size + delta * 2.5, 1.0)
	_light.scale = Vector3.ONE * _size * (1.0 + 0.12 * sin(_phase * 5.0))
	_light.position = Vector3(sin(_phase * 1.1), sin(_phase * 1.7) * 0.5, cos(_phase * 0.9)) * DRIFT
	# The spot of light stays on the ground below.
	_pool.position = Vector3(_light.position.x, _pool.position.y, _light.position.z)
	_pool.scale = Vector3.ONE * maxf(_size, 0.01)


func place(spot: Vector3, phase: float) -> void:
	_home = spot
	_phase = phase
	_size = 0.0
	global_position = spot
	reset_physics_interpolation()
	set_deferred("monitoring", true)


func home() -> Vector3:
	return _home


func _on_body_entered(body: Node3D) -> void:
	if not body is Player or not monitoring:
		return
	set_deferred("monitoring", false)
	_burst.restart()
	collected.emit(self)
