---
name: setup
description: Start a pygame-ce game from a playable starter with tests and a web-ready loop.
argument-hint: "[project name]"
---

# Start a pygame game

1. Check Python (`python3 --version`, on Windows `py -3 --version`). pygame-ce 2.5.9 needs Python 3.11 or newer. The `python3` that comes with macOS is older: install a current one from https://www.python.org/downloads/ or with Homebrew (`brew install python`), then use that for the steps below.
2. Copy the starter into an empty project folder (existing files are kept):

```bash
cp -Rn "${CLAUDE_PLUGIN_ROOT}/templates/pygame-starter/." .
```

3. Create the environment and run. macOS and Linux:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python main.py
```

Windows (PowerShell or cmd):

```bash
py -3 -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python main.py
```

4. Self-test without playing: `.venv/bin/python main.py --autoplay --frames 600 --screenshot shot.png`, then read `shot.png`.
5. Run `/ogs-core:init --engine pygame`, then `ogs-pygame:test` once to see the baseline pass.
