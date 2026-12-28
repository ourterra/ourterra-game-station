class_name Flipbook
extends GPUParticles3D
## add_child(Flipbook.create("res://assets/effects/explosion.json"))


static func create(sheet_path: String, tint := Color.WHITE) -> Flipbook:
	var facts: Dictionary = (load(sheet_path) as JSON).data
	var size: float = facts["size_m"]
	var pivot: Array = facts["pivot"]
	var adds: bool = facts["blend"] == "add"

	var material := StandardMaterial3D.new()
	material.albedo_texture = load(sheet_path.get_base_dir().path_join(facts["image"]))
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.blend_mode = BaseMaterial3D.BLEND_MODE_ADD if adds else BaseMaterial3D.BLEND_MODE_MIX
	material.vertex_color_use_as_albedo = true
	material.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	material.particles_anim_h_frames = facts["columns"]
	material.particles_anim_v_frames = facts["rows"]
	material.particles_anim_loop = facts["loop"]

	var quad := QuadMesh.new()
	quad.size = Vector2(size, size)
	quad.center_offset = Vector3(0.5 - pivot[0], 0.5 - pivot[1], 0.0) * size
	quad.material = material

	var motion := ParticleProcessMaterial.new()
	motion.gravity = Vector3.ZERO
	motion.color = tint
	motion.anim_speed_min = 1.0
	motion.anim_speed_max = 1.0

	var effect := Flipbook.new()
	effect.amount = 1
	effect.lifetime = facts["frames"] / facts["fps"]
	effect.fixed_fps = facts["fps"]
	effect.one_shot = not facts["loop"]
	effect.process_material = motion
	effect.draw_pass_1 = quad
	effect.finished.connect(effect.queue_free)
	return effect
