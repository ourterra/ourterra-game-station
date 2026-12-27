---
name: fog
description: Volumetric fog, ground mist and light shafts, with cheap fallbacks.
argument-hint: "[mood]"
---

# Fog and mist

Arguments: $ARGUMENTS

Fog gives depth: separate three layers, near clear, middle soft, far silhouettes.

1. Base: distance or height fog tinted to the horizon colour of the sky. Cheap, everywhere.
2. Ground mist: density `exp(-height_above_ground / falloff)`, broken by slowly drifting
   noise. Uniform mist looks like a dirty lens.
3. Light shafts: fog that samples the sun's shadow map and scatters forward (anisotropy
   about 0.5-0.8) toward the light.
4. Budget: ray-march at half resolution, fewer steps on weak targets, off on the lowest tier.

| Engine | Volumetric | Fallback |
|---|---|---|
| Godot Forward+ | `Environment.volumetric_fog_*`, `FogVolume` with a fog shader for patches | `Environment` fog with height falloff |
| three.js | custom half-resolution pass with scene depth and sun shadow | `FogExp2` |
| Unity 6.7 URP | no built-in volumetric fog; a full-screen pass or a reviewed third-party renderer feature | built-in distance fog |
| Unreal | Exponential Height Fog with Volumetric Fog, Local Fog Volumes, per-light scattering | height fog without volumetrics |

Tested code: `${CLAUDE_PLUGIN_ROOT}/templates/godot-forest/shaders/mist.gdshader` and
`${CLAUDE_PLUGIN_ROOT}/templates/three-forest/src/fog.js`.

Check at noon and against the sun: foreground stays crisp, far objects fade to the horizon
colour, no banding, no halos around near objects from the half-resolution upsample.
