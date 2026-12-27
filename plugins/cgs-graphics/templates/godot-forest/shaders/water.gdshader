// Stream water: refraction from the screen texture, absorption by depth, and
// Fresnel reflections from the reflection probe and sky.
shader_type spatial;
render_mode depth_draw_opaque, cull_back;

#include "noise.gdshaderinc"

uniform sampler2D screen_texture : hint_screen_texture, repeat_disable, filter_linear_mipmap;
uniform sampler2D depth_texture : hint_depth_texture, repeat_disable, filter_nearest;
uniform vec3 water_tint : source_color = vec3(0.55, 0.66, 0.45);
uniform float refraction = 0.03;

varying vec3 world_position;

void vertex() {
	world_position = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float waves(vec2 p, float t) {
	return noise2(p * 1.7 + vec2(-t * 0.6, 0.0)) * 0.045 + noise2(p * 4.1 + vec2(-t * 1.1, t * 0.2)) * 0.012;
}

// View-space position of whatever is already drawn behind a screen point.
vec3 view_position(vec2 uv, mat4 inverse_projection) {
	float depth = textureLod(depth_texture, uv, 0.0).r;
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	vec4 view = inverse_projection * vec4(vec3(uv, depth) * 2.0 - 1.0, 1.0);
#else
	vec4 view = inverse_projection * vec4(uv * 2.0 - 1.0, depth, 1.0);
#endif
	return view.xyz / view.w;
}

void fragment() {
	vec2 p = world_position.xz;
	float h = waves(p, TIME);
	vec3 world_normal = normalize(vec3((h - waves(p + vec2(0.04, 0.0), TIME)) / 0.04, 1.0,
			(h - waves(p + vec2(0.0, 0.04), TIME)) / 0.04));
	vec2 rings = rain_ripples(p, TIME);
	world_normal = normalize(world_normal + vec3(rings.x, 0.0, rings.y));
	NORMAL = normalize((VIEW_MATRIX * vec4(world_normal, 0.0)).xyz);

	vec2 uv = SCREEN_UV + world_normal.xz * refraction;
	vec3 behind_position = view_position(uv, INV_PROJECTION_MATRIX);
	if (behind_position.z > VERTEX.z) {
		uv = SCREEN_UV; // do not bend things in front of the water into it
		behind_position = view_position(uv, INV_PROJECTION_MATRIX);
	}
	float thickness = clamp(distance(behind_position, VERTEX) / 0.8, 0.0, 1.0);
	vec3 behind = textureLod(screen_texture, uv, 0.0).rgb;
	float fresnel = 0.02 + 0.98 * pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 5.0);

	ALBEDO = vec3(0.0);
	EMISSION = behind * mix(vec3(1.0), water_tint, thickness) * (1.0 - fresnel);
	ROUGHNESS = 0.05;
	METALLIC = 0.0;
	SPECULAR = 0.5;
}
