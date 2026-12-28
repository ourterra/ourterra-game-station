extends Node
## Takes a round from the title to the results and connects the parts. The rules are in rules.gd.

enum State { TITLE, PLAYING, PAUSED, OVER }

const FIREFLY_SCENE: PackedScene = preload("res://scenes/firefly.tscn")
const SLIME_SCENE: PackedScene = preload("res://scenes/slime.tscn")
const START: Vector3 = Vector3(0.0, 0.1, 4.0)

@export var firefly_count: int = 9
@export var slime_count: int = 3
## The same seed gives the same round; 0 takes a new one every time.
@export var round_seed: int = 0

var state: State = State.TITLE
var rules: RoundRules = RoundRules.new()

var _random := RandomNumberGenerator.new()
var _round: int = 0
var _had_mouse: bool = false

@onready var world: World = $World
@onready var player: Player = $Player
@onready var camera: CameraRig = $CameraRig
@onready var fireflies: Node3D = $Fireflies
@onready var slimes: Node3D = $Slimes
@onready var hud: Hud = $Hud
@onready var touch: TouchControls = $TouchControls
@onready var menu: Menu = $Menu


func _ready() -> void:
	player.jumped.connect(func() -> void: Sound.play("jump", _random.randf_range(0.95, 1.05)))
	player.landed.connect(func(speed: float) -> void: Sound.play("land", clampf(12.0 / speed, 0.7, 1.4)))
	player.fell.connect(_on_player_fell)
	menu.play_pressed.connect(start_round)
	menu.resume_pressed.connect(_set_state.bind(State.PLAYING))
	menu.title_pressed.connect(_set_state.bind(State.TITLE))
	Input.joy_connection_changed.connect(func(_device: int, connected: bool) -> void:
		if not connected:
			pause())
	player.place(START)
	await world.planted
	for i: int in slime_count:
		var slime: Slime = SLIME_SCENE.instantiate()
		slime.player = player
		slime.stomped.connect(_on_slime_stomped)
		slime.touched_player.connect(_on_slime_touched)
		slimes.add_child(slime)
	for i: int in firefly_count:
		var firefly: Firefly = FIREFLY_SCENE.instantiate()
		firefly.collected.connect(_on_firefly_collected)
		fireflies.add_child(firefly)
	_populate(7)
	_set_state(State.TITLE)
	Sound.play_music(true)


func _physics_process(delta: float) -> void:
	if state != State.PLAYING:
		return
	rules.tick(delta)
	hud.show_round(rules)
	if rules.is_over():
		var is_best: bool = SaveGame.finish_round(rules.score, rules.collected)
		menu.show_results(rules, SaveGame.best_score, is_best)
		_set_state(State.OVER)


func _process(_delta: float) -> void:
	# In a browser Esc frees the mouse without telling the game: treat that as a pause.
	var has_mouse: bool = Input.mouse_mode == Input.MOUSE_MODE_CAPTURED
	if state == State.PLAYING and _had_mouse and not has_mouse:
		pause()
	_had_mouse = has_mouse


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("pause") and state == State.PLAYING:
		get_viewport().set_input_as_handled()
		pause()


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT or what == NOTIFICATION_APPLICATION_PAUSED:
		pause()


func start_round() -> void:
	_round += 1
	rules = RoundRules.new()
	player.place(START)
	player.protect()
	_populate(round_seed if round_seed != 0 else randi())
	camera.snap_behind_target()
	_set_state(State.PLAYING)


func pause() -> void:
	if state == State.PLAYING:
		_set_state(State.PAUSED)


func _set_state(new_state: State) -> void:
	state = new_state
	get_tree().paused = state == State.PAUSED
	player.controls_on = state == State.PLAYING
	camera.orbit = state == State.TITLE or state == State.OVER
	hud.visible = state != State.TITLE
	touch.set_active(state == State.PLAYING)
	var wants_mouse: bool = state == State.PLAYING and not touch.is_used()
	_had_mouse = false
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED if wants_mouse else Input.MOUSE_MODE_VISIBLE
	menu.open([Menu.Page.TITLE, Menu.Page.NONE, Menu.Page.PAUSE, Menu.Page.RESULTS][state])


func _populate(seed_value: int) -> void:
	_random.seed = seed_value
	var taken: Array[Vector3] = [START]
	for slime: Slime in slimes.get_children():
		var spot: Vector3 = world.free_spot(_random, 0.3, taken, 7.0)
		slime.place(spot, _random.randi())
		taken.append(spot)
	taken = [START]
	for firefly: Firefly in fireflies.get_children():
		var spot: Vector3 = world.free_spot(_random, 1.1, taken)
		firefly.place(spot, _random.randf() * TAU)
		taken.append(spot)


func _on_firefly_collected(firefly: Firefly) -> void:
	if state != State.PLAYING:
		return
	var points: int = rules.collect()
	Sound.play("collect", pow(2.0, (rules.combo - 1) * 2.0 / 12.0))
	hud.pop("+%d" % points, camera.get_viewport().get_camera_3d().unproject_position(firefly.global_position))
	var this_round: int = _round
	await get_tree().create_timer(0.9, false).timeout
	if this_round != _round:
		return
	var others: Array[Vector3] = [player.global_position]
	for other: Firefly in fireflies.get_children():
		others.append(other.home())
	firefly.place(world.free_spot(_random, 1.1, others), _random.randf() * TAU)


func _on_slime_stomped(slime: Slime) -> void:
	player.bounce()
	player.protect()
	Sound.play("stomp")
	hud.pop("Squash!", camera.get_viewport().get_camera_3d().unproject_position(slime.global_position))


func _on_slime_touched(slime: Slime) -> void:
	if state == State.PLAYING and player.hurt(slime.global_position):
		_lose_heart()


func _on_player_fell() -> void:
	player.place(START)
	player.protect()
	if state == State.PLAYING:
		_lose_heart()


func _lose_heart() -> void:
	rules.hurt()
	Sound.play("hurt")
	camera.shake(0.8)
	hud.flash()
