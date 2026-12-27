---
name: test
description: Check a Defold project with reference and Lua checks, a bob build, unit tests and self-play.
allowed-tools: Read, Glob, Grep
---

# Test a Defold project

## 1. Project check (always)

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/check_project.py" --target .
```

With `BOB_JAR` and Java 25 (`--java PATH` or `JAVA_HOME`) it also builds the project for this computer. Report `NOT CHECKED` lines as not checked, never as passed. On Windows use `py -3` instead of `python3`.

## 2. Unit tests

```bash
luajit tests/test_rules.lua
```

Keep rules in plain Lua modules so they run without the engine.

## 3. Play it

Build and run from the editor. For an automated run of the starter, start a debug build of the game with `--config=gemrun.autoplay=1 --config=gemrun.frames=600`: it plays itself and prints the score.

Ask the person to judge feel and looks: a build that succeeds says nothing about either.
