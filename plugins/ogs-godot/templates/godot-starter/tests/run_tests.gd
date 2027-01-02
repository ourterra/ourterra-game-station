extends SceneTree
## Tests the rules, settings and saves, then plays the real game with simulated input.
##   godot --headless --fixed-fps 60 --path . --script res://tests/run_tests.gd
## Exits with 1 if anything fails. --fixed-fps runs game time as fast as the computer allows.

const FOLDER: String = "user://tests"

var _failures: int = 0
var _checks: int = 0


func _initialize() -> void:
	DirAccess.make_dir_recursive_absolute(FOLDER)
	_run()


func _run() -> void:
	await process_frame  # the autoloads are in the tree from here on
	_test_rules()
	_test_settings()
	_test_save_game()
	await _test_play()
	await _test_measuring()
	for file: String in DirAccess.get_files_at(FOLDER):
		DirAccess.remove_absolute(FOLDER.path_join(file))
	print("%d checks, %d failure(s)" % [_checks, _failures])
	OS.delay_msec(300)  # the sound thread lets go of what was still playing
	await process_frame
	quit(1 if _failures > 0 else 0)


func _expect(condition: bool, what: String) -> void:
	_checks += 1
	if not condition:
		_failures += 1
		printerr("FAIL: ", what)


func _test_rules() -> void:
	var rules := RoundRules.new()
	_expect(rules.collect() == 10 and rules.collect() == 20, "a quick second firefly doubles the points")
	for i: int in 10:
		rules.collect()
	_expect(rules.combo == RoundRules.MAX_COMBO, "the combo has a limit")
	rules.tick(RoundRules.COMBO_SECONDS + 0.1)
	_expect(rules.combo == 0 and rules.collect() == 10, "the combo runs out")
	rules.hurt()
	_expect(rules.hearts == RoundRules.MAX_HEARTS - 1 and rules.combo == 0, "a hit costs a heart and the combo")
	rules.hurt()
	rules.hurt()
	var score: int = rules.score
	_expect(rules.is_over(), "no hearts end the round")
	_expect(rules.collect() == 0 and rules.score == score, "nothing counts after the end")
	rules = RoundRules.new()
	rules.tick(RoundRules.ROUND_SECONDS + 5.0)
	_expect(rules.time_left == 0.0 and rules.is_over(), "the time ends the round and does not go below zero")


func _test_settings() -> void:
	var settings: Node = root.get_node("Settings").get_script().new()
	settings.path = FOLDER.path_join("settings.cfg")
	var file := ConfigFile.new()
	file.set_value("settings", "music", 7.5)
	file.set_value("settings", "look_speed", "fast")
	file.set_value("settings", "invert_y", true)
	file.set_value("settings", "quality", 1)
	file.save(settings.path)
	settings.load_settings()
	_expect(settings.value("music") == 1.0, "a volume outside the range is clamped")
	_expect(settings.value("look_speed") == 1.0, "a value of the wrong type falls back to the default")
	_expect(settings.value("invert_y") == true and settings.value("quality") == 1, "valid values are kept")
	settings._values["effects"] = 0.25
	_expect(settings.save_settings() == OK, "settings are written")
	settings._values["effects"] = 0.9
	settings.load_settings()
	_expect(settings.value("effects") == 0.25, "settings are read back")
	settings.free()


func _test_save_game() -> void:
	var save: Node = root.get_node("SaveGame").get_script().new()
	save.path = FOLDER.path_join("save.json")
	_expect(save.finish_round(120, 6), "the first score is the best")
	_expect(not save.finish_round(80, 4), "a lower score is not")
	_expect(save.best_score == 120 and save.rounds == 2 and save.fireflies == 10, "totals add up")
	_write(save.path, "{ broken")
	save.load_game()
	_expect(save.best_score == 120 and save.rounds == 1, "a damaged save falls back to the backup")
	_write(save.path, JSON.stringify({"version": 1, "best_score": -5, "rounds": "many"}))
	save.load_game()
	_expect(save.best_score == 0 and save.rounds == 0, "impossible values are not taken over")
	_write(save.path, JSON.stringify({"version": 99, "best_score": 5}))
	_write(save.path + ".bak", "")
	save.load_game()
	_expect(save.best_score == 0, "a save from a newer version is not misread")
	save.free()


func _write(path: String, text: String) -> void:
	var file := FileAccess.open(path, FileAccess.WRITE)
	file.store_string(text)
	file.close()


