extends CanvasLayer
## Measures the game on the device it runs on and makes a report to send back.
##
## Show or hide it with F3, with four quick taps in the top left corner, or with set_shown().
## "Record" measures for RECORD_SECONDS; then copy the report or save it as a file. Measure an
## exported release build: the editor and debug builds are slower. The report is JSON in the same
## form as the browser version (ogs-web, perf.js).

signal recorded(report: Dictionary)

const FORMAT: String = "ogs-perf 1"
const TAPS: int = 4
const TAP_AREA: float = 0.16
const TAP_SECONDS: float = 0.5

var record_seconds: float = 20.0
var report: Dictionary = {}

var _frame_ms := PackedFloat32Array()
var _draw_calls := PackedFloat32Array()
var _primitives := PackedFloat32Array()
var _last_usec: int = 0
var _recording: bool = false
var _seconds: float = 0.0
var _live_ms: float = 0.0
var _live_wait: float = 0.0
var _taps: int = 0
var _last_tap: float = -1.0
var _panel: PanelContainer
var _text: Label
var _record: Button
var _copy: Button
var _save: Button


func _ready() -> void:
	layer = 100
	process_mode = Node.PROCESS_MODE_ALWAYS
	_build()
	set_shown(false)


func set_shown(on: bool) -> void:
	visible = on
	set_process(on or _recording)
	_last_usec = 0


func start_recording(seconds: float = record_seconds) -> void:
	record_seconds = seconds
	_frame_ms.clear()
	_draw_calls.clear()
	_primitives.clear()
	_seconds = 0.0
	_last_usec = 0
	_recording = true
	_record.disabled = true
	set_process(true)


func _input(event: InputEvent) -> void:
	if event is InputEventKey and event.is_pressed() and not event.is_echo() and (event as InputEventKey).keycode == KEY_F3:
		set_shown(not visible)
	elif event is InputEventScreenTouch and event.is_pressed():
		var size: Vector2 = get_viewport().get_visible_rect().size
		var at: Vector2 = (event as InputEventScreenTouch).position
		var now: float = Time.get_ticks_msec() / 1000.0
		var is_corner: bool = maxf(at.x, at.y) < minf(size.x, size.y) * TAP_AREA * 1.5
		_taps = (_taps + 1 if now - _last_tap < TAP_SECONDS else 1) if is_corner else 0
		_last_tap = now
		if _taps >= TAPS:
			_taps = 0
			set_shown(not visible)


func _process(_delta: float) -> void:
	# The real time between frames; _delta is smoothed and capped by the engine.
	var now: int = Time.get_ticks_usec()
	var frame_ms: float = (now - _last_usec) / 1000.0
	var is_first: bool = _last_usec == 0
	_last_usec = now
	if is_first:
		return
	_live_ms = lerpf(_live_ms, frame_ms, 0.1) if _live_ms > 0.0 else frame_ms
	if _recording:
		_frame_ms.append(frame_ms)
		_draw_calls.append(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
		_primitives.append(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME))
		_seconds += frame_ms / 1000.0
		if _seconds >= record_seconds:
			_finish()
	_live_wait -= frame_ms / 1000.0
	if visible and _live_wait <= 0.0:
		_live_wait = 0.25
		_show_live()


func _finish() -> void:
	_recording = false
	_record.disabled = false
	_copy.visible = true
	_save.visible = true
	report = _make_report()
	set_process(visible)
	recorded.emit(report)


func _make_report() -> Dictionary:
	var missing: Array[String] = []
	var video: float = Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0
	if video <= 0.0:
		missing.append("video memory")
	var main_memory: float = OS.get_static_memory_usage() / 1048576.0
	if main_memory <= 0.0:
		missing.append("main memory (Godot counts it in debug builds only)")
	var total: float = 0.0
	for frame: float in _frame_ms:
		total += frame
	return {
		"report": FORMAT,
		"game": ProjectSettings.get_setting("application/config/name", ""),
		"engine": "Godot %s%s" % [Engine.get_version_info()["string"], " (debug build)" if OS.is_debug_build() else ""],
		"date": Time.get_datetime_string_from_system(true) + "Z",
		"device": {
			"system": "%s %s" % [OS.get_name(), OS.get_version()],
			"model": OS.get_model_name(),
			"gpu": RenderingServer.get_video_adapter_name(),
			"cores": OS.get_processor_count(),
			"refresh_rate": DisplayServer.screen_get_refresh_rate(),
		},
		"screen": {
			"pixels": _pair(DisplayServer.window_get_size()),
			"render_scale": get_tree().root.scaling_3d_scale,
			"renderer": RenderingServer.get_current_rendering_method(),
		},
		"seconds": snappedf(total / 1000.0, 0.01),
		"frames": _frame_ms.size(),
		"fps_average": snappedf(_frame_ms.size() * 1000.0 / maxf(total, 0.001), 0.1),
		"frame_ms": _summary(_frame_ms),
		"draw_calls": _peak(_draw_calls),
		"primitives": _peak(_primitives),
		"memory_mb": {
			"video": _known(video),
			"main": _known(main_memory),
		},
		"not_available": missing,
	}


