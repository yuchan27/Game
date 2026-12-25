extends Node2D

const ASSET_LOADER := preload("res://scripts/utils/RuntimeAssetLoader.gd")
const UiKit := preload("res://scripts/ui/UiKit.gd")
const SETTINGS_PANEL := preload("res://scripts/ui/SettingsPanel.gd")
const GameSettings := preload("res://scripts/utils/GameSettings.gd")
const TITLE_ART := "res://assets/world_v2/concepts/world-composition-v2-01.png"

var title_layer: CanvasLayer
var intro_active := false
var force_fullscreen_on_start := false
var title_panel: Panel
var intro_panel: Panel
var title_status: Label
var continue_button: Button
var new_game_button: Button
var new_game_confirmation: ConfirmationDialog
var _art: TextureRect
var _art_clock := 0.0
var _title_has_save := false
var _load_pending := false

func _ready() -> void:
	if not SaveManager.load_finished.is_connected(_on_save_load_finished):
		SaveManager.load_finished.connect(_on_save_load_finished)
	if force_fullscreen_on_start and not OS.has_feature("headless"):
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN)
	get_viewport().size_changed.connect(_layout_title_screen)
	print("涸井騎士：標題場景已載入")
	DataRegistry.load_all()
	GameSettings.apply()
	await get_tree().process_frame
	if OS.has_feature("headless"):
		SceneRouter.change_to("village", "default")
	else:
		_build_title_screen()

## The whole campaign in one picture: the village well below, six regions on the horizon.
func _add_world_art(root: Control, focus: Vector2, veil: float) -> void:
	var frame := Control.new()
	frame.set_anchors_preset(Control.PRESET_FULL_RECT)
	frame.clip_contents = true
	frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(frame)
	_art = TextureRect.new()
	_art.texture = ASSET_LOADER.load_png(TITLE_ART)
	_art.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_art.stretch_mode = TextureRect.STRETCH_SCALE
	_art.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	_art.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_art.set_meta("focus", focus)
	frame.add_child(_art)
	var ash := CPUParticles2D.new()
	ash.amount = 46
	ash.lifetime = 9.0
	ash.preprocess = 9.0
	ash.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	ash.emission_rect_extents = Vector2(900, 20)
	ash.position = Vector2(700, 760)
	ash.direction = Vector2(0.4, -1)
	ash.spread = 18.0
	ash.gravity = Vector2(6, -7)
	ash.initial_velocity_min = 30.0
	ash.initial_velocity_max = 78.0
	ash.scale_amount_min = 1.0
	ash.scale_amount_max = 3.0
	ash.color = Color(1.0, 0.62, 0.28, 0.75)
	frame.add_child(ash)
	var shade := TextureRect.new()
	var gradient := GradientTexture2D.new()
	gradient.gradient = Gradient.new()
	gradient.gradient.set_color(0, Color(0.02, 0.025, 0.03, minf(1.0, veil + 0.26)))
	gradient.gradient.set_color(1, Color(0.02, 0.025, 0.03, maxf(0.0, veil - 0.62)))
	shade.texture = gradient
	shade.set_anchors_preset(Control.PRESET_FULL_RECT)
	shade.stretch_mode = TextureRect.STRETCH_SCALE
	shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(shade)
	_drift_art()


func _process(delta: float) -> void:
	if is_instance_valid(_art):
		_art_clock += delta
		_drift_art()


func _drift_art() -> void:
	var view := get_viewport_rect().size
	var source := _art.texture.get_size() if _art.texture != null else view
	var cover := maxf(view.x / source.x, view.y / source.y) * 1.12
	_art.size = source * cover
	var focus: Vector2 = _art.get_meta("focus")
	focus += Vector2(sin(_art_clock * 0.045), cos(_art_clock * 0.06)) * 0.30
	_art.position = -(_art.size - view) * focus.clamp(Vector2.ZERO, Vector2.ONE)

func _unhandled_input(event: InputEvent) -> void:
	var main_content_visible := intro_active or (is_instance_valid(title_panel) and title_panel.is_visible_in_tree())
	if main_content_visible and event is InputEventKey and event.pressed and not event.echo and event.keycode in [KEY_PAGEUP, KEY_PAGEDOWN]:
		if _scroll_main_panel_content(event.keycode):
			get_viewport().set_input_as_handled()
		return
	if intro_active and event.is_action_pressed("ui_accept"):
		_finish_intro_to_game()

