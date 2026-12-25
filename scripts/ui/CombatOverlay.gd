extends Control
## Transient combat information: boss vitality, hurt vignette and the loot feed.
## Reads state only; it never grants or spends anything.

const UiKit := preload("res://scripts/ui/UiKit.gd")
const LOOT_ROWS := 5
const LOOT_SECONDS := 3.2
const BOSS_RANGE := 720.0
const VIGNETTE := """
shader_type canvas_item;
uniform float hurt = 0.0;
uniform float low = 0.0;
void fragment() {
	vec2 p = (UV - 0.5) * vec2(2.0, 2.0);
	float edge = smoothstep(0.62, 1.32, length(p));
	float strength = clamp(edge * (hurt + low * (0.55 + 0.20 * sin(TIME * 5.0))), 0.0, 0.85);
	COLOR = vec4(0.46, 0.045, 0.03, floor(strength * 14.0) / 14.0);
}
"""

var icon_provider: Callable
var _vignette: ShaderMaterial
var _hurt := 0.0
var _boss_box: VBoxContainer
var _boss_name: Label
var _boss_fill: ColorRect
var _boss_trail: ColorRect
var _boss_track: Control
var _loot_box: VBoxContainer
var _known_items: Dictionary = {}
var _placed_for := Vector2.ZERO
var _banner: ColorRect
var _banner_text: Label
var _banner_tween: Tween
var _announced_boss := 0


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var veil := ColorRect.new()
	veil.set_anchors_preset(Control.PRESET_FULL_RECT)
	veil.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_vignette = ShaderMaterial.new()
	_vignette.shader = Shader.new()
	_vignette.shader.code = VIGNETTE
	veil.material = _vignette
	add_child(veil)
	_build_boss()
	_banner = ColorRect.new()
	_banner.color = Color(0, 0, 0, 0.72)
	_banner.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_banner.modulate.a = 0.0
	add_child(_banner)
	_banner_text = UiKit.label("", 46, UiKit.BONE, true)
	_banner_text.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_banner_text.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_banner_text.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_banner.add_child(_banner_text)
	_loot_box = VBoxContainer.new()
	_loot_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_loot_box.alignment = BoxContainer.ALIGNMENT_END
	_loot_box.add_theme_constant_override("separation", 3)
	add_child(_loot_box)
	_known_items = _item_totals()
	GameState.inventory_changed.connect(_on_inventory_changed)
	GameState.feedback_requested.connect(_on_feedback)
	SceneRouter.transition_finished.connect(func(_ok: bool) -> void: _known_items = _item_totals())
	resized.connect(_place)
	_place()


func _build_boss() -> void:
	_boss_box = VBoxContainer.new()
	_boss_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_boss_box.add_theme_constant_override("separation", 2)
	_boss_box.visible = false
	add_child(_boss_box)
	_boss_name = UiKit.over_world(UiKit.label("", 19, UiKit.BONE, true))
	_boss_name.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_boss_box.add_child(_boss_name)
	_boss_track = PanelContainer.new()
	_boss_track.custom_minimum_size = Vector2(0, 16)
	_boss_track.add_theme_stylebox_override("panel", UiKit.slot("normal"))
	_boss_box.add_child(_boss_track)
	var lane := Control.new()
	lane.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_boss_track.add_child(lane)
	_boss_trail = ColorRect.new()
	_boss_trail.color = Color("d9b98a")
	_boss_fill = ColorRect.new()
	_boss_fill.color = Color("a8322a")
	for bar: ColorRect in [_boss_trail, _boss_fill]:
		bar.set_anchors_preset(Control.PRESET_FULL_RECT)
		bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
		lane.add_child(bar)


func _place() -> void:
	_placed_for = size
	var width := minf(560.0, size.x * 0.46)
	_boss_box.position = Vector2((size.x - width) * 0.5, 16.0)
	_boss_box.size = Vector2(width, 0)
	_banner.position = Vector2(0, size.y * 0.19)
	_banner.size = Vector2(size.x, 104)
	_loot_box.size = Vector2(230, 170)
	_loot_box.position = Vector2(size.x - 246.0, size.y - 262.0)


