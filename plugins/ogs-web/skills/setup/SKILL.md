---
name: setup
description: Start a browser game with Phaser 4 or PixiJS 8 (2D) or three.js (3D) from a playable starter.
argument-hint: "[phaser|pixi|three]"
---

# Start a browser game

1. Choose with the person:
   - **Phaser 4**: 2D games (platformers, puzzles, top-down, card games). Built-in physics, tweens, loader.
   - **PixiJS 8**: fast 2D rendering with no game framework on top: many sprites, custom effects, or your own physics.
   - **three.js r188**: 3D games and scenes. You write more game code; rendering is flexible.
   - **Plain canvas**: tiny games or learning the basics.
2. Check Node: Vite 8 needs Node 20.19+ or 22.12+.
3. Copy a starter into an empty project folder (nothing is overwritten without asking):

```bash
cp -Rn "${CLAUDE_PLUGIN_ROOT}/templates/phaser-starter/." .
```

Use `pixi-starter` for PixiJS and `three-starter` for 3D. All are complete small games with keyboard, gamepad or touch input. `pixi-starter` also has rule tests (`npm test`).

4. Run it:

```bash
npm install && npm run dev
```

5. Official library knowledge (ask before installing anything):
   - Phaser ships its own agent skills: `/plugin marketplace add phaserjs/skills`, then `/plugin install phaser@phaserjs`. After `npm install` they are also in `node_modules/phaser/skills/`.
   - PixiJS ships official skills: `/plugin marketplace add pixijs/pixijs-skills`, then `/plugin install pixijs-skills@pixijs-skills`. After `npm install` they are also in `node_modules/pixi.js/skills/`.
   - three.js publishes instructions for AI tools at https://threejs.org/docs/llms.txt. Fetch it before writing renderer code.
6. Run `/ogs-core:init --engine web`, then `ogs-web:playtest` once to see the baseline pass.
