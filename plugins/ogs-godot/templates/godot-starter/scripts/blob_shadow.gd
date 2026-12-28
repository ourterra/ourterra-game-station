extends RayCast3D
## A soft dark spot straight below the player: it shows where a jump will land, in any light.

@onready var _spot: MeshInstance3D = $Mesh


func _physics_process(_delta: float) -> void:
	_spot.visible = is_colliding()
	if not is_colliding():
		return
	var height: float = global_position.y - get_collision_point().y
	_spot.global_position = get_collision_point() + Vector3.UP * 0.02
	_spot.scale = Vector3.ONE * clampf(1.25 - height * 0.12, 0.4, 1.2)
	_spot.transparency = clampf((height - 0.6) * 0.1, 0.0, 0.7)
