// Rain streaks in a box around the camera, moved entirely on the GPU. Works in
// every renderer, so it also runs in web exports.
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, world_vertex_coords;

uniform vec3 box = vec3(26.0, 18.0, 26.0);
uniform vec2 wind = vec2(1.2, 0.5);
uniform vec3 color : source_color = vec3(0.77, 0.81, 0.87);

varying float fade;

void vertex() {
	vec3 seed = INSTANCE_CUSTOM.xyz;
	float speed = 8.0 + 4.0 * fract(seed.x * 17.3);
	vec3 drop = seed * box + vec3(wind.x, -speed, wind.y) * TIME;
	vec3 origin = CAMERA_POSITION_WORLD - box * 0.5;
	vec3 p = mod(drop - origin, box) + origin;
	vec3 along = normalize(vec3(wind.x, -speed, wind.y));
	vec3 side = normalize(cross(along, CAMERA_POSITION_WORLD - p));
	VERTEX = p + side * (UV.x - 0.5) * 0.006 - along * UV.y * 0.22;
	float range = distance(CAMERA_POSITION_WORLD, p);
	fade = smoothstep(0.6, 3.0, range) * (1.0 - smoothstep(9.0, 13.0, range)) * (1.0 - UV.y * 0.7);
}

void fragment() {
	ALBEDO = color;
	ALPHA = 0.14 * fade;
}
