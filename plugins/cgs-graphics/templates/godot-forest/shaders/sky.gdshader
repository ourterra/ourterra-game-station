// Equirectangular HDR sky with the same mapping as scripts/gen_sky.py, so that the
// sun direction in its JSON file matches the picture.
shader_type sky;

uniform sampler2D panorama : filter_linear, repeat_enable;

void sky() {
	vec2 uv = vec2(atan(EYEDIR.z, EYEDIR.x) / TAU + 0.5, acos(clamp(EYEDIR.y, -1.0, 1.0)) / PI);
	COLOR = textureLod(panorama, uv, 0.0).rgb;
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	// The Compatibility renderer (web, older phones) reads sky shader output as sRGB.
	// Linear HDR values written as they are make the sky and its light far too dark.
	COLOR = mix(1.055 * pow(COLOR, vec3(1.0 / 2.4)) - 0.055, COLOR * 12.92,
			vec3(lessThan(COLOR, vec3(0.0031308))));
#endif
}
