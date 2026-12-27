---
name: weather
description: Rain, wet surfaces, puddles, lightning and wind that hold up in motion.
argument-hint: "[weather]"
---

# Weather

Arguments: $ARGUMENTS

Rain that only falls reads as noise on the screen. Wetness sells it: build in this order.

1. Wet surfaces: darken albedo (about 0.6-0.85 of dry), lower roughness, keep a little
   variation so drained patches stay dull. Porous materials darken more than metal or stone.
2. Puddles: a mask from height or noise, flattened normal, roughness near 0.02, and sky or
   probe reflections. Leave dry islands, or a path turns into a river.
3. Rings: drop ripples as a normal offset only inside the puddle mask.
4. Falling rain: camera-attached volume of stretched quads, wrapped in the vertex shader.
   Low alpha, lit by the sky colour, no shadows. Count scales with the quality tier.
5. Lightning: two short pulses, a cool colour rather than the sun colour, thunder delayed
   by one to three seconds. Offer a setting to switch flashes off (photosensitivity).
6. Wind: one global direction and gust curve shared by plants, rain and sound.
7. Sound: a loop for rain and wind, one-shots for thunder and wet footsteps.

Tested implementations: `${CLAUDE_PLUGIN_ROOT}/templates/three-forest/src/` (`terrain.js`,
`rain.js`, `vegetation.js`) and `${CLAUDE_PLUGIN_ROOT}/templates/godot-forest/shaders/`
(`terrain.gdshader`, `rain.gdshader`, `foliage.gdshader`).

Unity: rain with VFX Graph or a particle system, wetness as a global shader value in Shader
Graph, puddles by vertex colour or a mask. Unreal: Niagara for rain, a material function for
wetness driven by a Material Parameter Collection.

Check in motion, not on a still: does the rain read against the dark parts, do puddles
mirror what stands behind them, is the frame time still inside the budget?
