# Building blocks

## Godot: node-based state machine

Each child is a state and may define `enter(data)`, `exit()` and `update(delta)`.

```gdscript
extends Node

signal changed(from: StringName, to: StringName)

var current: Node


func _ready() -> void:
	if get_child_count() > 0:
		transition(get_child(0).name)


func transition(to: StringName, data := {}) -> void:
	var next := get_node_or_null(NodePath(to))
	if next == null:
		push_error("No state named %s" % to)
		return
	var from := &""
	if current != null:
		from = current.name
		if current.has_method(&"exit"):
			current.call(&"exit")
	current = next
	if current.has_method(&"enter"):
		current.call(&"enter", data)
	changed.emit(from, to)


func _physics_process(delta: float) -> void:
	if current != null and current.has_method(&"update"):
		current.call(&"update", delta)
```

## Godot: object pool

```gdscript
extends Node

@export var scene: PackedScene
@export var size := 32

var _free: Array[Node] = []


func _ready() -> void:
	for i in size:
		_free.append(_create())


## The caller positions the item and must hand it back with give_back().
func take() -> Node:
	var item: Node = _free.pop_back() if not _free.is_empty() else _create()
	item.process_mode = Node.PROCESS_MODE_INHERIT
	item.set("visible", true)
	return item


func give_back(item: Node) -> void:
	if item in _free:
		return
	item.process_mode = Node.PROCESS_MODE_DISABLED  # also leaves the physics space
	item.set("visible", false)
	_free.append(item)


func _create() -> Node:
	var item := scene.instantiate()
	item.process_mode = Node.PROCESS_MODE_DISABLED
	item.set("visible", false)
	add_child(item)
	return item
```

## Web: fixed timestep with interpolation

```js
export function createLoop(update, render, step = 1 / 60) {
  let accumulator = 0;
  let previous;
  const frame = (now) => {
    // A background tab must not replay minutes of simulation when it returns.
    accumulator += previous === undefined ? 0 : Math.min((now - previous) / 1000, 0.25);
    previous = now;
    while (accumulator >= step) {
      update(step);
      accumulator -= step;
    }
    render(accumulator / step); // blend between the previous and current state
    requestAnimationFrame(frame);
  };
  requestAnimationFrame(frame);
}
```
