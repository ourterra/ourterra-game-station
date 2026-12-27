class_name Vegetation
extends RefCounted
## The forest: a few GLB models drawn thousands of times with MultiMesh. Instances are
## grouped in tiles so that whole tiles are culled and switch level of detail.

const WIND := {"bark": [1.0, 0.0], "needles": [1.0, 1.0], "fern": [7.0, 0.5], "grass": [16.0, 0.7]}


## Load models and replace their materials; all files share one material per name.
static func load_meshes(folder: String, names: Array) -> Dictionary:
	var materials := {}
	var meshes := {}
	for model_name: String in names:
		var scene := (load(folder + model_name + ".glb") as PackedScene).instantiate()
		var source := _first_mesh(scene)
		var mesh := source.duplicate() as ArrayMesh
		for surface in mesh.get_surface_count():
			var imported := mesh.surface_get_material(surface) as BaseMaterial3D
			var key := imported.resource_name
			if not materials.has(key):
				materials[key] = _material(imported)
			mesh.surface_set_material(surface, materials[key])
		meshes[model_name] = mesh
		scene.free()
	return meshes


static func _first_mesh(node: Node) -> Mesh:
	if node is MeshInstance3D:
		return (node as MeshInstance3D).mesh
	for child in node.get_children():
		var mesh := _first_mesh(child)
		if mesh != null:
			return mesh
	return null


static func _material(imported: BaseMaterial3D) -> Material:
	var key := imported.resource_name
	if not WIND.has(key):  # rocks: keep the imported PBR material, but wet
		var wet := imported.duplicate() as BaseMaterial3D
		wet.albedo_color = Color(0.7, 0.7, 0.7)
		wet.roughness = 0.45
		return wet
	var material := ShaderMaterial.new()
	material.shader = preload("res://shaders/foliage.gdshader")
	material.set_shader_parameter("albedo_texture", imported.albedo_texture)
	material.set_shader_parameter("sway", WIND[key][0])
	material.set_shader_parameter("flutter", WIND[key][1])
	if key == "bark":
		material.set_shader_parameter("normal_texture", imported.normal_texture)
		material.set_shader_parameter("orm_texture", imported.roughness_texture)
		material.set_shader_parameter("roughness_scale", 0.75)
		material.set_shader_parameter("tint", Color(0.85, 0.85, 0.85))
	else:
		material.set_shader_parameter("alpha_cut", 0.35)
		material.set_shader_parameter("keep_back_normal", true)
	return material


static func plant_trees(density: float) -> Array:
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	var trees: Array = []
	var spacing := 4.2
	var gz := -World.SIZE / 2.0
	while gz < World.SIZE / 2.0:
		var gx := -World.SIZE / 2.0
		while gx < World.SIZE / 2.0:
			var x := gx + rng.randf() * spacing * 0.9
			var z := gz + rng.randf() * spacing * 0.9
			var keep := rng.randf()
			var species := rng.randf()
			var variant := 1 if rng.randf() < 0.5 else 2
			var size := 0.7 + rng.randf() * 0.6
			var turn := rng.randf() * TAU
			var thin := rng.randf()
			gx += spacing
			var to_trail := absf(x - World.trail_x(z))
			if to_trail < 2.4 + 1.6 * size or absf(z - World.stream_z(x)) < 3.5:  # keep crowns off the path
				continue
			if keep > 0.3 + 1.2 * World.fbm(x * 0.05, z * 0.05, 21, 3):
				continue
			if to_trail > 20.0 and thin > density:
				continue
			var kind := "%s_%d" % ["spruce" if species < 0.62 else "pine", variant]
			trees.append({"x": x, "z": z, "kind": kind, "scale": size, "turn": turn})
		gz += spacing
	for i in 280:  # young spruces along the trail
		var z := rng.randf() * 180.0 - 110.0
		var x := World.trail_x(z) + (-1.0 if rng.randf() < 0.5 else 1.0) * (2.5 + rng.randf() * 6.0)
		var size := 0.1 + rng.randf() * 0.22
		var turn := rng.randf() * TAU
		if absf(z - World.stream_z(x)) >= 3.0:
			trees.append({"x": x, "z": z, "kind": "spruce_2", "scale": size, "turn": turn})
	return trees


