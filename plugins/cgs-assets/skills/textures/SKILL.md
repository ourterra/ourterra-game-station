---
name: textures
description: Generate tileable PBR textures (bark, mud, leather, rock, moss) and alpha foliage cards offline.
argument-hint: "[materials] [--size 1024]"
---

# Generate textures

Arguments: $ARGUMENTS

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/gen_textures.py" all --out assets/textures --size 1024
```

Needs Python 3.9+ with numpy and Pillow (`pip install numpy pillow`). On Windows use `python` instead of `python3`.

| Output | Content |
|---|---|
| `<name>_albedo.png` | Base colour, sRGB; cards (needles, fern, grass) carry alpha |
| `<name>_normal.png` | Normal map, OpenGL convention (+Y). `--directx` flips it for Unreal |
| `<name>_orm.png` | R = ambient occlusion, G = roughness, B = metallic (glTF, Godot, Unreal) |
| `<name>_height.png` | Height for parallax or terrain blending |
| `mud_wetness.png` | Puddle and damp mask for rain shaders |

Options: `--seed` for a different variation, `--size` power of two up to 4096, `--unity` adds URP metallic-smoothness and AO maps.

## Import settings

- Albedo is sRGB; normal, ORM, height and wetness are **linear** data.
- Godot: ORM goes into `ORMMaterial3D`, or set roughness texture channel to Green and AO to Red. Mark the normal map as such in the Import dock.
- Unity URP: use `--unity`; set the normal map type, and turn sRGB off for data maps.
- Unreal: generate with `--directx`; set ORM to "Masks" compression with sRGB off.
- three.js: `albedo.colorSpace = THREE.SRGBColorSpace`; use the ORM for `aoMap`, `roughnessMap` and `metalnessMap`.

## Check

Open the images. Tile one 2×2 to confirm there is no seam. If a material needs a different character, change the colours or noise frequencies in a copy of the script inside the project, not in the plugin.

The generator covers these materials only. For anything else use `cgs-assets:sources` or `cgs-assets:ai-generation`; do not present a recoloured rock as wood.
