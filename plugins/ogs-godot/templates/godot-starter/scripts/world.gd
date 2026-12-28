class_name World
extends Node3D
## Plants the island and finds free spots on it. Ground, stones and light are in world.tscn: move
## them in the editor, the plants keep clear of whatever has a collision shape.

## The plants stand and free_spot() can be used.
signal planted

const LAYER_WORLD: int = 1

@export var radius: float = 19.0
@export var tree_count: int = 26
@export var rock_count: int = 14
@export var grass_count: int = 6500
@export var layout_seed: int = 11

var _random := RandomNumberGenerator.new()
var _blocked: Array[Vector3] = []  # x and z of the middle, y holds the radius
var _grass: MultiMeshInstance3D

@onready var _sun: DirectionalLight3D = $Sun


func _ready() -> void:
	_random.seed = layout_seed
	# The physics server knows the shapes of the scene after its first step.
	await get_tree().physics_frame
	await get_tree().physics_frame
	_plant_trees()
	_place_rocks()
	_plant_grass()
	_apply_quality("quality")
	Settings.changed.connect(_apply_quality)
	planted.emit()


## A point on the ground or on a stone, away from trees and from the points in "avoid".
func free_spot(random: RandomNumberGenerator, above: float, avoid: Array[Vector3] = [], distance: float = 3.5) -> Vector3:
	var best := Vector3(0.0, above, 0.0)
	for attempt: int in 40:
		var spot: Vector3 = _ground(_scatter(random, radius - 2.0))
		if spot == Vector3.INF or _is_blocked(spot, 0.8):
			continue
		best = spot + Vector3.UP * above
		if avoid.all(func(other: Vector3) -> bool: return other.distance_to(best) > distance):
			return best
	return best


func _scatter(random: RandomNumberGenerator, reach: float) -> Vector2:
	return Vector2.from_angle(random.randf() * TAU) * reach * sqrt(random.randf())


func _ground(at: Vector2) -> Vector3:
	var query := PhysicsRayQueryParameters3D.create(Vector3(at.x, 12.0, at.y), Vector3(at.x, -1.0, at.y), LAYER_WORLD)
	var hit: Dictionary = get_world_3d().direct_space_state.intersect_ray(query)
	return hit["position"] if not hit.is_empty() else Vector3.INF


func _is_blocked(spot: Vector3, margin: float) -> bool:
	return _blocked.any(func(area: Vector3) -> bool:
		return Vector2(area.x - spot.x, area.z - spot.z).length() < area.y + margin)


func _plant_trees() -> void:
	var bark := _color_material(Color(0.36, 0.25, 0.2))
	var leaves := _color_material(Color.WHITE)
	leaves.vertex_color_use_as_albedo = true
	for material: StandardMaterial3D in [bark, leaves]:  # a tree in front of the camera fades out
		material.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_PIXEL_DITHER
		material.distance_fade_min_distance = 2.0
		material.distance_fade_max_distance = 5.5
	var builder := SurfaceTool.new()
	builder.append_from(_cone(0.13, 0.2, 1.3), 0, Transform3D(Basis(), Vector3.UP * 0.6))
	var mesh: ArrayMesh = builder.commit()
	mesh.surface_set_material(0, bark)
	builder.clear()
	for tier: int in 3:
		var width: float = 1.15 - tier * 0.27
		builder.append_from(_cone(0.02, width, 1.25), 0, Transform3D(Basis(), Vector3.UP * (1.55 + tier * 0.72)))
	mesh = builder.commit(mesh)
	mesh.surface_set_material(1, leaves)

	var places: Array[Transform3D] = []
	var tints: Array[Color] = []
	while places.size() < tree_count:
		var at: Vector2 = Vector2.from_angle(_random.randf() * TAU) * _random.randf_range(radius * 0.5, radius - 0.8)
		var spot: Vector3 = _ground(at)
		if spot == Vector3.INF or spot.y > 0.2 or _is_blocked(spot, 1.1):
			continue
		var size: float = _random.randf_range(0.8, 1.45)
		places.append(Transform3D(Basis(Vector3.UP, _random.randf() * TAU).scaled(Vector3.ONE * size), spot))
		tints.append(Color.from_hsv(_random.randf_range(0.34, 0.45), 0.6, _random.randf_range(0.3, 0.46)))
		_blocked.append(Vector3(spot.x, 0.5 * size, spot.z))
		_add_collision(spot, 0.28 * size, 3.0 * size)
	_add_instances(mesh, places, tints)


