---
name: grading
description: "Film look: tone mapping, exposure and colour grading with LUTs."
argument-hint: "[look]"
---

# Colour grading

Arguments: $ARGUMENTS

1. Fix lighting and exposure first. A LUT cannot repair a flat or clipped picture.
2. Tone map (AgX, or the filmic default in Unreal), then grade the display image.
3. Make LUTs with `ogs-assets:lighting-assets` (storm, warm, cold, noir, neutral as `.cube` and a
   PNG strip per engine), or grade a screenshot together with the neutral LUT in any editor
   and export the LUT. Test with `neutral` first: it must not change the picture.

| Engine | Apply | Import settings that matter |
|---|---|---|
| three.js | `LUTCubeLoader` + `LUTPass` after `OutputPass` | none |
| Godot | `adjustment_enabled` + `adjustment_color_correction` | `_godot.png` as Texture3D, 32 horizontal slices |
| Unity URP | Volume override Color Lookup, contribution 1 | sRGB off, no mipmaps, no compression; 1024x32 matches LUT size 32 |
| Unreal | Post Process Volume > Color Grading LUT | Texture Group ColorLookupTable, no mipmaps; 256x16 |

4. Add small film touches last and keep them optional: vignette, grain, slight bloom.

Check: skin tones and the player character stay readable, UI is not graded unless intended,
and the grade can be switched off for comparison. Display-space LUTs do not cover HDR
output; grade through the engine's HDR path for HDR targets.
