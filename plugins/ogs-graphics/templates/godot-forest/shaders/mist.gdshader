// Drifting ground mist inside a FogVolume (Forward+ volumetric fog).
shader_type fog;

#include "noise.gdshaderinc"

uniform sampler2D ground_height : filter_linear, repeat_disable;
uniform float world_size = 200.0;
uniform float density = 0.05;
uniform vec3 albedo : source_color = vec3(0.82, 0.86, 0.9);

void fog() {
	float ground = texture(ground_height, WORLD_POSITION.xz / world_size + 0.5).r;
	float above = max(WORLD_POSITION.y - ground, 0.0);
	float patches = noise3(WORLD_POSITION * 0.13 + vec3(TIME * 0.11, 0.0, TIME * 0.05));
	DENSITY = density * exp(-above / 1.2) * smoothstep(0.42, 0.78, patches);
	ALBEDO = albedo;
}
