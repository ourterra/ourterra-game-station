shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap;
// Blades take the color of the ground they stand on and bend in the wind. The instance color
// makes single blades lighter or darker.

#include "res://shaders/island_colors.gdshaderinc"

uniform float wind = 0.09;

varying vec3 tone;

void vertex() {
	vec3 root = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	float sway = sin(TIME * 1.7 + root.x * 0.6 + root.z * 0.4) + 0.4 * sin(TIME * 4.3 + root.x * 2.1);
	VERTEX.x += sway * wind * UV.y * UV.y;
	tone = grass_tone(root.xz) * COLOR.rgb;
}

void fragment() {
	ALBEDO = tone * mix(0.7, 1.9, UV.y);
	ROUGHNESS = 0.9;
	SPECULAR = 0.1;
	NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
}
