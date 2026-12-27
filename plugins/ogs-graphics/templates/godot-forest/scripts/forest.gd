extends Node3D
## Rainy forest: MultiMesh instancing, PBR ground, HDR storm sky, soft shadows, wet
## surfaces and rain, volumetric fog, refracting stream, caustics and a film LUT.
##
## User arguments (after "--"): --quality=low|medium|high  --off=fog,rain,grade,shadows,bloom
## --z=13 --yaw=0.5 --pitch=-0.2 --screenshot=/path/shot.png --frames=12

const ASSETS := "res://assets/"
const WATER_LAYER := 1 << 1
const SUN_ENERGY := 0.7  # a storm sky: the sun only breaks through
const EFFECTS: Array[String] = ["fog", "rain", "grade", "shadows", "bloom"]  # keys 1-5
const TIERS := {
	"low": {"msaa": Viewport.MSAA_DISABLED, "shadow": 2048, "trees": 0.45, "ferns": 0.3, "grass": 0.3,
			"rain": 2500, "lod": 14.0, "plants": 18.0, "segments": 200, "volumetric": false,
			"screen_effects": false, "sdfgi": false, "far_shadows": false},
	"medium": {"msaa": Viewport.MSAA_4X, "shadow": 2048, "trees": 0.75, "ferns": 0.65, "grass": 0.65,
			"rain": 5000, "lod": 24.0, "plants": 30.0, "segments": 300, "volumetric": true,
			"screen_effects": true, "sdfgi": false, "far_shadows": true},
	"high": {"msaa": Viewport.MSAA_4X, "shadow": 4096, "trees": 1.0, "ferns": 1.0, "grass": 1.0,
			"rain": 9000, "lod": 34.0, "plants": 40.0, "segments": 400, "volumetric": true,
			"screen_effects": true, "sdfgi": true, "far_shadows": true},
}

static var quality_override := ""  # survives the scene reload when Q changes the tier

var args: Dictionary = {}
var tier_name := "high"
var tier: Dictionary = {}
var off: Dictionary = {}
var sky_info: Dictionary = {}
var sounds: Dictionary = {}
var camera: Camera3D
var environment: Environment
var sun: DirectionalLight3D
var rain: MultiMeshInstance3D
var mist: FogVolume

var walk_z := 13.0
var walk_offset := 0.25
var yaw := 0.0
var pitch := -0.08
var auto_walk := true
var elapsed := 0.0
var next_flash := 9.0
var flash_start := -10.0
var step_timer := 0.0
var frames_left := -1
var started := Time.get_ticks_msec()


func _ready() -> void:
	_read_arguments()
	if not ResourceLoader.exists(ASSETS + "models/spruce_1.glb"):
		set_process(false)
		set_process_unhandled_input(false)
		_label("The assets are missing.\nGenerate them as described in README.md, then open the project again.")
		return
	_choose_tier()
	get_viewport().msaa_3d = tier["msaa"]
	sky_info = JSON.parse_string(FileAccess.get_file_as_string(ASSETS + "sky/storm_sky.json"))
	_build_environment()
	_build_sun()
	var trees := Vegetation.plant_trees(tier["trees"])
	_build_ground(trees)
	_build_forest(trees)
	_build_water()
	_build_mist()
	_build_rain()
	_build_satchel()
	_build_audio()
	camera = Camera3D.new()
	camera.fov = 62.0
	camera.far = 260.0
	add_child(camera)
	_build_hud()
	_apply_effects()
	_move_camera(0.0)
	if args.has("screenshot"):
		auto_walk = false
		frames_left = int(args.get("frames", "12"))
		print("Scene built in %.1f s" % ((Time.get_ticks_msec() - started) / 1000.0))


func _read_arguments() -> void:
	for argument in OS.get_cmdline_user_args():
		var parts := argument.trim_prefix("--").split("=", true, 1)
		args[parts[0]] = parts[1] if parts.size() > 1 else "1"
	for effect in str(args.get("off", "")).split(",", false):
		off[effect] = true
	walk_z = float(args.get("z", walk_z))
	yaw = float(args.get("yaw", yaw))
	pitch = float(args.get("pitch", pitch))


