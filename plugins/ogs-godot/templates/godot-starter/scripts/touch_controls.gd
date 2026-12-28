class_name TouchControls
extends CanvasLayer
## On-screen stick, jump and pause for touch screens. The camera reads the free right side itself.
## They press the same input actions as keys and gamepads, so the game does not know the difference.

const JUMP_SIZE: float = 116.0
const PAUSE_SIZE: float = 64.0
const MARGIN: float = 28.0

@onready var _stick: VirtualJoystick = $Stick
@onready var _jump: TouchScreenButton = $Jump
@onready var _pause: TouchScreenButton = $Pause


func _ready() -> void:
	_jump.texture_normal = _button_texture(int(JUMP_SIZE), func(p: Vector2) -> bool:
		return absf(p.y + 0.18 - absf(p.x) * 0.9) < 0.1 and absf(p.x) < 0.38)
	_pause.texture_normal = _button_texture(int(PAUSE_SIZE), func(p: Vector2) -> bool:
		return absf(absf(p.x) - 0.2) < 0.09 and absf(p.y) < 0.34)
	get_viewport().size_changed.connect(_arrange)
	_arrange()
	set_active(false)


func is_used() -> bool:
	return DisplayServer.is_touchscreen_available() and Settings.is_phone()


func set_active(on: bool) -> void:
	visible = on and is_used()


func _arrange() -> void:
	var size: Vector2 = get_viewport().get_visible_rect().size
	var inset: Vector2 = _safe_inset(size)
	_stick.position = Vector2(0.0, size.y * 0.35)
	_stick.size = Vector2(size.x * 0.45, size.y * 0.65)
	_jump.position = size - Vector2.ONE * (JUMP_SIZE + MARGIN) - inset
	_pause.position = Vector2(size.x - PAUSE_SIZE - MARGIN * 0.6 - inset.x, 74.0 + inset.y)


## Distance to keep from notches and round corners, in viewport units.
func _safe_inset(size: Vector2) -> Vector2:
	if not OS.has_feature("mobile"):
		return Vector2.ZERO
	var window: Vector2 = DisplayServer.window_get_size()
	var safe: Rect2 = DisplayServer.get_display_safe_area()
	var side: float = maxf(safe.position.x, window.x - safe.end.x)
	var edge: float = maxf(safe.position.y, window.y - safe.end.y)
	return Vector2(maxf(side, 0.0), maxf(edge, 0.0)) * size / window


## Draws a round button; "icon" says for a point from -1 to 1 whether it belongs to the sign.
func _button_texture(size: int, icon: Callable) -> ImageTexture:
	var image := Image.create_empty(size, size, false, Image.FORMAT_RGBA8)
	for y: int in size:
		for x: int in size:
			var p := Vector2(x + 0.5, y + 0.5) / size * 2.0 - Vector2.ONE
			var edge: float = clampf((1.0 - p.length()) * size * 0.5, 0.0, 1.0)
			var is_bright: bool = icon.call(p) or p.length() > 0.93
			var color := Color(1.0, 1.0, 1.0, 0.85) if is_bright else Color(0.05, 0.06, 0.14, 0.35)
			image.set_pixel(x, y, Color(color, color.a * edge))
	return ImageTexture.create_from_image(image)
