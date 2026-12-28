extends Node
## Progress that outlives a round, as versioned JSON. It is written to a temporary file first and
## the last save is kept as a backup, so a crash while saving cannot destroy it.

const VERSION: int = 1

var path: String = "user://save.json"
var best_score: int = 0
var rounds: int = 0
var fireflies: int = 0


func _ready() -> void:
	load_game()


## Adds a finished round. Returns true for a new best score.
func finish_round(score: int, collected: int) -> bool:
	var is_best: bool = score > best_score
	best_score = maxi(best_score, score)
	rounds += 1
	fireflies += collected
	save_game()
	return is_best


func save_game() -> Error:
	var file := FileAccess.open(path + ".tmp", FileAccess.WRITE)
	if file == null:
		push_warning("The game could not be saved: %s" % error_string(FileAccess.get_open_error()))
		return FileAccess.get_open_error()
	file.store_string(JSON.stringify({
		"version": VERSION, "best_score": best_score, "rounds": rounds, "fireflies": fireflies,
	}))
	file.close()
	if FileAccess.file_exists(path):
		DirAccess.copy_absolute(path, path + ".bak")
	return DirAccess.rename_absolute(path + ".tmp", path)


func load_game() -> void:
	var data: Dictionary = _read(path)
	if data.is_empty():
		data = _read(path + ".bak")
	best_score = _count(data, "best_score")
	rounds = _count(data, "rounds")
	fireflies = _count(data, "fireflies")


func _read(file_path: String) -> Dictionary:
	if not FileAccess.file_exists(file_path):
		return {}
	var json := JSON.new()  # unlike JSON.parse_string() it stays quiet about a damaged file
	if json.parse(FileAccess.get_file_as_string(file_path)) != OK or not json.data is Dictionary:
		return {}
	var data: Dictionary = json.data
	# When VERSION goes up, convert older saves here instead of dropping them.
	return data if _count(data, "version") in range(1, VERSION + 1) else {}


func _count(data: Dictionary, key: String) -> int:
	var raw: Variant = data.get(key, 0)
	return maxi(int(raw), 0) if raw is float or raw is int else 0