func _place_rocks() -> void:
	var sphere := SphereMesh.new()
	sphere.radial_segments = 7
	sphere.rings = 4
	var builder := SurfaceTool.new()
	builder.create_from(sphere, 0)
	builder.deindex()
	builder.generate_normals()
	var mesh: ArrayMesh = builder.commit()
	mesh.surface_set_material(0, _color_material(Color(0.47, 0.46, 0.5)))
	var places: Array[Transform3D] = []
	var tints: Array[Color] = []
	while places.size() < rock_count:
		var spot: Vector3 = _ground(_scatter(_random, radius - 0.5))
		if spot == Vector3.INF or spot.y > 0.2 or spot.length() < 4.0 or _is_blocked(spot, 1.0):
			continue
		var size := Vector3(_random.randf_range(0.7, 1.7), _random.randf_range(0.5, 1.1), _random.randf_range(0.7, 1.5))
		places.append(Transform3D(Basis(Vector3.UP, _random.randf() * TAU).scaled_local(size), spot))
		tints.append(Color.WHITE)
		_blocked.append(Vector3(spot.x, maxf(size.x, size.z) * 0.5, spot.z))
		_add_collision(spot, maxf(size.x, size.z) * 0.42, size.y * 0.9)
	_add_instances(mesh, places, tints)


func _plant_grass() -> void:
	var blade := SurfaceTool.new()
	blade.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i: int in 3:
		var turn := Basis(Vector3.UP, TAU * i / 3.0)
		for corner: Vector3 in [Vector3(-0.045, 0.0, 0.07), Vector3(0.045, 0.0, 0.07), Vector3(0.0, 0.38, 0.17)]:
			blade.set_normal(Vector3.UP)
			blade.set_uv(Vector2(0.5, corner.y / 0.38))
			blade.add_vertex(turn * corner)
	var mesh: ArrayMesh = blade.commit()
	var material := ShaderMaterial.new()
	material.shader = preload("res://shaders/grass.gdshader")
	mesh.surface_set_material(0, material)
	var places: Array[Transform3D] = []
	var tints: Array[Color] = []
	for i: int in grass_count:
		var spot: Vector3 = _ground(_scatter(_random, radius - 0.3))
		if spot == Vector3.INF or spot.y > 0.2 or spot.length() > radius - 1.4 + _random.randf() or _is_blocked(spot, -0.1):
			continue
		var size: float = _random.randf_range(0.6, 1.35)
		places.append(Transform3D(Basis(Vector3.UP, _random.randf() * TAU).scaled(Vector3.ONE * size), spot))
		tints.append(Color.WHITE * _random.randf_range(0.75, 1.25))
	_grass = _add_instances(mesh, places, tints)
	_grass.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func _add_instances(mesh: Mesh, places: Array[Transform3D], tints: Array[Color]) -> MultiMeshInstance3D:
	var multi := MultiMesh.new()
	multi.transform_format = MultiMesh.TRANSFORM_3D
	multi.use_colors = true
	multi.mesh = mesh
	multi.instance_count = places.size()
	for i: int in places.size():
		multi.set_instance_transform(i, places[i])
		multi.set_instance_color(i, tints[i])
	var node := MultiMeshInstance3D.new()
	node.multimesh = multi
	add_child(node)
	return node


func _add_collision(spot: Vector3, shape_radius: float, height: float) -> void:
	var shape := CylinderShape3D.new()
	shape.radius = shape_radius
	shape.height = height
	var collider := CollisionShape3D.new()
	collider.shape = shape
	collider.position = spot + Vector3.UP * height * 0.5
	$Plants.add_child(collider)


func _cone(top: float, bottom: float, height: float) -> CylinderMesh:
	var mesh := CylinderMesh.new()
	mesh.top_radius = top
	mesh.bottom_radius = bottom
	mesh.height = height
	mesh.radial_segments = 9
	mesh.rings = 1
	return mesh


func _color_material(color: Color) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	material.roughness = 0.95
	return material


func _apply_quality(key: String) -> void:
	if key != "quality":
		return
	var quality: Settings.Quality = Settings.value("quality")
	_sun.shadow_enabled = quality != Settings.Quality.LOW
	@warning_ignore("integer_division")
	_grass.multimesh.visible_instance_count = [0, _grass.multimesh.instance_count / 2, -1][quality]
