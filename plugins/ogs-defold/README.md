# Ourterra Game Station Defold (`ogs-defold`)

Defold support for Ourterra Game Station: a small playable starter with tests, conventions for messages and collections, a project checker and command line bundles with bob for the web, Windows, macOS, Linux, Android and iOS.

## Install

Add the marketplace once (see the repository README) and install `ogs-core` first, then:

```
/plugin install ogs-defold@ourterra-game-station
```

## Checker

`/ogs-defold:test` runs `scripts/check_project.py`. It checks `game.project`, references between resources, `require` targets, Lua syntax and signing files that should not be committed. With `BOB_JAR` set and Java 25 it also builds the project.

Checked with Defold 1.14.2 (December 2026): web, Linux, Windows, macOS and Android bundles were built on Linux; the web and Linux builds were run. The Android, Windows and macOS builds were not run on those systems; no iOS build was made.
