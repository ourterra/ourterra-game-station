// Ground: PBR mud and moss blended per pixel, soaked trail, puddles with rain
// rings, occlusion under the canopy and caustics in the stream.
shader_type spatial;

#include "noise.gdshaderinc"

uniform sampler2D mud_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D mud_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D mud_orm : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D moss_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D moss_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D moss_orm : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D canopy : filter_linear, repeat_disable;
uniform vec3 sun_color : source_color = vec3(0.8, 0.82, 0.86);
uniform float water_level = 0.0;
uniform float world_size = 200.0;

varying vec3 world_position;

void vertex() {
	world_position = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float caustics(vec2 p, float t) {
	for (int i = 1; i < 4; i++) {
		float fi = float(i);
		p += vec2(sin(p.y * 1.7 + t * 0.9 + fi), cos(p.x * 1.5 - t * 0.8 + 2.0 * fi)) / fi;
	}
	float lines = abs(sin(p.x * 2.1) + sin(p.y * 1.9));
	return pow(clamp(1.0 - lines * 0.7, 0.0, 1.0), 4.0);
}

void fragment() {
	vec2 ground = world_position.xz;
	float to_trail = abs(ground.x - trail_x(ground.y));
	float ragged = (fbm2(ground * 0.9) - 0.5) * 1.3;
	float trail = 1.0 - smoothstep(1.0, 2.1, to_trail + ragged);
	float to_stream = abs(ground.y - stream_z(ground.x));
	float bank = 1.0 - smoothstep(2.2, 3.8, to_stream + ragged);
	float mud_weight = max(trail, bank);
	float in_stream = 1.0 - smoothstep(2.4, 3.0, to_stream);
	float rut = exp(-pow((to_trail - 0.62) / 0.24, 2.0));
	float puddle = smoothstep(0.59, 0.67, fbm2(ground * 0.55 + 3.1) + rut * 0.16) * trail * (1.0 - in_stream);
	float wet = clamp(trail * 0.85 + bank, 0.0, 1.0);

	vec2 mud_uv = ground / 2.4;
	vec2 moss_uv = ground / 3.1;
	vec3 mud_packed = texture(mud_orm, mud_uv).rgb;
	vec3 moss_packed = texture(moss_orm, moss_uv).rgb;

	vec3 albedo = mix(texture(moss_albedo, moss_uv).rgb, texture(mud_albedo, mud_uv).rgb, mud_weight);
	albedo *= mix(0.85, 0.66, wet);
	ALBEDO = mix(albedo, albedo * 0.5 + vec3(0.010, 0.008, 0.006), puddle);

	// Wet mud is smoother than dry mud, standing water is a mirror. Patches of the
	// trail have drained: without them the whole path reads as a stream.
	float roughness = mix(moss_packed.g, mud_packed.g, mud_weight);
	float drained = smoothstep(0.38, 0.62, fbm2(ground * 1.7 + 11.0));
	roughness = mix(roughness, mix(0.26, 0.55, drained), wet * mud_weight * 0.8);
	ROUGHNESS = mix(roughness, 0.03, puddle);
	METALLIC = 0.0;

	vec2 detail = mix(texture(moss_normal, moss_uv).rg, texture(mud_normal, mud_uv).rg, mud_weight);
	detail = mix(detail, vec2(0.5), puddle);
	if (puddle > 0.01) {
		vec2 rings = rain_ripples(ground, TIME) * puddle;
		detail += vec2(rings.x, -rings.y) * 0.5;
	}
	NORMAL_MAP = vec3(clamp(detail, 0.0, 1.0), 1.0);

	// Less sky light reaches the ground under the trees.
	// The sky reflection is hidden too: occlude specular light the same way.
	float shade = texture(canopy, ground / world_size + 0.5).r;
	AO = mix(moss_packed.r, mud_packed.r, mud_weight) * shade;
	AO_LIGHT_AFFECT = 0.0;
	SPECULAR = 0.5 * mix(shade, 1.0, puddle * 0.6);

	float under = (1.0 - smoothstep(-0.08, 0.01, world_position.y - water_level)) * in_stream;
	EMISSION = ALBEDO * sun_color * caustics(ground * 2.2, TIME) * under * 1.6;
}
