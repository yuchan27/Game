extends Control
## Settings page shared by the title and the pause menu. Every change applies at once.

signal closed

const UiKit := preload("res://scripts/ui/UiKit.gd")
const GameSettings := preload("res://scripts/utils/GameSettings.gd")

var _return_focus: Control
var _first: Control


func _ready() -> void:
	name = "SettingsPanel"
	theme = UiKit.make_theme()
	process_mode = Node.PROCESS_MODE_ALWAYS
	z_index = 130
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	visible = false
	add_to_group("gameplay_input_blocker")
	var veil := ColorRect.new()
	veil.color = Color(0.02, 0.025, 0.03, 0.7)
	veil.set_anchors_preset(Control.PRESET_FULL_RECT)
	veil.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(veil)
	var center := CenterContainer.new()
	center.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(center)
	var frame := PanelContainer.new()
	frame.custom_minimum_size = Vector2(520, 0)
	frame.add_theme_stylebox_override("panel", UiKit.panel())
	center.add_child(frame)
	var stack := VBoxContainer.new()
	stack.add_theme_constant_override("separation", 14)
	frame.add_child(stack)
	stack.add_child(UiKit.label("設定", 26, UiKit.BONE, true))
	for entry: Array in [["master", "整體音量"], ["music", "音樂"], ["sfx", "音效"], ["shake", "畫面震動"]]:
		_add_slider(stack, String(entry[0]), String(entry[1]))
	_add_toggle(stack, "camera_lead", "鏡頭跟著準星偏移")
	_add_toggle(stack, "fullscreen", "全螢幕")
	var back := Button.new()
	back.name = "SettingsBack"
	back.text = "返回"
	back.custom_minimum_size = Vector2(0, 42)
	UiKit.style_button(back, "primary")
	back.pressed.connect(close)
	stack.add_child(back)


func open() -> void:
	_return_focus = get_viewport().gui_get_focus_owner()
	visible = true
	if _first != null:
		_first.grab_focus()


func close() -> void:
	visible = false
	if is_instance_valid(_return_focus) and _return_focus.is_visible_in_tree():
		_return_focus.grab_focus()
	closed.emit()


func _input(event: InputEvent) -> void:
	if visible and event.is_action_pressed("ui_cancel"):
		close()
		get_viewport().set_input_as_handled()


func _add_slider(stack: VBoxContainer, key: String, title: String) -> void:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 14)
	stack.add_child(row)
	var name_label := UiKit.label(title, UiKit.SIZE_LEAD)
	name_label.custom_minimum_size.x = 130
	row.add_child(name_label)
	var slider := HSlider.new()
	slider.name = "Setting_%s" % key
	slider.step = 5.0
	slider.value = float(GameSettings.value(key))
	slider.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	slider.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	slider.add_theme_stylebox_override("slider", UiKit.flat(Color(UiKit.INK, 0.9), 4))
	slider.add_theme_stylebox_override("grabber_area", UiKit.flat(UiKit.WATER.darkened(0.25), 4))
	slider.add_theme_stylebox_override("grabber_area_highlight", UiKit.flat(UiKit.WATER, 4))
	slider.add_theme_stylebox_override("focus", UiKit.focus_ring())
	row.add_child(slider)
	var shown := UiKit.label("%d" % slider.value, UiKit.SIZE_BODY, UiKit.WATER_LIGHT)
	shown.custom_minimum_size.x = 36
	shown.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	row.add_child(shown)
	slider.value_changed.connect(func(next: float) -> void:
		shown.text = "%d" % next
		GameSettings.change(key, next)
		if key in ["master", "sfx"]:
			AudioManager.play_sfx("ui")
	)
	if _first == null:
		_first = slider


func _add_toggle(stack: VBoxContainer, key: String, title: String) -> void:
	var toggle := Button.new()
	toggle.name = "Setting_%s" % key
	toggle.toggle_mode = true
	toggle.alignment = HORIZONTAL_ALIGNMENT_LEFT
	toggle.button_pressed = bool(GameSettings.value(key))
	toggle.custom_minimum_size = Vector2(0, 40)
	var describe := func(on: bool) -> void: toggle.text = "%s　%s" % ["■" if on else "□", title]
	describe.call(toggle.button_pressed)
	toggle.toggled.connect(func(on: bool) -> void:
		describe.call(on)
		GameSettings.change(key, on)
	)
	stack.add_child(toggle)
