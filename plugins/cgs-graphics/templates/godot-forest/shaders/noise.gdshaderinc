// Procedural noise shared by the shaders. trail_x and stream_z match scripts/world.gd.

float hash12(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * 0.1031);
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.x + p3.y) * p3.z);
}

float hash13(vec3 p) {
	vec3 p3 = fract(p * 0.1031);
	p3 += dot(p3, p3.zyx + 31.32);
	return fract((p3.x + p3.y) * p3.z);
}

float noise2(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash12(i), hash12(i + vec2(1.0, 0.0)), f.x),
			mix(hash12(i + vec2(0.0, 1.0)), hash12(i + vec2(1.0, 1.0)), f.x), f.y);
}

float noise3(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	float a = mix(mix(hash13(i), hash13(i + vec3(1.0, 0.0, 0.0)), f.x),
			mix(hash13(i + vec3(0.0, 1.0, 0.0)), hash13(i + vec3(1.0, 1.0, 0.0)), f.x), f.y);
	float b = mix(mix(hash13(i + vec3(0.0, 0.0, 1.0)), hash13(i + vec3(1.0, 0.0, 1.0)), f.x),
			mix(hash13(i + vec3(0.0, 1.0, 1.0)), hash13(i + vec3(1.0, 1.0, 1.0)), f.x), f.y);
	return mix(a, b, f.z);
}

float fbm2(vec2 p) {
	float sum = 0.0;
	float amplitude = 0.5;
	for (int i = 0; i < 4; i++) {
		sum += amplitude * noise2(p);
		p = p * 2.03 + 17.1;
		amplitude *= 0.5;
	}
	return sum / 0.9375;
}

// Slope of the rings left by raindrops: every cell spawns one drop per cycle.
vec2 rain_ripples(vec2 p, float time) {
	vec2 slope = vec2(0.0);
	vec2 cell = floor(p * 4.0);
	for (int j = -1; j <= 1; j++) {
		for (int i = -1; i <= 1; i++) {
			vec2 c = cell + vec2(float(i), float(j));
			vec2 centre = (c + vec2(hash12(c + 7.1), hash12(c + 3.7))) / 4.0;
			float age = fract(time * 0.85 + hash12(c));
			vec2 d = p - centre;
			float dist = length(d);
			float x = dist - age * 0.2;
			float ring = sin(x * 110.0) * exp(-x * x * 1400.0) * (1.0 - age) * (1.0 - age);
			if (dist > 0.001) {
				slope += d / dist * ring * 0.22;
			}
		}
	}
	return slope;
}

float trail_x(float z) {
	return 5.5 * sin(z * 0.045) + 2.2 * sin(z * 0.117 + 1.3);
}

float stream_z(float x) {
	return -18.0 + 3.0 * sin(x * 0.071) + 1.2 * sin(x * 0.19);
}
