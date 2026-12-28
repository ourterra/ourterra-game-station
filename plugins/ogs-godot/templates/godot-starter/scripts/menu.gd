class_name Menu
extends CanvasLayer
## Title, pause, settings and results, for mouse, keyboard, gamepad and touch.

signal play_pressed
signal resume_pressed
signal title_pressed

enum Page { NONE, TITLE, PAUSE, SETTINGS, RESULTS }

## Phones show the interface larger: buttons need about 9 mm for a thumb.
const PHONE_SCALE: float = 1.5

var page: Page = Page.NONE
var _page_before_settings: Page = Page.TITLE

@onready var _pages: Dictionary[Page, Control] = {
	Page.TITLE: %TitlePage, Page.PAUSE: %PausePage, Page.SETTINGS: %SettingsPage, Page.RESULTS: %ResultsPage,
}
@onready var _first_focus: Dictionary[Page, Control] = {
	Page.TITLE: %Play, Page.PAUSE: %Resume, Page.SETTINGS: %Music, Page.RESULTS: %Again,
}
@onready var _sliders: Dictionary[String, Slider] = {
	"music": %Music, "effects": %Effects, "look_speed": %LookSpeed,
}
@onready var _switches: Dictionary[String, BaseButton] = {
	"invert_y": %InvertY, "screen_shake": %ScreenShake, "fullscreen": %Fullscreen, "measurements": %Measurements,
}
@onready var _quality: OptionButton = %Quality


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	%Play.pressed.connect(play_pressed.emit)
	%Again.pressed.connect(play_pressed.emit)
	%Restart.pressed.connect(play_pressed.emit)
	%Resume.pressed.connect(resume_pressed.emit)
	%PauseToTitle.pressed.connect(title_pressed.emit)
	%ResultsToTitle.pressed.connect(title_pressed.emit)
	%TitleSettings.pressed.connect(open.bind(Page.SETTINGS))
	%PauseSettings.pressed.connect(open.bind(Page.SETTINGS))
	%Back.pressed.connect(_leave_settings)
	%Quit.pressed.connect(get_tree().quit)
	%Quit.visible = not (OS.has_feature("web") or OS.has_feature("mobile"))
	%Fullscreen.get_parent().visible = not Settings.is_phone()
	if Settings.is_phone():
		%Help.text = "Left thumb: move. Right thumb: look around."
	get_viewport().size_changed.connect(_fit_interface)
	_fit_interface()
	for button: BaseButton in find_children("*", "BaseButton"):
		button.pressed.connect(Sound.play.bind("click"))
	for key: String in _sliders:
		_sliders[key].value_changed.connect(func(new_value: float) -> void: Settings.put(key, new_value))
	for key: String in _switches:
		_switches[key].toggled.connect(func(on: bool) -> void: Settings.put(key, on))
	for quality: String in ["Low", "Medium", "High"]:
		_quality.add_item(quality)
	_quality.item_selected.connect(func(index: int) -> void: Settings.put("quality", index))


func _unhandled_input(event: InputEvent) -> void:
	if not (event.is_action_pressed("pause") or event.is_action_pressed("ui_cancel")):
		return
	if page == Page.SETTINGS:
		get_viewport().set_input_as_handled()
		_leave_settings()
	elif page == Page.PAUSE:
		get_viewport().set_input_as_handled()
		resume_pressed.emit()


func open(new_page: Page) -> void:
	if new_page == Page.SETTINGS and page != Page.SETTINGS:
		_page_before_settings = page
		_show_settings()
	page = new_page
	visible = page != Page.NONE
	for key: Page in _pages:
		_pages[key].visible = key == page
	%Best.text = "Best score: %d" % SaveGame.best_score if SaveGame.best_score > 0 else "Collect the fireflies before dawn"
	if visible:
		_first_focus[page].grab_focus()


func show_results(rules: RoundRules, best_score: int, is_best: bool) -> void:
	%ResultsTitle.text = "Dawn is here" if rules.hearts > 0 else "Out of hearts"
	%ResultsText.text = "%d points, %d fireflies\n%s" % [rules.score, rules.collected,
			"New best score!" if is_best else "Best score: %d" % best_score]


## The shorter side of the screen sets the size of the interface. The engine alone would fit the whole
## 1280 x 720 design into the width of an upright phone, and nobody could read it.
func _fit_interface() -> void:
	var window: Window = get_window()
	var size: Vector2 = window.size.max(Vector2i.ONE)
	var design: Vector2 = window.content_scale_size
	var fitted: float = minf(size.x / design.x, size.y / design.y)
	var factor: float = minf(size.x, size.y) / design.y / fitted * (PHONE_SCALE if Settings.is_phone() else 1.0)
	if not is_equal_approx(factor, window.content_scale_factor):
		window.content_scale_factor = factor
	_fit_settings()


## The settings scroll when the screen is too low for all of them.
func _fit_settings() -> void:
	var room: float = get_viewport().get_visible_rect().size.y - 90.0
	var wanted: Vector2 = %SettingsColumn.get_combined_minimum_size()
	%Scroll.custom_minimum_size = Vector2(wanted.x + 16.0, minf(wanted.y, room))


func _leave_settings() -> void:
	open(_page_before_settings)


func _show_settings() -> void:
	for key: String in _sliders:
		_sliders[key].set_value_no_signal(Settings.value(key))
	for key: String in _switches:
		_switches[key].set_pressed_no_signal(Settings.value(key))
	_quality.select(Settings.value("quality"))
	_fit_settings()