func _scroll_main_panel_content(keycode: int) -> bool:
	var panel := intro_panel if intro_active else title_panel
	if not is_instance_valid(panel) or not panel.is_visible_in_tree():
		return false
	var scroll := panel.find_child("PanelContentScroll", true, false) as ScrollContainer
	if scroll == null or not scroll.is_visible_in_tree():
		return false
	var scrollbar := scroll.get_v_scroll_bar()
	var maximum := maxi(0, floori(scrollbar.max_value - scrollbar.page))
	if maximum == 0:
		return false
	var page := maxi(48, floori(scroll.get_global_rect().size.y * 0.8))
	var delta := -page if keycode == KEY_PAGEUP else page
	scroll.scroll_vertical = clampi(scroll.scroll_vertical + delta, 0, maximum)
	return true

func _build_title_screen() -> void:
	# 第一個畫面：主選單。序章只會在玩家開始新旅程後顯示。
	AudioManager.play_music("title")
	get_window().title = "涸井騎士" # The project name stays: it decides where saves live.
	intro_active = false

	if title_layer == null or not is_instance_valid(title_layer):
		title_layer = CanvasLayer.new()
		add_child(title_layer)
	else:
		for child in title_layer.get_children():
			child.queue_free()

	var root := Control.new()
	root.theme = UiKit.make_theme()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	title_layer.add_child(root)
	_add_world_art(root, Vector2(0.35, 0.55), 0.62)

	title_panel = Panel.new()
	title_panel.set_anchors_preset(Control.PRESET_TOP_LEFT)
	title_panel.add_theme_stylebox_override("panel", StyleBoxEmpty.new())
	root.add_child(title_panel)
	var content := _add_panel_content(title_panel)
	content.get_v_scroll_bar().modulate.a = 0.0 # Still scrolls on short windows; a bar would cut the painting.

	var stack := VBoxContainer.new()
	stack.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	stack.size_flags_vertical = Control.SIZE_EXPAND_FILL
	stack.add_theme_constant_override("separation", 6)
	content.add_child(stack)

	var title := UiKit.over_world(UiKit.label("涸井騎士", 68, UiKit.BONE, true))
	title.add_theme_constant_override("outline_size", 10)
	stack.add_child(title)
	var chapter := UiKit.over_world(UiKit.label("水 在 人 在", 20, UiKit.WATER_LIGHT, true))
	stack.add_child(chapter)
	var gap := Control.new()
	gap.custom_minimum_size.y = 22
	stack.add_child(gap)

	_title_has_save = SaveManager.has_save()
	continue_button = _make_title_entry("繼續旅程")
	continue_button.disabled = _load_pending or not _title_has_save
	continue_button.visible = _title_has_save
	continue_button.pressed.connect(_continue_game)
	stack.add_child(continue_button)

	new_game_button = _make_title_entry("開始新旅程")
	new_game_button.disabled = _load_pending
	new_game_button.pressed.connect(_new_game)
	stack.add_child(new_game_button)

	var settings_panel: Control = SETTINGS_PANEL.new()
	root.add_child(settings_panel)
	var settings_button := _make_title_entry("設定")
	settings_button.pressed.connect(func() -> void: settings_panel.call("open"))
	stack.add_child(settings_button)

	var exit_button := _make_title_entry("離開遊戲")
	exit_button.pressed.connect(_quit_game)
	stack.add_child(exit_button)

	var help := UiKit.over_world(UiKit.label("Tab 或滑鼠選擇　　Enter 確認", UiKit.SIZE_CAPTION, UiKit.ASH))
	help.name = "TitleControlGuide"
	stack.add_child(help)
	title_status = Label.new()
	title_status.add_theme_font_size_override("font_size", 14)
	title_status.add_theme_color_override("font_color", Color(1.0, 0.58, 0.42))
	title_status.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	title_status.visible = false
	stack.add_child(title_status)
	if continue_button.disabled:
		new_game_button.grab_focus()
	else:
		continue_button.grab_focus()
	_layout_title_screen()

func _make_styled_button(label_text: String) -> Button:
	var btn := Button.new()
	btn.text = label_text
	btn.custom_minimum_size = Vector2(0, 46)
	_apply_styled_button_appearance(btn, 17)
	return btn


func _make_title_entry(label_text: String) -> Button:
	var btn := Button.new()
	btn.text = label_text
	btn.alignment = HORIZONTAL_ALIGNMENT_LEFT
	btn.custom_minimum_size = Vector2(300, 48)
	btn.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	btn.add_theme_font_override("font", UiKit.display_font())
	btn.add_theme_font_size_override("font_size", 24)
	btn.add_theme_color_override("font_color", Color(UiKit.BONE, 0.78))
	btn.add_theme_color_override("font_outline_color", Color(UiKit.INK, 0.9))
	btn.add_theme_constant_override("outline_size", 6)
	var rest := StyleBoxEmpty.new()
	rest.content_margin_left = 16
	var lit := UiKit.flat(Color(UiKit.INK, 0.55))
	lit.content_margin_left = 16
	lit.border_color = UiKit.AMBER
	lit.border_width_left = 4
	btn.add_theme_stylebox_override("normal", rest)
	btn.add_theme_stylebox_override("disabled", rest)
	for state: String in ["hover", "pressed", "focus"]:
		btn.add_theme_stylebox_override(state, lit)
	btn.mouse_entered.connect(btn.grab_focus)
	return btn

