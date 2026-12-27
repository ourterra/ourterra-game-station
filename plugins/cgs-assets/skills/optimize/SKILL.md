---
name: optimize
description: Shrink 3D models and textures (glTF-Transform, meshopt, KTX2), make LODs and check budgets.
argument-hint: "<file or folder>"
---

# Optimize assets

Arguments: $ARGUMENTS

Measure first, then change. Keep originals; write optimized copies to a separate folder.

## Inspect

```bash
npx --yes @gltf-transform/cli@4 inspect model.glb
```

Look at triangles, draw calls (primitives), texture sizes and GPU memory.

## Reduce

```bash
npx --yes @gltf-transform/cli@4 optimize model.glb model.opt.glb --compress meshopt --texture-compress webp --texture-size 1024
```

- `optimize` simplifies geometry by default; add `--simplify false` when the shape must not change, and check instancing-ready files with `--join false --flatten false` if nodes are addressed by name.
- `--compress meshopt` needs a meshopt decoder at load time (three.js: `MeshoptDecoder`; Godot, Unity and Unreal importers differ: test the import, or use `--compress false` for them).
- `--texture-compress ktx2` saves GPU memory but needs KTX-Software (`ktx`) installed. WebP only saves download size.
- LOD: `npx --yes @gltf-transform/cli@4 simplify in.glb out_lod1.glb --ratio 0.3 --error 0.01`. Godot and Unreal can generate LODs on import instead.

## Textures

Power-of-two sizes, one ORM map instead of three greyscale files, no 4K for objects that cover a few hundred pixels. Compare against the texture budget in `design/performance-budget.md`.

## Report

Before and after: file size, triangles, texture memory. Open or render the result; simplification can eat thin foliage and hard edges.
