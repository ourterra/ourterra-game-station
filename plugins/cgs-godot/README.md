# Game Station Godot (`cgs-godot`)

Godot 4 support for CLAUDE GAME STATION: project setup, GDScript and C# conventions, vetted add-ons, a headless project checker and export commands for web, Windows, macOS, Linux, Android and iOS.

## Install

Add the marketplace once (see the repository README) and install `cgs-core` first, then:

```
/plugin install cgs-godot@claude-game-station
```

## Checker

`/cgs-godot:test` runs `scripts/check_project.py`. With a Godot 4.5+ binary it loads every script, scene and resource, compiles every shader, and reports missing files, secrets in export presets and effects that a target renderer cannot draw.

Checked against Godot 4.8 (December 2026). Set `GODOT_BIN` if Godot is not on your PATH.
