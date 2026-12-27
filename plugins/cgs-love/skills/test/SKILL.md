---
name: test
description: Check a LÖVE game with a syntax check, a short run that catches errors, unit tests and screenshots.
allowed-tools: Read, Glob, Grep
---

# Test a LÖVE project

## 1. Project check (always)

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/check_project.py" --target .
```

It finds `love` or `lovec` (`--love PATH` or `LOVE_BIN` otherwise), compiles every Lua file, runs a copy of the game for 180 frames and reports the first runtime error, then runs `tests/test_*.lua` with `luajit`. Report `NOT CHECKED` lines as not checked, never as passed. On Windows use `py -3` instead of `python3`.

## 2. Unit tests

```bash
luajit tests/test_rules.lua
```

Keep rules free of `love.*` so tests run without a window. Seed the random numbers. A test script ends with a non-zero exit code when something failed.

## 3. Play it and look

With the starter:

```bash
love . --autoplay --frames=600 --screenshot
```

Read `shot.png` from the save folder. For other games add the same options: an autopilot, a frame limit and `love.graphics.captureScreenshot`.

A passing run does not prove the game feels good: ask the person to play it.
