---
name: lighting-assets
description: Generate HDR skies (storm, sunset, clear, overcast) and movie-look color LUTs for each engine.
argument-hint: "[sky preset] [lut look]"
---

# Skies and colour grading assets

Arguments: $ARGUMENTS

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/gen_sky.py" --preset storm --out assets/sky --width 2048
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/gen_lut.py" storm --out assets/lut
```

On Windows use `py -3` instead of `python3`.

## Sky

Writes an equirectangular `.hdr`, a tone-mapped preview and a `.json` with `sun_direction` and colours. Presets: `storm`, `sunset`, `clear`, `overcast`. Options: `--azimuth`, `--elevation`, `--seed`, `--width` (4096 for close-up reflections).

An HDRI lights the scene from all sides but casts no sharp shadow. Add one directional light pointing along `sun_direction` from the JSON so shadows agree with the sky.

| Engine | Use |
|---|---|
| Godot | `PanoramaSkyMaterial` on the `Sky` of `WorldEnvironment`; ambient and reflections from Sky |
| Unity URP | Import as Cube map (latitude-longitude), Skybox/Cubemap material, then Lighting > Environment |
| Unreal | Import as texture cube; assign to a Sky Light (specified cubemap) and a sky sphere |
| three.js | `HDRLoader`, `mapping = THREE.EquirectangularReflectionMapping`, set `scene.environment` and `scene.background` |

Engines wrap panoramas with different zero directions: after import, rotate the sky until the sun disc and the shadow direction match.

## LUT

Looks: `neutral`, `storm` (teal and orange movie grade), `warm`, `cold`, `noir`.

| File | For |
|---|---|
| `<look>.cube` | three.js `LUTCubeLoader` + `LUTPass`, video editors |
| `<look>_godot.png` | Import as Texture3D with 32 horizontal slices, 1 vertical; set Environment > Adjustments > Color Correction |
| `<look>_unity.png` | Volume > Color Lookup; sRGB off, no compression; URP asset "LUT size" 32 |
| `<look>_unreal.png` | Texture group ColorLookupTable; Post Process Volume > Color Grading > Misc > Color Grading LUT |

LUTs act on the image **after** tone mapping. Check with `neutral` first: it must not change the picture. If it does, the import settings are wrong.
