extends Node3D
## A street corner built only from generated assets. It shows how the pieces fit together:
## surfaces at their real size, props with their own materials, tinted effects, few lights.

const TILE := 2.0  ## metres that one surface picture covers
const WOOD_WIDTH := 0.16

var fire_light: OmniLight3D


func _ready() -> void:
	_build_sky()
	_build_ground()
	_build_walls()
	_build_door(Vector3(1.15, 0.14, -3.04))
	_place_props()
	_light_fire(Vector3(-2.4, 0.86, -0.35))

	var camera := Camera3D.new()
	add_child(camera)
	camera.fov = 35.0
	camera.position = Vector3(0.7, 1.75, 7.6)
	camera.look_at(Vector3(0.45, 1.5, 0.0))


func _process(_delta: float) -> void:
	var time := Time.get_ticks_msec() / 1000.0
	fire_light.light_energy = 1.3 + 0.2 * sin(time * 11.0) * sin(time * 7.3)


# --- building blocks -----------------------------------------------------------------------

## A flat piece of wall, floor or roof. The picture keeps its scale, whatever the size.
func add_panel(surface: String, size: Vector2, at: Vector3, turn := Vector3.ZERO, shift := 0.0) -> void:
	var material := ORMMaterial3D.new()
	material.albedo_texture = load("res://assets/textures/%s_albedo.png" % surface)
	material.orm_texture = load("res://assets/textures/%s_orm.png" % surface)
	material.normal_enabled = true
	material.normal_texture = load("res://assets/textures/%s_normal.png" % surface)
	material.uv1_scale = Vector3(size.x, size.y, 1.0) / TILE
	material.uv1_offset = Vector3(shift, shift * 1.7, 0.0)
	material.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	var quad := QuadMesh.new()
	quad.size = size
	quad.material = material
	var panel := MeshInstance3D.new()
	panel.mesh = quad
	panel.position = at
	panel.rotation_degrees = turn
	add_child(panel)


## A block seen from the front, the sides and above; "at" is the middle of its foot.
func add_block(surface: String, size: Vector3, at: Vector3) -> void:
	var middle := at + Vector3.UP * size.y / 2.0
	add_panel(surface, Vector2(size.x, size.y), middle + Vector3.BACK * size.z / 2.0)
	add_panel(surface, Vector2(size.x, size.z), at + Vector3.UP * size.y, Vector3(-90.0, 0.0, 0.0))
	for side: float in [-1.0, 1.0]:
		add_panel(surface, Vector2(size.z, size.y), middle + Vector3.RIGHT * side * size.x / 2.0, Vector3(0.0, 90.0 * side, 0.0))


func add_prop(model: String, at: Vector3, turn := 0.0) -> void:
	var prop: Node3D = (load("res://assets/models/%s.glb" % model) as PackedScene).instantiate()
	prop.position = at
	prop.rotation_degrees.y = turn
	add_child(prop)


func add_lamp_light(at: Vector3, color: Color, energy: float, reach: float) -> OmniLight3D:
	var light := OmniLight3D.new()
	light.position = at
	light.light_color = color
	light.light_energy = energy
	light.omni_range = reach
	light.shadow_enabled = true
	add_child(light)
	return light


# --- the street ----------------------------------------------------------------------------

func _build_sky() -> void:
	var environment := Environment.new()
	environment.background_mode = Environment.BG_COLOR
	environment.background_color = Color(0.09, 0.13, 0.22)
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color(0.42, 0.52, 0.75)
	environment.ambient_light_energy = 0.35
	environment.tonemap_mode = Environment.TONE_MAPPER_ACES
	environment.tonemap_exposure = 0.7
	environment.glow_enabled = true
	environment.glow_intensity = 0.5
	var world := WorldEnvironment.new()
	world.environment = environment
	add_child(world)

	var moon := DirectionalLight3D.new()
	moon.rotation_degrees = Vector3(-38.0, 28.0, 0.0)
	moon.light_color = Color(0.62, 0.74, 1.0)
	moon.light_energy = 0.22
	moon.shadow_enabled = true
	add_child(moon)


