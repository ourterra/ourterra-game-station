# Ourterra Game Station Ebitengine (`ogs-ebitengine`)

2D games in Go with [Ebitengine](https://ebitengine.org) for Ourterra Game Station: a playable starter with tests, conventions, a checker and a browser build.

## Install

Add the marketplace once (see the repository README) and install `ogs-core` first, then:

```
/plugin install ogs-ebitengine@ourterra-game-station
```

## Scripts

- `scripts/check_project.py` runs `go vet` and `go test`, builds for Windows, macOS, Linux and the browser, and lets the game play itself for a few seconds.
- `scripts/build_web.py` writes the browser version to `dist/web`.

Checked on Linux with Go 1.27.5 and Ebitengine 2.10.7 (December 2026): tests, all four builds, a self-playing run in a virtual display, and the browser build in Chromium on desktop and phone sizes. Not run on a real Mac or Windows PC. iOS and Android builds are not checked.
