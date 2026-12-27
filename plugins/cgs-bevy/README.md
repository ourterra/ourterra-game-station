# Game Station Bevy (`cgs-bevy`)

Bevy 0.20 support for CLAUDE GAME STATION: a small playable starter with tests that run without a window, ECS conventions, a project checker and desktop and web builds.

## Install

Add the marketplace once (see the repository README) and install `cgs-core` first, then:

```
/plugin install cgs-bevy@claude-game-station
```

## Checker

`/cgs-bevy:test` runs `scripts/check_project.py`: settings in `Cargo.toml`, the installed `rustc` against `rust-version`, `cargo check` on all targets and, on request, the tests and the web target. The first build compiles the whole engine and takes many minutes.

Checked with Bevy 0.20.1 on Linux (December 2026). Windows and macOS builds were not run.