## Ferns or grass clustered by noise beside the trail.
static func scatter(rng: RandomNumberGenerator, count: int, spread: float, inner: float, clearance: float,
		kinds: Array, scale_min: float, scale_range: float) -> Array:
	var items: Array = []
	var guard := count * 6
	while items.size() < count and guard > 0:
		guard -= 1
		var z := rng.randf() * 150.0 - 100.0
		var side := -1.0 if rng.randf() < 0.5 else 1.0
		var x := World.trail_x(z) + side * (inner + rng.randf() * spread)
		if World.fbm(x * 0.12, z * 0.12, 40, 3) + rng.randf() * 0.5 < 0.62 or absf(z - World.stream_z(x)) <= clearance:
			continue
		items.append({"x": x, "z": z, "kind": kinds[rng.randi() % kinds.size()],
				"scale": scale_min + rng.randf() * scale_range, "turn": rng.randf() * TAU})
	return items


static func rocks() -> Array:
	var rng := RandomNumberGenerator.new()
	rng.seed = 31
	var items: Array = []
	for i in 260:
		var x := rng.randf() * 90.0 - 45.0
		var beside_stream := i < 150
		var z := World.stream_z(x) + (-1.0 if rng.randf() < 0.5 else 1.0) * (1.6 + rng.randf() * 2.4) if beside_stream \
				else rng.randf() * 140.0 - 90.0
		if not beside_stream:
			x = World.trail_x(z) + (-1.0 if rng.randf() < 0.5 else 1.0) * (2.0 + rng.randf() * 9.0)
		if absf(x - World.trail_x(z)) < 1.8:
			continue
		items.append({"x": x, "z": z, "kind": "rock_%d" % (1 + rng.randi() % 2),
				"scale": 0.2 + pow(rng.randf(), 2.0) * 0.9, "turn": rng.randf() * TAU})
	# Stepping stones where the trail fords the stream.
	var ford := World.stream_z(World.trail_x(-18.0))
	for i in 6:
		var z := ford + 2.2 - i * 0.85
		items.append({"x": World.trail_x(z) + (0.28 if i % 2 == 1 else -0.2), "z": z, "y": World.water_level() - 0.12,
				"kind": "rock_%d" % (1 + i % 2), "scale": 0.5, "scale_y": 0.34, "turn": i * 2.1})
	return items


## One MultiMeshInstance3D per tile, model and level of detail.
## levels: [{"suffix": "", "begin": 0.0, "end": 40.0, "shadows": true}, ...] (end 0 = no limit).
static func build_tiles(parent: Node3D, meshes: Dictionary, items: Array, tile_size: float, levels: Array) -> void:
	var tiles := {}
	for item: Dictionary in items:
		var key := Vector2i(floori(item["x"] / tile_size), floori(item["z"] / tile_size))
		if not tiles.has(key):
			tiles[key] = {}
		var by_kind: Dictionary = tiles[key]
		if not by_kind.has(item["kind"]):
			by_kind[item["kind"]] = []
		by_kind[item["kind"]].append(item)

	for key: Vector2i in tiles:
		var centre := Vector3((key.x + 0.5) * tile_size, 0.0, (key.y + 0.5) * tile_size)
		for kind: String in tiles[key]:
			var list: Array = tiles[key][kind]
			for level: Dictionary in levels:
				var multimesh := MultiMesh.new()
				multimesh.transform_format = MultiMesh.TRANSFORM_3D
				multimesh.use_colors = true
				multimesh.mesh = meshes[kind + level["suffix"]]
				multimesh.instance_count = list.size()
				for i in list.size():
					var item: Dictionary = list[i]
					var size: float = item["scale"]
					var basis := Basis(Vector3.UP, item["turn"]).scaled(Vector3(size, item.get("scale_y", size), size))
					var y: float = item["y"] if item.has("y") else World.height(item["x"], item["z"]) - 0.05
					multimesh.set_instance_transform(i, Transform3D(basis, Vector3(item["x"], y, item["z"]) - centre))
					var n := World.fbm(item["x"] * 0.3, item["z"] * 0.3, 77, 2)
					multimesh.set_instance_color(i, Color(0.8 + n * 0.45, 0.85 + n * 0.3, 0.8 + n * 0.25))
				var instance := MultiMeshInstance3D.new()
				instance.multimesh = multimesh
				instance.position = centre
				instance.visibility_range_begin = level["begin"]
				instance.visibility_range_end = level["end"]
				instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if level["shadows"] \
						else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				parent.add_child(instance)