func _apply_styled_button_appearance(btn: Button, font_size: int) -> void:
	btn.add_theme_font_size_override("font_size", font_size)
	UiKit.style_button(btn)

func _continue_game() -> void:
	if _load_pending:
		return
	_set_load_pending(true, "回到上次的地方……")
	if not SaveManager.load_game(true, false):
		_set_load_pending(false, "讀取失敗，仍留在標題畫面；請確認存檔後重試。")

func _set_load_pending(pending: bool, message: String) -> void:
	_load_pending = pending
	if continue_button != null and is_instance_valid(continue_button):
		continue_button.disabled = pending or not _title_has_save
	if new_game_button != null and is_instance_valid(new_game_button):
		new_game_button.disabled = pending
	if title_status != null and is_instance_valid(title_status):
		title_status.text = message
		title_status.visible = not message.is_empty()

func _on_save_load_finished(succeeded: bool) -> void:
	if not _load_pending or succeeded:
		return
	_set_load_pending(false, "讀取失敗，仍留在標題畫面；請確認存檔後重試。")

func _new_game() -> void:
	if _load_pending:
		return
	if SaveManager.has_save():
		_show_new_game_confirmation()
		return
	_begin_new_game()

func _show_new_game_confirmation() -> void:
	if _load_pending:
		return
	if title_status != null and is_instance_valid(title_status):
		title_status.text = ""
		title_status.visible = false
	# Presentation-only so an isolated preview can render this dialog safely.
	if new_game_confirmation == null or not is_instance_valid(new_game_confirmation):
		new_game_confirmation = ConfirmationDialog.new()
		new_game_confirmation.name = "NewGameConfirmation"
		new_game_confirmation.title = "開始新旅程"
		new_game_confirmation.dialog_text = "只有一個存檔。看完序章、按下「走出井」時，目前的進度會被覆寫。要重新開始嗎？"
		new_game_confirmation.dialog_autowrap = true
		new_game_confirmation.wrap_controls = true
		new_game_confirmation.add_theme_stylebox_override("panel", _panel_style())
		new_game_confirmation.add_theme_font_size_override("font_size", 14)
		new_game_confirmation.confirmed.connect(_begin_new_game)
		add_child(new_game_confirmation)
		var message := new_game_confirmation.get_label()
		message.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		message.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var confirm_button := new_game_confirmation.get_ok_button()
		confirm_button.text = "開始新旅程"
		_apply_styled_button_appearance(confirm_button, 14)
		var cancel_button := new_game_confirmation.get_cancel_button()
		cancel_button.text = "保留原進度"
		_apply_styled_button_appearance(cancel_button, 14)
	var dialog_width := minf(480.0, maxf(1.0, float(get_window().size.x) - 48.0))
	var dialog_size := Vector2i(roundi(dialog_width), 0)
	new_game_confirmation.min_size = dialog_size
	new_game_confirmation.popup_centered(dialog_size)
	new_game_confirmation.get_cancel_button().grab_focus()
	call_deferred("_layout_new_game_confirmation")

func _begin_new_game() -> void:
	if _load_pending:
		return
	GameState.reset_new_run(true)
	_show_intro()

func _quit_game() -> void:
	get_tree().quit(0)

