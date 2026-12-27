---
name: setup
description: Start a LÖVE game from a playable starter with tests and touch, keyboard and gamepad input.
argument-hint: "[project name]"
---

# Start a LÖVE game

1. Install LÖVE 11.5 from https://love2d.org.
   - macOS: move `love.app` to `/Applications`. Run with `/Applications/love.app/Contents/MacOS/love .`
   - Windows: use the installer or the zip. Run with `"C:\Program Files\LOVE\love.exe" .` (`lovec.exe` shows console output).
   - Linux: the distribution package or the AppImage. Run with `love .`
2. Copy the starter into an empty project folder (existing files are kept):

```bash
cp -Rn "${CLAUDE_PLUGIN_ROOT}/templates/love-starter/." .
```

3. Change `t.identity` and `t.window.title` in `conf.lua`.
4. Self-test without playing: add `--autoplay --frames=600 --screenshot` to the run command. `shot.png` is written to the save folder: `~/Library/Application Support/LOVE/gem_run/` (macOS), `%APPDATA%\LOVE\gem_run\` (Windows), `~/.local/share/love/gem_run/` (Linux).
5. Run `/ogs-core:init --engine love`, then `ogs-love:test` once to see the baseline pass.
