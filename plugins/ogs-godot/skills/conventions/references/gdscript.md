# GDScript patterns

Every `gdscript` block is a complete script that compiles with Godot 4.8.

## Platformer controller with coyote time and jump buffer

```gdscript
class_name PlatformerController
extends CharacterBody2D
## Jump stays possible shortly after leaving a ledge and shortly before landing.

signal jumped

@export var speed: float = 220.0
@export var jump_velocity: float = -420.0
@export var coyote_time: float = 0.1
@export var jump_buffer: float = 0.1

var _coyote_left: float = 0.0
var _buffer_left: float = 0.0


func _physics_process(delta: float) -> void:
	_coyote_left = coyote_time if is_on_floor() else maxf(_coyote_left - delta, 0.0)
	_buffer_left = maxf(_buffer_left - delta, 0.0)
	if Input.is_action_just_pressed("jump"):
		_buffer_left = jump_buffer
	if not is_on_floor():
		velocity += get_gravity() * delta
	if _buffer_left > 0.0 and _coyote_left > 0.0:
		velocity.y = jump_velocity
		_buffer_left = 0.0
		_coyote_left = 0.0
		jumped.emit()
	# A released jump button cuts the jump short.
	if Input.is_action_just_released("jump") and velocity.y < 0.0:
		velocity.y *= 0.5
	velocity.x = Input.get_axis("move_left", "move_right") * speed
	move_and_slide()
```

`move_and_slide()` already uses the physics delta: do not multiply `velocity` by `delta`, only accelerations.

## Third-person movement relative to the camera

```gdscript
class_name ThirdPersonController
extends CharacterBody3D

@export var speed: float = 5.0
@export var acceleration: float = 20.0
@export var turn_speed: float = 10.0
@export var camera: Camera3D

@onready var _model: Node3D = get_node_or_null(^"Model")


func _physics_process(delta: float) -> void:
	var input := Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	var basis_source := camera.global_transform.basis if camera else global_transform.basis
	var forward := -basis_source.z
	forward.y = 0.0
	forward = forward.normalized()
	var right := basis_source.x
	right.y = 0.0
	right = right.normalized()
	var direction := right * input.x - forward * input.y
	var target := direction * speed
	velocity.x = move_toward(velocity.x, target.x, acceleration * delta)
	velocity.z = move_toward(velocity.z, target.z, acceleration * delta)
	if not is_on_floor():
		velocity += get_gravity() * delta
	move_and_slide()
	if _model and direction.length_squared() > 0.01:
		var angle := atan2(-direction.x, -direction.z)
		_model.rotation.y = lerp_angle(_model.rotation.y, angle, 1.0 - exp(-turn_speed * delta))
```

## Data as resources

```gdscript
class_name WeaponData
extends Resource

@export var display_name: String = "Sword"
@export_range(1, 999) var damage: int = 10
@export_range(0.05, 5.0, 0.05, "suffix:s") var cooldown: float = 0.4
@export var resistances: Dictionary[String, float] = {}
@export var hit_sound: AudioStream


func damage_against(kind: String) -> int:
	return roundi(damage * (1.0 - resistances.get(kind, 0.0)))
```

## Health component with signals

```gdscript
class_name Health
extends Node

signal changed(current: int, maximum: int)
signal died

@export var maximum: int = 100
@export var invulnerable_seconds: float = 0.5

var current: int
var _invulnerable_until_ms: int = 0


func _ready() -> void:
	current = maximum


func damage(amount: int) -> void:
	if current <= 0 or Time.get_ticks_msec() < _invulnerable_until_ms:
		return
	current = maxi(current - maxi(amount, 0), 0)
	_invulnerable_until_ms = Time.get_ticks_msec() + int(invulnerable_seconds * 1000.0)
	changed.emit(current, maximum)
	if current == 0:
		died.emit()


func heal(amount: int) -> void:
	if current <= 0:
		return
	current = mini(current + maxi(amount, 0), maximum)
	changed.emit(current, maximum)
```

## State machine with abstract states (4.5+)

```gdscript
@abstract
class_name State
extends Node

signal finished(next_state: StringName)


func enter() -> void:
	pass


func exit() -> void:
	pass


@abstract func physics_update(delta: float) -> void
```

```gdscript
class_name StateMachine
extends Node

@export var initial: State

var current: State


func _ready() -> void:
	for child in get_children():
		if child is State:
			(child as State).finished.connect(_change_to)
	if initial:
		current = initial
		current.enter()


func _physics_process(delta: float) -> void:
	if current:
		current.physics_update(delta)


func _change_to(next_state: StringName) -> void:
	var next := get_node_or_null(NodePath(next_state)) as State
	if next == null or next == current:
		return
	current.exit()
	current = next
	current.enter()
```

## Object pool

```gdscript
class_name Pool
extends Node
## Reuses nodes instead of instantiating and freeing them during play.

@export var scene: PackedScene
@export var prewarm: int = 16

var _free: Array[Node] = []


func _ready() -> void:
	for i in prewarm:
		release(_create())


func acquire() -> Node:
	var node: Node = _free.pop_back() if not _free.is_empty() else _create()
	node.process_mode = Node.PROCESS_MODE_INHERIT
	if node is CanvasItem or node is Node3D:
		node.set(&"visible", true)
	return node


func release(node: Node) -> void:
	node.process_mode = Node.PROCESS_MODE_DISABLED
	if node is CanvasItem or node is Node3D:
		node.set(&"visible", false)
	_free.append(node)


func _create() -> Node:
	var node := scene.instantiate()
	add_child(node)
	return node
```

## Async without freezing

```gdscript
extends Node


func load_level(path: String) -> PackedScene:
	ResourceLoader.load_threaded_request(path)
	while ResourceLoader.load_threaded_get_status(path) == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
		await get_tree().process_frame
	if ResourceLoader.load_threaded_get_status(path) != ResourceLoader.THREAD_LOAD_LOADED:
		push_error("Could not load %s" % path)
		return null
	return ResourceLoader.load_threaded_get(path) as PackedScene


func fade_out(overlay: ColorRect) -> void:
	var tween := create_tween()
	tween.tween_property(overlay, "modulate:a", 1.0, 0.3).set_trans(Tween.TRANS_SINE)
	await tween.finished
```

## Godot 3 names that must not appear

| Godot 3 | Godot 4 |
|---|---|
| `onready var`, `export var` | `@onready var`, `@export var` |
| `yield(obj, "sig")` | `await obj.sig` |
| `connect("sig", self, "_f")` | `sig.connect(_f)` |
| `instance()` | `instantiate()` |
| `KinematicBody`, `KinematicBody2D` | `CharacterBody3D`, `CharacterBody2D` |
| `move_and_slide(velocity, up)` | set `velocity`, then `move_and_slide()` |
| `Tween` node | `create_tween()` |
| `Spatial` | `Node3D` |
| `deg2rad` | `deg_to_rad` |
| `TileMap` (deprecated in 4.3) | `TileMapLayer` |
| `OS.get_ticks_msec()` | `Time.get_ticks_msec()` |
| `rand_range(a, b)` | `randf_range(a, b)` / `randi_range(a, b)` |

## Other version notes

- 4.4: scripts and shaders get `.uid` files. Commit them; move them with their scripts.
- 4.5: `@abstract`, variadic parameters (`...args`), custom loggers.
- 4.6: new 3D projects use Jolt; older projects keep Godot Physics until changed.
- 4.8: C# needs .NET 10. `Alt+Enter` toggles fullscreen by default.
