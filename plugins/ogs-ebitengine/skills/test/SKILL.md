---
name: test
description: Check an Ebitengine project with vet, tests, builds for each platform, a self-playing run and a browser playtest.
allowed-tools: Read, Glob, Grep
---

# Test an Ebitengine project

## 1. Project check (always)

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/check_project.py" --target . --screenshot shot.png
```

It runs `go vet` and `go test`, builds for Windows, macOS, Linux and the browser, and lets the game play itself. Then look at `shot.png`. Report `NOT CHECKED` lines as not checked, never as passed. On Windows use `py -3` instead of `python3`.

## 2. Unit tests

```bash
go test ./...
```

Put rules in packages without Ebitengine imports and cover them there.

## 3. Browser

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/build_web.py" --target .
```

With `ogs-web` installed, run `ogs-web:playtest` on `dist/web` with `--expect-change`. The starter exposes `window.__game.state()` for it.

A passing check does not prove the game feels good: ask the person to play it.