func _choose_tier() -> void:
	var method := RenderingServer.get_current_rendering_method()
	tier_name = quality_override if quality_override != "" else str(args.get("quality", ""))
	if not TIERS.has(tier_name):
		tier_name = "low" if method == "gl_compatibility" or OS.has_feature("mobile") else "medium"
	tier = (TIERS[tier_name] as Dictionary).duplicate()
	if method != "forward_plus":  # volumetric fog, SSR and SDFGI need Forward+
		tier["volumetric"] = false
		tier["screen_effects"] = false
		tier["sdfgi"] = false


func _color(values: Array) -> Color:
	# The sky metadata is linear; Godot colours are sRGB.
	return Color(values[0], values[1], values[2]).linear_to_srgb()


func _build_environment() -> void:
	var sky_material := ShaderMaterial.new()
	sky_material.shader = load("res://shaders/sky.gdshader")
	sky_material.set_shader_parameter("panorama", load(ASSETS + "sky/storm_sky.hdr"))
	var sky := Sky.new()
	sky.sky_material = sky_material

	environment = Environment.new()
	environment.background_mode = Environment.BG_SKY
	environment.sky = sky
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	environment.ambient_light_energy = 2.0
	environment.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	environment.tonemap_mode = Environment.TONE_MAPPER_AGX
	environment.tonemap_exposure = 1.3
	environment.glow_intensity = 0.25
	environment.adjustment_color_correction = _load_cube(ASSETS + "lut/storm.cube")
	environment.ssao_enabled = tier["screen_effects"]
	environment.ssr_enabled = tier["screen_effects"]  # puddles mirror the trees
	environment.sdfgi_enabled = tier["sdfgi"]  # global illumination
	environment.sdfgi_min_cell_size = 0.35

	var horizon := _color(sky_info["horizon_color"])
	if tier["volumetric"]:
		environment.volumetric_fog_density = 0.005
		environment.volumetric_fog_albedo = Color(0.82, 0.86, 0.9)
		environment.volumetric_fog_anisotropy = 0.55
		environment.volumetric_fog_length = 70.0
		environment.volumetric_fog_ambient_inject = 0.5
	else:
		environment.fog_light_color = horizon.darkened(0.35)
		environment.fog_density = 0.016
		environment.fog_sky_affect = 0.0
		environment.fog_height = World.water_level() + 1.0
		environment.fog_height_density = 0.1
	var world_environment := WorldEnvironment.new()
	world_environment.environment = environment
	add_child(world_environment)


## Read a .cube file into a 3D texture for Environment.adjustment_color_correction.
func _load_cube(path: String) -> ImageTexture3D:
	var size := 0
	var values := PackedFloat32Array()
	for line in FileAccess.get_file_as_string(path).split("\n", false):
		var words := line.strip_edges().split(" ", false)
		if words.size() == 2 and words[0] == "LUT_3D_SIZE":
			size = int(words[1])
		elif words.size() == 3 and words[0].is_valid_float():
			for word in words:
				values.append(float(word))
	var slices: Array[Image] = []
	for blue in size:
		var image := Image.create_empty(size, size, false, Image.FORMAT_RGB8)
		for green in size:
			for red in size:  # .cube files list red fastest
				var i := (red + green * size + blue * size * size) * 3
				image.set_pixel(red, green, Color(values[i], values[i + 1], values[i + 2]))
		slices.append(image)
	var texture := ImageTexture3D.new()
	texture.create(Image.FORMAT_RGB8, size, size, size, false, slices)
	return texture


func _build_sun() -> void:
	var towards: Array = sky_info["sun_direction"]
	sun = DirectionalLight3D.new()
	add_child(sun)
	sun.look_at_from_position(Vector3(towards[0], towards[1], towards[2]).normalized() * 100.0, Vector3.ZERO)
	sun.light_color = _color(sky_info["sun_color"])
	sun.light_energy = SUN_ENERGY
	sun.light_angular_distance = 1.5 if tier["screen_effects"] else 0.0  # soft penumbra (PCSS)
	sun.shadow_blur = 1.5
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sun.directional_shadow_max_distance = 70.0
	RenderingServer.directional_shadow_atlas_set_size(tier["shadow"], true)


