// Colors of the island from the world position, shared by the ground and the grass on it.

const vec3 GRASS = vec3(0.075, 0.17, 0.042);
const vec3 DRY = vec3(0.24, 0.235, 0.055);
const vec3 EARTH = vec3(0.155, 0.083, 0.045);

float hash(vec2 p) {
	p = fract(p * vec2(0.3183099, 0.3678794));
	p += dot(p, p.yx + 19.19);
	return fract((p.x + p.y) * p.x * 43.7585);
}

float noise(vec2 p) {
	vec2 cell = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(cell), hash(cell + vec2(1.0, 0.0)), f.x),
			mix(hash(cell + vec2(0.0, 1.0)), hash(cell + vec2(1.0, 1.0)), f.x), f.y);
}

float broad_noise(vec2 p) {
	return noise(p * 0.35) * 0.65 + noise(p * 1.3) * 0.35;
}

float earth_amount(vec2 p) {
	return smoothstep(0.64, 0.76, noise(p * 0.55 + 31.0));
}

vec3 grass_tone(vec2 p) {
	return mix(GRASS, DRY, smoothstep(0.35, 0.8, broad_noise(p)));
}
