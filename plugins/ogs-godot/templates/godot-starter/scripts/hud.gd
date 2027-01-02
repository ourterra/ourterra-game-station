class_name Hud
extends CanvasLayer
## Score, time, hearts and short messages during a round.

const HEART_COLOR: Color = Color(1.0, 0.42, 0.4)
const EMPTY_COLOR: Color = Color(1.0, 1.0, 1.0, 0.22)

var _hearts: int = RoundRules.MAX_HEARTS

@onready var _margin: Control = $Margin
@onready var _score: Label = %Score
@onready var _combo: Label = %Combo
@onready var _time: Label = %Time
@onready var _heart_row: Control = %Hearts
@onready var _hurt: ColorRect = %Hurt


func _ready() -> void:
	_heart_row.draw.connect(_draw_hearts)


func show_round(rules: RoundRules) -> void:
	_score.text = str(rules.score)
	_combo.text = "x%d" % rules.combo if rules.combo > 1 else ""
	_combo.modulate.a = clampf(rules.combo_left / RoundRules.COMBO_SECONDS * 2.0, 0.0, 1.0)
	var seconds: int = ceili(rules.time_left)
	@warning_ignore("integer_division")
	_time.text = "%d:%02d" % [seconds / 60, seconds % 60]
	_time.modulate = HEART_COLOR if seconds <= 10 else Color.WHITE
	if rules.hearts != _hearts:
		_hearts = rules.hearts
		_heart_row.queue_redraw()


## A short message that rises from a point on the screen.
func pop(text: String, from: Vector2) -> void:
	var label := Label.new()
	label.text = text
	label.theme = _margin.theme  # a control right under a CanvasLayer inherits no theme
	label.theme_type_variation = &"PopLabel"
	add_child(label)
	label.position = from - label.get_minimum_size() * 0.5
	var tween: Tween = label.create_tween().set_parallel()
	tween.tween_property(label, "position:y", label.position.y - 70.0, 0.7).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
	tween.tween_property(label, "modulate:a", 0.0, 0.3).set_delay(0.4)
	tween.chain().tween_callback(label.queue_free)


func flash() -> void:
	_hurt.color.a = 0.4
	create_tween().tween_property(_hurt, "color:a", 0.0, 0.45)


func _draw_hearts() -> void:
	for i: int in RoundRules.MAX_HEARTS:
		var points := PackedVector2Array()
		for step: int in 28:
			var t: float = TAU * step / 28.0
			points.append(Vector2(16.0 * pow(sin(t), 3.0),
					-(13.0 * cos(t) - 5.0 * cos(2.0 * t) - 2.0 * cos(3.0 * t) - cos(4.0 * t))))
		var middle := Vector2(18.0 + i * 42.0, 20.0)
		_heart_row.draw_colored_polygon(Transform2D(0.0, middle) * points,
				HEART_COLOR if i < _hearts else EMPTY_COLOR)
