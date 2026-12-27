class_name Props
extends RefCounted
## A worn leather satchel left on a rock beside the trail: a close-up PBR material.
## The meshes are built in code so that the demo ships without model files for props.


static func satchel(leather: ORMMaterial3D) -> Node3D:
	var worn := leather.duplicate() as ORMMaterial3D
	worn.albedo_color = Color(1.0, 0.92, 0.85)
	var dark := leather.duplicate() as ORMMaterial3D
	dark.albedo_color = Color(0.45, 0.42, 0.4)
	var brass := StandardMaterial3D.new()
	brass.albedo_color = Color(0.69, 0.55, 0.29)
	brass.metallic = 1.0
	brass.roughness = 0.3

	var bag := Node3D.new()
	bag.name = "Satchel"
	var parts := [  # size, corner radius, position, material
		[Vector3(0.46, 0.3, 0.16), 0.04, Vector3(0, 0.15, 0), leather],
		[Vector3(0.48, 0.045, 0.19), 0.02, Vector3(0, 0.3, 0.003), worn],
		[Vector3(0.48, 0.17, 0.028), 0.012, Vector3(0, 0.215, 0.085), worn],
		[Vector3(0.036, 0.16, 0.012), 0.004, Vector3(-0.12, 0.145, 0.102), dark],
		[Vector3(0.036, 0.16, 0.012), 0.004, Vector3(0.12, 0.145, 0.102), dark],
		[Vector3(0.052, 0.036, 0.012), 0.004, Vector3(-0.12, 0.105, 0.11), brass],
		[Vector3(0.052, 0.036, 0.012), 0.004, Vector3(0.12, 0.105, 0.11), brass],
	]
	for part: Array in parts:
		var instance := MeshInstance3D.new()
		instance.mesh = rounded_box(part[0], part[1])
		instance.material_override = part[3]
		instance.position = part[2]
		bag.add_child(instance)

	# The shoulder strap drapes from both sides onto the rock.
	var points: Array[Vector3] = [
		Vector3(-0.225, 0.27, 0.0), Vector3(-0.3, 0.17, 0.03), Vector3(-0.34, 0.03, 0.1),
		Vector3(-0.2, 0.0, 0.19), Vector3(0.1, 0.005, 0.22), Vector3(0.31, 0.03, 0.12),
		Vector3(0.29, 0.17, 0.03), Vector3(0.225, 0.27, 0.0),
	]
	var strap := MeshInstance3D.new()
	strap.mesh = ribbon_tube(points, 0.019, 0.005)
	strap.material_override = dark
	bag.add_child(strap)
	return bag


## A box with rounded edges: each face is a grid whose border is wrapped around the edges.
static func rounded_box(size: Vector3, radius: float) -> ArrayMesh:
	var half := size / 2.0
	var r := minf(radius, minf(half.x, minf(half.y, half.z)))
	var inner := half - Vector3(r, r, r)
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	var faces := [  # normal, right, up (right x up = normal)
		[Vector3.RIGHT, Vector3.FORWARD, Vector3.UP], [Vector3.LEFT, Vector3.BACK, Vector3.UP],
		[Vector3.UP, Vector3.RIGHT, Vector3.FORWARD], [Vector3.DOWN, Vector3.RIGHT, Vector3.BACK],
		[Vector3.BACK, Vector3.RIGHT, Vector3.UP], [Vector3.FORWARD, Vector3.LEFT, Vector3.UP],
	]
	var first := 0
	for face: Array in faces:
		var normal: Vector3 = face[0]
		var right: Vector3 = face[1]
		var up: Vector3 = face[2]
		var columns := _stops(absf(inner.dot(right)), r)
		var rows := _stops(absf(inner.dot(up)), r)
		var depth := absf(half.dot(normal))
		for b: float in rows:
			for a: float in columns:
				var point := normal * depth + right * a + up * b
				var core := point.clamp(-inner, inner)
				var bent := (point - core).normalized()
				surface.set_normal(bent)
				surface.set_uv(Vector2(a, -b))  # metres
				surface.add_vertex(core + bent * r)
		for j in rows.size() - 1:
			for i in columns.size() - 1:
				var lower := first + j * columns.size() + i
				var upper := lower + columns.size()
				for index: int in [lower, upper, upper + 1, lower, upper + 1, lower + 1]:
					surface.add_index(index)  # clockwise seen from outside
		first += rows.size() * columns.size()
	surface.generate_tangents()
	return surface.commit()


## Grid positions across one face: flat in the middle, even angle steps around the edges.
static func _stops(flat: float, radius: float) -> Array[float]:
	var stops: Array[float] = []
	for degrees: float in [45.0, 30.0, 15.0, 0.0]:
		stops.append(-flat - radius * tan(deg_to_rad(degrees)))
	for degrees: float in [0.0, 15.0, 30.0, 45.0]:
		stops.append(flat + radius * tan(deg_to_rad(degrees)))
	return stops


## A flat strap with an oval cross-section along a smooth path through the points.
static func ribbon_tube(points: Array[Vector3], width: float, thickness: float) -> ArrayMesh:
	var curve := Curve3D.new()
	for i in points.size():
		var before := points[maxi(i - 1, 0)]
		var after := points[mini(i + 1, points.size() - 1)]
		var handle := (after - before) / 6.0  # Catmull-Rom as Bezier handles
		curve.add_point(points[i], -handle, handle)
	var length := curve.get_baked_length()
	var segments := 48
	var sides := 10
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	for s in segments + 1:
		var offset := length * s / segments
		var centre := curve.sample_baked(offset, true)
		var tangent := (curve.sample_baked(minf(offset + 0.01, length), true)
				- curve.sample_baked(maxf(offset - 0.01, 0.0), true)).normalized()
		var side := tangent.cross(Vector3.UP).normalized()
		var lift := side.cross(tangent).normalized()
		for k in sides + 1:
			var angle := TAU * k / sides
			var outward := side * cos(angle) * width + lift * sin(angle) * thickness
			surface.set_normal((side * cos(angle) / width + lift * sin(angle) / thickness).normalized())
			surface.set_uv(Vector2(offset, float(k) / sides * 0.1) * 6.0)
			surface.add_vertex(centre + outward)
	for s in segments:
		for k in sides:
			var a := s * (sides + 1) + k
			var b := a + sides + 1
			for index: int in [a, b + 1, b, a, a + 1, b + 1]:  # clockwise
				surface.add_index(index)
	surface.generate_tangents()
	return surface.commit()
