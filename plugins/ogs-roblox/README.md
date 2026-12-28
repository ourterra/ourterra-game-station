# Ourterra Game Station Roblox (`ogs-roblox`)

Roblox games for Ourterra Game Station, kept as files (Rojo) so they can be reviewed, tested and versioned: a small multiplayer starter with server authority and saved best scores, conventions, a checker and publishing steps.

It complements Roblox's official **Roblox Studio** plugin, which connects Claude to Studio for building and playtesting. Install that one through `/plugin`.

## Install

Add the marketplace once (see the repository README) and install `ogs-core` first, then:

```
/plugin install ogs-roblox@ourterra-game-station
```

## Scripts

`scripts/check_project.py` builds the place with Rojo, type-checks every script against the Roblox API with luau-lsp and runs the tests with Lune. Tool versions are pinned in the starter's `rokit.toml`.

Checked on Linux with Rojo 7.8.1, luau-lsp 1.71.0 and Lune 0.11.2 (December 2026). On GitHub's Windows machine the commands of `ogs-roblox:setup` also install the tools with Rokit, with nobody at the keyboard. The starter has not been played in Roblox Studio, which runs only on Windows and macOS.
