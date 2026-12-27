---
name: setup
description: Start a Bevy game from a playable starter with tests and fast debug builds.
argument-hint: "[project name]"
---

# Start a Bevy game

1. Install Rust from https://rustup.rs and check `rustc --version`: the starter needs 1.97.1 or newer (`rustup update stable`).
2. System packages:
   - macOS: `xcode-select --install`
   - Windows: Visual Studio Build Tools with "Desktop development with C++"
   - Ubuntu: `sudo apt-get install g++ pkg-config libx11-dev libasound2-dev libudev-dev libxkbcommon-x11-0 libwayland-dev libxkbcommon-dev`
3. Copy the starter into an empty project folder (existing files are kept):

```bash
cp -Rn "${CLAUDE_PLUGIN_ROOT}/templates/bevy-starter/." .
```

4. Change `name` in `Cargo.toml` (then `gem_run` in `web/index.html` too) and run:

```bash
cargo run
```

The first build compiles the engine and takes a long time; later builds are much faster. It needs several gigabytes of disk space.

5. Run `/ogs-core:init --engine bevy`, then `ogs-bevy:test` once to see the baseline pass.
