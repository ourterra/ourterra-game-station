---
name: test
description: Check and test a Godot game headless, covering scripts, shaders, missing files and unit tests.
allowed-tools: Read, Glob, Grep
---

# Test a Godot project

## 1. Project check (always)

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/check_project.py" --target .
```

On Windows use `py -3` instead of `python3`.

It imports the project (writes Godot's normal cache), loads all scripts, scenes and resources, compiles shaders, and reports missing files, passwords in export presets and effects a target renderer cannot draw. Set `GODOT_BIN` or pass `--godot PATH` if Godot is not found. Report `NOT CHECKED` lines as not checked, never as passed.

## 2. Run the game briefly

```bash
godot --headless --path . --quit-after 120
```

Errors printed during the first frames count as failures. Headless mode draws nothing, so it says nothing about looks.

## 3. Unit tests

Use the framework already in `addons/`. For gdUnit4 or GUT follow their README for the headless command of the installed version; do not guess flags. Without a framework, a test scene that asserts and quits is enough for a small project:

```gdscript
extends SceneTree
## Run: godot --headless --path . --script res://tests/test_inventory.gd

var _failures: int = 0


func _initialize() -> void:
	var bag: Array[String] = []
	bag.append("key")
	_expect(bag.has("key"), "item is stored")
	_expect(bag.size() == 1, "one item")
	print("%d failure(s)" % _failures)
	quit(1 if _failures > 0 else 0)


func _expect(condition: bool, what: String) -> void:
	if not condition:
		_failures += 1
		printerr("FAIL: ", what)
```

`assert()` is removed from release builds and does not stop a script reliably in headless runs: count failures and set the exit code.

## 4. Looks and feel

Screenshots need a display. With a GPU, run the game and capture with `get_viewport().get_texture().get_image().save_png("user://shot.png")` after `await RenderingServer.frame_post_draw`. Ask the person to judge feel: timing, camera and controls cannot be proven by a test.
