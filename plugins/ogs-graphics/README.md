# Ourterra Game Station Graphics

Rendering techniques for Godot 4, three.js, Unity (URP) and Unreal Engine 5, with two tested
templates of the same scene: a rainy forest with instanced trees, PBR mud, bark and leather,
an HDR storm sky with soft shadows, wet surfaces and rain, volumetric mist, a refracting
stream with caustics and a film LUT.

| Skill | For |
|---|---|
| `render-plan` | renderer, effect matrix and budgets per target device |
| `materials` | PBR surfaces and procedural noise |
| `shaders` | writing and debugging shaders |
| `lighting` | HDR skies, shadows, reflections, global illumination |
| `weather` | rain, wetness, puddles, lightning, wind |
| `water` | refraction, Fresnel, absorption, caustics |
| `fog` | volumetric fog, mist, light shafts |
| `grading` | tone mapping and LUTs |
| `forest` | instancing, LOD, culling, foliage |
| `rainy-forest` | copy and run the demo (only when you ask for it) |

The agent `rendering-engineer` handles shader and performance work.

The demo templates need the asset generators of `ogs-assets` (Python 3.9+, numpy, Pillow);
no downloaded art is required.

## Install

Add the marketplace once (see the repository README) and install `ogs-core` first, then:

```
/plugin install ogs-graphics@ourterra-game-station
```

## What is tested

- three.js template: built with Vite and rendered in headless Chrome at three quality tiers,
  including a phone-sized viewport with touch controls. Its `low` tier ran on one iPhone at 60 frames
  per second, the limit there, for 20 seconds.
- Godot template: imported headless and rendered with the Forward+ and Compatibility renderers.
- All other rendering ran on a software renderer. **Measure on your own devices**: F3, or four quick
  taps in the top left corner, opens a panel that records it.
- Unity and Unreal guidance was checked against documentation and source code, not in their editors.
