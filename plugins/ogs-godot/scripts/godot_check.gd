extends SceneTree
## Ourterra Game Station project checker, run by check_project.py:
##   godot --headless --path <project> --script <this file> -- [--include-addons]
## Loads every script, shader, scene and resource, compiles shaders, and prints
## one line "OGS_CHECK:{json}". Exits with 1 if anything fails. Needs Godot 4.5+.

const SKIP_ROOT_DIRS: Array[String] = ["build", "builds", "export"]
const EXTENSIONS: Array[String] = ["gd", "gdshader", "tscn", "tres"]


class Capture extends Logger:
	var _mutex := Mutex.new()
	var _errors: Array[String] = []

	func _log_error(_function: String, file: String, line: int, code: String, rationale: String,
			_editor_notify: bool, error_type: int, _backtraces: Array[ScriptBacktrace]) -> void:
		if error_type == ERROR_TYPE_WARNING:
			return
		var message := rationale if not rationale.is_empty() else code
		var location := "line %d" % line if file.is_empty() else "%s:%d" % [file, line]
		if file.begins_with("res://") or file.is_empty():
			message = "%s: %s" % [location, message]
		_mutex.lock()
		_errors.append(message)
		_mutex.unlock()

	func take() -> Array[String]:
		_mutex.lock()
		var out: Array[String] = _errors.duplicate()
		_errors.clear()
		_mutex.unlock()
		return out


var _capture := Capture.new()


func _initialize() -> void:
	OS.add_logger(_capture)
	var include_addons := "--include-addons" in OS.get_cmdline_user_args()
	var paths: Array[String] = []
	_collect("res://", include_addons, paths)
	var failures: Array[Dictionary] = []
	for path in paths:
		var problems := _check(path)
		if not problems.is_empty():
			failures.append({"path": path, "errors": problems})
	OS.remove_logger(_capture)
	print("OGS_CHECK:" + JSON.stringify({"checked": paths.size(), "failures": failures}))
	quit(1 if not failures.is_empty() else 0)


func _collect(folder: String, include_addons: bool, out: Array[String]) -> void:
	if FileAccess.file_exists(folder.path_join(".gdignore")):
		return
	var dir := DirAccess.open(folder)
	if dir == null:
		return
	for sub in dir.get_directories():
		if sub.begins_with(".") or (folder == "res://" and sub in SKIP_ROOT_DIRS):
			continue
		if sub == "addons" and not include_addons:
			continue
		_collect(folder.path_join(sub), include_addons, out)
	for file in dir.get_files():
		if file.get_extension() in EXTENSIONS:
			out.append(folder.path_join(file))


func _check(path: String) -> Array[String]:
	_capture.take()
	# Scripts are re-read so that errors logged earlier (autoloads, preloads) show up again.
	var mode := ResourceLoader.CACHE_MODE_IGNORE if path.ends_with(".gd") else ResourceLoader.CACHE_MODE_REUSE
	var resource := ResourceLoader.load(path, "", mode)
	var problems: Array[String] = []
	if resource is Shader:
		# Shaders compile lazily; asking for the uniform list forces it.
		(resource as Shader).get_shader_uniform_list()
	problems.append_array(_capture.take())
	if resource == null:
		problems.append("could not be loaded")
	elif resource is Script:
		var script := resource as Script
		if not script.can_instantiate() and not script.is_abstract() and problems.is_empty():
			problems.append("did not compile (the error is reported above)")
	return _deduplicate(problems)


func _deduplicate(messages: Array[String]) -> Array[String]:
	var unique: Array[String] = []
	for message in messages:
		if message not in unique:
			unique.append(message)
	# Drop generic follow-up lines when a specific error is already listed.
	var specific: Array[String] = []
	for message in unique:
		if not ("Failed to load script" in message or "Shader compilation failed" in message):
			specific.append(message)
	return specific if not specific.is_empty() else unique
