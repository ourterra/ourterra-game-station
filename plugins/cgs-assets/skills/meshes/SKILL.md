---
name: meshes
description: Generate low-poly trees, rocks, ferns and grass as GLB with LODs, ready for mass instancing.
argument-hint: "[kinds] [--variants 2]"
---

# Generate vegetation and rocks

Arguments: $ARGUMENTS

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/gen_meshes.py" all --out assets/models --variants 2
```

On Windows use `py -3` instead of `python3`.

Kinds: `spruce`, `pine`, `rock`, `fern`, `grass`. Trees and rocks also get `_lod1.glb`. Units are metres, Y up, pivot at the base. Shared textures go to `assets/textures` (missing ones are generated); `--embed` packs them inside each GLB; `--no-textures` exports geometry only.

Typical triangle counts: spruce 650–800 (LOD1 about 100), pine 360 (70), rock 1280 (320), fern 72, grass 8.

## Using them

- Instance them: Godot `MultiMeshInstance3D`, Unity GPU instancing or `Graphics.RenderMeshPrimitives`, Unreal Instanced/Hierarchical Instanced Static Mesh or Foliage, three.js `InstancedMesh`. See `cgs-graphics:forest`.
- Foliage materials are alpha-masked and double-sided with vertex colours. In engines that ignore vertex colours by default, enable them or the crowns look flat.
- Collision: use a capsule for the trunk and none for foliage.

Characters and props are not generated here: see `cgs-assets:sources` and `cgs-assets:ai-generation`.
