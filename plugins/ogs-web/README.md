# Ourterra Game Station Web (`ogs-web`)

Browser games for Ourterra Game Station, also wrapped as iOS and Android apps.

- Three playable starters: `templates/three-starter` (3D, three.js r188), `templates/phaser-starter` (2D, Phaser 4.3) and `templates/pixi-starter` (2D, PixiJS 8.24, with rule tests). Keyboard, gamepad or touch input, fixed timestep, no asset files.
- `scripts/playtest.mjs`: loads the game in Chrome at desktop and phone size, fails on console errors, missing files, a blank screen or input that changes nothing, and saves screenshots. Also tests Godot web exports.
- `src/perf.js` in every starter: a panel that measures frame times, resolution and draw calls on the device and makes a report to send back.
- Skills for setup, conventions, publishing and Capacitor 9 mobile builds.

For API details use the official Phaser (`phaserjs/skills`) and PixiJS (`pixijs/pixijs-skills`) skills; for three.js read https://threejs.org/docs/llms.txt.

## Install

Add the marketplace once (see the repository README) and install `ogs-core` first, then:

```
/plugin install ogs-web@ourterra-game-station
```
