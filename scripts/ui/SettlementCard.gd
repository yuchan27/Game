extends PanelContainer
## The moment an expedition pays off: every carried item is counted into the stores,
## or crossed out when the frame was recovered without it. Presentation only.

const UiKit := preload("res://scripts/ui/UiKit.gd")
const ITEM_DELAY := 0.13

var icon_provider: Callable
var _title: Label
var _subtitle: Label
var _items: HFlowContainer
var _note: Label
var _run := 0


func _ready() -> void:
	visible = false
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_theme_stylebox_override("panel", UiKit.paper())
	var stack := VBoxContainer.new()
	stack.mouse_filter = Control.MOUSE_FILTER_IGNORE
	stack.add_theme_constant_override("separation", 8)
	add_child(stack)
	_title = UiKit.label("", 34, UiKit.PAPER_INK, true)
	_subtitle = UiKit.label("", UiKit.SIZE_BODY, UiKit.PAPER_FADED)
	_items = HFlowContainer.new()
	_items.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_items.alignment = FlowContainer.ALIGNMENT_CENTER
	_items.add_theme_constant_override("h_separation", 10)
	_items.add_theme_constant_override("v_separation", 8)
	_note = UiKit.label("", UiKit.SIZE_BODY, UiKit.PAPER_INK)
	for line: Label in [_title, _subtitle, _note]:
		line.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	stack.add_child(_title)
	stack.add_child(_subtitle)
	stack.add_child(HSeparator.new())
	stack.add_child(_items)
	stack.add_child(_note)


func present(result: Dictionary) -> void:
	_run += 1
	var run := _run
	var extracted := String(result.get("outcome", "")) == "extracted"
	var route := DataRegistry.get_wasteland_route(String(result.get("route", "")))
	_title.text = "平安歸來" if extracted else "歸井"
	_title.add_theme_color_override("font_color", UiKit.PAPER_INK if extracted else UiKit.SEAL)
	_subtitle.text = String(route.get("name", "六地"))
	for child: Node in _items.get_children():
		child.queue_free()
	var haul: Dictionary = result.get("haul", {})
	var counters: Dictionary = result.get("counters", {})
	var kills := int(counters.get("defeat_enemy", 0))
	_note.text = "這趟沒有帶東西回來。" if haul.is_empty() else ("全部入庫。" if extracted else "這些東西留在了你倒下的地方。")
	if kills > 0 and extracted:
		_note.text += "　擊倒怪物 %d 名。" % kills
	visible = true
	modulate.a = 0.0
	create_tween().tween_property(self, "modulate:a", 1.0, 0.18)
	for item_id: Variant in haul:
		if int(haul[item_id]) <= 0:
			continue
		await get_tree().create_timer(ITEM_DELAY, true).timeout
		if run != _run or not visible:
			return
		_add_item(String(item_id), int(haul[item_id]), extracted)
		AudioManager.play_sfx("pickup" if extracted else "ui")


func dismiss() -> void:
	_run += 1
	visible = false


func _add_item(item_id: String, amount: int, kept: bool) -> void:
	var slot := PanelContainer.new()
	slot.mouse_filter = Control.MOUSE_FILTER_IGNORE
	slot.add_theme_stylebox_override("panel", UiKit.slot("normal"))
	slot.custom_minimum_size = Vector2(76, 86)
	var stack := VBoxContainer.new()
	stack.alignment = BoxContainer.ALIGNMENT_CENTER
	stack.add_theme_constant_override("separation", 0)
	slot.add_child(stack)
	var icon := TextureRect.new()
	icon.texture = icon_provider.call(item_id) if icon_provider.is_valid() else null
	icon.custom_minimum_size = Vector2(48, 48)
	icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	icon.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	stack.add_child(icon)
	var count := UiKit.label("%s%d" % ["+" if kept else "−", amount], UiKit.SIZE_BODY, UiKit.GOOD if kept else UiKit.DANGER, true)
	count.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	stack.add_child(count)
	var name_label := UiKit.label(GameState.item_display_name(item_id), 12, UiKit.ASH)
	name_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	stack.add_child(name_label)
	_items.add_child(slot)
	slot.pivot_offset = Vector2(38, 43)
	slot.scale = Vector2(1.25, 1.25)
	slot.modulate = Color.WHITE if kept else Color(0.72, 0.66, 0.64, 1)
	slot.create_tween().tween_property(slot, "scale", Vector2.ONE, 0.16).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