func _build_ground(trees: Array) -> void:
	var material := ShaderMaterial.new()
	material.shader = load("res://shaders/terrain.gdshader")
	for surface in ["mud", "moss"]:
		for map in ["albedo", "normal", "orm"]:
			material.set_shader_parameter("%s_%s" % [surface, map], load(ASSETS + "textures/%s_%s.png" % [surface, map]))
	material.set_shader_parameter("canopy", Terrain.canopy_texture(trees))
	material.set_shader_parameter("water_level", World.water_level())
	material.set_shader_parameter("sun_color", sun.light_color)
	material.set_shader_parameter("world_size", World.SIZE)
	var ground := MeshInstance3D.new()
	ground.mesh = Terrain.ground(tier["segments"])
	ground.material_override = material
	add_child(ground)


func _build_forest(trees: Array) -> void:
	var names := ["spruce_1", "spruce_2", "pine_1", "pine_2", "rock_1", "rock_2"]
	var all: Array = []
	for model_name: String in names:
		all.append(model_name)
		all.append(model_name + "_lod1")
	all.append_array(["fern_1", "fern_2", "grass_1", "grass_2"])
	var meshes := Vegetation.load_meshes(ASSETS + "models/", all)

	var rng := RandomNumberGenerator.new()
	rng.seed = 19
	var ferns := Vegetation.scatter(rng, roundi(2600 * tier["ferns"]), 13.0, 1.9, 2.7, ["fern_1", "fern_2"], 0.45, 0.7)
	var grass := Vegetation.scatter(rng, roundi(8000 * tier["grass"]), 4.5, 1.3, 2.2, ["grass_1", "grass_2"], 0.4, 0.75)

	var switch: float = tier["lod"] + 14.0  # half a tile further than the wanted distance
	var levels := [
		{"suffix": "", "begin": 0.0, "end": switch, "shadows": true},
		{"suffix": "_lod1", "begin": switch, "end": 0.0, "shadows": tier["far_shadows"]},
	]
	var forest := Node3D.new()
	forest.name = "Vegetation"
	add_child(forest)
	Vegetation.build_tiles(forest, meshes, trees, 28.0, levels)
	Vegetation.build_tiles(forest, meshes, Vegetation.rocks(), 28.0, levels)
	Vegetation.build_tiles(forest, meshes, ferns + grass, 20.0,
			[{"suffix": "", "begin": 0.0, "end": tier["plants"] + 10.0, "shadows": false}])
	set_meta("rock_mesh", meshes["rock_1"])
	print("Trees %d, ferns %d, grass %d, quality %s" % [trees.size(), ferns.size(), grass.size(), tier_name])


func _build_water() -> void:
	var material := ShaderMaterial.new()
	material.shader = load("res://shaders/water.gdshader")
	var stream := MeshInstance3D.new()
	stream.mesh = Terrain.stream()
	stream.material_override = material
	stream.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	stream.layers = 1 | WATER_LAYER
	add_child(stream)

	var ford := World.trail_x(World.stream_z(0.0))
	var probe := ReflectionProbe.new()  # local reflections for the stream only:
	probe.reflection_mask = WATER_LAYER  # on the wet ground its box showed up as a pale patch
	probe.size = Vector3(60.0, 18.0, 40.0)
	probe.position = Vector3(ford, World.water_level() + 1.2, World.stream_z(ford))
	probe.box_projection = true
	probe.update_mode = ReflectionProbe.UPDATE_ONCE
	probe.ambient_mode = ReflectionProbe.AMBIENT_DISABLED  # keep the sky's ambient light
	add_child(probe)


func _build_mist() -> void:
	if not tier["volumetric"]:
		return
	var material := ShaderMaterial.new()
	material.shader = load("res://shaders/mist.gdshader")
	material.set_shader_parameter("ground_height", Terrain.height_texture())
	material.set_shader_parameter("world_size", World.SIZE)
	mist = FogVolume.new()
	mist.size = Vector3(World.SIZE, 16.0, World.SIZE)
	mist.material = material
	add_child(mist)


