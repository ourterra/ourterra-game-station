---
name: textures
description: Generate PBR surfaces (nature, walls, roofs, wood, metal), foliage cards and smoke or fire flipbooks offline.
argument-hint: "[materials or effects] [--size 1024]"
---

# Generate textures and effect sheets

Arguments: $ARGUMENTS

Needs Python 3.9+ with numpy and Pillow (`pip install numpy pillow`). On Windows use `py -3` instead of `python3`.

## Surfaces

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/gen_textures.py" buildings --out assets/textures --size 1024
```

| Group | Materials |
|---|---|
| `nature` | `bark`, `mud`, `leather`, `rock`, `moss`; cards with alpha: `needles`, `fern`, `grass` |
| `buildings` | `brick`, `stone`, `plaster`, `slate`, `cobble`, `planks` (painted), `wood` (bare), `metal` (painted, rusty), `iron` |

Name single materials, a group or `all`. Every material tiles.

| Output | Content |
|---|---|
| `<name>_albedo.png` | Base colour, sRGB; cards carry alpha |
| `<name>_normal.png` | Normal map, OpenGL convention (+Y). `--directx` flips it for Unreal |
| `<name>_orm.png` | R = ambient occlusion, G = roughness, B = metallic (glTF, Godot, Unreal) |
| `<name>_height.png` | Height for parallax or terrain blending |
| `mud_wetness.png` | Puddle and damp mask for rain shaders |

Options: `--seed` for a different variation, `--size` power of two up to 4096, `--color "#a8503c"` for `plaster`, `planks` and `metal`, `--unity` adds URP metallic-smoothness and AO maps.

**Scale**: a building surface covers 2 m x 2 m. Set texture coordinates to metres divided by 2, or bricks end up as big as doors. Wood grain and rain marks run down the picture.

### Import settings

- Albedo is sRGB; normal, ORM, height and wetness are **linear** data.
- Godot: ORM goes into `ORMMaterial3D`, or set roughness texture channel to Green and AO to Red. Mark the normal map as such in the Import dock.
- Unity URP: use `--unity`; set the normal map type, and turn sRGB off for data maps.
- Unreal: generate with `--directx`; set ORM to "Masks" compression with sRGB off.
- three.js: `albedo.colorSpace = THREE.SRGBColorSpace`; use the ORM for `aoMap`, `roughnessMap` and `metalnessMap`.

## Effects

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/gen_flipbooks.py" smoke fire explosion dust sparks --out assets/effects
```

Each effect is a sheet of 64 frames (8 by 8) and a JSON file that says how to play it; `fire` repeats without a jump. `--frame 64`, `128` (default) or `256` sets the size of a frame. A fluid simulation makes the frames, about ten seconds per effect. Code that plays them in Godot and three.js, and the settings for other engines: `ogs-systems:vfx`.

## A complete example

`${CLAUDE_PLUGIN_ROOT}/templates/godot-street` is a small Godot scene made only of generated surfaces, props and effects. Its `street.gd` shows how to keep the scale of surfaces, tint smoke and place lights; its README lists the commands.

## Check

Open the images. Tile a surface 2×2 to confirm there is no seam, and look at it from game distance: if the repeat shows on a large wall, break it up with a second material, dirt or props. If a material needs a different character, change the colours or noise frequencies in a copy of the script inside the project, not in the plugin.

The generators cover these materials and effects only. For anything else use `ogs-assets:sources` or `ogs-assets:ai-generation`; do not present a recoloured rock as concrete.
