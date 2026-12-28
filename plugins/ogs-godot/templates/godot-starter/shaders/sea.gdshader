shader_type spatial;
render_mode shadows_disabled;
// Three scrolling waves, the sky's color towards the horizon and foam around the island.

uniform vec3 deep_color : source_color = vec3(0.07, 0.25, 0.37);
uniform vec3 horizon_color : source_color = vec3(0.74, 0.47, 0.38);
uniform vec3 foam_color : source_color = vec3(1.0, 0.93, 0.86);
uniform float island_radius = 18.0;

varying vec3 world_position;

void vertex() {
	world_position = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

vec2 slope(vec2 p, vec2 direction, float length_m, float speed) {
	return direction * cos(dot(p, direction) * TAU / length_m + TIME * speed);
}

void fragment() {
	vec2 p = world_position.xz;
	float away = length(p - CAMERA_POSITION_WORLD.xz);
	vec2 waves = slope(p, vec2(0.8, 0.6), 5.3, 1.1) + slope(p, vec2(-0.5, 0.86), 3.1, 1.6)
			+ slope(p, vec2(0.96, -0.28), 1.7, 2.3) * 0.7;
	waves *= 0.05 * exp(-away * 0.025);  // far waves would only flicker
	vec3 normal = normalize(vec3(-waves.x, 1.0, -waves.y));
	NORMAL = normalize((VIEW_MATRIX * vec4(normal, 0.0)).xyz);
	float mirror = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	float edge = length(p) - island_radius - 0.35 * sin(atan(p.y, p.x) * 9.0 + TIME * 0.8) - 0.3 * sin(TIME * 1.3);
	float foam = smoothstep(1.2, 0.2, abs(edge - 0.6));
	ALBEDO = mix(mix(deep_color, horizon_color, mirror * 0.9), foam_color, foam * 0.6);
	ROUGHNESS = 0.4;
	SPECULAR = 0.35;
}
