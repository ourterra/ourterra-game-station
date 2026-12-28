extends Node
## Every sound of the game, synthesized at start: no audio files, no licences.
## To use your own sounds, load them in _samples, for example
## _samples["jump"] = preload("res://assets/audio/jump.wav").
## Effects play on the bus "SFX", music on "Music" (default_bus_layout.tres).

const RATE: int = 22050
const VOICES: int = 8
const BEAT: float = 0.42
## Semitones above the root of the music: a pentatonic scale, so every note fits.
const SCALE: Array[int] = [0, 3, 5, 7, 10, 12, 15, 17]
const ROOTS: Array[int] = [0, 0, -4, -4, 3, 3, -2, -2]

var _samples: Dictionary[String, AudioStream] = {}
var _voices: Array[AudioStreamPlayer] = []
var _next_voice: int = 0
var _notes: Array[AudioStreamPlayer] = []
var _music_on: bool = false
var _to_next_note: float = 0.0
var _step: int = 0
var _random := RandomNumberGenerator.new()


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_random.seed = 5
	for i: int in VOICES:
		_voices.append(_player("SFX"))
	for i: int in 4:
		_notes.append(_player("Music"))
	# One sound per frame keeps the title screen smooth on phones.
	var recipes: Dictionary[String, Callable] = {
		"click": _render.bind(0.05, func(t: float, k: float) -> float:
			return 0.35 * sin(TAU * 1200.0 * t) * (1.0 - k)),
		"jump": _render.bind(0.2, func(t: float, k: float) -> float:
			return 0.4 * sin(TAU * (300.0 + 900.0 * t) * t) * (1.0 - k)),
		"land": _render.bind(0.14, func(t: float, k: float) -> float:
			return 0.6 * sin(TAU * 90.0 * t) * pow(1.0 - k, 3.0)),
		"collect": _render.bind(0.5, func(t: float, k: float) -> float:
			return 0.35 * (sin(TAU * 660.0 * t) + 0.5 * sin(TAU * 1320.0 * t)) * pow(1.0 - k, 2.5)),
		"stomp": _render.bind(0.25, func(t: float, k: float) -> float:
			return 0.6 * sin(TAU * (240.0 - 600.0 * t) * t) * pow(1.0 - k, 2.0)),
		"hurt": _render.bind(0.35, func(t: float, k: float) -> float:
			return 0.35 * signf(sin(TAU * (180.0 - 220.0 * t) * t)) * pow(1.0 - k, 1.5)),
		"note": _render.bind(1.1, func(t: float, k: float) -> float:
			var tone: float = sin(TAU * 220.0 * t) + 0.3 * sin(TAU * 440.0 * t) * exp(-6.0 * t)
			return 0.3 * tone * minf(t * 60.0, 1.0) * pow(1.0 - k, 2.0)),
	}
	for key: String in recipes:
		_samples[key] = recipes[key].call()
		await get_tree().process_frame


func _process(delta: float) -> void:
	if not _music_on or not _samples.has("note"):
		return
	_to_next_note -= delta
	if _to_next_note > 0.0:
		return
	_to_next_note += BEAT
	@warning_ignore("integer_division")
	var root: int = ROOTS[(_step / 8) % ROOTS.size()]
	if _step % 8 == 0:
		_play_note(root - 12, 0.0)
	elif _random.randf() < 0.7:
		_play_note(root + SCALE[_random.randi() % SCALE.size()], -7.0)
	_step += 1


func play(sound: String, pitch: float = 1.0) -> void:
	if not _samples.has(sound):
		return
	var voice: AudioStreamPlayer = _voices[_next_voice]
	_next_voice = (_next_voice + 1) % VOICES
	voice.stream = _samples[sound]
	voice.pitch_scale = pitch
	voice.play()


func play_music(on: bool) -> void:
	_music_on = on
	_to_next_note = 0.0


func _play_note(semitone: int, volume_db: float) -> void:
	var note: AudioStreamPlayer = _notes[_step % _notes.size()]
	note.stream = _samples["note"]
	note.pitch_scale = pow(2.0, semitone / 12.0)
	note.volume_db = volume_db
	note.play()


func _player(bus: String) -> AudioStreamPlayer:
	var player := AudioStreamPlayer.new()
	player.bus = bus
	add_child(player)
	return player


## wave gets the time in seconds and the progress from 0 to 1, and returns -1 to 1.
func _render(seconds: float, wave: Callable) -> AudioStreamWAV:
	var count: int = int(seconds * RATE)
	var data := PackedByteArray()
	data.resize(count * 2)
	for i: int in count:
		var level: float = wave.call(float(i) / RATE, float(i) / count)
		data.encode_s16(i * 2, int(clampf(level, -1.0, 1.0) * 32767.0))
	var stream := AudioStreamWAV.new()
	stream.format = AudioStreamWAV.FORMAT_16_BITS
	stream.mix_rate = RATE
	stream.data = data
	return stream
