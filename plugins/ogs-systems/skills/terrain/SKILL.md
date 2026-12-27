---
name: terrain
description: "Terrain: heightfields, chunks, LOD, Terrain3D, voxels, Unity Terrain, Landscape."
argument-hint: "[world size or style]"
---

# Terrain

Arguments: $ARGUMENTS

Decide first: world size in metres, smallest detail, whether the player digs or builds, target
devices. Then:

| Need | Godot | Unity | Unreal | Web |
|---|---|---|---|---|
| Small fixed level | sculpted mesh | ProBuilder or mesh | modelling tools | glTF mesh |
| Large heightfield | Terrain3D (MIT) | Terrain + Terrain Tools | Landscape, World Partition | chunked grid |
| Caves, digging | Voxel Tools (godot_voxel, MIT) | custom or a voxel asset | voxel plugin | own marching cubes |
| Generated endless world | noise chunks in threads | Jobs + Burst | PCG framework | Web Workers |

Rules:

- Heightfield first; voxels cost much more memory and tooling and are only worth it when the
  ground changes.
- Chunk it (32-128 m). Load by distance, build meshes off the main thread, add to the scene on
  the main thread.
- LOD per chunk; hide seams with skirts or matching edge vertices.
- Collision only near things that can touch it.
- Materials by slope and height with a few textures and triplanar on cliffs; break tiling with
  a second scale of noise.
- Plants: instancing with per-chunk cells so whole cells can be culled
  (`ogs-graphics:forest`).

Generation: see `ogs-systems:procgen`. A working chunkless example with noise, a trail, wetness
and instanced vegetation is the forest template of `ogs-graphics:rainy-forest`.
