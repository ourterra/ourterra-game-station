extends Node
## Player settings: applied at once and kept in user://settings.cfg.
## Read them with Settings.value("music"), change them with Settings.put("music", 0.5).

signal changed(key: String)

enum Quality { LOW, MEDIUM, HIGH }

const SECTION: String = "settings"
const DEFAULTS: Dictionary = {
	"music": 0.6,
	"effects": 0.8,
	"look_speed": 1.0,
	"invert_y": false,
	"screen_shake": true,
	"quality": Quality.HIGH,
	"fullscreen": false,
	"measurements": false,
}
const RANGES: Dictionary = {
	"music": [0.0, 1.0],
	"effects": [0.0, 1.0],
	"look_speed": [0.2, 3.0],
	"quality": [Quality.LOW, Quality.HIGH],
}
const SAVE_DELAY: float = 0.5

var path: String = "user://settings.cfg"
var _values: Dictionary = DEFAULTS.duplicate()
var _save_in: float = -1.0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	if is_phone():
		_values["quality"] = Quality.MEDIUM
	load_settings()
	for key: String in _values:
		_apply(key)


func _process(delta: float) -> void:
	# A dragged slider changes many times: write the file once it rests.
	if _save_in >= 0.0:
		_save_in -= delta
		if _save_in < 0.0:
			save_settings()


func _exit_tree() -> void:
	if _save_in >= 0.0:
		save_settings()


func value(key: String) -> Variant:
	return _values[key]


func put(key: String, new_value: Variant) -> void:
	var checked: Variant = _checked(key, new_value)
	if checked == _values[key]:
		return
	_values[key] = checked
	_apply(key)
	_save_in = SAVE_DELAY
	changed.emit(key)


func load_settings() -> void:
	var file := ConfigFile.new()
	if file.load(path) != OK:
		return
	for key: String in DEFAULTS:
		_values[key] = _checked(key, file.get_value(SECTION, key, _values[key]))


func save_settings() -> Error:
	_save_in = -1.0
	var file := ConfigFile.new()
	for key: String in _values:
		file.set_value(SECTION, key, _values[key])
	return file.save(path)


func is_phone() -> bool:
	return OS.has_feature("mobile") or OS.has_feature("web_android") or OS.has_feature("web_ios")


## The file can be edited or damaged: a wrong type falls back to the default, a number is clamped.
func _checked(key: String, raw: Variant) -> Variant:
	var fallback: Variant = DEFAULTS[key]
	if fallback is bool:
		return raw if raw is bool else fallback
	if not (raw is float or raw is int):
		return fallback
	var limits: Array = RANGES[key]
	if fallback is int:
		return clampi(int(raw), limits[0], limits[1])
	return clampf(float(raw), limits[0], limits[1])


func _apply(key: String) -> void:
	match key:
		"music":
			AudioServer.set_bus_volume_linear(AudioServer.get_bus_index("Music"), _values[key])
		"effects":
			AudioServer.set_bus_volume_linear(AudioServer.get_bus_index("SFX"), _values[key])
		"quality":
			var viewport := get_viewport()
			viewport.scaling_3d_scale = [0.7, 0.85, 1.0][_values[key]]
			viewport.msaa_3d = [Viewport.MSAA_DISABLED, Viewport.MSAA_2X, Viewport.MSAA_4X][_values[key]]
		"fullscreen":
			if is_phone() or DisplayServer.get_name() == "headless":
				return
			var is_full: bool = DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN
			if is_full != _values[key]:
				DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if _values[key]
						else DisplayServer.WINDOW_MODE_WINDOWED)
		"measurements":
			PerfOverlay.set_shown(_values[key])