func _test_play() -> void:
	root.get_node("SaveGame").path = FOLDER.path_join("played.json")
	root.get_node("SaveGame").load_game()
	var game: Node = load("res://scenes/main.tscn").instantiate()
	game.round_seed = 3
	root.add_child(game)
	await _seconds(0.5)
	_expect(game.state == game.State.TITLE and game.menu.visible, "the game starts with the title")
	_expect(game.fireflies.get_child_count() == game.firefly_count, "fireflies are placed")
	var wide: Vector2i = root.size
	for size: Vector2i in [Vector2i(400, 800), Vector2i(1280, 720)]:
		root.size = size
		await process_frame
		var seen: Vector2 = root.get_visible_rect().size
		_expect(absf(minf(seen.x, seen.y) - 720.0) < 2.0, "the interface fits a window of %d x %d" % [size.x, size.y])
	root.size = wide
	game.menu.get_node("%Play").pressed.emit()
	await _seconds(0.3)
	_expect(game.state == game.State.PLAYING and not game.menu.visible, "Play starts a round")

	# Nothing may disturb the movement checks.
	for slime: Slime in game.slimes.get_children():
		slime.process_mode = Node.PROCESS_MODE_DISABLED
		slime.global_position.y = 50.0
	var player: Player = game.player
	var start: Vector3 = player.global_position
	_hold("move_forward")
	await _seconds(0.5)
	_let_go("move_forward")
	_expect(player.global_position.distance_to(start) > 1.5, "the player walks")
	await _seconds(0.5)
	_expect(player.is_on_floor(), "the player stands on the ground")

	var ground: float = player.global_position.y
	_hold("jump")
	var top: float = await _highest(player, 0.5)
	_let_go("jump")
	_expect(top - ground > 1.7 and top - ground < 2.6, "a full jump is about 2.1 m high (%.2f)" % (top - ground))
	await _seconds(0.8)
	_hold("jump")
	await physics_frame
	await physics_frame
	_let_go("jump")
	var small: float = await _highest(player, 0.5)
	_expect(small - ground > 0.2 and small < top - 0.4, "a tap gives a smaller jump (%.2f)" % (small - ground))
	await _seconds(0.8)

	var firefly: Firefly = game.fireflies.get_child(0)
	firefly.place(player.global_position + Vector3.UP * 0.8, 0.0)
	await _seconds(0.3)
	_expect(game.rules.collected >= 1 and game.rules.score >= 10, "touching a firefly scores")
	var message: Label = game.hud.get_child(-1)
	var message_size: int = game.hud.get_node("%Combo").get_theme_font_size("font_size")
	_expect(message.text.begins_with("+") and message.get_theme_font_size("font_size") == message_size, "the points appear in the style of the interface")
	await _seconds(1.2)
	_expect(firefly.global_position.distance_to(player.global_position) > 2.0, "the firefly comes back elsewhere")

	var slime: Slime = game.slimes.get_child(0)
	slime.process_mode = Node.PROCESS_MODE_INHERIT
	slime.place(player.global_position + Vector3(0.5, 0.1, 0.0), 1)
	await _seconds(0.3)
	_expect(game.rules.hearts == RoundRules.MAX_HEARTS - 1, "a slime costs one heart, not more")
	slime.process_mode = Node.PROCESS_MODE_DISABLED
	await _seconds(1.6)
	slime.process_mode = Node.PROCESS_MODE_INHERIT
	slime.place(player.global_position, 1)
	player.place(slime.global_position + Vector3.UP * 1.6)
	await _seconds(0.45)
	_expect(slime.state == Slime.State.FLAT, "jumping on a slime squashes it")
	_expect(game.rules.hearts == RoundRules.MAX_HEARTS - 1, "squashing costs nothing")

	var hearts: int = game.rules.hearts
	player.place(Vector3(40.0, 1.0, 0.0))
	await _seconds(1.5)
	_expect(game.rules.hearts == hearts - 1 and player.global_position.length() < 20.0, "falling into the sea costs a heart and brings the player back")

	_tap("pause")
	await _seconds(0.1)
	var time_left: float = game.rules.time_left
	_expect(game.state == game.State.PAUSED and paused and game.menu.visible, "pause opens the menu")
	await _seconds(0.5)
	_expect(game.rules.time_left == time_left, "the clock stands still while paused")
	_tap("pause")
	await _seconds(0.2)
	_expect(game.state == game.State.PLAYING and not paused, "pause again continues")

	game.rules.score = 500
	game.rules.time_left = 0.05
	await _seconds(0.3)
	_expect(game.state == game.State.OVER and game.menu.visible, "the round ends when the time is up")
	_expect(root.get_node("SaveGame").best_score == 500, "the best score is saved")
	game.menu.get_node("%Again").pressed.emit()
	await _seconds(0.2)
	_expect(game.state == game.State.PLAYING and game.rules.score == 0, "a new round starts from zero")
	game.queue_free()
	await _seconds(0.1)


func _test_measuring() -> void:
	var overlay: CanvasLayer = root.get_node("PerfOverlay")
	overlay.set_shown(true)
	overlay.start_recording(0.05)
	var report: Dictionary = await overlay.recorded
	_expect(report["frames"] > 0 and report["frame_ms"]["worst"] >= report["frame_ms"]["median"], "the overlay measures frames")
	_expect(JSON.parse_string(JSON.stringify(report)) is Dictionary, "the report is valid JSON")
	overlay.set_shown(false)


func _hold(action: String) -> void:
	Input.action_press(action)


func _let_go(action: String) -> void:
	Input.action_release(action)


func _tap(action: String) -> void:
	for pressed: bool in [true, false]:
		var event := InputEventAction.new()
		event.action = action
		event.pressed = pressed
		Input.parse_input_event(event)


func _seconds(time: float) -> void:
	for i: int in ceili(time * Engine.physics_ticks_per_second):
		await physics_frame


func _highest(body: Node3D, time: float) -> float:
	var top: float = body.global_position.y
	for i: int in ceili(time * Engine.physics_ticks_per_second):
		await physics_frame
		top = maxf(top, body.global_position.y)
	return top
