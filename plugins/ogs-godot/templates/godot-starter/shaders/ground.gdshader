shader_type spatial;
// Grass, earth and a sandy rim from the world position: no texture needed, no visible tiling.

#include "res://shaders/island_colors.gdshaderinc"

uniform vec3 sand_color : source_color = vec3(0.86, 0.7, 0.48);
uniform float island_radius = 20.0;

varying vec3 world_position;

void vertex() {
	world_position = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 p = world_position.xz;
	vec3 color = mix(grass_tone(p), EARTH, earth_amount(p) * 0.85);
	float rim = length(p) + (broad_noise(p) - 0.5) * 2.2;
	color = mix(color, sand_color, smoothstep(island_radius - 2.2, island_radius - 0.9, rim));
	ALBEDO = color * (0.82 + 0.36 * noise(p * 6.0));
	ROUGHNESS = 0.95;
	SPECULAR = 0.15;
}
