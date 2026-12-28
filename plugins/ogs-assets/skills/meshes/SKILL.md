---
name: meshes
description: Generate trees, rocks, plants and props (barrel, crate, pipe, lamp, fence, bench) as GLB with LODs.
argument-hint: "[kinds] [--variants 2]"
---

# Generate plants, rocks and props

Arguments: $ARGUMENTS

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/gen_meshes.py" props --out assets/models --variants 2
```

Needs Python 3.9+ with numpy and Pillow. On Windows use `py -3` instead of `python3`.

| Group | Kinds | Triangles (LOD1) |
|---|---|---|
| `nature` | `spruce`, `pine`, `rock`, `fern`, `grass` | 650–800 (100), 360 (70), 1280 (320), 72, 8 |
| `props` | `barrel`, `crate`, `pipe`, `lamp`, `fence`, `bench` | 1480 (180), 2700 (410), 810–1080 (220–320), 850 (440), 710 (180), 710 (180) |

Name single kinds, a group or `all`. Everything except fern and grass also gets `_lod1.glb`. Units are metres, Y up, the pivot is on the ground. Shared textures go to `assets/textures` (missing ones are generated); `--embed` packs them inside each GLB; `--no-textures` exports geometry only.

A Godot scene that uses the props: `${CLAUDE_PLUGIN_ROOT}/templates/godot-street`.

## Using them

- Instance them: Godot `MultiMeshInstance3D`, Unity GPU instancing or `Graphics.RenderMeshPrimitives`, Unreal Instanced/Hierarchical Instanced Static Mesh or Foliage, three.js `InstancedMesh`. See `ogs-graphics:forest`.
- Vertex colours hold depth and contact shadows. In engines that ignore them by default, enable them or crowns and props look flat.
- Foliage materials are alpha-masked and double-sided.
- `pipe`: odd variants are straight, 2 m long, even variants are elbows. `fence` is one 2 m piece with one post, so pieces join end to end; close the row with a post of its own.
- `lamp` has a glowing glass but no light: add one at 3.2 m, and switch most lamps to glow only.
- Another colour of paint: `gen_textures.py metal --color "#7a2e24" --out assets/textures` replaces the shared texture.
- Collision: a box or cylinder for props, a capsule for the trunk, none for foliage.

Buildings and characters are not generated here: see `ogs-assets:sources` and `ogs-assets:ai-generation`. For a hero prop that players study up close, use an artist's model.
