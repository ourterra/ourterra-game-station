// Bark, needles, ferns and grass: wind in the vertex shader, alpha cut-out cards.
shader_type spatial;
render_mode cull_disabled, alpha_to_coverage;

uniform sampler2D albedo_texture : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_texture : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D orm_texture : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float sway = 1.0;
uniform float flutter = 0.0;
uniform float roughness_scale = 0.85;
uniform float alpha_cut = 0.0;
uniform bool keep_back_normal = false;
uniform vec3 tint : source_color = vec3(1.0);

void vertex() {
	// MODEL_MATRIX includes the MultiMesh instance transform.
	vec3 root = MODEL_MATRIX[3].xyz;
	float gust = sin(TIME * 0.9 + root.x * 0.11 + root.z * 0.07) + 0.4 * sin(TIME * 2.1 + root.z * 0.4);
	float bend = max(VERTEX.y, 0.0);
	VERTEX.x += gust * bend * bend * sway * 0.0011;
	VERTEX.z += gust * bend * bend * sway * 0.0006;
	VERTEX += NORMAL * sin(TIME * 5.0 + dot(VERTEX, vec3(7.0, 5.0, 3.0)) + root.x) * flutter * 0.012;
}

void fragment() {
	vec4 base = texture(albedo_texture, UV);
	ALBEDO = base.rgb * COLOR.rgb * tint;
	if (alpha_cut > 0.0) {
		// Mipmaps average the alpha away and far trees turn see-through: give it back.
		vec2 texel = UV * vec2(textureSize(albedo_texture, 0));
		float mip = max(0.0, 0.5 * log2(max(dot(dFdx(texel), dFdx(texel)), dot(dFdy(texel), dFdy(texel)))));
		ALPHA = base.a * (1.0 + mip * 0.3);
		ALPHA_SCISSOR_THRESHOLD = alpha_cut;
		ALPHA_ANTIALIASING_EDGE = 0.3;
		ALPHA_TEXTURE_COORDINATE = UV * vec2(textureSize(albedo_texture, 0));
	}
	// Foliage normals point outwards on both sides of a card: undo the back-face flip.
	if (keep_back_normal && !FRONT_FACING) {
		NORMAL = -NORMAL;
	}
	vec3 packed = texture(orm_texture, UV).rgb;
	AO = packed.r;
	ROUGHNESS = packed.g * roughness_scale;
	NORMAL_MAP = texture(normal_texture, UV).rgb;
}
