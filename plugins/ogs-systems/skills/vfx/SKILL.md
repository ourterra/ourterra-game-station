---
name: vfx
description: "Effects and particles: GPUParticles, VFX Graph, Niagara, Effekseer, budgets."
argument-hint: "[effect]"
---

# Visual effects

Arguments: $ARGUMENTS

Describe the effect in time first: anticipation, impact, decay, in seconds. Then build the
layers: flash, main shape, debris, smoke, light, sound, camera response.

| Engine | Tools |
|---|---|
| Godot 4 | `GPUParticles3D`/`2D` with `ParticleProcessMaterial`; Compatibility (web) has no particle trails or `emit_particle()` |
| Unity 6 | Particle System (runs everywhere), VFX Graph (needs compute shaders) |
| Unreal 5 | Niagara |
| Web | `Points` or `InstancedMesh` with a custom shader |
| Across engines | Effekseer (MIT editor and runtimes for Godot, Unity, Unreal; the web runtime is old) |

Budget:

- Overdraw is the cost, not the particle count: small quads, trimmed to the shape, short
  lifetimes, few large transparent layers.
- Pool and reuse emitters; warm them up so the first shot does not stutter.
- Flipbook textures give more detail than more particles. `ogs-assets:textures` generates smoke,
  fire, explosion, dust and sparks; [references/flipbooks.md](references/flipbooks.md) plays them in
  Godot, three.js and other engines.
- Scale by quality tier; the effect must still read with half the particles.

Accessibility: no more than three flashes per second, and offer a "reduce flashing" and a
"screen shake off" setting.

Test: trigger twenty at once on the weakest target device and watch frame time.