func _build_rain() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 5
	var multimesh := MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.use_custom_data = true
	var quad := QuadMesh.new()
	quad.size = Vector2.ONE
	multimesh.mesh = quad
	multimesh.instance_count = tier["rain"]
	for i in multimesh.instance_count:
		multimesh.set_instance_transform(i, Transform3D.IDENTITY)
		multimesh.set_instance_custom_data(i, Color(rng.randf(), rng.randf(), rng.randf()))
	var material := ShaderMaterial.new()
	material.shader = load("res://shaders/rain.gdshader")
	rain = MultiMeshInstance3D.new()
	rain.multimesh = multimesh
	rain.material_override = material
	rain.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	rain.custom_aabb = AABB(Vector3(-200, -30, -200), Vector3(400, 80, 400))  # drops move in the shader
	add_child(rain)


## A worn leather satchel on a rock beside the trail: a close-up PBR material.
func _build_satchel() -> void:
	var leather := ORMMaterial3D.new()
	leather.albedo_texture = load(ASSETS + "textures/leather_albedo.png")
	leather.albedo_color = Color(0.8, 0.72, 0.66)  # damp leather reads darker
	leather.normal_enabled = true
	leather.normal_texture = load(ASSETS + "textures/leather_normal.png")
	leather.orm_texture = load(ASSETS + "textures/leather_orm.png")
	leather.roughness = 0.75
	leather.uv1_scale = Vector3(2, 2, 2)

	var rest_z := 8.0
	var rest_x := World.trail_x(rest_z) + 1.55
	var rock := MeshInstance3D.new()
	rock.mesh = get_meta("rock_mesh")
	rock.scale = Vector3(0.75, 0.7, 0.7)
	rock.position = Vector3(rest_x, World.height(rest_x, rest_z) - 0.06, rest_z)
	add_child(rock)

	var bag := Props.satchel(leather)
	bag.position = Vector3(rest_x - 0.04, rock.position.y + 0.33, rest_z + 0.05)
	bag.rotation = Vector3(0.04, -0.55, 0.02)
	add_child(bag)


func _build_audio() -> void:
	for sound_name: String in ["rain_loop", "wind_loop", "thunder", "step_mud"]:
		var path := ASSETS + "audio/%s.wav" % sound_name
		if not ResourceLoader.exists(path):
			continue
		var player := AudioStreamPlayer.new()
		player.stream = load(path)
		add_child(player)
		sounds[sound_name] = player
	for loop: Array in [["rain_loop", -4.0], ["wind_loop", -10.0]]:
		if sounds.has(loop[0]):
			var player: AudioStreamPlayer = sounds[loop[0]]
			var stream := player.stream as AudioStreamWAV
			stream.loop_mode = AudioStreamWAV.LOOP_FORWARD
			stream.loop_end = int(stream.get_length() * stream.mix_rate)
			player.volume_db = loop[1]
			player.play()


func _play(sound_name: String, volume_db: float, pitch_scale: float = 1.0) -> void:
	if sounds.has(sound_name):
		var player: AudioStreamPlayer = sounds[sound_name]
		player.volume_db = volume_db
		player.pitch_scale = pitch_scale
		player.play()


func _label(text: String) -> Label:
	var layer := CanvasLayer.new()
	add_child(layer)
	var label := Label.new()
	label.text = text
	label.position = Vector2(16, 16)
	label.add_theme_color_override("font_outline_color", Color.BLACK)
	label.add_theme_constant_override("outline_size", 4)
	layer.add_child(label)
	return label


func _build_hud() -> void:
	if args.has("screenshot"):
		return
	if not DisplayServer.is_touchscreen_available():
		_label("Drag to look · WASD walk · C auto-walk · Q quality · M sound · 1 fog 2 rain 3 grade 4 shadows 5 bloom")
		return
	var layer := CanvasLayer.new()
	add_child(layer)
	var row := HFlowContainer.new()
	row.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE, Control.PRESET_MODE_MINSIZE, 16)
	row.grow_vertical = Control.GROW_DIRECTION_BEGIN
	layer.add_child(row)
	for effect in EFFECTS:
		var button := Button.new()
		button.text = effect
		button.custom_minimum_size = Vector2(96, 56)
		button.pressed.connect(_toggle.bind(effect))
		row.add_child(button)


func _toggle(effect: String) -> void:
	if not off.erase(effect):
		off[effect] = true
	_apply_effects()


