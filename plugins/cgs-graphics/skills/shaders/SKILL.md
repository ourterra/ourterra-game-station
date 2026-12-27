---
name: shaders
description: "Write and debug shaders: Godot, three.js, Unity, Unreal; mobile cost and common faults."
argument-hint: "[effect or bug]"
---

# Shaders

Arguments: $ARGUMENTS

1. Name the effect, the object it goes on, the renderer and the weakest device. Check whether a
   material setting already does it.
2. Change one thing at a time and look at it: output the value itself as colour
   (`ALBEDO = vec3(value)`) to debug masks, normals and UVs.

| Engine | Write in | Note |
|---|---|---|
| Godot 4 | `.gdshader` or visual shader | the Compatibility renderer (web) lacks some Forward+ features |
| three.js | `onBeforeCompile`, `ShaderMaterial` or TSL | keep lighting by patching a standard material |
| Unity 6 (URP) | Shader Graph or HLSL | keep material properties in one constant buffer for the SRP Batcher |
| Unreal 5 | Material Editor, custom HLSL nodes sparingly | material instances for variants; watch instruction count |

Cost rules: fill rate matters most on phones (transparency, overdraw, full-screen effects);
limit texture samples; compute in the vertex stage what varies slowly; avoid per-pixel loops;
compile shaders before they are first seen to prevent stutter.

Common faults: wrong colour space on a texture, normals not renormalised, depth not reversed
where the engine reverses it, UVs in the wrong space, sorting of transparent surfaces.

Godot 4 example, dissolve with a glowing edge:

```gdshader
shader_type spatial;
render_mode cull_disabled;

uniform vec4 albedo_color : source_color = vec4(0.55, 0.45, 0.35, 1.0);
uniform sampler2D noise_texture : filter_linear_mipmap, repeat_enable;
uniform float progress : hint_range(0.0, 1.0) = 0.0;
uniform float edge_width : hint_range(0.0, 0.2) = 0.05;
uniform vec4 edge_color : source_color = vec4(1.0, 0.5, 0.1, 1.0);

void fragment() {
	float noise = texture(noise_texture, UV).r;
	float cut = progress * (1.0 + edge_width);
	if (noise < cut - edge_width) {
		discard;
	}
	float edge = 1.0 - smoothstep(cut - edge_width, cut, noise);
	ALBEDO = albedo_color.rgb;
	EMISSION = edge_color.rgb * edge * step(0.001, progress) * 3.0;
}
```

Water, rain, foliage wind, fog and grading have their own skills in this plugin.
