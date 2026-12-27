# Procedural noise

| Noise | Looks like | Use it for |
|---|---|---|
| Value | soft blocks | cheap masks, variation per object |
| Gradient (Perlin) or simplex | smooth hills | terrain, wind, smoke |
| Worley (cellular) | cells, cracks | bark, stones, leather grain, caustic-like nets |
| fBm (octaves of any of these) | natural detail at every scale | almost everything |
| Domain warping (noise displaces the input of noise) | flowing, eroded shapes | moss, mud ripples, clouds |

Ground rules:

- Seed everything and store the seed with the asset.
- Textures that must tile need periodic noise: wrap the lattice indices at the period.
- Octaves above the pixel size only add shimmer: stop at about two texels.
- Bake to a texture what does not change at run time.

The texture, sky and audio generators of `cgs-assets` share `scripts/cgs_noise.py`
(periodic value noise, fBm, Worley), so results are reproducible from a seed.

## Built in

| Engine | Noise |
|---|---|
| Godot 4 | `FastNoiseLite` (simplex, cellular, Perlin, value), `NoiseTexture2D` for materials |
| Unity | `Mathf.PerlinNoise`, `Unity.Mathematics.noise` in jobs, Shader Graph noise nodes |
| Unreal | `Noise` and `VectorNoise` material expressions |
| three.js | `ImprovedNoise` and `SimplexNoise` in `three/addons/math/`; own GLSL in shaders |

## Godot: seeded fBm and cellular noise

```gdscript
extends Node
## Height in metres at a world position, with a ridged cellular detail layer.

var hills := FastNoiseLite.new()
var cracks := FastNoiseLite.new()


func _ready() -> void:
	hills.seed = 7
	hills.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	hills.fractal_type = FastNoiseLite.FRACTAL_FBM
	hills.fractal_octaves = 4
	hills.frequency = 0.02
	cracks.seed = 11
	cracks.noise_type = FastNoiseLite.TYPE_CELLULAR
	cracks.cellular_return_type = FastNoiseLite.RETURN_DISTANCE2_SUB
	cracks.frequency = 0.35


func height_at(x: float, z: float) -> float:
	return hills.get_noise_2d(x, z) * 6.0 - maxf(0.0, 0.2 - cracks.get_noise_2d(x, z)) * 0.4
```

## Shader: periodic value noise with domain warping

```gdshader
shader_type spatial;

uniform float period = 8.0;
uniform vec3 dark : source_color = vec3(0.12, 0.08, 0.05);
uniform vec3 light : source_color = vec3(0.34, 0.27, 0.2);

float hash(vec2 cell) {
	vec3 p = fract(vec3(cell.xyx) * 0.1031);
	p += dot(p, p.yzx + 33.33);
	return fract((p.x + p.y) * p.z);
}

// Tiles every `wrap` cells because the lattice indices wrap.
float value_noise(vec2 p, float wrap) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	float a = hash(mod(i, wrap));
	float b = hash(mod(i + vec2(1.0, 0.0), wrap));
	float c = hash(mod(i + vec2(0.0, 1.0), wrap));
	float d = hash(mod(i + vec2(1.0, 1.0), wrap));
	return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}

float fbm(vec2 p, float wrap) {
	float sum = 0.0;
	float amplitude = 0.5;
	for (int octave = 0; octave < 4; octave++) {
		sum += amplitude * value_noise(p, wrap);
		p *= 2.0;
		wrap *= 2.0;
		amplitude *= 0.5;
	}
	return sum / 0.9375;
}

void fragment() {
	vec2 p = UV * period;
	vec2 warp = vec2(fbm(p + vec2(5.2, 1.3), period), fbm(p + vec2(1.7, 9.2), period));
	float n = fbm(p + warp * 2.0, period);
	ALBEDO = mix(dark, light, smoothstep(0.3, 0.7, n));
	ROUGHNESS = mix(0.85, 0.6, n);
}
```