func _process(delta: float) -> void:
	if _placed_for != size:
		_place()
	_hurt = move_toward(_hurt, 0.0, delta * 2.2)
	var health := float(GameState.hp) / maxf(1.0, float(GameState.get_max_hp()))
	_vignette.set_shader_parameter("hurt", _hurt)
	_vignette.set_shader_parameter("low", clampf((0.32 - health) / 0.32, 0.0, 1.0))
	var boss := _nearest_boss()
	_boss_box.visible = boss != null
	if boss == null:
		return
	if _announced_boss != boss.get_instance_id():
		_announced_boss = boss.get_instance_id()
		_boss_trail.anchor_right = 1.0
		announce(String(boss.get("enemy_name")), UiKit.BONE, 1.8)
		GameState.request_feedback("boss_arrives", 0.0)
	var ratio := clampf(float(boss.get("hp")) / maxf(1.0, float(boss.get("max_hp"))), 0.0, 1.0)
	_boss_name.text = String(boss.get("enemy_name"))
	_boss_fill.anchor_right = ratio
	_boss_trail.anchor_right = maxf(ratio, move_toward(_boss_trail.anchor_right, ratio, delta * 0.35))


func boss_visible() -> bool:
	return _boss_box != null and _boss_box.visible


func _nearest_boss() -> Node:
	var player := get_tree().get_first_node_in_group("player") as Node2D
	if player == null:
		return null
	for candidate: Node in get_tree().get_nodes_in_group("boss"):
		if candidate is Node2D and not bool(candidate.get("is_dead")) and (candidate as Node2D).global_position.distance_to(player.global_position) < BOSS_RANGE:
			return candidate
	return null


func _on_feedback(kind: String, _strength: float) -> void:
	match kind:
		"player_hit":
			_hurt = 1.0 if bool(GameState.last_hit.get("heavy", false)) else 0.65
		"player_dead":
			announce("歸　井", Color("b0332a"), 2.4)
		"boss_felled":
			announce("穢　核　已　碎", Color("e9c878"), 3.0)


## One wide line across the battlefield for moments that change the expedition.
func announce(text: String, color: Color, seconds: float) -> void:
	if _banner_tween != null:
		_banner_tween.kill()
	_banner_text.text = text
	_banner_text.add_theme_color_override("font_color", color)
	_banner_text.pivot_offset = _banner.size * 0.5
	_banner_text.scale = Vector2(0.94, 0.94)
	_banner.modulate.a = 0.0
	_banner_tween = create_tween()
	_banner_tween.tween_property(_banner, "modulate:a", 1.0, 0.45)
	_banner_tween.parallel().tween_property(_banner_text, "scale", Vector2.ONE, seconds).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
	_banner_tween.tween_property(_banner, "modulate:a", 0.0, 0.7)


func _item_totals() -> Dictionary:
	var totals: Dictionary = {}
	for item_id: Variant in GameState.inventory:
		totals[String(item_id)] = GameState.quest_item_count(String(item_id))
	for item_id: String in GameState.expedition_haul_items():
		totals[item_id] = GameState.quest_item_count(item_id)
	return totals


func _on_inventory_changed() -> void:
	var totals := _item_totals()
	if GameState.current_scene_id == "wasteland" and not SceneRouter.is_transition_pending():
		for item_id: String in totals:
			var gained := int(totals[item_id]) - int(_known_items.get(item_id, 0))
			if gained > 0:
				_push_loot(item_id, gained)
	_known_items = totals


func _push_loot(item_id: String, amount: int) -> void:
	for row: Node in _loot_box.get_children():
		if row.get_meta("item_id", "") == item_id and not row.is_queued_for_deletion():
			amount += int(row.get_meta("amount", 0))
			row.free()
			break
	while _loot_box.get_child_count() >= LOOT_ROWS:
		_loot_box.get_child(0).free()
	var row := HBoxContainer.new()
	row.set_meta("item_id", item_id)
	row.set_meta("amount", amount)
	row.alignment = BoxContainer.ALIGNMENT_END
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_theme_constant_override("separation", 7)
	var is_equipment := not DataRegistry.get_equipment(item_id).is_empty()
	row.add_child(UiKit.over_world(UiKit.label("%s　+%d" % [GameState.item_display_name(item_id), amount], UiKit.SIZE_BODY, UiKit.AMBER if is_equipment else UiKit.BONE)))
	if icon_provider.is_valid():
		var icon := TextureRect.new()
		icon.texture = icon_provider.call(item_id)
		icon.custom_minimum_size = Vector2(26, 26)
		icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		icon.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
		row.add_child(icon)
	_loot_box.add_child(row)
	row.modulate.a = 0.0
	var tween := row.create_tween()
	tween.tween_property(row, "modulate:a", 1.0, 0.12)
	tween.tween_interval(LOOT_SECONDS)
	tween.tween_property(row, "modulate:a", 0.0, 0.45)
	tween.tween_callback(row.queue_free)
