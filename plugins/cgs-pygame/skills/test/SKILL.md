---
name: test
description: Check and test a pygame game with a syntax check, a headless run, unit tests and screenshots.
allowed-tools: Read, Glob, Grep
---

# Test a pygame project

## 1. Project check (always)

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/check_project.py" --target .
```

It uses `.venv` or `venv` when present (`--python PATH` otherwise). Add `--platform web` before a browser build and `--entry FILE` when the game does not start in `main.py`. Report `NOT CHECKED` lines as not checked, never as passed.

On Windows use `py -3` instead of `python3`.

## 2. Unit tests

```bash
python3 -m unittest discover -s tests
```

Test the rules module, not the window. Seed random numbers so a failure repeats.

## 3. Play it and look

With the starter's options:

```bash
.venv/bin/python main.py --autoplay --frames 600 --screenshot shot.png
```

Read the picture. For other games, add the same three options: an autopilot, a frame limit and `pygame.image.save(screen, path)`. Without a display set `SDL_VIDEODRIVER=dummy`.

A passing run does not prove the game feels good: ask the person to play it.
