# Game Station Web (`cgs-web`)

Browser games for CLAUDE GAME STATION, also wrapped as iOS and Android apps.

- Two playable starters: `templates/three-starter` (3D, three.js r188) and `templates/phaser-starter` (2D, Phaser 4.3). Keyboard, gamepad and touch input, fixed timestep, synthesized sounds, no asset files.
- `scripts/playtest.mjs`: loads the game in Chrome at desktop and phone size, fails on console errors, missing files, a blank screen or input that changes nothing, and saves screenshots. Also tests Godot web exports.
- Skills for setup, conventions, publishing and Capacitor 9 mobile builds.

For Phaser API details use the official Phaser skills (`phaserjs/skills`); for three.js read https://threejs.org/docs/llms.txt.

## Install

Add the marketplace once (see the repository README) and install `cgs-core` first, then:

```
/plugin install cgs-web@claude-game-station
```
