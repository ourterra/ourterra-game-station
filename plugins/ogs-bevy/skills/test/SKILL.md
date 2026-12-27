---
name: test
description: Check a Bevy project with manifest checks, cargo check, tests without a window and self-play.
allowed-tools: Read, Glob, Grep
---

# Test a Bevy project

## 1. Project check (always)

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/check_project.py" --target . --test
```

`--web` also checks the `wasm32` target. The first run can take longer than ten minutes: run it in the background and raise `--timeout` if needed. Report `NOT CHECKED` lines as not checked, never as passed. On Windows use `py -3` instead of `python3`.

## 2. Tests without a window

Test rules in an `App` with `MinimalPlugins` (add `StatesPlugin` for states), control time with `TimeUpdateStrategy::ManualDuration` and call `app.update()`. See the tests in the starter's `game.rs`.

## 3. Play it and look

The starter reads test options from the environment:

```bash
GEMRUN_AUTOPLAY=1 GEMRUN_FRAMES=600 GEMRUN_SCREENSHOT=shot.png cargo run
```

In PowerShell set `$env:GEMRUN_AUTOPLAY=1` and the others first. Read the screenshot. For other games add the same harness: an autopilot system, a frame limit and `Screenshot::primary_window()`.

A passing run does not prove the game feels good: ask the person to play it.
