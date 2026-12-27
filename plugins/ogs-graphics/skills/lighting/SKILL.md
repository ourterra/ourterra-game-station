---
name: lighting
description: HDRI sky, sun and soft shadows, reflections and global illumination.
argument-hint: "[scene or mood]"
---

# Lighting

Arguments: $ARGUMENTS

Order of work: sky first (it lights everything), then one sun, then shadows, then indirect
light, then exposure and tone mapping. Judge after each step, with grading off.

## 1. HDR sky

Get an equirectangular `.hdr`: `ogs-assets:lighting-assets` generates storm, overcast,
sunset and clear skies with a JSON of sun direction and colours; Poly Haven has CC0 captures.
Read the sun direction from that JSON instead of guessing, so shadows match the clouds.

- Godot: `Sky` with `PanoramaSkyMaterial`; ambient and reflected light from the sky.
  Trap for web and Compatibility builds (measured on 4.8): sky shader output is read as sRGB
  there, so an HDR panorama looks far too dark and barely lights the scene. Use a sky shader
  that encodes to sRGB under `#if CURRENT_RENDERER == RENDERER_COMPATIBILITY`
  (see `shaders/sky.gdshader` in the rainy-forest template).
- three.js: `HDRLoader`, `mapping = EquirectangularReflectionMapping`, set as `scene.environment`
  and `scene.background`; tune `environmentIntensity`.
- Unity: material with shader `Skybox/Panoramic` as the Skybox Material in Lighting settings.
- Unreal: Sky Light with source `SLS Specified Cubemap`, or the HDRI Backdrop plugin.

## 2. Sun and soft shadows

One directional light casts shadows; keep the others shadowless. Fit the shadow distance to
what the camera needs: a shorter distance means sharper shadows.

- Godot: `shadow_blur`; on Forward+ `light_angular_distance` about 0.5-2 degrees gives
  penumbrae that widen with distance.
- three.js: `PCFShadowMap` (`PCFSoftShadowMap` was removed), or `VSMShadowMap` with
  `shadow.radius`; tighten the light's shadow camera; `SunLight` from the addons does cascades.
- Unity: Soft Shadows on in the URP asset and on the light.
- Unreal: Virtual Shadow Maps; the light's Source Angle sets the penumbra.

## 3. Indirect light (global illumination)

| Need | Godot | Unity URP | Unreal | three.js |
|---|---|---|---|---|
| Static, mobile friendly | `LightmapGI` | baked lightmaps, Adaptive Probe Volumes | Lightmass | baked lightmaps |
| Fully dynamic | SDFGI, VoxelGI (Forward+) | Surface Cache GI | Lumen | none; fake with hemisphere and probes |
| Reflections | `ReflectionProbe`, SSR (Forward+) | reflection probes, SSR | Lumen | environment map, probes |

A reflection probe inside a room or under canopy stops the sky from shining where it cannot.

## 4. Exposure and tone mapping

Use AgX (Godot, three.js, Unity 6.7) or the filmic default (Unreal), set exposure by the
mid grey of the ground, and only then grade (`ogs-graphics:grading`).

Check: the sun side and the shade side differ; contact points are dark; nothing is pure
black or clipped white except the sun. Screenshot before and after each change.
