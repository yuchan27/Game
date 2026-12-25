extends CanvasLayer
## The last words of the story over the open water, then the village again. Any confirm key
## moves on; Esc leaves at once.

const ART := "res://assets/world_v2/concepts/world-composition-v2-01.png"
const ASSET_LOADER := preload("res://scripts/utils/RuntimeAssetLoader.gd")
const UiKit := preload("res://scripts/ui/UiKit.gd")
const LINE_SECONDS := 8.0
const FADE := 1.6
const LINES := [
	"水回來了。\n不多，每戶一天三杯。",
	"五道閘現在都開著。\n沒有人再把它們關上。",
	"外面還有四百一十二戶。\n有些門敲了很久，沒有人應。",
	"有些門開了。",
	"你沒有名字。\n米婭在冊子最後一頁寫：騎士一名，在。",
	"誓言說，水在人在。",
	"第二天早上，井沒有叫你。\n你自己從井邊站了起來。"
]

var _line := -1
var _clock := 0.0
var _label: Label
var _art: TextureRect
var _veil: ColorRect
var _was_paused := false


func _ready() -> void:
	layer = 120
	process_mode = Node.PROCESS_MODE_ALWAYS
	_was_paused = get_tree().paused
	get_tree().paused = true
	var root := Control.new()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.set_meta("gameplay_input_blocked", true)
	root.add_to_group("gameplay_input_blocker")
	add_child(root)
	var black := ColorRect.new()
	black.color = Color("06080a")
	black.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.add_child(black)
	_art = TextureRect.new()
	_art.texture = ASSET_LOADER.load_png(ART)
	_art.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_art.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	_art.set_anchors_preset(Control.PRESET_FULL_RECT)
	_art.modulate.a = 0.0
	root.add_child(_art)
	_veil = ColorRect.new()
	_veil.color = Color(0.02, 0.03, 0.04, 0.55)
	_veil.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.add_child(_veil)
	_label = UiKit.over_world(UiKit.label("", 30, UiKit.BONE, true))
	_label.set_anchors_preset(Control.PRESET_FULL_RECT)
	_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_label.add_theme_constant_override("line_spacing", 16)
	_label.modulate.a = 0.0
	root.add_child(_label)
	AudioManager.play_music("ending")
	_advance()


func _process(delta: float) -> void:
	_clock += delta
	var reading := _line < LINES.size()
	_art.modulate.a = move_toward(_art.modulate.a, 0.85 if reading else 0.0, delta * 0.22)
	_art.pivot_offset = _art.size * Vector2(0.86, 0.78) # Drift toward the open sluice.
	_art.scale = _art.scale.lerp(Vector2.ONE * 1.45, 1.0 - exp(-delta * 0.012))
	_label.modulate.a = clampf(minf(_clock / FADE, (LINE_SECONDS - _clock) / FADE), 0.0, 1.0)
	if _clock >= LINE_SECONDS:
		_advance()


func _advance() -> void:
	_line += 1
	_clock = 0.0
	if _line < LINES.size():
		_label.text = LINES[_line]
	elif _line == LINES.size():
		_label.text = "涸 井 騎 士"
		_label.add_theme_font_size_override("font_size", 64)
	else:
		_leave()


func _input(event: InputEvent) -> void:
	if not event.is_pressed() or event.is_echo():
		return
	if event.is_action("ui_cancel"):
		_leave()
	elif event is InputEventMouseButton or event.is_action("ui_accept") or event.is_action("interact"):
		_clock = maxf(_clock, LINE_SECONDS - FADE)
	else:
		return
	get_viewport().set_input_as_handled()


func _leave() -> void:
	get_tree().paused = _was_paused
	AudioManager.play_music("village")
	queue_free()
