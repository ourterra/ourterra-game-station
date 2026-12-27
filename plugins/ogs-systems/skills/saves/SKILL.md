---
name: saves
description: "Save games: versioned data, safe writes, migrations, cloud and web limits."
argument-hint: "[what to save]"
---

# Save games

Arguments: $ARGUMENTS

Save game state (what the player changed), not scene objects. Keep one schema with a version
number and a migration for every older version.

Rules:

- Write to a temporary file, then rename it over the old one; keep the previous save as backup.
- Autosave at safe points, never in the middle of a transition; show that it happened.
- Never load executable data from a file the player can change: in Godot no `.tres`/`.res`
  saves (resources can carry scripts) and no `get_var(true)`; in .NET no `BinaryFormatter`.
- Validate ranges after loading; a broken file falls back to the backup, not to a crash.
- Settings live in a separate file from progress.

| Where | Path or API |
|---|---|
| Godot | `user://` |
| Unity | `Application.persistentDataPath` |
| Unreal | `USaveGame`, `AsyncSaveGameToSlot` |
| Web | `localStorage` or IndexedDB in `try/catch`; browsers may delete site data, offer export |
| Cloud | Steam Cloud, iCloud, Play Games saved games: handle conflicts by asking the player |

Godot example:

```gdscript
extends Node

const PATH := "user://save.json"
const VERSION := 2


func save_game(state: Dictionary) -> bool:
	var file := FileAccess.open(PATH + ".tmp", FileAccess.WRITE)
	if file == null:
		return false
	file.store_string(JSON.stringify({"version": VERSION, "state": state}))
	file.close()
	if FileAccess.file_exists(PATH):
		DirAccess.copy_absolute(PATH, PATH + ".bak")
	return DirAccess.rename_absolute(PATH + ".tmp", PATH) == OK


func load_game() -> Dictionary:
	for path: String in [PATH, PATH + ".bak"]:
		if not FileAccess.file_exists(path):
			continue
		var data: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
		if data is Dictionary and data.get("state") is Dictionary:
			return _migrate(int(data.get("version", 1)), data["state"])
	return {}


func _migrate(version: int, state: Dictionary) -> Dictionary:
	if version < 2:
		state["coins"] = state.get("gold", 0)
		state.erase("gold")
	return state
```

JSON turns integers into floats: convert with `int()` where it matters.

Test: save, kill the game during a save, load a file from an older version, load garbage.
