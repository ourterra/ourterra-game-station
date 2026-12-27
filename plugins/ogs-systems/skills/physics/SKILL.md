---
name: physics
description: "Physics with Jolt or built-in engines: layers, stability, tunnelling, determinism."
argument-hint: "[problem]"
---

# Physics

Arguments: $ARGUMENTS

| Engine | 3D physics | Notes |
|---|---|---|
| Godot 4.4+ | Jolt built in: Project Settings > Physics > 3D > Physics Engine = `Jolt Physics` (default for new projects) | some joint softness properties are ignored under Jolt |
| Unity 6 | PhysX for GameObjects; Unity Physics or Havok for DOTS | keep one per project |
| Unreal 5 | Chaos | substepping in project physics settings |
| Web | `jolt-physics` (Jolt compiled to WebAssembly) or `@dimforge/rapier3d-compat` | step it from your own fixed loop |

Set up before the first collider:

1. Name the layers and the matrix (player, enemy, world, pickup, projectile, trigger).
2. Scale: one unit is one metre; gravity and jump height follow from design numbers.
3. Character controllers are kinematic (`CharacterBody3D`, Unity `CharacterController` or
   kinematic body); do not drive them with forces unless the game is about that.
4. Move bodies in the fixed step; interpolate visuals (Godot `physics/common/physics_interpolation`,
   Unity Rigidbody interpolation).

When something misbehaves:

| Symptom | Look at |
|---|---|
| Fast objects pass through walls | continuous collision (Godot `continuous_cd`, Unity collision detection mode, Unreal CCD), thicker walls, ray sweep for bullets |
| Jitter or sinking stacks | mass ratios above 10:1, too small shapes, solver iterations, tick rate |
| Bumps on flat floors | internal edges of triangle meshes; merge shapes or use a heightfield |
| Different results per machine | floating point and variable steps; lockstep needs a deterministic engine build |

Test with a scripted scene that drops, stacks and shoots, run at 30 and 144 fps.
