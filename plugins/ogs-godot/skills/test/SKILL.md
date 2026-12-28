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

## 2. Run the game and its tests

Add `--run 240` to play the main scene for 240 frames and `--test` to run `tests/run_tests.gd`:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/check_project.py" --target . --run 240 --test
```

Errors printed while the game runs count as failures. Headless mode draws nothing, so it says nothing about looks.

## 3. Write tests

The starter's `${CLAUDE_PLUGIN_ROOT}/templates/godot-starter/tests/run_tests.gd` shows both kinds: rules as plain code, and the real game played with simulated input. `--fixed-fps 60` runs game time as fast as the computer allows.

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

## 5. Speed on the device

The starter's `scripts/autoload/perf_overlay.gd` (autoload `PerfOverlay`) records frame times, draw calls and memory on the device and makes a report to send back; copy it into any project. Export a release build, open the panel with F3 or four quick taps in the top left corner, press "Record", play the busiest part, then copy or save. Enter the numbers in `design/performance-budget.md`. Godot counts main memory in debug builds only: report it as NOT CHECKED.
