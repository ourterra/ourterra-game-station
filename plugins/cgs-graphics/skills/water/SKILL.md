---
name: water
description: "Streams and pools: refraction, Fresnel reflections, depth colour, caustics."
argument-hint: "[water body]"
---

# Water

Arguments: $ARGUMENTS

A convincing water surface needs four things, in this order of impact:

1. **Fresnel**: reflection grows toward grazing angles. With IOR 1.333 the reflectance is
   about 2% straight down and near 100% at the horizon. Standard PBR shaders do this if
   roughness is low and there is something to reflect (sky, probe, screen-space).
2. **Refraction**: offset the view of the bottom by the wave normal, scaled by water depth,
   and reject samples in front of the surface (they smear foreground objects).
3. **Absorption**: deeper is darker and greener; the shore fades to transparent.
4. **Caustics**: a moving light pattern on the bed, only where water covers it, lit by the sun.

Waves: two or three scrolling normal layers at different scales and speeds; add rain rings
under rain. Geometry displacement only for water the camera stands next to.

| Engine | Start from |
|---|---|
| Godot 4 | spatial shader with `hint_screen_texture` and `hint_depth_texture`: `${CLAUDE_PLUGIN_ROOT}/templates/godot-forest/shaders/water.gdshader` |
| three.js | `MeshPhysicalMaterial` with `transmission` and `ior`, or transparent on weak targets: `${CLAUDE_PLUGIN_ROOT}/templates/three-forest/src/water.js` |
| Unity URP | Shader Graph with Scene Color and Scene Depth (enable Opaque and Depth Texture in the URP asset) |
| Unreal | Single Layer Water shading model (refraction, absorption and scattering built in) |

Caustics: project an animated pattern in the bed's material (see the terrain shaders of the
templates). Ray-traced caustics are not a realistic goal on mobile or web.

Check from a grazing and from a steep angle, at the shore line, and with an object half
submerged.
