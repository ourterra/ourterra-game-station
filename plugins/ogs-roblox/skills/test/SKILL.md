---
name: test
description: Check a Roblox project by building it, type-checking against the Roblox API and running tests.
allowed-tools: Read, Glob, Grep
---

# Test a Roblox project

## 1. Project check (always)

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/check_project.py" --target .
```

It builds the place with Rojo, type-checks every script against the Roblox API with luau-lsp (this catches deprecated calls, and invented ones in strict scripts) and runs `tests/` with Lune. Report `NOT CHECKED` lines as not checked, never as passed. On Windows use `py -3` instead of `python3`.

## 2. Unit tests

```bash
lune run tests/rules
```

Test rules in modules without Roblox APIs, required by relative path (`require("../src/shared/Rules")`).

## 3. Play it

In Studio press Play. With the official Studio plugin: `list_roblox_studios`, `start_stop_play`, then `get_console_output` and `screen_capture`. Check server and client errors separately.

Multiplayer: Studio's Test tab, start a local server with two players. Check what happens when one leaves and when a saved value fails to load.

A passing check does not prove the game feels good: ask the person to play it.
