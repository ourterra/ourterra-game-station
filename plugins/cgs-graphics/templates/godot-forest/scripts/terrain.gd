class_name Terrain
extends RefCounted
## Builds the ground mesh, the stream surface and the lookup textures the shaders use.


static func ground(segments: int) -> ArrayMesh:
	var count := segments + 1
	var step := World.SIZE / segments
	var heights := PackedFloat32Array()
	heights.resize(count * count)
	for row in count:
		for col in count:
			heights[row * count + col] = World.height(col * step - World.SIZE / 2.0, row * step - World.SIZE / 2.0)

	var vertices := PackedVector3Array()
	var normals := PackedVector3Array()
	var tangents := PackedFloat32Array()
	var uvs := PackedVector2Array()
	for row in count:
		for col in count:
			var x := col * step - World.SIZE / 2.0
			var z := row * step - World.SIZE / 2.0
			var dx := (heights[row * count + mini(col + 1, segments)] - heights[row * count + maxi(col - 1, 0)]) / (2.0 * step)
			var dz := (heights[mini(row + 1, segments) * count + col] - heights[maxi(row - 1, 0) * count + col]) / (2.0 * step)
			vertices.append(Vector3(x, heights[row * count + col], z))
			normals.append(Vector3(-dx, 1.0, -dz).normalized())
			var tangent := Vector3(1.0, dx, 0.0).normalized()
			tangents.append_array(PackedFloat32Array([tangent.x, tangent.y, tangent.z, 1.0]))
			uvs.append(Vector2(x, z))

	var indices := PackedInt32Array()
	for row in segments:
		for col in segments:
			var a := row * count + col
			var b := a + 1
			var c := a + count
			var d := c + 1
			indices.append_array(PackedInt32Array([a, b, d, a, d, c]))  # clockwise front faces

	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = vertices
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_TANGENT] = tangents
	arrays[Mesh.ARRAY_TEX_UV] = uvs
	arrays[Mesh.ARRAY_INDEX] = indices
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh


static func stream(steps: int = 200) -> ArrayMesh:
	var level := World.water_level()
	var vertices := PackedVector3Array()
	var normals := PackedVector3Array()
	var indices := PackedInt32Array()
	for i in steps + 1:
		var x := (float(i) / steps - 0.5) * World.SIZE
		for side: float in [-1.0, 1.0]:
			vertices.append(Vector3(x, level, World.stream_z(x) + side * World.STREAM_HALF_WIDTH))
			normals.append(Vector3.UP)
	for i in steps:
		var a := i * 2
		indices.append_array(PackedInt32Array([a, a + 2, a + 3, a, a + 3, a + 1]))
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = vertices
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_INDEX] = indices
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh


static func height_texture(resolution: int = 256) -> ImageTexture:
	var data := PackedFloat32Array()
	data.resize(resolution * resolution)
	for row in resolution:
		for col in resolution:
			var x := (float(col) / (resolution - 1) - 0.5) * World.SIZE
			var z := (float(row) / (resolution - 1) - 0.5) * World.SIZE
			data[row * resolution + col] = World.height(x, z)
	var image := Image.create_from_data(resolution, resolution, false, Image.FORMAT_RF, data.to_byte_array())
	return ImageTexture.create_from_image(image)


## A cheap stand-in for global illumination: less sky light reaches the ground under trees.
static func canopy_texture(trees: Array, resolution: int = 256) -> ImageTexture:
	var cover := PackedFloat32Array()
	cover.resize(resolution * resolution)
	var to_texel := resolution / World.SIZE
	for tree: Dictionary in trees:
		var radius: float = 2.8 * tree["scale"] * to_texel
		var cx: float = (tree["x"] + World.SIZE / 2.0) * to_texel
		var cz: float = (tree["z"] + World.SIZE / 2.0) * to_texel
		for row in range(maxi(0, floori(cz - radius)), mini(resolution - 1, ceili(cz + radius)) + 1):
			for col in range(maxi(0, floori(cx - radius)), mini(resolution - 1, ceili(cx + radius)) + 1):
				var d2 := (pow(col - cx, 2.0) + pow(row - cz, 2.0)) / (radius * radius)
				if d2 < 1.0:
					cover[row * resolution + col] += 1.0 - d2
	var bytes := PackedByteArray()
	bytes.resize(cover.size())
	for i in cover.size():
		bytes[i] = roundi(255.0 * (1.0 - minf(0.6, cover[i] * 0.38)))
	return ImageTexture.create_from_image(Image.create_from_data(resolution, resolution, false, Image.FORMAT_R8, bytes))
