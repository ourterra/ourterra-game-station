---
name: materials
description: "PBR surfaces and procedural noise: bark, mud, leather, ground blending."
argument-hint: "[surface]"
---

# PBR materials

Arguments: $ARGUMENTS

1. Fix the surface and the closest viewing distance. Texture resolution follows from
   texels per metre on screen, not from habit.
2. Get the maps: generate them (`ogs-assets:textures`) or take CC0 sets (Poly Haven,
   ambientCG) and record them in the asset ledger (`ogs-assets:sources`).
3. Respect the engine's conventions:

| Engine | Normal map green | Packed map | Generator flag |
|---|---|---|---|
| Godot, three.js | up (OpenGL) | ORM: R occlusion, G roughness, B metallic | none |
| Unity URP Lit | up | Metallic RGB with smoothness in alpha, occlusion in G | `--unity` |
| Unreal | down (DirectX) | ORM, imported with Masks compression | `--directx` |

4. Rules that decide how real it looks:
   - No lighting baked into albedo. sRGB only for albedo and emission; all data maps linear.
   - Roughness carries the story: wet is darker and smoother, worn edges are smoother.
   - Metallic is 0 or 1; in-between only for dirt over metal.
   - Break tiling with a second scale or a blend mask; match texel density between neighbours.
5. Wire it up:
   - Godot: `ORMMaterial3D`; blending two grounds needs a shader, see
     `${CLAUDE_PLUGIN_ROOT}/templates/godot-forest/shaders/terrain.gdshader`.
   - three.js: `MeshStandardMaterial` with `map` in sRGB and ORM as `roughnessMap` and `aoMap`;
     blending, see `${CLAUDE_PLUGIN_ROOT}/templates/three-forest/src/terrain.js`.
   - Unity: URP/Lit, normal maps imported as type Normal map, sRGB off on data maps.
   - Unreal: ORM sampler into Ambient Occlusion, Roughness, Metallic; blend with material
     functions or Landscape layers.
6. Check under the same HDR sky at noon and at grazing light: seams, visible tiling from
   10 m, plastic highlights, scale of the detail against a 1.8 m figure.

Noise for masks, height and variation: [references/noise.md](references/noise.md).
