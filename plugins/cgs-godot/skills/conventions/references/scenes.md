# Scenes, resources, saving and performance

## Scene structure

- One scene per thing that can be tested alone (player, enemy, door, HUD).
- A scene's root script owns its children. Outside code talks to the root, not to inner nodes.
- Mark nodes you reference as unique names and use `%Name`.
- Instance levels from sub-scenes; avoid one giant level file that conflicts on every merge.

## Saving

Save plain data to `user://` as JSON or a `ConfigFile`. Do not load `.tres` or `.res` files that a player could have edited: resources can contain scripts that run on load.

```gdscript
class_name SaveStore
extends RefCounted
## Versioned JSON saves, written through a temporary file.

const VERSION: int = 1
const PATH: String = "user://save.json"


static func save(data: Dictionary) -> Error:
	var file := FileAccess.open(PATH + ".tmp", FileAccess.WRITE)
	if file == null:
		return FileAccess.get_open_error()
	file.store_string(JSON.stringify({"version": VERSION, "data": data}))
	file.close()
	return DirAccess.rename_absolute(PATH + ".tmp", PATH)


static func load_data() -> Dictionary:
	if not FileAccess.file_exists(PATH):
		return {}
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(PATH))
	if not parsed is Dictionary or int(parsed.get("version", 0)) != VERSION:
		push_warning("Save file is damaged or from another version")
		return {}
	var data: Variant = parsed.get("data", {})
	return data if data is Dictionary else {}
```

JSON turns every number into a float: convert with `int()` where you need integers.

## Performance checklist

1. Measure first: Debugger > Profiler and Visual Profiler, monitors for draw calls, primitives and video memory.
2. Many identical meshes: `MultiMeshInstance3D`, split into chunks so frustum culling still works.
3. Visibility ranges (HLOD) and imported mesh LODs for distance; occlusion culling for interiors.
4. Fewer shadow-casting lights; shorter directional shadow max distance.
5. `set_process(false)` or `process_mode = PROCESS_MODE_DISABLED` for idle things.
6. Avoid per-frame allocations: reuse arrays, pool projectiles and effects.
7. On phones, check overdraw from particles and large transparent quads.
8. Physics interpolation (`physics/common/physics_interpolation`) when the tick rate and refresh rate differ.
