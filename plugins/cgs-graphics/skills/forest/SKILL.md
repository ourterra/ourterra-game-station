---
name: forest
description: "Instanced forests and vegetation: LOD, culling, wind, foliage shading."
argument-hint: "[area and species]"
---

# Forests and vegetation

Arguments: $ARGUMENTS

1. A few good models beat many weak ones: 2-3 variants per species with a low-detail copy
   each. `cgs-assets:meshes` generates conifers, rocks, ferns and grass with LOD1.
2. Instance them; never one node per plant.

| Engine | Instancing | Far distance |
|---|---|---|
| Godot | `MultiMeshInstance3D` per tile, `visibility_range_*` for LOD | lower LOD, then fog |
| three.js | `InstancedMesh` per tile, swap LOD per tile | lower LOD, impostor cards |
| Unity | GPU Resident Drawer or Terrain trees, LODGroup | LOD cross-fade, billboards |
| Unreal | Foliage tool or PCG with ISM; Nanite for dense meshes | Nanite, World Partition HLOD |

3. Tile the world (20-30 m tiles) so whole tiles are culled and switch detail.
4. Place with noise: clusters and clearings, varied scale, rotation and tint; keep crowns off
   paths, scaled by tree size; more density near the camera paths, thinner far away.
5. Foliage shading: alpha cut-out (not blending), normals pointing outward on both faces,
   mip-level alpha boost so far cards do not turn see-through, wind in the vertex shader.
6. Overdraw is the usual limit on phones: fewer, larger cards; no shadows for grass; shorter
   draw distance for small plants.

Working code: `${CLAUDE_PLUGIN_ROOT}/templates/three-forest/src/vegetation.js`,
`${CLAUDE_PLUGIN_ROOT}/templates/godot-forest/scripts/vegetation.gd` and `shaders/foliage.gdshader`.

Check draw calls and triangles with the engine's profiler at the densest spot.