func _build_ground() -> void:
	add_panel("cobble", Vector2(18.0, 10.0), Vector3(0.0, 0.0, 2.0), Vector3(-90.0, 0.0, 0.0))
	add_block("stone", Vector3(18.0, 0.14, 1.5), Vector3(0.0, 0.0, -2.35))


func _build_walls() -> void:
	add_panel("brick", Vector2(8.4, 5.2), Vector3(-4.2, 2.6, -3.1))
	add_block("stone", Vector3(8.4, 0.7, 0.08), Vector3(-4.2, 0.0, -3.08))
	# every bay shows another part of the picture, so the cracks do not repeat
	var bays: Array[Vector3] = [Vector3(0.0, 2.2, 0.0), Vector3(2.2, 5.0, 0.37), Vector3(5.0, 8.0, 0.71)]
	for bay: Vector3 in bays:
		add_panel("plaster", Vector2(bay.y - bay.x, 5.2), Vector3((bay.x + bay.y) / 2.0, 2.6, -3.1), Vector3.ZERO, bay.z)
		add_block("wood", Vector3(WOOD_WIDTH, 5.2, 0.1), Vector3(bay.x + WOOD_WIDTH / 2.0, 0.0, -3.05))
	add_block("wood", Vector3(8.0, WOOD_WIDTH, 0.08), Vector3(4.0, 2.67, -3.06))


func _build_door(at: Vector3) -> void:
	add_panel("planks", Vector2(1.15, 2.2), at + Vector3.UP * 1.1)
	for side: float in [-0.63, 0.63]:
		add_block("wood", Vector3(0.12, 2.3, 0.12), at + Vector3.RIGHT * side)
	add_block("wood", Vector3(1.38, 0.14, 0.12), at + Vector3.UP * 2.2)
	add_panel("slate", Vector2(2.3, 1.15), at + Vector3(0.0, 2.84, 0.42), Vector3(-38.0, 0.0, 0.0))
	add_block("wood", Vector3(2.3, 0.08, 0.06), at + Vector3(0.0, 2.42, 0.84))


func _place_props() -> void:
	add_prop("lamp_1", Vector3(-1.35, 0.0, -1.35), 20.0)
	add_lamp_light(Vector3(-1.35, 3.16, -1.0), Color(1.0, 0.72, 0.4), 2.2, 9.0)
	add_prop("crate_1", Vector3(-4.35, 0.0, -0.95), 12.0)
	add_prop("crate_2", Vector3(-3.3, 0.0, -1.05), -8.0)
	add_prop("crate_2", Vector3(-3.95, 0.75, -1.0), 24.0)
	add_prop("bench_1", Vector3(3.55, 0.14, -2.55))
	add_prop("barrel_1", Vector3(5.35, 0.14, -2.4), 80.0)
	add_prop("barrel_2", Vector3(6.05, 0.14, -2.3), 10.0)
	add_prop("pipe_1", Vector3(1.7, 0.0, 0.35), 16.0)
	add_prop("pipe_2", Vector3(3.2, 0.0, 1.1), 200.0)
	add_prop("fence_1", Vector3(4.6, 0.0, -0.75))
	add_prop("fence_2", Vector3(6.6, 0.0, -0.75))


func _light_fire(at: Vector3) -> void:
	add_prop("barrel_1", Vector3(at.x, 0.0, at.z), 40.0)
	fire_light = add_lamp_light(at + Vector3(0.05, 0.64, 0.5), Color(1.0, 0.5, 0.16), 1.3, 5.0)
	var fire := Flipbook.create("res://assets/effects/fire.json")
	fire.position = at
	fire.scale = Vector3.ONE * 0.85
	add_child(fire)
	_puff(at + Vector3(0.1, 1.3, -0.15))


## Dark smoke above the fire, again and again. It is tinted, because effects are not lit.
func _puff(at: Vector3) -> void:
	var smoke := Flipbook.create("res://assets/effects/smoke.json", Color(0.5, 0.44, 0.42))
	smoke.position = at
	smoke.scale = Vector3.ONE * 0.8
	smoke.tree_exited.connect(_puff.bind(at), CONNECT_DEFERRED)
	add_child(smoke)
