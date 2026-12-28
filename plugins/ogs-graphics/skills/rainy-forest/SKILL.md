---
name: rainy-forest
description: Copy the tested rainy-forest demo (three.js or Godot), generate its assets and run it.
argument-hint: "[three|godot] [folder]"
disable-model-invocation: true
---

# Rainy forest demo

Arguments: $ARGUMENTS

The demo shows instancing, PBR, an HDR storm sky, soft shadows, wet surfaces and rain,
volumetric fog, refraction and caustics, and a film LUT. All assets are generated locally.

1. Pick the template: `three` (browser) or `godot` (4.8). Ask only if the project does not
   make it obvious. Target folder: the argument, else `demo/rainy-forest`. Stop if it
   already has files.
2. Copy `${CLAUDE_PLUGIN_ROOT}/templates/three-forest` or `.../godot-forest` there,
   including hidden files.
3. Find the asset generators of the `ogs-assets` plugin (`scripts/gen_textures.py`). If
   that plugin is not installed, say so and stop; do not substitute downloaded art.
4. Run the commands in the copied `README.md` with `ASSETS` set to that folder. They need
   Python 3.9+ with numpy and Pillow and take about a minute.
5. three.js: `npm install`, `npm run build`, then `npm run dev`. Godot: import headless,
   then run. Report real errors; do not patch around them silently.
6. Take a screenshot (three.js: open `?still=1`; Godot: `-- --screenshot=shot.png --frames=12`)
   and look at it before you report success.
7. Tell the user the controls, how to switch effects off with keys 1-5, and that frame rate
   on their devices is not measured yet: F3, or four quick taps in the top left corner, opens
   a panel that records it and makes a report.

To reuse one effect in the user's game, copy that file or shader and adapt it; the README
of each template says where each technique lives.
