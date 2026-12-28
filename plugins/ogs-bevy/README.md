# Ourterra Game Station Bevy (`ogs-bevy`)

Bevy 0.20 support for Ourterra Game Station: a small playable starter with tests that run without a window, ECS conventions, a project checker and desktop and web builds.

## Install

Add the marketplace once (see the repository README) and install `ogs-core` first, then:

```
/plugin install ogs-bevy@ourterra-game-station
```

## Checker

`/ogs-bevy:test` runs `scripts/check_project.py`: settings in `Cargo.toml`, the installed `rustc` against `rust-version`, `cargo check` on all targets and, on request, the tests and the web target. The first build compiles the whole engine and takes many minutes.

Checked with Bevy 0.20.1 on Linux (December 2026). On Windows and macOS the starter compiled and its tests passed; the game itself was not started there.
