# Game Station pygame (`cgs-pygame`)

Python games with pygame-ce for CLAUDE GAME STATION: a small playable starter with tests, conventions, a project checker and builds for Windows, macOS, Linux (PyInstaller) and the browser (pygbag).

## Install

Add the marketplace once (see the repository README) and install `cgs-core` first, then:

```
/plugin install cgs-pygame@claude-game-station
```

## Checker

`/cgs-pygame:test` runs `scripts/check_project.py`. It compiles every file, rejects the common `pygame` + `pygame-ce` conflict, starts the game with a dummy display, runs the unit tests and, for web builds, checks the async loop and what pygbag would pack.

The game needs Python 3.11 or newer (pygame-ce 2.5.9). Checked with pygame-ce 2.5.9 and PyInstaller 6.22 (December 2026). The browser build downloads its runtime from the pygbag CDN and was not verified here.
