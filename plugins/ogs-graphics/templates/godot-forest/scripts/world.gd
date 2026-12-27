class_name World
extends RefCounted
## The shape of the world: one winding trail that fords a shallow stream.
## Terrain, vegetation, camera and shaders all use these functions.

const SIZE := 200.0
const STREAM_HALF_WIDTH := 2.6

static var _noise: Dictionary = {}
static var _water_level := INF


static func fbm(x: float, z: float, seed_value: int, octaves: int = 4) -> float:
	## Fractal noise in 0..1, one cached generator per seed.
	var key := seed_value * 16 + octaves
	if not _noise.has(key):
		var generator := FastNoiseLite.new()
		generator.noise_type = FastNoiseLite.TYPE_VALUE_CUBIC
		generator.seed = seed_value
		generator.frequency = 1.0
		generator.fractal_octaves = octaves
		_noise[key] = generator
	return clampf((_noise[key] as FastNoiseLite).get_noise_2d(x, z) * 0.7 + 0.5, 0.0, 1.0)


static func trail_x(z: float) -> float:
	return 5.5 * sin(z * 0.045) + 2.2 * sin(z * 0.117 + 1.3)


static func stream_z(x: float) -> float:
	return -18.0 + 3.0 * sin(x * 0.071) + 1.2 * sin(x * 0.19)


static func trail_height(z: float) -> float:
	return (fbm(trail_x(z) * 0.018, z * 0.018, 11, 3) - 0.5) * 9.0


static func water_level() -> float:
	if is_inf(_water_level):
		_water_level = trail_height(stream_z(trail_x(-18.0))) - 0.15
	return _water_level


static func height(x: float, z: float) -> float:
	var level := water_level()
	var h := (fbm(x * 0.018, z * 0.018, 11, 4) - 0.5) * 9.0 + (fbm(x * 0.11, z * 0.11, 5, 3) - 0.5) * 0.5
	var to_trail := absf(x - trail_x(z))
	h += (trail_height(z) - 0.12 - h) * (1.0 - smoothstep(1.2, 4.0, to_trail))
	var to_stream := absf(z - stream_z(x))
	var valley := 1.0 - smoothstep(3.5, 13.0, to_stream)
	h += (level + 0.2 + (fbm(x * 0.3, z * 0.3, 3, 2) - 0.5) * 0.15 - h) * valley
	var channel := 1.0 - smoothstep(0.8, 2.4, to_stream)
	h += (level - 0.3 + (fbm(x * 0.7, z * 0.7, 8, 3) - 0.5) * 0.2 - h) * channel
	var rut := exp(-pow((to_trail - 0.62) / 0.22, 2.0))
	return h - 0.06 * rut * (1.0 - valley)