## Null when the platform does not tell.
func _known(megabytes: float) -> Variant:
	if megabytes > 0.0:
		return snappedf(megabytes, 0.1)
	return null


func _summary(values: PackedFloat32Array) -> Dictionary:
	var sorted: PackedFloat32Array = values.duplicate()
	sorted.sort()
	var at := func(share: float) -> float:
		return snappedf(sorted[mini(int(share * sorted.size()), sorted.size() - 1)], 0.01)
	return {"median": at.call(0.5), "p95": at.call(0.95), "p99": at.call(0.99), "worst": at.call(1.0)}


func _peak(values: PackedFloat32Array) -> Dictionary:
	var total: float = 0.0
	var most: float = 0.0
	for value: float in values:
		total += value
		most = maxf(most, value)
	return {"average": roundi(total / maxi(values.size(), 1)), "most": int(most)}


func _pair(size: Vector2i) -> Array[int]:
	return [size.x, size.y]


func _show_live() -> void:
	if not report.is_empty() and not _recording:
		var frame: Dictionary = report["frame_ms"]
		_text.text = "%.0f fps on average, worst frame %.0f ms\n95 %% of the frames under %.1f ms\nup to %d draw calls" % [
				report["fps_average"], frame["worst"], frame["p95"], report["draw_calls"]["most"]]
		return
	var size: Vector2i = DisplayServer.window_get_size()
	_text.text = "%.0f fps, %.1f ms\n%d x %d, 3D scale %.2f\n%d draw calls, %d MB video memory%s" % [
			1000.0 / maxf(_live_ms, 0.001), _live_ms, size.x, size.y, get_tree().root.scaling_3d_scale,
			Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
			Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0,
			"\nrecording %d s" % ceili(record_seconds - _seconds) if _recording else ""]


func _on_copy() -> void:
	DisplayServer.clipboard_set(JSON.stringify(report, "  "))
	_text.text = "Copied. Paste it into a message."
	_live_wait = 2.0


func _on_save() -> void:
	var text: String = JSON.stringify(report, "  ")
	var file_name: String = "perf-%s.json" % Time.get_datetime_string_from_system().replace(":", "-")
	if OS.has_feature("web"):
		JavaScriptBridge.download_buffer(text.to_utf8_buffer(), file_name, "application/json")
		_text.text = "Saved as %s" % file_name
	else:
		var file := FileAccess.open("user://" + file_name, FileAccess.WRITE)
		if file != null:
			file.store_string(text)
			file.close()
		_text.text = ("Saved: " + ProjectSettings.globalize_path("user://" + file_name)) if file != null else "Not saved"
	_live_wait = 4.0


func _build() -> void:
	_panel = PanelContainer.new()
	_panel.position = Vector2(12.0, 84.0)  # below a score line, beside a centered menu
	add_child(_panel)
	var column := VBoxContainer.new()
	_panel.add_child(column)
	_text = Label.new()
	_text.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_text.custom_minimum_size.x = 300.0
	column.add_child(_text)
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	column.add_child(row)
	_record = _button(row, "Record %d s" % int(record_seconds), start_recording)
	_copy = _button(row, "Copy", _on_copy)
	_save = _button(row, "Save", _on_save)
	_copy.visible = false
	_save.visible = false


func _button(row: Control, text: String, action: Callable) -> Button:
	var button := Button.new()
	button.text = text
	button.custom_minimum_size = Vector2(96.0, 48.0)
	button.focus_mode = Control.FOCUS_NONE  # Space and Enter stay with the game
	button.pressed.connect(func() -> void: action.call())
	row.add_child(button)
	return button