func _apply_effects() -> void:
	environment.volumetric_fog_enabled = tier["volumetric"] and not off.has("fog")
	environment.fog_enabled = not tier["volumetric"] and not off.has("fog")
	environment.adjustment_enabled = not off.has("grade")
	environment.glow_enabled = not off.has("bloom")
	sun.shadow_enabled = not off.has("shadows")
	rain.visible = not off.has("rain")
	if mist != null:
		mist.visible = not off.has("fog")


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
		yaw -= event.relative.x * 0.004
		pitch = clampf(pitch - event.relative.y * 0.004, -1.1, 1.1)
	if not (event is InputEventKey and event.pressed and not event.echo):
		return
	var key: Key = event.physical_keycode
	if key >= KEY_1 and key <= KEY_5:
		_toggle(EFFECTS[key - KEY_1])
	elif key == KEY_C:
		auto_walk = not auto_walk
	elif key == KEY_M:
		AudioServer.set_bus_mute(0, not AudioServer.is_bus_mute(0))
	elif key == KEY_Q:
		var order := ["low", "medium", "high"]
		quality_override = order[(order.find(tier_name) + 1) % 3]
		get_tree().reload_current_scene()
	elif key in [KEY_W, KEY_A, KEY_S, KEY_D, KEY_UP, KEY_DOWN, KEY_LEFT, KEY_RIGHT]:
		auto_walk = false


func _axis(positive: Array, negative: Array) -> float:
	var value := 0.0
	for key: Key in positive:
		if Input.is_physical_key_pressed(key):
			value = 1.0
	for key: Key in negative:
		if Input.is_physical_key_pressed(key):
			value -= 1.0
	return value


func _move_camera(delta: float) -> float:
	var speed := 0.0
	if auto_walk:
		speed = 1.1
		walk_z -= speed * delta
		if walk_z < -62.0:
			walk_z = 40.0
		walk_offset = lerpf(walk_offset, 0.25, minf(1.0, delta))
	elif delta > 0.0:
		var forward := _axis([KEY_W, KEY_UP], [KEY_S, KEY_DOWN])
		var strafe := _axis([KEY_D, KEY_RIGHT], [KEY_A, KEY_LEFT])
		speed = 2.4 if forward != 0.0 or strafe != 0.0 else 0.0
		walk_z = clampf(walk_z - (cos(yaw) * forward + sin(yaw) * strafe) * 2.4 * delta, -75.0, 60.0)
		walk_offset = clampf(walk_offset + (-sin(yaw) * forward + cos(yaw) * strafe) * 2.4 * delta, -12.0, 12.0)
	var x := World.trail_x(walk_z) + walk_offset
	var bob := sin(elapsed * 7.5) * 0.025 if speed > 0.0 else 0.0
	camera.position = Vector3(x, maxf(World.height(x, walk_z), World.water_level()) + 1.6 + bob, walk_z)
	# Follow the bend of the trail while walking on it.
	var heading := atan2(-(World.trail_x(walk_z - 6.0) - World.trail_x(walk_z)), 6.0) if auto_walk else 0.0
	camera.rotation = Vector3(pitch, yaw + heading, 0.0)
	return speed


func _process(delta: float) -> void:
	elapsed += delta
	var speed := _move_camera(delta)
	_storm()
	step_timer += delta if speed > 0.0 else 0.0
	if step_timer > 0.62:
		step_timer = 0.0
		_play("step_mud", -9.0, randf_range(0.9, 1.1))
	if frames_left > 0:
		frames_left -= 1
		if frames_left == 0:
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png(str(args["screenshot"]))
			print("Saved %s after %.1f s" % [args["screenshot"], (Time.get_ticks_msec() - started) / 1000.0])
			get_tree().quit()


func _storm() -> void:
	if args.has("screenshot"):
		return
	if elapsed > next_flash:
		flash_start = elapsed
		next_flash = elapsed + randf_range(9.0, 23.0)
		get_tree().create_timer(randf_range(0.6, 2.4)).timeout.connect(
				_play.bind("thunder", randf_range(-6.0, 0.0), randf_range(0.85, 1.1)))
	var t := elapsed - flash_start
	var flash := maxf(0.0, 1.0 - t * 7.0) + (maxf(0.0, 0.7 - (t - 0.22) * 5.0) if t > 0.22 else 0.0)
	sun.light_energy = SUN_ENERGY + flash * 3.0
	environment.background_energy_multiplier = 1.0 + flash * 1.2