func _show_intro() -> void:
	# This presentation-only entry is also safe for isolated visual previews.
	intro_active = true
	AudioManager.play_music("prologue")

	if title_layer == null or not is_instance_valid(title_layer):
		title_layer = CanvasLayer.new()
		add_child(title_layer)
	else:
		for child in title_layer.get_children():
			child.queue_free()

	var root := Control.new()
	root.theme = UiKit.make_theme()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	title_layer.add_child(root)
	_add_world_art(root, Vector2(0.0, 1.0), 0.80)

	intro_panel = Panel.new()
	intro_panel.set_anchors_preset(Control.PRESET_TOP_LEFT)
	intro_panel.add_theme_stylebox_override("panel", StyleBoxEmpty.new())
	root.add_child(intro_panel)
	var content := _add_panel_content(intro_panel)

	var stack := VBoxContainer.new()
	stack.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	stack.size_flags_vertical = Control.SIZE_EXPAND_FILL
	stack.add_theme_constant_override("separation", 14)
	content.add_child(stack)
	stack.add_child(UiKit.over_world(UiKit.label("序章　井又把你還了回來", 34, UiKit.BONE, true)))
	var story := UiKit.over_world(UiKit.wrap(UiKit.label("你在井底醒來，身上的甲還在。有人放下繩子，繩子那頭是一雙很老的手。\n\n「醒了？」守井人看不見。她摸到你的面甲，摸到上面的十字，手停了一下。「這是第幾次了，我沒有數。」\n\n井裡沒有水，二十一年沒有了。你不記得自己的名字，只記得一句話：水在人在。\n\n井邊站著一個年輕的獵人，一直看著你的甲，沒有說話。", 18)))
	story.add_theme_constant_override("line_spacing", 9)
	stack.add_child(story)
	var steps := PanelContainer.new()
	steps.add_theme_stylebox_override("panel", UiKit.paper())
	stack.add_child(steps)
	var step_list := VBoxContainer.new()
	step_list.add_theme_constant_override("separation", 6)
	steps.add_child(step_list)
	step_list.add_child(UiKit.label("天亮之後", 19, UiKit.PAPER_INK, true))
	for line: String in ["按 J 看井約，接下「南渠復流」。", "走到南門，按 E 出發。", "路上得到的東西，要走回村門才是你的。"]:
		step_list.add_child(UiKit.wrap(UiKit.label("·　" + line, 16, UiKit.PAPER_INK)))

	var enter_button := _make_styled_button("走出井")
	UiKit.style_button(enter_button, "primary")
	enter_button.custom_minimum_size = Vector2(260, 50)
	enter_button.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	enter_button.pressed.connect(_finish_intro_to_game)
	stack.add_child(enter_button)
	enter_button.grab_focus()

	_layout_title_screen()

func _layout_title_screen() -> void:
	var viewport_size := get_viewport_rect().size
	if is_instance_valid(title_panel):
		var title_size := Vector2(maxf(0.0, minf(640.0, viewport_size.x - 48.0)), maxf(0.0, minf(440.0, viewport_size.y - 48.0)))
		title_panel.custom_minimum_size = title_size
		title_panel.size = title_size
		title_panel.position = Vector2(clampf(viewport_size.x * 0.07, 24.0, 120.0), (viewport_size.y - title_size.y) * 0.62)
	if is_instance_valid(intro_panel):
		var intro_size := Vector2(maxf(0.0, minf(700.0, viewport_size.x - 48.0)), maxf(0.0, minf(620.0, viewport_size.y - 48.0)))
		intro_panel.custom_minimum_size = intro_size
		intro_panel.size = intro_size
		intro_panel.position = Vector2(clampf(viewport_size.x * 0.06, 24.0, 110.0), (viewport_size.y - intro_size.y) * 0.5)
	_layout_new_game_confirmation()

func _layout_new_game_confirmation() -> void:
	if not is_instance_valid(new_game_confirmation) or not new_game_confirmation.visible:
		return
	var focus_owner := new_game_confirmation.get_viewport().gui_get_focus_owner()
	var dialog_width := minf(480.0, maxf(1.0, float(get_window().size.x) - 48.0))
	var dialog_size := Vector2i(roundi(dialog_width), 0)
	new_game_confirmation.min_size = dialog_size
	new_game_confirmation.popup_centered(dialog_size)
	if focus_owner != null and is_instance_valid(focus_owner) and new_game_confirmation.is_ancestor_of(focus_owner):
		focus_owner.grab_focus()

func _add_panel_content(panel: Panel) -> ScrollContainer:
	var margin := MarginContainer.new()
	margin.set_anchors_preset(Control.PRESET_FULL_RECT)
	margin.add_theme_constant_override("margin_left", 22)
	margin.add_theme_constant_override("margin_right", 22)
	margin.add_theme_constant_override("margin_top", 18)
	margin.add_theme_constant_override("margin_bottom", 18)
	panel.add_child(margin)
	var scroll := ScrollContainer.new()
	scroll.name = "PanelContentScroll"
	scroll.set_anchors_preset(Control.PRESET_FULL_RECT)
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_AUTO
	scroll.follow_focus = true
	scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	margin.add_child(scroll)
	return scroll

func _finish_intro_to_game() -> void:
	if not intro_active:
		return
	intro_active = false
	GameState.mark_intro_seen()
	SaveManager.save_game(false)
	if title_layer != null:
		title_layer.queue_free()
	SceneRouter.change_to("village", "default")

func _start_new_run_after_intro() -> void:
	_finish_intro_to_game()

func _panel_style() -> StyleBoxTexture:
	return UiKit.panel()

