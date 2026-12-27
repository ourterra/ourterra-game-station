# Game Station LÖVE (`cgs-love`)

2D games in Lua with LÖVE 11.5 for CLAUDE GAME STATION: a small playable starter with tests, conventions, a checker that compiles and runs the game, and packaging for Windows, macOS, Linux and the web (love.js).

## Install

Add the marketplace once (see the repository README) and install `cgs-core` first, then:

```
/plugin install cgs-love@claude-game-station
```

## Scripts

- `/cgs-love:test` runs `scripts/check_project.py`: syntax with LÖVE's own compiler, a short run that reports the first runtime error, and the Lua tests.
- `/cgs-love:export` uses `scripts/package.py`: a `.love` file, a Windows folder with a fused `.exe`, or a macOS `.app`.

Checked with LÖVE 11.5 on Linux and love.js 11.4.1 in Chrome (December 2026). Windows and macOS packages were built from stand-in files and not started on those systems.
