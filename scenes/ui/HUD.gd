extends CanvasLayer

const MAP_VIEW := preload("res://scripts/ui/WorldMapView.gd")
const WORLD_PROP := preload("res://scripts/components/WorldProp.gd")
const PIXEL := preload("res://scripts/utils/PixelArtFactory.gd")
const ASSET_LOADER := preload("res://scripts/utils/RuntimeAssetLoader.gd")
const INVENTORY_SYSTEM := preload("res://scripts/systems/InventorySystem.gd")
const WORLD_ATLAS := preload("res://scripts/ui/WorldAtlasPanel.gd")
const UiKit := preload("res://scripts/ui/UiKit.gd")
const LIQUID_GAUGE := preload("res://scripts/ui/LiquidGauge.gd")
const COMBAT_OVERLAY := preload("res://scripts/ui/CombatOverlay.gd")
const KNIGHT_MIRROR := preload("res://scripts/ui/KnightMirror.gd")
const EPILOGUE := preload("res://scripts/ui/Epilogue.gd")
const SETTLEMENT_CARD := preload("res://scripts/ui/SettlementCard.gd")
const SETTINGS_PANEL := preload("res://scripts/ui/SettingsPanel.gd")
const GAUGE_SIZE := 96.0
const SLOT_SIZE := 62.0
const FIRST_STEPS_SECONDS := 24.0
const UI_CHARCOAL := Color("14171a")
const UI_BRONZE := Color("475056")
const UI_AMBER := Color("e6b45c")
const UI_PAPER := Color("ece4d2")
const WORKSHOP_MIN_CARD_WIDTH := 420.0
const WORKSHOP_CARD_GAP := 14.0
const CONTROLS_HINT := "WASD 移動　　左鍵攻擊　　右鍵射擊　　Shift 閃避／疾跑　　R 飲水　　E 互動"

var root: Control
var status_panel: Control
var stats_label: Label
var hp_gauge: LIQUID_GAUGE
var ep_gauge: LIQUID_GAUGE
var weapon_label: Label
var repair_slot: PanelContainer
var repair_label: Label
var xp_bar: ProgressBar
var combat_overlay: COMBAT_OVERLAY
var modal_scrim: ColorRect
var settlement_card: SETTLEMENT_CARD
var _epilogue_due := false
var settings_panel: SETTINGS_PANEL
var quest_goals: VBoxContainer
var _session_seconds := 0.0
var _quest_goal_signature := ""
var _selected_bag_item := ""
var _settlement_shown := false
var _named_regions: Dictionary = {}
var quest_panel: PanelContainer
var quest_header_label: Label
var quest_label: Label
var campaign_status_label: Label
var campaign_progress_bar: ProgressBar
var _campaign_status_timer := 0.0
var _campaign_status_blocked := false
var nav_bar_panel: PanelContainer
var nav_bar: GridContainer
var quick_bar_panel: PanelContainer
var quick_bar: HBoxContainer
var inventory_panel: PanelContainer
var inventory_list: VBoxContainer
var workshop_panel: PanelContainer
var workshop_list: VBoxContainer
var contract_panel: PanelContainer
var contract_list: VBoxContainer
var terminal_panel: PanelContainer
var terminal_list: VBoxContainer
var codex_panel: PanelContainer
var codex_list: VBoxContainer
var atlas_panel: PanelContainer
var expedition_draft_panel: PanelContainer
var expedition_draft_title: Label
var expedition_draft_build_label: Label
var expedition_draft_cards: GridContainer
var campaign_choice_panel: PanelContainer
var campaign_choice_title: Label
var campaign_choice_prompt: Label
var campaign_choice_options: VBoxContainer
var _campaign_choice_action_id := ""
var _campaign_choice_submitting := false
var notice_label: Label
var notice_timer: Timer
var minimap_panel: PanelContainer
var minimap_title: Label
var map_view
var tutorial_panel: PanelContainer
var tutorial_journey_label: Label
var tutorial_status_label: Label
var controls_hint: Label
var dialogue_panel: PanelContainer
var dialogue_portrait: TextureRect
var dialogue_speaker: Label
var dialogue_role: Label
var dialogue_body: Label
var dialogue_hint: Label
var dialogue_timer: Timer
var _dialogue_npc_owner: Node
var pause_panel: PanelContainer
var pause_status_label: Label
var pause_resume_button: Button
var pause_save_button: Button
var pause_load_button: Button
var pause_title_button: Button
var pause_exit_button: Button
var _pause_load_pending := false
var death_recovery_panel: PanelContainer
var death_recovery_status: Label
var death_retry_button: Button
var death_panel_delay := 2.0 # Leaves the collapse and its caption unobstructed.
var _death_seconds := 0.0
var _viewport_layout_pending := false
var _inventory_stacked_layout := false
var map_open := true
var map_fullscreen := false
var workshop_active_tab := "craft"
var _workshop_scroll_tab := ""
var _workshop_card_width := 510.0
var _workshop_card_columns := 2
var _workshop_layout_source_width := -1.0
var _workshop_resize_refresh_queued := false
var _journal_signature := ""
var _story_paused_tree := false
var _journal_paused_tree := false
var _atlas_paused_tree := false
var _tutorial_paused_tree := false
var _draft_paused_tree := false
var _campaign_choice_paused_tree := false
var _last_world_region := ""

func _exit_tree() -> void:
	if _draft_paused_tree or _campaign_choice_paused_tree:
		get_tree().paused = _story_paused_tree or _journal_paused_tree or _atlas_paused_tree or _tutorial_paused_tree or (pause_panel != null and pause_panel.visible)
	elif _story_paused_tree or _journal_paused_tree or _atlas_paused_tree or _tutorial_paused_tree:
		get_tree().paused = false

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	add_to_group("hud")
	_build_hud()
	GameState.stats_changed.connect(_refresh)
	GameState.inventory_changed.connect(_refresh_inventory)
	GameState.inventory_changed.connect(_refresh_workshop)
	GameState.equipment_changed.connect(_refresh_inventory)
	GameState.equipment_changed.connect(_refresh_workshop)
	GameState.equipment_changed.connect(_refresh_terminal)
	GameState.equipment_changed.connect(_refresh_hotbar)
	GameState.inventory_changed.connect(_refresh_terminal)
	GameState.notification_requested.connect(_show_notice)
	GameState.dialogue_requested.connect(_show_dialogue)
	GameState.dialogue_closed.connect(_hide_dialogue)
	GameState.npc_dialogue_requested.connect(_show_npc_dialogue)
	GameState.npc_dialogue_closed.connect(_on_npc_dialogue_closed)
	SceneRouter.transition_finished.connect(_on_transition_finished)
	if not SaveManager.load_finished.is_connected(_on_save_load_finished):
		SaveManager.load_finished.connect(_on_save_load_finished)
	if GameState.has_signal("expedition_draft_changed"):
		GameState.connect("expedition_draft_changed", _on_expedition_draft_changed)
	if GameState.has_signal("campaign_choice_requested"):
		GameState.connect("campaign_choice_requested", _on_campaign_choice_requested)
	if GameState.has_signal("campaign_changed"):
		GameState.connect("campaign_changed", _on_campaign_changed)
	get_viewport().size_changed.connect(_schedule_viewport_layout)
	if get_window() != get_viewport():
		get_window().size_changed.connect(_schedule_viewport_layout)
	get_viewport().size_changed.connect(_refresh_workshop_after_layout)
	get_viewport().size_changed.connect(_fit_expedition_draft)
	get_viewport().size_changed.connect(_fit_campaign_choice)
	_refresh()
	_refresh_hotbar()
	_refresh_inventory()
	_refresh_overlay_visibility()
	_layout()
	call_deferred("_sync_campaign_choice")
	call_deferred("_sync_expedition_draft")

func _on_transition_finished(succeeded: bool) -> void:
	if succeeded:
		_sync_campaign_choice()
		_sync_expedition_draft()
	_update_notice_visibility()

func _process(_delta: float) -> void:
	if GameState.current_scene_id == "wasteland" and (GameState.death_pending or GameState.hp <= 0) and not death_recovery_panel.visible:
		_death_seconds += _delta
		if _death_seconds >= death_panel_delay:
			_refresh_overlay_visibility()
	if SceneRouter.is_transition_pending():
		if campaign_status_label != null and campaign_status_label.visible:
			_refresh_campaign_status()
		else:
			_set_campaign_status({})
		_update_notice_visibility()
		return
	_campaign_status_timer -= _delta
	if _campaign_status_timer <= 0.0:
		_campaign_status_timer = 0.25
		_refresh_campaign_status()
	_refresh_context_hint()
	if pause_panel.visible or (expedition_draft_panel != null and expedition_draft_panel.visible) or (campaign_choice_panel != null and campaign_choice_panel.visible):
		return
	if death_recovery_panel != null and death_recovery_panel.visible:
		return
	var region := String(get_parent().get_meta("current_region", ""))
	if region != _last_world_region:
		# The arrival curtain already names the first place; later ones surface as he walks in.
		if not _last_world_region.is_empty() and not region.is_empty() and not _named_regions.has(region):
			combat_overlay.announce(region, UI_PAPER, 1.7)
			GameState.request_feedback("region", 0.0)
		_named_regions[region] = true
		_last_world_region = region
		_refresh()
	if Input.is_action_just_pressed("open_inventory"):
		_set_inventory_visible(not inventory_panel.visible)
	if Input.is_action_just_pressed("toggle_minimap"):
		_toggle_map()
	if Input.is_action_just_pressed("toggle_help"):
		_set_tutorial_visible(not tutorial_panel.visible)

func _refresh_context_hint() -> void:
	if controls_hint == null:
		return
	_session_seconds += get_process_delta_time()
	# New recyclers see the basic controls for a moment; afterwards only context remains.
	var text := CONTROLS_HINT if _session_seconds < FIRST_STEPS_SECONDS and GameState.completed_quests.is_empty() else ""
	var is_context := false
	var player := get_tree().get_first_node_in_group("player")
	if is_instance_valid(player) and player.has_method("get_nearest_interaction_target"):
		var target: Node2D = player.call("get_nearest_interaction_target", false)
		if is_instance_valid(target) and target.has_method("get_screen_safe_prompt_text"):
			var context := String(target.call("get_screen_safe_prompt_text"))
			if not context.is_empty():
				text = context
				is_context = true
	if not is_context:
		for errand: Node in get_tree().get_nodes_in_group("campaign_action"):
			var load_text := String(errand.call("load_prompt")) if errand.has_method("load_prompt") else ""
			if not load_text.is_empty():
				text = load_text
				is_context = true
	if controls_hint.text == text and controls_hint.has_theme_stylebox_override("normal"):
		return
	controls_hint.text = text
	controls_hint.modulate.a = 1.0 if not text.is_empty() else 0.0
	controls_hint.add_theme_stylebox_override("normal", UiKit.slot("active") if is_context else UiKit.inset())
	controls_hint.add_theme_font_size_override("font_size", UiKit.SIZE_LEAD if is_context else UiKit.SIZE_CAPTION)
	controls_hint.reset_size()
	_layout()

func _unhandled_input(event: InputEvent) -> void:
	if SceneRouter.is_transition_pending():
		return
	if event is InputEventKey and event.pressed and not event.echo:
		if event.keycode in [KEY_PAGEUP, KEY_PAGEDOWN] and _scroll_active_modal(event.keycode):
			get_viewport().set_input_as_handled()
			return
		if death_recovery_panel != null and death_recovery_panel.visible and event.keycode == KEY_E:
			_retry_death_recovery()
			get_viewport().set_input_as_handled()
			return
		if campaign_choice_panel != null and campaign_choice_panel.visible:
			if event.keycode == KEY_ESCAPE:
				_dismiss_campaign_choice()
			get_viewport().set_input_as_handled()
			return
		if expedition_draft_panel != null and expedition_draft_panel.visible:
			if event.keycode == KEY_ESCAPE:
				_dismiss_expedition_draft()
			get_viewport().set_input_as_handled()
			return
		if event.keycode == KEY_G and not pause_panel.visible:
			_set_atlas_visible(not atlas_panel.visible)
			get_viewport().set_input_as_handled()
			return
		if event.keycode == KEY_ESCAPE:
			if atlas_panel != null and atlas_panel.visible:
				_set_atlas_visible(false)
				get_viewport().set_input_as_handled()
			elif inventory_panel.visible:
				_set_inventory_visible(false)
			elif workshop_panel != null and workshop_panel.visible:
				_set_workshop_visible(false)
			elif contract_panel != null and contract_panel.visible:
				_set_contract_visible(false)
			elif terminal_panel != null and terminal_panel.visible:
				_set_terminal_visible(false)
			elif codex_panel != null and codex_panel.visible:
				_set_codex_visible(false)
			elif tutorial_panel.visible:
				_set_tutorial_visible(false)
			elif map_fullscreen:
				map_fullscreen = false
				_refresh_overlay_visibility()
			elif dialogue_panel.visible:
				_hide_dialogue()
			elif pause_panel.visible:
				_set_pause_visible(false)
			else:
				_set_pause_visible(true)
		elif not pause_panel.visible:
			if event.keycode == KEY_C:
				_set_workshop_visible(not workshop_panel.visible)
			elif event.keycode == KEY_J:
				_set_contract_visible(not contract_panel.visible)
			elif event.keycode == KEY_T:
				_set_terminal_visible(not (terminal_panel != null and terminal_panel.visible))
			elif event.keycode == KEY_K:
				_set_codex_visible(not codex_panel.visible)

func _window_scale_x() -> float:
	return float(get_window().size.x) / maxf(1.0, get_viewport().get_visible_rect().size.x)

func _contract_font_size(base_size: int) -> int:
	var display_scale := clampf(_window_scale_x(), 0.75, 1.0)
	return ceili(float(base_size) / display_scale)

func _set_contract_font_size(control: Control, base_size: int) -> void:
	control.set_meta("contract_base_font_size", base_size)
	control.add_theme_font_size_override("font_size", _contract_font_size(base_size))

func _apply_contract_font_sizes(node: Node) -> void:
	if node is Control and (node as Control).has_meta("contract_base_font_size"):
		_set_contract_font_size(node as Control, int((node as Control).get_meta("contract_base_font_size")))
	for child: Node in node.get_children():
		_apply_contract_font_sizes(child)

func _inventory_available_display_width() -> float:
	var viewport_width := get_viewport().get_visible_rect().size.x
	return maxf(1.0, viewport_width - 68.0) * _window_scale_x()

func _terminal_grid_columns() -> int:
	if terminal_panel == null:
		return 1
	var available_display_width := maxf(1.0, terminal_panel.size.x - 48.0) * _window_scale_x()
	return 2 if available_display_width >= 760.0 else 1

func _layout() -> void:
	var size: Vector2 = get_viewport().get_visible_rect().size
	var window_width := float(get_window().size.x)
	var physical_scale_x := _window_scale_x()
	var slots_width := SLOT_SIZE * 4.0 + 18.0
	var bar_width := slots_width + (GAUGE_SIZE + 12.0) * 2.0
	var bar_left := (size.x - bar_width) * 0.5
	if status_panel != null:
		status_panel.position = Vector2(bar_left, size.y - GAUGE_SIZE - 12.0)
		status_panel.size = Vector2(bar_width, GAUGE_SIZE + 4.0)
		hp_gauge.position = Vector2.ZERO
		ep_gauge.position = Vector2(bar_width - GAUGE_SIZE, 0.0)
		repair_slot.position = Vector2(-56.0, 38.0)
		repair_slot.size = Vector2(46.0, 52.0)
		weapon_label.position = Vector2(GAUGE_SIZE + 12.0, -4.0)
		weapon_label.size = Vector2(slots_width, 22.0)
		xp_bar.position = Vector2(GAUGE_SIZE + 12.0, GAUGE_SIZE - 5.0)
		xp_bar.size = Vector2(slots_width, 5.0)
	if quest_panel != null:
		var q_w := minf(340.0, size.x * 0.36)
		# Wrapped labels need their width first, or their minimum height is one glyph wide.
		for text: Label in [quest_header_label, quest_label, campaign_status_label]:
			text.custom_minimum_size.x = q_w - 36.0
		for goal: Node in quest_goals.get_children():
			(goal as Label).custom_minimum_size.x = q_w - 36.0
		quest_panel.position = Vector2(0.0, 12.0)
		quest_panel.custom_minimum_size = Vector2(q_w, 0.0)
		quest_panel.size = Vector2(q_w, 0.0)
		quest_panel.reset_size()
	var quick_bar_top: float = size.y - GAUGE_SIZE + 9.0
	if quick_bar_panel != null:
		quick_bar_panel.position = Vector2(bar_left + GAUGE_SIZE + 12.0, quick_bar_top)
		quick_bar_panel.custom_minimum_size = Vector2(slots_width, SLOT_SIZE)
		quick_bar_panel.size = Vector2(slots_width, SLOT_SIZE)
	if nav_bar_panel != null:
		nav_bar.columns = 8 if size.x >= 1180.0 else 4
		nav_bar_panel.size = Vector2.ZERO
		var nav_size := nav_bar_panel.get_combined_minimum_size()
		nav_bar_panel.position = Vector2(size.x - nav_size.x - 14.0, size.y - nav_size.y - 12.0)
	if controls_hint != null:
		var controls_min_size: Vector2 = controls_hint.get_combined_minimum_size()
		controls_hint.position = Vector2(maxf(16.0, (size.x - controls_min_size.x) * 0.5), size.y - GAUGE_SIZE - controls_min_size.y - 30.0)
	if stats_label != null:
		stats_label.size = Vector2(230.0, 20.0)
		stats_label.position = Vector2(size.x - 246.0, 176.0)
	if dialogue_panel != null:
		var dialogue_size := Vector2(min(920.0, size.x - 48.0), min(248.0, size.y - 96.0))
		dialogue_panel.position = Vector2(max(24.0, (size.x - dialogue_size.x) * 0.5), size.y - dialogue_size.y - 12.0)
		dialogue_panel.custom_minimum_size = dialogue_size
		dialogue_panel.size = dialogue_size
		if dialogue_portrait != null:
			dialogue_portrait.custom_minimum_size.x = 96.0 if size.x < 900.0 else 192.0 # Portraits are 192 px: whole or half size.
		if dialogue_body != null:
			dialogue_body.custom_minimum_size = Vector2(max(300.0, dialogue_size.x - 290.0), 0)
	if settlement_card != null:
		var card_width := minf(620.0, size.x - 80.0)
		settlement_card.custom_minimum_size = Vector2(card_width, 0.0)
		settlement_card.size = Vector2(card_width, 0.0)
		settlement_card.position = Vector2((size.x - card_width) * 0.5, 74.0)
	if minimap_panel != null:
		if map_fullscreen:
			minimap_panel.position = Vector2(24, 24)
			minimap_panel.custom_minimum_size = size - Vector2(48, 48)
			minimap_panel.size = size - Vector2(48, 48)
		else:
			minimap_panel.position = Vector2(max(16.0, size.x - 172.0), 12.0)
			minimap_panel.custom_minimum_size = Vector2(158, 158)
			minimap_panel.size = Vector2(158, 158)

	var modal_size: Vector2 = Vector2(min(1160.0, size.x - 44.0), min(660.0, size.y - 40.0))
	var modal_pos := Vector2(max(22.0, (size.x - modal_size.x) * 0.5), max(20.0, (size.y - modal_size.y) * 0.5))
	for panel: PanelContainer in [inventory_panel, workshop_panel, contract_panel, terminal_panel, codex_panel, atlas_panel]:
		if panel != null:
			panel.position = modal_pos
			panel.custom_minimum_size = modal_size
			panel.size = modal_size
			var navigation := panel.get_node_or_null("ModalContentShell/ModalNavigation") as GridContainer
			if navigation != null:
				navigation.columns = 8 if window_width >= 1000.0 else 4
	if contract_panel != null and contract_list != null:
		var catalog_columns := 2 if (contract_panel.size.x - 48.0) * physical_scale_x >= 760.0 else 1
		for child: Node in contract_list.get_children():
			if child is GridContainer and child.name.begins_with("ContractCatalog_"):
				(child as GridContainer).columns = catalog_columns
		_apply_contract_font_sizes(contract_panel)
	if terminal_list != null:
		var terminal_columns := _terminal_grid_columns()
		for child: Node in terminal_list.get_children():
			if child is GridContainer and child.name in ["TerminalRouteGrid", "TerminalLockedGrid"]:
				(child as GridContainer).columns = terminal_columns
	if expedition_draft_panel != null:
		var draft_height := 460.0 if size.x >= 1000.0 else 660.0
		var draft_size := Vector2(maxf(1.0, minf(1040.0, size.x - 40.0)), maxf(1.0, minf(draft_height, size.y - 44.0)))
		expedition_draft_panel.position = Vector2(maxf(20.0, (size.x - draft_size.x) * 0.5), maxf(22.0, (size.y - draft_size.y) * 0.5))
		expedition_draft_panel.custom_minimum_size = draft_size
		expedition_draft_panel.size = draft_size
		if expedition_draft_cards != null:
			expedition_draft_cards.columns = 3 if size.x >= 1000.0 else 1
	if campaign_choice_panel != null:
		var choice_size := Vector2(maxf(1.0, minf(820.0, size.x - 48.0)), maxf(1.0, minf(500.0, size.y - 56.0)))
		campaign_choice_panel.position = Vector2(maxf(24.0, (size.x - choice_size.x) * 0.5), maxf(28.0, (size.y - choice_size.y) * 0.5))
		campaign_choice_panel.custom_minimum_size = choice_size
		campaign_choice_panel.size = choice_size
	if codex_list != null:
		var equipment_grid := codex_list.get_node_or_null("CodexEquipmentGrid") as GridContainer
		if equipment_grid != null:
			equipment_grid.columns = 2 if size.x < 1180.0 else 3
	if tutorial_panel != null:
		var tutorial_size: Vector2 = Vector2(min(760.0, size.x - 44.0), min(560.0, size.y - 110.0))
		tutorial_panel.position = Vector2(max(22.0, (size.x - tutorial_size.x) * 0.5), max(52.0, (size.y - tutorial_size.y) * 0.5))
		tutorial_panel.custom_minimum_size = tutorial_size
		tutorial_panel.size = tutorial_size
	if pause_panel != null:
		var pause_size := Vector2(minf(480.0, maxf(1.0, size.x - 48.0)), minf(440.0, maxf(1.0, size.y - 48.0)))
		pause_panel.position = Vector2(maxf(24.0, (size.x - pause_size.x) * 0.5), maxf(24.0, (size.y - pause_size.y) * 0.5))
		pause_panel.custom_minimum_size = pause_size
		pause_panel.size = pause_size
	if death_recovery_panel != null:
		var death_size := Vector2(minf(560.0, maxf(1.0, size.x - 48.0)), minf(276.0, maxf(1.0, size.y - 48.0)))
		death_recovery_panel.position = Vector2(maxf(24.0, (size.x - death_size.x) * 0.5), maxf(24.0, (size.y - death_size.y) * 0.5))
		death_recovery_panel.custom_minimum_size = death_size
		death_recovery_panel.size = death_size
	if notice_label != null:
		var side := 360.0 if size.x >= 1180.0 else 300.0
		var limit := maxf(260.0, size.x - side * 2.0) if quest_panel != null and quest_panel.visible else minf(760.0, size.x - 36.0)
		var font := notice_label.get_theme_font("font")
		var text_width := font.get_string_size(notice_label.text, HORIZONTAL_ALIGNMENT_LEFT, -1, UiKit.SIZE_BODY).x + 40.0
		var notice_width := minf(limit, text_width)
		notice_label.custom_minimum_size = Vector2(notice_width, 0.0)
		notice_label.size = Vector2(notice_width, 0.0)
		notice_label.position = Vector2((size.x - notice_width) * 0.5, 78.0 if combat_overlay != null and combat_overlay.boss_visible() else 22.0)

func _schedule_viewport_layout() -> void:
	if _viewport_layout_pending:
		return
	_viewport_layout_pending = true
	_apply_viewport_layout.call_deferred()

func _apply_viewport_layout() -> void:
	await get_tree().process_frame
	_viewport_layout_pending = false
	if is_inside_tree():
		_layout()
		if inventory_panel != null and inventory_panel.visible:
			var available_width := _inventory_available_display_width()
			var should_stack := available_width < 940.0
			if should_stack != _inventory_stacked_layout:
				var scroll := inventory_list.get_parent() as ScrollContainer if inventory_list != null else null
				var previous_scroll := scroll.scroll_vertical if scroll != null else 0
				_refresh_inventory()
				if scroll != null:
					await get_tree().process_frame
					scroll.scroll_vertical = previous_scroll

func _build_hud() -> void:
	root = Control.new()
	root.name = "HudRoot"
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.theme = UiKit.make_theme()
	add_child(root)
	combat_overlay = COMBAT_OVERLAY.new()
	combat_overlay.name = "CombatOverlay"
	combat_overlay.icon_provider = _item_icon
	root.add_child(combat_overlay)
	modal_scrim = ColorRect.new()
	modal_scrim.name = "ModalScrim"
	modal_scrim.color = Color(0.02, 0.025, 0.03, 0.74)
	modal_scrim.set_anchors_preset(Control.PRESET_FULL_RECT)
	modal_scrim.mouse_filter = Control.MOUSE_FILTER_STOP
	modal_scrim.z_index = 50
	modal_scrim.visible = false
	root.add_child(modal_scrim)
	_build_status_panel()
	_build_quest_panel()
	_build_inventory_panel()
	_build_workshop_panel()
	_build_contract_panel()
	_build_terminal_panel()
	_build_codex_panel()
	_build_atlas_panel()
	_build_expedition_draft_panel()
	_build_campaign_choice_panel()
	_add_nav_bar()
	_add_quick_bar()
	_add_minimap()
	_add_tutorial()
	_add_controls_hint()
	_add_dialogue_box()
	settlement_card = SETTLEMENT_CARD.new()
	settlement_card.name = "SettlementCard"
	settlement_card.icon_provider = _item_icon
	settlement_card.z_index = 88
	root.add_child(settlement_card)
	GameState.expedition_settled.connect(_on_expedition_settled)
	GameState.story_finished.connect(func() -> void: _epilogue_due = true)
	_add_pause_menu()
	_add_death_recovery_panel()
	settings_panel = SETTINGS_PANEL.new()
	root.add_child(settings_panel)
	_add_notice_label()

func _build_status_panel() -> void:
	status_panel = Control.new()
	status_panel.name = "StatusPanel"
	status_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(status_panel)
	hp_gauge = LIQUID_GAUGE.new("生命", Color("5a1210"), Color("d4483a"))
	ep_gauge = LIQUID_GAUGE.new("氣力", Color("0f4a4a"), Color("58cdbf"))
	for gauge: Control in [hp_gauge, ep_gauge]:
		gauge.custom_minimum_size = Vector2(GAUGE_SIZE, GAUGE_SIZE)
		gauge.size = Vector2(GAUGE_SIZE, GAUGE_SIZE)
		status_panel.add_child(gauge)
	repair_slot = PanelContainer.new()
	repair_slot.custom_minimum_size = Vector2(46, 52)
	repair_slot.tooltip_text = "井水瓶 [R]：回復 45% 生命。每擊倒 5 名敵人接滿一瓶。"
	repair_slot.add_theme_stylebox_override("panel", UiKit.slot("normal"))
	repair_label = UiKit.label("", 17, UiKit.WATER_LIGHT, true)
	repair_label.add_theme_constant_override("line_spacing", -4)
	repair_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	repair_label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	var flask: Texture2D = ASSET_LOADER.item_icon("flask")
	if flask != null:
		repair_slot.add_child(_fit_texture_rect(flask, Vector2(40, 46)))
		repair_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		repair_label.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM
		UiKit.over_world(repair_label)
	repair_slot.add_child(repair_label)
	status_panel.add_child(repair_slot)
	weapon_label = UiKit.over_world(UiKit.label("", UiKit.SIZE_BODY, UI_PAPER))
	weapon_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	status_panel.add_child(weapon_label)
	xp_bar = ProgressBar.new()
	xp_bar.show_percentage = false
	xp_bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	xp_bar.add_theme_stylebox_override("background", UiKit.flat(Color(UiKit.INK, 0.85)))
	xp_bar.add_theme_stylebox_override("fill", UiKit.flat(UiKit.BRASS))
	status_panel.add_child(xp_bar)
	stats_label = UiKit.over_world(UiKit.label("", UiKit.SIZE_CAPTION, UiKit.ASH))
	stats_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	stats_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(stats_label)

func _build_quest_panel() -> void:
	quest_panel = PanelContainer.new()
	quest_panel.name = "QuestPanel"
	quest_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	# No box: a soot gradient keeps text legible without framing off the battlefield.
	var shade := GradientTexture2D.new()
	shade.gradient = Gradient.new()
	shade.gradient.set_color(0, Color(UiKit.INK, 0.80))
	shade.gradient.set_color(1, Color(UiKit.INK, 0.0))
	shade.width = 128
	shade.height = 4
	var backing := StyleBoxTexture.new()
	backing.texture = shade
	backing.content_margin_left = 16
	backing.content_margin_right = 20
	backing.content_margin_top = 10
	backing.content_margin_bottom = 12
	quest_panel.add_theme_stylebox_override("panel", backing)
	quest_panel.minimum_size_changed.connect(func() -> void: quest_panel.reset_size.call_deferred())
	root.add_child(quest_panel)
	var q_stack := VBoxContainer.new()
	q_stack.add_theme_constant_override("separation", 4)
	quest_panel.add_child(q_stack)
	quest_header_label = UiKit.over_world(UiKit.label("村莊", 21, UI_PAPER, true))
	quest_header_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	quest_header_label.custom_minimum_size.x = 280.0
	q_stack.add_child(quest_header_label)
	quest_label = UiKit.over_world(UiKit.wrap(UiKit.label("", UiKit.SIZE_BODY, UI_PAPER)))
	quest_label.custom_minimum_size.x = 280.0
	q_stack.add_child(quest_label)
	quest_goals = VBoxContainer.new()
	quest_goals.add_theme_constant_override("separation", 1)
	q_stack.add_child(quest_goals)
	campaign_status_label = UiKit.over_world(UiKit.wrap(UiKit.label("", UiKit.SIZE_BODY, UiKit.WATER_LIGHT)))
	campaign_status_label.name = "CampaignLiveStatus"
	campaign_status_label.custom_minimum_size.x = 280.0
	campaign_status_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	campaign_status_label.hide()
	q_stack.add_child(campaign_status_label)
	campaign_progress_bar = _make_bar(UiKit.WATER, Color(UiKit.INK, 0.90))
	campaign_progress_bar.name = "CampaignLiveProgress"
	campaign_progress_bar.step = 0.0
	campaign_progress_bar.custom_minimum_size = Vector2(0, 7)
	campaign_progress_bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	campaign_progress_bar.hide()
	q_stack.add_child(campaign_progress_bar)

func _add_nav_bar() -> void:
	nav_bar_panel = PanelContainer.new()
	nav_bar_panel.name = "NavBarPanel"
	nav_bar_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	nav_bar_panel.add_theme_stylebox_override("panel", StyleBoxEmpty.new())
	root.add_child(nav_bar_panel)
	nav_bar = GridContainer.new()
	nav_bar.add_theme_constant_override("h_separation", 4)
	nav_bar.add_theme_constant_override("v_separation", 4)
	nav_bar_panel.add_child(nav_bar)
	# Each page is a one-character guild seal; the full name lives in the tooltip.
	var entries := [
		["囊", "I", "行囊", func() -> void: _set_inventory_visible(true)],
		["鐵", "C", "鐵匠鋪", func() -> void: _set_workshop_visible(true)],
		["約", "J", "井約", func() -> void: _set_contract_visible(true)],
		["閘", "T", "閘圖", func() -> void: _set_terminal_visible(true)],
		["記", "K", "手記", func() -> void: _set_codex_visible(true)],
		["誌", "G", "六地圖誌", func() -> void: _set_atlas_visible(true)],
		["圖", "M", "地圖", func() -> void: set_fullscreen_map(true)],
		["問", "H", "說明", func() -> void: _set_tutorial_visible(true)],
	]
	for entry in entries:
		var btn := Button.new()
		btn.text = String(entry[0])
		btn.tooltip_text = "%s　[%s]" % [entry[2], entry[1]]
		btn.custom_minimum_size = Vector2(40, 40)
		btn.add_theme_font_override("font", UiKit.display_font())
		btn.add_theme_font_size_override("font_size", 18)
		btn.add_theme_color_override("font_color", UiKit.ASH)
		for state: String in ["normal", "hover", "pressed"]:
			btn.add_theme_stylebox_override(state, UiKit.slot("normal" if state == "normal" else "hover"))
		var key := UiKit.over_world(UiKit.label(String(entry[1]), 11, UI_AMBER))
		key.position = Vector2(3, -4)
		btn.add_child(key)
		btn.pressed.connect(entry[3])
		nav_bar.add_child(btn)

func _build_modal_switcher(active_tab: String) -> GridContainer:
	var row := GridContainer.new()
	row.columns = 8 if get_window().size.x >= 1000 else 4
	row.add_theme_constant_override("h_separation", 0)
	row.add_theme_constant_override("v_separation", 4)
	var tabs := [
		["inventory", "行囊", "I", func() -> void: _set_inventory_visible(true)],
		["workshop", "鐵匠鋪", "C", func() -> void: _set_workshop_visible(true)],
		["contract", "井約", "J", func() -> void: _set_contract_visible(true)],
		["terminal", "閘圖", "T", func() -> void: _set_terminal_visible(true)],
		["codex", "手記", "K", func() -> void: _set_codex_visible(true)],
		["atlas", "圖誌", "G", func() -> void: _set_atlas_visible(true)],
		["tutorial", "說明", "H", func() -> void: _set_tutorial_visible(true)],
	]
	for t in tabs:
		var tab_id := String(t[0])
		var is_cur := tab_id == active_tab
		var btn := Button.new()
		btn.name = "ModalTab_%s" % tab_id
		btn.text = "%s  %s" % [t[1], t[2]]
		btn.custom_minimum_size = Vector2(0, 38)
		btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var field_locked_workshop := tab_id == "workshop" and GameState.current_scene_id == "wasteland"
		btn.disabled = field_locked_workshop
		if field_locked_workshop:
			btn.tooltip_text = "鐵匠鋪在村裡。"
		btn.add_theme_font_override("font", UiKit.display_font())
		btn.add_theme_font_size_override("font_size", 17)
		btn.add_theme_color_override("font_color", UI_PAPER if is_cur else UiKit.ASH)
		btn.add_theme_stylebox_override("normal", UiKit.tab(is_cur))
		btn.add_theme_stylebox_override("hover", UiKit.tab(is_cur, true))
		btn.add_theme_stylebox_override("pressed", UiKit.tab(true))
		btn.add_theme_stylebox_override("disabled", UiKit.tab(false))
		btn.pressed.connect(t[3])
		row.add_child(btn)
	var close_btn := Button.new()
	close_btn.name = "ModalCloseButton"
	close_btn.text = "關閉  Esc"
	close_btn.custom_minimum_size = Vector2(0, 38)
	close_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	close_btn.add_theme_font_size_override("font_size", UiKit.SIZE_BODY)
	close_btn.add_theme_color_override("font_color", UiKit.ASH)
	close_btn.add_theme_stylebox_override("normal", UiKit.tab(false))
	close_btn.add_theme_stylebox_override("hover", UiKit.tab(false, true))
	close_btn.pressed.connect(_close_all_modals)
	row.add_child(close_btn)
	return row

func _add_modal_navigation(panel: PanelContainer, scroll: ScrollContainer, active_tab: String) -> void:
	var shell := VBoxContainer.new()
	shell.name = "ModalContentShell"
	shell.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	shell.size_flags_vertical = Control.SIZE_EXPAND_FILL
	shell.add_theme_constant_override("separation", 8)
	panel.add_child(shell)
	var navigation := _build_modal_switcher(active_tab)
	navigation.name = "ModalNavigation"
	navigation.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	shell.add_child(navigation)
	scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.follow_focus = true
	shell.add_child(scroll)

func _refresh_modal_navigation(panel: PanelContainer, active_tab: String) -> void:
	var shell := panel.get_node_or_null("ModalContentShell") as VBoxContainer
	if shell == null:
		return
	var old_navigation := shell.get_node_or_null("ModalNavigation")
	if old_navigation != null:
		shell.remove_child(old_navigation)
		old_navigation.queue_free()
	var navigation := _build_modal_switcher(active_tab)
	navigation.name = "ModalNavigation"
	navigation.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	shell.add_child(navigation)
	shell.move_child(navigation, 0)

func _ensure_scroll_control_visible(control: Control) -> void:
	var ancestor: Node = control.get_parent()
	while ancestor != null and not ancestor is ScrollContainer:
		ancestor = ancestor.get_parent()
	if not ancestor is ScrollContainer:
		return
	var scroll := ancestor as ScrollContainer
	var visible_rect := scroll.get_global_rect()
	var control_rect := control.get_global_rect()
	var visible_top := visible_rect.position.y + 2.0
	var visible_bottom := visible_rect.end.y - 2.0
	if control_rect.position.y < visible_top:
		scroll.scroll_vertical = maxi(0, scroll.scroll_vertical - int(ceil(visible_top - control_rect.position.y)))
	elif control_rect.end.y > visible_bottom:
		scroll.scroll_vertical += int(ceil(control_rect.end.y - visible_bottom))

func _find_first_visible_scroll_container(node: Node) -> ScrollContainer:
	for child: Node in node.get_children():
		if child is ScrollContainer and (child as ScrollContainer).is_visible_in_tree():
			return child as ScrollContainer
		var nested := _find_first_visible_scroll_container(child)
		if nested != null:
			return nested
	return null

func _find_first_focusable_button(node: Node) -> Button:
	for child: Node in node.get_children():
		if not child is Control or not (child as Control).is_visible_in_tree():
			continue
		if child is Button:
			var button := child as Button
			if not button.disabled and button.focus_mode != Control.FOCUS_NONE:
				return button
		var nested := _find_first_focusable_button(child)
		if nested != null:
			return nested
	return null

func _focus_initial_modal_action(panel: Control) -> void:
	await get_tree().process_frame
	if not is_instance_valid(panel) or not panel.is_visible_in_tree():
		return
	var scroll := _find_first_visible_scroll_container(panel)
	var target: Button
	if panel == contract_panel:
		target = panel.find_child("ModalTab_contract", true, false) as Button
	if panel == contract_panel and scroll != null:
		scroll.scroll_vertical = 0
	if target == null:
		target = _find_first_focusable_button(scroll) if scroll != null else null
	if target == null:
		var navigation := panel.find_child("ModalNavigation", true, false) as Control
		if navigation != null:
			target = _find_first_focusable_button(navigation)
	if target == null:
		target = _find_first_focusable_button(panel)
	if target == null:
		return
	target.grab_focus()
	_ensure_scroll_control_visible(target)

func _scroll_active_modal(keycode: int) -> bool:
	var active_panels: Array[Control] = [
		dialogue_panel, tutorial_panel, campaign_choice_panel, expedition_draft_panel,
		pause_panel, inventory_panel, workshop_panel, contract_panel, terminal_panel,
		codex_panel, atlas_panel
	]
	for panel: Control in active_panels:
		if panel == null or not panel.is_visible_in_tree():
			continue
		var scroll := _find_first_visible_scroll_container(panel)
		if scroll == null:
			continue
		var scrollbar := scroll.get_v_scroll_bar()
		var maximum := maxi(0, floori(scrollbar.max_value - scrollbar.page))
		if maximum == 0:
			return false
		var page := maxi(48, floori(scroll.get_global_rect().size.y * 0.8))
		var delta := -page if keycode == KEY_PAGEUP else page
		scroll.scroll_vertical = clampi(scroll.scroll_vertical + delta, 0, maximum)
		return true
	return false

func _close_all_modals() -> void:
	inventory_panel.visible = false
	if workshop_panel != null:
		workshop_panel.visible = false
	if contract_panel != null:
		contract_panel.visible = false
	if terminal_panel != null:
		terminal_panel.visible = false
	if codex_panel != null:
		codex_panel.visible = false
	if atlas_panel != null:
		atlas_panel.visible = false
	if expedition_draft_panel != null:
		expedition_draft_panel.visible = false
	if campaign_choice_panel != null:
		campaign_choice_panel.visible = false
	tutorial_panel.visible = false
	_refresh_overlay_visibility()

func _build_atlas_panel() -> void:
	atlas_panel = WORLD_ATLAS.new()
	atlas_panel.visible = false
	root.add_child(atlas_panel)
	atlas_panel.minimum_size_changed.connect(_layout)
	atlas_panel.call("set_navigation", _build_modal_switcher("atlas"))

func _build_expedition_draft_panel() -> void:
	expedition_draft_panel = PanelContainer.new()
	expedition_draft_panel.name = "ExpeditionDraftPanel"
	expedition_draft_panel.add_to_group("gameplay_input_blocker")
	expedition_draft_panel.set_meta("gameplay_input_blocked", false)
	expedition_draft_panel.z_index = 110
	expedition_draft_panel.process_mode = Node.PROCESS_MODE_ALWAYS
	expedition_draft_panel.visible = false
	expedition_draft_panel.mouse_filter = Control.MOUSE_FILTER_STOP
	expedition_draft_panel.clip_contents = true
	expedition_draft_panel.add_theme_stylebox_override("panel", UiKit.panel())
	root.add_child(expedition_draft_panel)

	var content := VBoxContainer.new()
	content.add_theme_constant_override("separation", 8)
	content.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	content.size_flags_vertical = Control.SIZE_EXPAND_FILL
	expedition_draft_panel.add_child(content)

	var header := HBoxContainer.new()
	header.add_theme_constant_override("separation", 12)
	content.add_child(header)
	expedition_draft_title = Label.new()
	expedition_draft_title.text = "殘誓"
	expedition_draft_title.add_theme_font_size_override("font_size", 23)
	expedition_draft_title.add_theme_color_override("font_color", UI_AMBER)
	expedition_draft_title.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	expedition_draft_title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	header.add_child(expedition_draft_title)
	var close_button := Button.new()
	close_button.text = "再想想 [Esc]"
	close_button.custom_minimum_size = Vector2(164.0, 38.0)
	close_button.focus_mode = Control.FOCUS_ALL
	close_button.add_theme_stylebox_override("normal", _button_style(false))
	close_button.add_theme_stylebox_override("hover", _button_style(true))
	close_button.pressed.connect(_dismiss_expedition_draft)
	header.add_child(close_button)

	var rules := Label.new()
	rules.text = "他沒能走完的路，你替他走一段。三道殘誓選一道，只在這一趟有效；下一具遺骸旁可以再選，選同一道會更強。"
	rules.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	rules.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	rules.add_theme_font_size_override("font_size", 13)
	rules.add_theme_color_override("font_color", UI_PAPER)
	content.add_child(rules)
	expedition_draft_build_label = Label.new()
	expedition_draft_build_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	expedition_draft_build_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	expedition_draft_build_label.add_theme_font_size_override("font_size", 13)
	expedition_draft_build_label.add_theme_color_override("font_color", Color(0.67, 0.88, 0.74))
	content.add_child(expedition_draft_build_label)

	var cards_viewport := Control.new()
	cards_viewport.name = "DraftOptionsViewport"
	cards_viewport.clip_contents = true
	cards_viewport.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	cards_viewport.size_flags_vertical = Control.SIZE_EXPAND_FILL
	content.add_child(cards_viewport)
	var cards_scroll := ScrollContainer.new()
	cards_scroll.name = "DraftOptionsScroll"
	cards_scroll.clip_contents = true
	cards_scroll.follow_focus = true
	cards_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	cards_scroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_AUTO
	cards_scroll.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	cards_viewport.add_child(cards_scroll)
	expedition_draft_cards = GridContainer.new()
	expedition_draft_cards.name = "DraftOptions"
	expedition_draft_cards.columns = 3
	expedition_draft_cards.add_theme_constant_override("h_separation", 8)
	expedition_draft_cards.add_theme_constant_override("v_separation", 8)
	expedition_draft_cards.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	expedition_draft_cards.size_flags_vertical = Control.SIZE_EXPAND_FILL
	cards_scroll.add_child(expedition_draft_cards)

func _build_campaign_choice_panel() -> void:
	campaign_choice_panel = PanelContainer.new()
	campaign_choice_panel.name = "CampaignChoicePanel"
	campaign_choice_panel.add_to_group("gameplay_input_blocker")
	campaign_choice_panel.set_meta("gameplay_input_blocked", false)
	campaign_choice_panel.z_index = 120
	campaign_choice_panel.process_mode = Node.PROCESS_MODE_ALWAYS
	campaign_choice_panel.visible = false
	campaign_choice_panel.mouse_filter = Control.MOUSE_FILTER_STOP
	campaign_choice_panel.clip_contents = true
	campaign_choice_panel.add_theme_stylebox_override("panel", UiKit.panel())
	root.add_child(campaign_choice_panel)
	var content := VBoxContainer.new()
	content.add_theme_constant_override("separation", 10)
	content.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	content.size_flags_vertical = Control.SIZE_EXPAND_FILL
	campaign_choice_panel.add_child(content)
	var header := HBoxContainer.new()
	header.add_theme_constant_override("separation", 10)
	content.add_child(header)
	campaign_choice_title = Label.new()
	campaign_choice_title.text = "抉擇"
	campaign_choice_title.add_theme_font_size_override("font_size", 22)
	campaign_choice_title.add_theme_color_override("font_color", UI_AMBER)
	campaign_choice_title.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	campaign_choice_title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	header.add_child(campaign_choice_title)
	var defer_button := Button.new()
	defer_button.text = "再想想 [Esc]"
	defer_button.custom_minimum_size = Vector2(156.0, 36.0)
	defer_button.focus_mode = Control.FOCUS_ALL
	defer_button.add_theme_stylebox_override("normal", _button_style(false))
	defer_button.add_theme_stylebox_override("hover", _button_style(true))
	defer_button.pressed.connect(_dismiss_campaign_choice)
	header.add_child(defer_button)
	campaign_choice_prompt = Label.new()
	campaign_choice_prompt.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	campaign_choice_prompt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	campaign_choice_prompt.add_theme_font_size_override("font_size", 16)
	campaign_choice_prompt.add_theme_color_override("font_color", UI_PAPER)
	content.add_child(campaign_choice_prompt)
	var options_scroll := ScrollContainer.new()
	options_scroll.name = "CampaignChoiceOptionsScroll"
	options_scroll.clip_contents = true
	options_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	options_scroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_AUTO
	options_scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	options_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	content.add_child(options_scroll)
	campaign_choice_options = VBoxContainer.new()
	campaign_choice_options.name = "CampaignChoiceOptions"
	campaign_choice_options.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	campaign_choice_options.add_theme_constant_override("separation", 8)
	options_scroll.add_child(campaign_choice_options)
	var footer := Label.new()
	footer.text = "選了就不能改。不急。"
	footer.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	footer.add_theme_font_size_override("font_size", 12)
	footer.add_theme_color_override("font_color", Color(0.70, 0.83, 0.78))
	content.add_child(footer)

func _sync_campaign_choice() -> void:
	if SceneRouter.is_transition_pending():
		return
	if campaign_choice_panel == null or not GameState.has_method("campaign_choice_state"):
		return
	if pause_panel != null and pause_panel.visible and not campaign_choice_panel.visible:
		return
	var value: Variant = GameState.call("campaign_choice_state")
	var state: Dictionary = value if value is Dictionary else {}
	var action_id := String(state.get("action_id", ""))
	if action_id.is_empty():
		if campaign_choice_panel.visible:
			campaign_choice_panel.visible = false
			_campaign_choice_action_id = ""
			_campaign_choice_submitting = false
			_refresh_overlay_visibility()
			call_deferred("_sync_expedition_draft")
		return
	_campaign_choice_action_id = action_id
	if not campaign_choice_panel.visible:
		_close_overlays_for_campaign_choice()
		campaign_choice_panel.visible = true
		if dialogue_panel != null and dialogue_panel.visible:
			_hide_dialogue()
	_refresh_campaign_choice(state)
	_refresh_overlay_visibility()
	call_deferred("_focus_first_campaign_choice")
	call_deferred("_fit_campaign_choice")

func _close_overlays_for_campaign_choice() -> void:
	for panel: Control in [inventory_panel, workshop_panel, contract_panel, terminal_panel, codex_panel, atlas_panel, expedition_draft_panel, tutorial_panel]:
		if panel != null:
			panel.visible = false
	map_fullscreen = false

func _refresh_campaign_choice(state: Dictionary) -> void:
	if campaign_choice_title == null or campaign_choice_prompt == null or campaign_choice_options == null:
		return
	campaign_choice_title.text = String(state.get("name", "抉擇"))
	campaign_choice_prompt.text = String(state.get("prompt", "該怎麼做？"))
	for child: Node in campaign_choice_options.get_children():
		campaign_choice_options.remove_child(child)
		child.queue_free()
	var action_id := String(state.get("action_id", ""))
	var first_button: Button
	for option_value in state.get("options", []):
		if not option_value is Dictionary:
			continue
		var option: Dictionary = option_value
		var option_id := String(option.get("id", ""))
		if option_id.is_empty():
			continue
		var card := PanelContainer.new()
		card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		card.add_theme_stylebox_override("panel", _panel_style(Color(0.065, 0.075, 0.079, 0.98), Color(0.38, 0.51, 0.47, 0.96), 1))
		campaign_choice_options.add_child(card)
		var stack := VBoxContainer.new()
		stack.add_theme_constant_override("separation", 4)
		stack.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		card.add_child(stack)
		var option_name := Label.new()
		option_name.text = String(option.get("name", option_id))
		option_name.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		option_name.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		option_name.add_theme_font_size_override("font_size", 17)
		option_name.add_theme_color_override("font_color", Color(0.98, 0.86, 0.55))
		stack.add_child(option_name)
		var description := Label.new()
		description.text = String(option.get("description", ""))
		description.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		description.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		description.add_theme_color_override("font_color", UI_PAPER)
		stack.add_child(description)
		var choose_button := Button.new()
		choose_button.name = "ChooseCampaignOptionButton"
		choose_button.text = "%s" % option_name.text
		choose_button.custom_minimum_size = Vector2(170.0, 36.0)
		choose_button.size_flags_horizontal = Control.SIZE_SHRINK_END
		choose_button.focus_mode = Control.FOCUS_ALL
		choose_button.add_theme_stylebox_override("normal", _button_style(false))
		choose_button.add_theme_stylebox_override("hover", _button_style(true))
		choose_button.pressed.connect(_complete_campaign_choice.bind(action_id, option_id))
		stack.add_child(choose_button)
		if first_button == null:
			first_button = choose_button
	if campaign_choice_options.get_child_count() == 0:
		var empty_label := Label.new()
		empty_label.text = "現在還決定不了。"
		empty_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		empty_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		campaign_choice_options.add_child(empty_label)
	if first_button != null:
		first_button.call_deferred("grab_focus")

func _fit_campaign_choice() -> void:
	for layout_pass in range(2):
		await get_tree().process_frame
		if campaign_choice_panel == null or not campaign_choice_panel.visible:
			return
		_layout()

func _focus_first_campaign_choice() -> void:
	if campaign_choice_panel == null or not campaign_choice_panel.visible or campaign_choice_options == null:
		return
	for card: Node in campaign_choice_options.get_children():
		var button := card.find_child("ChooseCampaignOptionButton", true, false) as Button
		if button != null:
			button.grab_focus()
			return

func _has_pending_campaign_choice() -> bool:
	if not GameState.has_method("campaign_choice_state"):
		return false
	var value: Variant = GameState.call("campaign_choice_state")
	return value is Dictionary and not String(value.get("action_id", "")).is_empty()

func _on_campaign_choice_requested(_action_id: String) -> void:
	_sync_campaign_choice()

func _on_campaign_changed() -> void:
	_refresh()
	if campaign_choice_panel != null and campaign_choice_panel.visible:
		_sync_campaign_choice()
	if contract_panel != null and contract_panel.visible:
		_refresh_contracts()
	if codex_panel != null and codex_panel.visible:
		_refresh_codex()

func _complete_campaign_choice(action_id: String, option_id: String) -> void:
	if campaign_choice_panel == null or not campaign_choice_panel.visible or _campaign_choice_action_id != action_id or _campaign_choice_submitting or action_id.is_empty() or option_id.is_empty() or not GameState.has_method("campaign_choice_state") or not GameState.has_method("complete_campaign_action"):
		return
	var value: Variant = GameState.call("campaign_choice_state")
	if not value is Dictionary or String(value.get("action_id", "")) != action_id:
		_sync_campaign_choice()
		return
	var found := false
	for option_value in value.get("options", []):
		if option_value is Dictionary and String(option_value.get("id", "")) == option_id:
			found = true
			break
	if not found:
		_sync_campaign_choice()
		return
	_campaign_choice_submitting = true
	var completed := bool(GameState.call("complete_campaign_action", action_id, option_id))
	_campaign_choice_submitting = false
	if completed:
		campaign_choice_panel.visible = false
		_campaign_choice_action_id = ""
		_refresh_overlay_visibility()
		_refresh()
		call_deferred("_sync_expedition_draft")
	else:
		_sync_campaign_choice()

func _dismiss_campaign_choice() -> void:
	if campaign_choice_panel == null or not campaign_choice_panel.visible:
		return
	campaign_choice_panel.visible = false
	_campaign_choice_action_id = ""
	_campaign_choice_submitting = false
	_refresh_overlay_visibility()
	call_deferred("_sync_expedition_draft")

func _sync_expedition_draft() -> void:
	if SceneRouter.is_transition_pending():
		return
	if expedition_draft_panel == null or not GameState.has_method("expedition_draft_state"):
		return
	if _has_pending_campaign_choice():
		if expedition_draft_panel.visible:
			expedition_draft_panel.visible = false
			_refresh_overlay_visibility()
		return
	var state: Dictionary = GameState.call("expedition_draft_state")
	var pending := String(state.get("pending", ""))
	if pending.is_empty():
		if expedition_draft_panel.visible:
			expedition_draft_panel.visible = false
			_refresh_overlay_visibility()
		return
	if not expedition_draft_panel.visible:
		_close_all_modals()
		if dialogue_panel != null and dialogue_panel.visible:
			_hide_dialogue()
		map_fullscreen = false
		expedition_draft_panel.visible = true
	_refresh_expedition_draft(state)
	_refresh_overlay_visibility()
	call_deferred("_focus_first_expedition_draft_option")
	call_deferred("_fit_expedition_draft")

func _fit_expedition_draft() -> void:
	# Wrapped labels briefly report a tall minimum before their first width pass.
	for layout_pass in range(2):
		await get_tree().process_frame
		if expedition_draft_panel == null or not expedition_draft_panel.visible:
			return
		_layout()

func _refresh_expedition_draft(state: Dictionary) -> void:
	if expedition_draft_title == null or expedition_draft_cards == null:
		return
	var site_name := String(state.get("site_name", "騎士遺骸"))
	expedition_draft_title.text = "%s" % site_name
	if GameState.has_method("expedition_build_summary"):
		var build_summary := String(GameState.call("expedition_build_summary"))
		expedition_draft_build_label.text = build_summary.replace("｜還有一道沒選，回遺骸旁按 E", "")
	else:
		expedition_draft_build_label.text = "身上還沒有殘誓"
	for child: Node in expedition_draft_cards.get_children():
		child.queue_free()
	var choices: Dictionary = state.get("choices", {})
	var options: Array = state.get("options", [])
	var first_choice_button: Button
	for option_value in options:
		if not option_value is Dictionary:
			continue
		var option: Dictionary = option_value
		var package_id := String(option.get("id", ""))
		if package_id.is_empty():
			continue
		var card := PanelContainer.new()
		card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		card.add_theme_stylebox_override("panel", _panel_style(Color(0.075, 0.083, 0.084, 0.98), Color(0.32, 0.43, 0.39, 0.92), 1))
		expedition_draft_cards.add_child(card)
		var card_content := VBoxContainer.new()
		card_content.add_theme_constant_override("separation", 4)
		card_content.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		card.add_child(card_content)
		var name_label := Label.new()
		name_label.text = String(option.get("name", package_id))
		name_label.add_theme_font_size_override("font_size", 18)
		name_label.add_theme_color_override("font_color", Color(0.98, 0.86, 0.55))
		name_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		name_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		card_content.add_child(name_label)
		var prior_stacks := 0
		for chosen_value in choices.values():
			if String(chosen_value) == package_id:
				prior_stacks += 1
		if prior_stacks > 0:
			var stack_label := Label.new()
			stack_label.text = "已承 %d 次，再承 +1" % prior_stacks
			stack_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			stack_label.add_theme_font_size_override("font_size", 12)
			stack_label.add_theme_color_override("font_color", Color(0.68, 0.86, 0.73))
			stack_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			card_content.add_child(stack_label)
		var description := Label.new()
		description.text = String(option.get("description", ""))
		description.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		description.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		description.add_theme_color_override("font_color", UI_PAPER)
		card_content.add_child(description)
		var effects: Array[String] = []
		for effect_value in option.get("effects", []):
			var effect := String(effect_value)
			if not effect.is_empty():
				effects.append("• " + effect)
		var effect_label := Label.new()
		effect_label.text = "%s" % "\n".join(effects)
		effect_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		effect_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		effect_label.add_theme_font_size_override("font_size", 13)
		effect_label.add_theme_color_override("font_color", Color(0.72, 0.91, 0.80))
		card_content.add_child(effect_label)
		var tradeoff := Label.new()
		tradeoff.text = "%s" % String(option.get("tradeoff", ""))
		tradeoff.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		tradeoff.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		tradeoff.add_theme_font_size_override("font_size", 13)
		tradeoff.add_theme_color_override("font_color", Color(0.90, 0.72, 0.66))
		card_content.add_child(tradeoff)
		var choose_button := Button.new()
		choose_button.name = "ChooseDraftButton"
		choose_button.text = "承此殘誓"
		choose_button.custom_minimum_size = Vector2(142.0, 34.0)
		choose_button.size_flags_horizontal = Control.SIZE_SHRINK_END
		choose_button.focus_mode = Control.FOCUS_ALL
		choose_button.add_theme_stylebox_override("normal", _button_style(false))
		choose_button.add_theme_stylebox_override("hover", _button_style(true))
		choose_button.pressed.connect(_choose_expedition_draft.bind(package_id))
		card_content.add_child(choose_button)
		if first_choice_button == null:
			first_choice_button = choose_button
	if options.is_empty():
		var empty_label := Label.new()
		empty_label.text = "誓言已經散了。"
		empty_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		empty_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		expedition_draft_cards.add_child(empty_label)
	var scroll := expedition_draft_cards.get_parent() as ScrollContainer
	if scroll != null:
		scroll.scroll_vertical = 0
	if first_choice_button != null:
		first_choice_button.call_deferred("grab_focus")

func _focus_first_expedition_draft_option() -> void:
	if expedition_draft_panel == null or not expedition_draft_panel.visible or expedition_draft_cards == null:
		return
	for card: Node in expedition_draft_cards.get_children():
		var button := card.find_child("ChooseDraftButton", true, false) as Button
		if button != null:
			button.grab_focus()
			return

func _on_expedition_draft_changed() -> void:
	_sync_expedition_draft()
	_refresh()
	if inventory_panel != null and inventory_panel.visible:
		_refresh_inventory()

func _choose_expedition_draft(package_id: String) -> void:
	if not GameState.has_method("choose_expedition_draft"):
		return
	if not bool(GameState.call("choose_expedition_draft", package_id)):
		_sync_expedition_draft()

func _dismiss_expedition_draft() -> void:
	if expedition_draft_panel == null or not expedition_draft_panel.visible:
		return
	expedition_draft_panel.visible = false
	_refresh_overlay_visibility()

func _set_atlas_visible(is_visible: bool) -> void:
	if atlas_panel == null:
		return
	var was_visible := atlas_panel.visible
	if is_visible:
		if pause_panel.visible:
			_set_pause_visible(false)
		_close_all_modals()
		_hide_dialogue()
		map_fullscreen = false
	atlas_panel.visible = is_visible
	if is_visible:
		atlas_panel.call("refresh")
	_refresh_overlay_visibility()
	if is_visible and not was_visible:
		call_deferred("_focus_initial_modal_action", atlas_panel)

func _build_inventory_panel() -> void:
	inventory_panel = PanelContainer.new()
	inventory_panel.name = "InventoryPanel"
	inventory_panel.add_to_group("equipment_panel")
	inventory_panel.add_to_group("gameplay_input_blocker")
	inventory_panel.set_meta("gameplay_input_blocked", false)
	inventory_panel.z_index = 60
	inventory_panel.visible = false
	inventory_panel.mouse_filter = Control.MOUSE_FILTER_STOP
	inventory_panel.add_theme_stylebox_override("panel", UiKit.panel())
	root.add_child(inventory_panel)
	var scroll: ScrollContainer = ScrollContainer.new()
	scroll.name = "InventoryScroll"
	scroll.clip_contents = true
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	inventory_list = VBoxContainer.new()
	inventory_list.add_theme_constant_override("separation", 10)
	inventory_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	inventory_list.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.add_child(inventory_list)
	_add_modal_navigation(inventory_panel, scroll, "inventory")

func _build_workshop_panel() -> void:
	workshop_panel = PanelContainer.new()
	workshop_panel.name = "WorkshopPanel"
	workshop_panel.add_to_group("workshop_panel")
	workshop_panel.add_to_group("gameplay_input_blocker")
	workshop_panel.set_meta("gameplay_input_blocked", false)
	workshop_panel.z_index = 60
	workshop_panel.visible = false
	workshop_panel.mouse_filter = Control.MOUSE_FILTER_STOP
	workshop_panel.add_theme_stylebox_override("panel", UiKit.panel())
	root.add_child(workshop_panel)
	var scroll := ScrollContainer.new()
	scroll.name = "WorkshopScroll"
	scroll.clip_contents = true
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	workshop_list = VBoxContainer.new()
	workshop_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	workshop_list.size_flags_vertical = Control.SIZE_EXPAND_FILL
	workshop_list.add_theme_constant_override("separation", 10)
	scroll.add_child(workshop_list)
	_add_modal_navigation(workshop_panel, scroll, "workshop")

func _build_contract_panel() -> void:
	contract_panel = PanelContainer.new()
	contract_panel.name = "ContractPanel"
	contract_panel.add_to_group("contract_panel")
	contract_panel.add_to_group("gameplay_input_blocker")
	contract_panel.set_meta("gameplay_input_blocked", false)
	contract_panel.z_index = 60
	contract_panel.visible = false
	contract_panel.mouse_filter = Control.MOUSE_FILTER_STOP
	contract_panel.add_theme_stylebox_override("panel", UiKit.panel())
	root.add_child(contract_panel)
	var scroll := ScrollContainer.new()
	scroll.name = "ContractScroll"
	scroll.clip_contents = true
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_AUTO
	scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	contract_list = VBoxContainer.new()
	contract_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	contract_list.add_theme_constant_override("separation", 10)
	scroll.add_child(contract_list)
	_add_modal_navigation(contract_panel, scroll, "contract")

func _build_terminal_panel() -> void:
	terminal_panel = PanelContainer.new()
	terminal_panel.name = "TerminalPanel"
	terminal_panel.add_to_group("terminal_panel")
	terminal_panel.add_to_group("gameplay_input_blocker")
	terminal_panel.set_meta("gameplay_input_blocked", false)
	terminal_panel.z_index = 60
	terminal_panel.visible = false
	terminal_panel.mouse_filter = Control.MOUSE_FILTER_STOP
	terminal_panel.add_theme_stylebox_override("panel", UiKit.panel())
	root.add_child(terminal_panel)
	var scroll := ScrollContainer.new()
	scroll.clip_contents = true
	terminal_list = VBoxContainer.new()
	terminal_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	terminal_list.add_theme_constant_override("separation", 10)
	scroll.add_child(terminal_list)
	_add_modal_navigation(terminal_panel, scroll, "terminal")

func _build_codex_panel() -> void:
	codex_panel = PanelContainer.new()
	codex_panel.name = "CodexPanel"
	codex_panel.add_to_group("codex_panel")
	codex_panel.add_to_group("gameplay_input_blocker")
	codex_panel.set_meta("gameplay_input_blocked", false)
	codex_panel.z_index = 60
	codex_panel.visible = false
	codex_panel.mouse_filter = Control.MOUSE_FILTER_STOP
	codex_panel.add_theme_stylebox_override("panel", UiKit.panel())
	root.add_child(codex_panel)
	var scroll := ScrollContainer.new()
	scroll.clip_contents = true
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	codex_list = VBoxContainer.new()
	codex_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	codex_list.add_theme_constant_override("separation", 10)
	scroll.add_child(codex_list)
	_add_modal_navigation(codex_panel, scroll, "codex")

func _add_quick_bar() -> void:
	quick_bar_panel = PanelContainer.new()
	quick_bar_panel.name = "QuickBar"
	quick_bar_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	quick_bar_panel.add_theme_stylebox_override("panel", StyleBoxEmpty.new())
	root.add_child(quick_bar_panel)
	quick_bar = HBoxContainer.new()
	quick_bar.alignment = BoxContainer.ALIGNMENT_CENTER
	quick_bar.add_theme_constant_override("separation", 6)
	quick_bar_panel.add_child(quick_bar)

func _add_minimap() -> void:
	minimap_panel = PanelContainer.new()
	minimap_panel.name = "MinimapPanel"
	minimap_panel.add_to_group("minimap_panel")
	minimap_panel.add_to_group("gameplay_input_blocker")
	minimap_panel.set_meta("gameplay_input_blocked", false)
	minimap_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	minimap_panel.add_theme_stylebox_override("panel", StyleBoxEmpty.new())
	root.add_child(minimap_panel)
	var stack: VBoxContainer = VBoxContainer.new()
	stack.add_theme_constant_override("separation", 2)
	minimap_panel.add_child(stack)
	minimap_title = Label.new()
	minimap_title.visible = false
	minimap_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	minimap_title.add_theme_font_override("font", UiKit.display_font())
	minimap_title.add_theme_font_size_override("font_size", 20)
	stack.add_child(minimap_title)
	map_view = MAP_VIEW.new()
	map_view.custom_minimum_size = Vector2(110, 100)
	map_view.size_flags_vertical = Control.SIZE_EXPAND_FILL
	stack.add_child(map_view)


func _add_tutorial() -> void:
	tutorial_panel = PanelContainer.new()
	tutorial_panel.name = "TutorialPanel"
	tutorial_panel.add_to_group("tutorial_panel")
	tutorial_panel.add_to_group("gameplay_input_blocker")
	tutorial_panel.set_meta("gameplay_input_blocked", false)
	tutorial_panel.z_index = 65
	tutorial_panel.visible = false
	tutorial_panel.mouse_filter = Control.MOUSE_FILTER_STOP
	tutorial_panel.add_theme_stylebox_override("panel", UiKit.panel())
	root.add_child(tutorial_panel)

	var panel_stack := VBoxContainer.new()
	panel_stack.add_theme_constant_override("separation", 8)
	tutorial_panel.add_child(panel_stack)

	var header_row := HBoxContainer.new()
	header_row.add_theme_constant_override("separation", 10)
	panel_stack.add_child(header_row)
	var header := Label.new()
	header.text = "說明"
	header.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	header.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	header.add_theme_font_size_override("font_size", 20)
	header.add_theme_color_override("font_color", Color(0.98, 0.84, 0.42))
	header_row.add_child(header)
	var close_btn := Button.new()
	close_btn.name = "TutorialCloseButton"
	close_btn.text = "關閉  Esc"
	close_btn.custom_minimum_size = Vector2(136, 36)
	close_btn.pressed.connect(func() -> void: _set_tutorial_visible(false))
	header_row.add_child(close_btn)

	var scroll := ScrollContainer.new()
	scroll.name = "TutorialScroll"
	scroll.clip_contents = true
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_AUTO
	scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	panel_stack.add_child(scroll)
	var vbox := VBoxContainer.new()
	vbox.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	vbox.add_theme_constant_override("separation", 10)
	scroll.add_child(vbox)

	var sec_ops := _make_section_box(vbox, "操作")
	var ops_grid := GridContainer.new()
	ops_grid.name = "TutorialControlsGrid"
	ops_grid.columns = 2
	ops_grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ops_grid.add_theme_constant_override("h_separation", 18)
	ops_grid.add_theme_constant_override("v_separation", 6)
	sec_ops.add_child(ops_grid)
	for pair in [
		["[W] [A] [S] [D]", "移動"],
		["滑鼠左鍵", "使用手上的兵器。"],
		["滑鼠右鍵", "射擊。"],
		["[Space]", "揮砍。連續打中會讓敵人失衡，失衡時的下一擊是處決。"],
		["[Shift]", "移動時按下翻滾，開頭一瞬不會受傷（氣力 6）；按住疾跑（每秒 10）。"],
		["[E]", "交談、翻找、開門。"],
		["[R]", "飲井水瓶，回復 45% 生命。被打斷不會耗掉。每擊倒 5 名敵人接滿一瓶。"],
		["[F]", "放下或背起差事要搬的東西。背著時跑不動，翻滾也更費力。"],
		["[1]–[4] / [Q]", "切換快捷欄。"],
		["[I]；[C]", "行囊與裝備；鐵匠鋪。"],
		["[J] / [K]", "井約；手記。"],
		["[G] / [M] / [T] / [H]", "六地圖誌；地圖；閘圖；說明。"],
		["[PageUp / PageDown]", "翻頁，也可用滾輪。"],
		["[F5] / [F9]", "存檔；讀檔。"],
		["[Esc]", "關閉畫面，或暫停。"],
	]:
		var k_lbl := Label.new()
		k_lbl.text = String(pair[0])
		k_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		k_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		k_lbl.add_theme_font_size_override("font_size", 14)
		k_lbl.add_theme_color_override("font_color", Color(0.98, 0.86, 0.44))
		ops_grid.add_child(k_lbl)
		var v_lbl := Label.new()
		v_lbl.text = String(pair[1])
		v_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		v_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		v_lbl.add_theme_font_size_override("font_size", 14)
		v_lbl.add_theme_color_override("font_color", Color(0.92, 0.92, 0.88))
		ops_grid.add_child(v_lbl)

	var sec_journey := _make_section_box(vbox, "眼前的事")
	tutorial_journey_label = Label.new()
	tutorial_journey_label.name = "TutorialJourneyLabel"
	tutorial_journey_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	tutorial_journey_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tutorial_journey_label.add_theme_font_size_override("font_size", 14)
	sec_journey.add_child(tutorial_journey_label)

	var sec_flow := _make_section_box(vbox, "出征")
	var flow_list := VBoxContainer.new()
	flow_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	flow_list.add_theme_constant_override("separation", 5)
	sec_flow.add_child(flow_list)
	for step_text in [
		"在村裡或公會按 [J] 接一樁差事，一次一樁。",
		"走到那條路的門，按 [E] 出發。",
		"路旁有騎士遺骸，可以承接一道殘誓，每趟最多兩道。",
		"路上得到的東西、做完的事，要活著走回村門才是你的。",
		"每樁主線要走兩趟。東西齊了，回村按 [J] 交差。"
	]:
		var step_label := Label.new()
		step_label.text = String(step_text)
		step_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		step_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		step_label.add_theme_font_size_override("font_size", 14)
		flow_list.add_child(step_label)

	var sec_status := _make_section_box(vbox, "倒下之後")
	tutorial_status_label = Label.new()
	tutorial_status_label.name = "TutorialStatusLabel"
	tutorial_status_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	tutorial_status_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tutorial_status_label.add_theme_font_size_override("font_size", 14)
	tutorial_status_label.add_theme_color_override("font_color", Color(0.90, 0.92, 0.88))
	sec_status.add_child(tutorial_status_label)

	var sec_tips := _make_section_box(vbox, "其他")
	var tips_txt := Label.new()
	tips_txt.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	tips_txt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tips_txt.add_theme_font_size_override("font_size", 14)
	tips_txt.add_theme_color_override("font_color", Color(0.82, 0.94, 0.78))
	tips_txt.text = "前四樁主線可以照任何順序走，做完才進得了白塔廢都，最後才是深閘。\n讀過的東西都記在手記 [K]。\n不疾跑、不翻滾時，氣力每秒回復 4。"
	sec_tips.add_child(tips_txt)
	_refresh_tutorial_rules()

func _refresh_tutorial_rules() -> void:
	if tutorial_journey_label != null:
		tutorial_journey_label.text = GameState.get_journey_hint()
	if tutorial_status_label == null:
		return
	if GameState.is_legacy_expedition():
		tutorial_status_label.text = "這是舊存檔的旅程：這一趟得到的東西已經入庫，倒下也不會丟。下一趟起，走回村門才算數。"
	else:
		tutorial_status_label.text = "你會在井畔醒來。這一趟得到的東西、做完的事會留在外面；庫存、裝備、等級與手記都還在。"

func _make_section_box(parent_vbox: VBoxContainer, title_text: String) -> VBoxContainer:
	var panel := PanelContainer.new()
	panel.add_theme_stylebox_override("panel", _panel_style(Color(0.05, 0.055, 0.065, 0.92), Color(0.46, 0.38, 0.24, 0.88), 1))
	parent_vbox.add_child(panel)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 6)
	panel.add_child(box)
	var lbl := Label.new()
	lbl.text = title_text
	lbl.add_theme_font_size_override("font_size", 16)
	lbl.add_theme_color_override("font_color", Color(0.98, 0.78, 0.34))
	box.add_child(lbl)
	return box

func _add_controls_hint() -> void:
	controls_hint = UiKit.label(CONTROLS_HINT, UiKit.SIZE_BODY, UI_PAPER)
	controls_hint.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(controls_hint)

func _add_dialogue_box() -> void:
	dialogue_panel = PanelContainer.new()
	dialogue_panel.name = "DialoguePanel"
	dialogue_panel.add_to_group("dialogue_panel")
	dialogue_panel.add_to_group("gameplay_input_blocker")
	dialogue_panel.set_meta("gameplay_input_blocked", false)
	dialogue_panel.set_meta("dialogue_npc_owner_id", 0)
	dialogue_panel.custom_minimum_size = Vector2(920, 248)
	dialogue_panel.z_index = 90
	dialogue_panel.visible = false
	dialogue_panel.mouse_filter = Control.MOUSE_FILTER_STOP
	dialogue_panel.add_theme_stylebox_override("panel", UiKit.panel())
	root.add_child(dialogue_panel)
	var row: HBoxContainer = HBoxContainer.new()
	row.add_theme_constant_override("separation", 18)
	dialogue_panel.add_child(row)
	var portrait_frame := PanelContainer.new()
	portrait_frame.custom_minimum_size = Vector2(0, 206)
	portrait_frame.add_theme_stylebox_override("panel", UiKit.inset())
	row.add_child(portrait_frame)
	dialogue_portrait = TextureRect.new()
	dialogue_portrait.custom_minimum_size = Vector2(192, 192)
	dialogue_portrait.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	dialogue_portrait.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	dialogue_portrait.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	portrait_frame.add_child(dialogue_portrait)
	var stack: VBoxContainer = VBoxContainer.new()
	stack.add_theme_constant_override("separation", 6)
	stack.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(stack)
	var name_row := HBoxContainer.new()
	name_row.add_theme_constant_override("separation", 10)
	stack.add_child(name_row)
	dialogue_speaker = Label.new()
	dialogue_speaker.add_theme_font_override("font", UiKit.display_font())
	dialogue_speaker.add_theme_font_size_override("font_size", 23)
	dialogue_speaker.add_theme_color_override("font_color", Color(1.0, 0.88, 0.45))
	dialogue_speaker.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.9))
	dialogue_speaker.add_theme_constant_override("shadow_offset_x", 1)
	dialogue_speaker.add_theme_constant_override("shadow_offset_y", 1)
	name_row.add_child(dialogue_speaker)
	dialogue_role = Label.new()
	dialogue_role.add_theme_font_size_override("font_size", 14)
	dialogue_role.add_theme_color_override("font_color", Color(0.46, 0.86, 0.94))
	name_row.add_child(dialogue_role)
	var sep := HSeparator.new()
	stack.add_child(sep)
	dialogue_body = Label.new()
	dialogue_body.add_theme_font_size_override("font_size", 18)
	dialogue_body.add_theme_constant_override("line_spacing", 8)
	dialogue_body.custom_minimum_size = Vector2(720, 110)
	dialogue_body.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	dialogue_body.add_theme_color_override("font_color", Color(0.94, 0.95, 0.92))
	var dialogue_scroll := ScrollContainer.new()
	dialogue_scroll.name = "DialogueScroll"
	dialogue_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	dialogue_scroll.custom_minimum_size.y = 110
	dialogue_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	stack.add_child(dialogue_scroll)
	dialogue_body.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	dialogue_scroll.add_child(dialogue_body)
	dialogue_hint = Label.new()
	dialogue_hint.text = "[E] 下一段　　[Esc] 關閉"
	dialogue_hint.add_theme_font_size_override("font_size", 12)
	dialogue_hint.add_theme_color_override("font_color", Color(0.68, 0.74, 0.72))
	stack.add_child(dialogue_hint)
	dialogue_timer = Timer.new()
	dialogue_timer.one_shot = true
	dialogue_timer.timeout.connect(_hide_dialogue)
	add_child(dialogue_timer)

func _add_pause_menu() -> void:
	pause_panel = PanelContainer.new()
	pause_panel.name = "PausePanel"
	pause_panel.add_to_group("gameplay_input_blocker")
	pause_panel.set_meta("gameplay_input_blocked", false)
	pause_panel.z_index = 100
	pause_panel.visible = false
	pause_panel.mouse_filter = Control.MOUSE_FILTER_STOP
	pause_panel.add_theme_stylebox_override("panel", UiKit.panel())
	root.add_child(pause_panel)
	var stack: VBoxContainer = VBoxContainer.new()
	stack.add_theme_constant_override("separation", 10)
	pause_panel.add_child(stack)
	var title: Label = Label.new()
	title.text = "暫停"
	title.add_theme_font_override("font", UiKit.display_font())
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.add_theme_font_size_override("font_size", 24)
	stack.add_child(title)
	var scroll := ScrollContainer.new()
	scroll.name = "PauseScroll"
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_AUTO
	scroll.follow_focus = true
	scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	stack.add_child(scroll)
	var buttons := VBoxContainer.new()
	buttons.name = "PauseButtons"
	buttons.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	buttons.size_flags_vertical = Control.SIZE_EXPAND_FILL
	buttons.add_theme_constant_override("separation", 8)
	scroll.add_child(buttons)
	pause_status_label = Label.new()
	pause_status_label.name = "PauseStatusLabel"
	pause_status_label.text = "返回標題或退出不會自動存檔。"
	pause_status_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	pause_status_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	pause_status_label.add_theme_font_size_override("font_size", 14)
	pause_status_label.add_theme_color_override("font_color", Color(0.82, 0.82, 0.76))
	buttons.add_child(pause_status_label)
	pause_resume_button = _add_pause_button(buttons, "繼續遊戲", _resume_or_retry_recovery)
	pause_save_button = _add_pause_button(buttons, "儲存進度", _save_from_pause)
	pause_load_button = _add_pause_button(buttons, "讀取存檔", _load_from_pause)
	_add_pause_button(buttons, "設定", func() -> void: settings_panel.open())
	pause_title_button = _add_pause_button(buttons, "返回標題", _return_to_title)
	pause_exit_button = _add_pause_button(buttons, "退出遊戲", _quit_from_pause)

func _add_death_recovery_panel() -> void:
	death_recovery_panel = PanelContainer.new()
	death_recovery_panel.name = "DeathRecoveryPanel"
	death_recovery_panel.add_to_group("gameplay_input_blocker")
	death_recovery_panel.set_meta("gameplay_input_blocked", false)
	death_recovery_panel.z_index = 95
	death_recovery_panel.visible = false
	death_recovery_panel.mouse_filter = Control.MOUSE_FILTER_STOP
	death_recovery_panel.add_theme_stylebox_override("panel", _panel_style(Color(0.015, 0.018, 0.018, 0.97), Color(0.82, 0.58, 0.24, 0.98), 2))
	root.add_child(death_recovery_panel)
	var stack := VBoxContainer.new()
	stack.add_theme_constant_override("separation", 12)
	death_recovery_panel.add_child(stack)
	var title := Label.new()
	title.text = "歸　井"
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.add_theme_font_size_override("font_size", 25)
	title.add_theme_color_override("font_color", UI_AMBER)
	stack.add_child(title)
	death_recovery_status = Label.new()
	death_recovery_status.name = "DeathRecoveryStatus"
	death_recovery_status.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	death_recovery_status.custom_minimum_size = Vector2(0, 72)
	death_recovery_status.add_theme_font_size_override("font_size", 15)
	death_recovery_status.add_theme_color_override("font_color", UI_PAPER)
	stack.add_child(death_recovery_status)
	death_retry_button = Button.new()
	death_retry_button.name = "DeathRetryButton"
	death_retry_button.text = "醒來"
	death_retry_button.custom_minimum_size = Vector2(0, 46)
	death_retry_button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	death_retry_button.add_theme_stylebox_override("normal", _button_style(true))
	death_retry_button.add_theme_stylebox_override("hover", _button_style(true))
	death_retry_button.pressed.connect(_retry_death_recovery)
	stack.add_child(death_retry_button)
	var hint := Label.new()
	hint.text = "[E] 醒來　　[Esc] 暫停"
	hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	hint.add_theme_font_size_override("font_size", 13)
	hint.add_theme_color_override("font_color", Color(0.72, 0.74, 0.70))
	stack.add_child(hint)

func _retry_death_recovery() -> void:
	if GameState.retry_death_recovery():
		death_recovery_status.text = "井在叫你。"
		death_retry_button.disabled = true
		return
	death_recovery_status.text = "沒能醒來。按 [Esc] 再試一次，或返回標題。"

func _update_death_recovery_panel() -> void:
	if death_recovery_panel == null:
		return
	var death_pending := GameState.current_scene_id == "wasteland" and (GameState.death_pending or GameState.hp <= 0)
	if not death_pending:
		_death_seconds = 0.0
	var show_panel := death_pending and _death_seconds >= death_panel_delay and not SceneRouter.is_transition_pending() and (pause_panel == null or not pause_panel.visible)
	var was_visible := death_recovery_panel.visible
	death_recovery_panel.visible = show_panel
	death_recovery_panel.set_meta("gameplay_input_blocked", show_panel)
	if show_panel and not was_visible:
		_schedule_viewport_layout()
		call_deferred("_focus_initial_modal_action", death_recovery_panel)
	if death_retry_button != null:
		death_retry_button.disabled = not death_pending or SceneRouter.is_transition_pending()
	if death_recovery_status != null:
		if GameState.is_legacy_expedition():
			death_recovery_status.text = "東西都已入庫。井在叫你。"
		else:
			death_recovery_status.text = "這一趟的東西留在了外面。其餘的都還在。"

func _add_notice_label() -> void:
	notice_label = Label.new()
	notice_label.name = "NoticeLabel"
	notice_label.z_index = 120
	notice_label.visible = false
	notice_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	notice_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	notice_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	notice_label.add_theme_font_size_override("font_size", UiKit.SIZE_BODY)
	notice_label.add_theme_color_override("font_color", UI_PAPER)
	var strip := UiKit.flat(Color(UiKit.INK, 0.86), 9)
	strip.content_margin_left = 18
	strip.content_margin_right = 18
	strip.border_color = UiKit.WATER
	strip.border_width_bottom = 2
	notice_label.add_theme_stylebox_override("normal", strip)
	notice_label.minimum_size_changed.connect(func() -> void: notice_label.reset_size.call_deferred())
	root.add_child(notice_label)
	notice_timer = Timer.new()
	notice_timer.one_shot = true
	notice_timer.timeout.connect(_on_notice_timeout)
	add_child(notice_timer)

func _add_pause_button(container: VBoxContainer, text: String, callback: Callable) -> Button:
	var button: Button = Button.new()
	button.text = text
	button.custom_minimum_size = Vector2(290, 42)
	button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	button.pressed.connect(callback)
	container.add_child(button)
	return button

func _resume_or_retry_recovery() -> void:
	if _pause_load_pending:
		return
	if GameState.death_pending and not GameState.retry_death_recovery():
		_set_pause_feedback("現在還不行，等一下再試，或返回標題。", false)
		return
	_set_pause_visible(false)

func _set_pause_feedback(message: String, success: bool) -> void:
	if pause_status_label == null:
		return
	pause_status_label.text = message
	pause_status_label.add_theme_color_override("font_color", Color(0.58, 0.88, 0.68) if success else Color(1.0, 0.52, 0.42))
	var scroll := pause_panel.find_child("PauseScroll", true, false) as ScrollContainer
	if scroll != null:
		scroll.call_deferred("ensure_control_visible", pause_status_label)

func _save_from_pause() -> void:
	if _pause_load_pending:
		return
	var saved := SaveManager.save_game(true)
	if saved:
		_set_pause_feedback("已存檔。身上的東西仍要走回村門才算數。", true)
	else:
		_set_pause_feedback("存檔失敗。", false)

func _load_from_pause() -> void:
	if _pause_load_pending:
		return
	_set_pause_load_state(true, "回到上次的地方……", true)
	var loaded := SaveManager.load_game(true, true)
	if not loaded:
		_set_pause_load_state(false, "讀檔失敗，目前的進度沒有動。", false)

func _set_pause_load_state(pending: bool, message: String, success: bool) -> void:
	_pause_load_pending = pending
	for button: Button in [pause_resume_button, pause_save_button, pause_load_button, pause_title_button, pause_exit_button]:
		if button != null and is_instance_valid(button):
			button.disabled = pending
	if not message.is_empty():
		_set_pause_feedback(message, success)

func _on_save_load_finished(succeeded: bool) -> void:
	if not _pause_load_pending:
		return
	if succeeded:
		_pause_load_pending = false
		return
	_set_pause_load_state(false, "讀檔失敗，目前的進度沒有動。", false)

func _return_to_title() -> void:
	if _pause_load_pending:
		return
	_set_pause_visible(false)
	SceneRouter.change_to("main", "default")

func _quit_from_pause() -> void:
	if _pause_load_pending:
		return
	get_tree().quit(0)

func _toggle_map() -> void:
	if atlas_panel != null and atlas_panel.visible:
		set_fullscreen_map(true)
		return
	if not map_open:
		map_open = true
		map_fullscreen = false
	elif not map_fullscreen:
		map_fullscreen = true
	else:
		map_open = false
		map_fullscreen = false
	_refresh_overlay_visibility()

func set_fullscreen_map(enabled: bool) -> void:
	map_open = enabled
	map_fullscreen = enabled
	_refresh_overlay_visibility()

func _set_inventory_visible(is_visible: bool) -> void:
	var was_visible := inventory_panel.visible
	if is_visible and pause_panel.visible:
		_set_pause_visible(false)
	inventory_panel.visible = is_visible
	if is_visible:
		map_fullscreen = false
		tutorial_panel.visible = false
		if workshop_panel != null:
			workshop_panel.visible = false
		if contract_panel != null:
			contract_panel.visible = false
		if terminal_panel != null:
			terminal_panel.visible = false
		if codex_panel != null:
			codex_panel.visible = false
		pause_panel.visible = false
		_hide_dialogue()
		_refresh_inventory()
	_refresh_overlay_visibility()
	if is_visible and not was_visible:
		call_deferred("_focus_initial_modal_action", inventory_panel)

func open_workshop(tab := "craft") -> void:
	workshop_active_tab = tab
	_set_workshop_visible(true)

func open_contracts() -> void:
	_set_contract_visible(true)

func _set_workshop_visible(is_visible: bool) -> void:
	if workshop_panel == null:
		return
	if is_visible and GameState.current_scene_id == "wasteland":
		GameState.notify("回村裡才能整備。")
		return
	var was_visible := workshop_panel.visible
	if is_visible and pause_panel.visible:
		_set_pause_visible(false)
	workshop_panel.visible = is_visible
	if is_visible:
		map_fullscreen = false
		inventory_panel.visible = false
		if contract_panel != null:
			contract_panel.visible = false
		if terminal_panel != null:
			terminal_panel.visible = false
		if codex_panel != null:
			codex_panel.visible = false
		tutorial_panel.visible = false
		pause_panel.visible = false
		_hide_dialogue()
		_refresh_workshop()
	_refresh_overlay_visibility()
	if is_visible and not was_visible:
		call_deferred("_focus_initial_modal_action", workshop_panel)

func _set_contract_visible(is_visible: bool) -> void:
	if contract_panel == null:
		return
	var was_visible := contract_panel.visible
	if is_visible and pause_panel.visible:
		_set_pause_visible(false)
	contract_panel.visible = is_visible
	if is_visible:
		map_fullscreen = false
		inventory_panel.visible = false
		if workshop_panel != null:
			workshop_panel.visible = false
		if terminal_panel != null:
			terminal_panel.visible = false
		if codex_panel != null:
			codex_panel.visible = false
		tutorial_panel.visible = false
		pause_panel.visible = false
		_hide_dialogue()
		_layout()
		_refresh_contracts()
	_refresh_overlay_visibility()
	if is_visible and not was_visible:
		call_deferred("_focus_initial_modal_action", contract_panel)

func _set_terminal_visible(is_visible: bool) -> void:
	if terminal_panel == null:
		return
	var was_visible := terminal_panel.visible
	if is_visible and pause_panel.visible:
		_set_pause_visible(false)
	terminal_panel.visible = is_visible
	if is_visible:
		map_fullscreen = false
		inventory_panel.visible = false
		if workshop_panel != null:
			workshop_panel.visible = false
		if contract_panel != null:
			contract_panel.visible = false
		if codex_panel != null:
			codex_panel.visible = false
		tutorial_panel.visible = false
		pause_panel.visible = false
		_hide_dialogue()
		_refresh_terminal()
	_refresh_overlay_visibility()
	if is_visible and not was_visible:
		call_deferred("_focus_initial_modal_action", terminal_panel)

func _set_codex_visible(is_visible: bool) -> void:
	if codex_panel == null:
		return
	var was_visible := codex_panel.visible
	if is_visible and pause_panel.visible:
		_set_pause_visible(false)
	codex_panel.visible = is_visible
	if is_visible:
		map_fullscreen = false
		inventory_panel.visible = false
		if workshop_panel != null:
			workshop_panel.visible = false
		if contract_panel != null:
			contract_panel.visible = false
		if terminal_panel != null:
			terminal_panel.visible = false
		tutorial_panel.visible = false
		pause_panel.visible = false
		_hide_dialogue()
		_refresh_codex()
	_refresh_overlay_visibility()
	if is_visible and not was_visible:
		call_deferred("_focus_initial_modal_action", codex_panel)

func _set_tutorial_visible(is_visible: bool) -> void:
	var was_visible := tutorial_panel.visible
	if is_visible and pause_panel.visible:
		_set_pause_visible(false)
	tutorial_panel.visible = is_visible
	if is_visible:
		_refresh_tutorial_rules()
		map_fullscreen = false
		inventory_panel.visible = false
		if workshop_panel != null:
			workshop_panel.visible = false
		if contract_panel != null:
			contract_panel.visible = false
		if terminal_panel != null:
			terminal_panel.visible = false
		if codex_panel != null:
			codex_panel.visible = false
		pause_panel.visible = false
		_hide_dialogue()
	_refresh_overlay_visibility()
	if is_visible and not was_visible:
		call_deferred("_focus_initial_modal_action", tutorial_panel)

func _set_pause_visible(is_visible: bool) -> void:
	var was_visible := pause_panel.visible
	pause_panel.visible = is_visible
	if is_visible:
		if pause_status_label != null:
			if _pause_load_pending:
				pause_status_label.text = "回到上次的地方……"
				pause_status_label.add_theme_color_override("font_color", Color(0.58, 0.88, 0.68))
			else:
				pause_status_label.text = "返回標題或退出不會自動存檔。"
				if GameState.death_pending:
					pause_status_label.text = "你倒下了。可以再試一次醒來，或返回標題。"
					if GameState.is_legacy_expedition():
						pause_status_label.text = "你倒下了。可以再試一次醒來，或返回標題。"
				pause_status_label.add_theme_color_override("font_color", Color(0.82, 0.82, 0.76))
		if pause_resume_button != null:
			pause_resume_button.text = "再試一次醒來" if GameState.death_pending else "繼續遊戲"
		for button: Button in [pause_resume_button, pause_save_button, pause_load_button, pause_title_button, pause_exit_button]:
			if button != null:
				button.disabled = _pause_load_pending
		var scroll := pause_panel.find_child("PauseScroll", true, false) as ScrollContainer
		if scroll != null:
			scroll.scroll_vertical = 0
		map_fullscreen = false
		inventory_panel.visible = false
		if workshop_panel != null:
			workshop_panel.visible = false
		if contract_panel != null:
			contract_panel.visible = false
		if terminal_panel != null:
			terminal_panel.visible = false
		if codex_panel != null:
			codex_panel.visible = false
		tutorial_panel.visible = false
		_hide_dialogue()
	get_tree().paused = is_visible
	_refresh_overlay_visibility()
	if not is_visible:
		call_deferred("_sync_campaign_choice")
	elif not was_visible:
		call_deferred("_focus_initial_modal_action", pause_panel)

func _refresh_overlay_visibility() -> void:
	if settlement_card != null and settlement_card.visible and not dialogue_panel.visible and dialogue_panel.is_node_ready() and _settlement_shown:
		settlement_card.dismiss()
		_settlement_shown = false
	elif settlement_card != null and settlement_card.visible and dialogue_panel.visible:
		_settlement_shown = true
	_update_death_recovery_panel()
	var draft_open := expedition_draft_panel != null and expedition_draft_panel.visible
	var campaign_choice_open := campaign_choice_panel != null and campaign_choice_panel.visible
	var death_recovery_open := death_recovery_panel != null and death_recovery_panel.visible
	var competing_modal := inventory_panel.visible or tutorial_panel.visible or dialogue_panel.visible or pause_panel.visible or death_recovery_open or map_fullscreen or draft_open or campaign_choice_open
	for panel: Control in [workshop_panel, contract_panel, terminal_panel, codex_panel]:
		competing_modal = competing_modal or (panel != null and panel.visible)
	if competing_modal and atlas_panel != null:
		atlas_panel.visible = false
	var atlas_open := atlas_panel != null and atlas_panel.visible
	var journal_open := codex_panel != null and codex_panel.visible
	var owned_reading_pause := _journal_paused_tree or _atlas_paused_tree or _tutorial_paused_tree or _draft_paused_tree or _campaign_choice_paused_tree
	var reading_modal_open := journal_open or atlas_open or tutorial_panel.visible or draft_open or campaign_choice_open
	if reading_modal_open and (owned_reading_pause or not get_tree().paused):
		_journal_paused_tree = journal_open
		_atlas_paused_tree = atlas_open
		_tutorial_paused_tree = tutorial_panel.visible
		_draft_paused_tree = draft_open
		_campaign_choice_paused_tree = campaign_choice_open
		get_tree().paused = true
	elif owned_reading_pause and not reading_modal_open:
		_journal_paused_tree = false
		_atlas_paused_tree = false
		_tutorial_paused_tree = false
		_draft_paused_tree = false
		_campaign_choice_paused_tree = false
		get_tree().paused = _story_paused_tree or (pause_panel != null and pause_panel.visible)
	var extra_modal := (workshop_panel != null and workshop_panel.visible) or (contract_panel != null and contract_panel.visible) or (terminal_panel != null and terminal_panel.visible) or (codex_panel != null and codex_panel.visible)
	extra_modal = extra_modal or atlas_open or draft_open or campaign_choice_open
	var modal_open: bool = inventory_panel.visible or extra_modal or tutorial_panel.visible or map_fullscreen or dialogue_panel.visible or pause_panel.visible or death_recovery_open
	_campaign_status_blocked = modal_open
	inventory_panel.set_meta("gameplay_input_blocked", inventory_panel.visible)
	if workshop_panel != null:
		workshop_panel.set_meta("gameplay_input_blocked", workshop_panel.visible)
	if contract_panel != null:
		contract_panel.set_meta("gameplay_input_blocked", contract_panel.visible)
	if terminal_panel != null:
		terminal_panel.set_meta("gameplay_input_blocked", terminal_panel.visible)
	if codex_panel != null:
		codex_panel.set_meta("gameplay_input_blocked", codex_panel.visible)
	if atlas_panel != null:
		atlas_panel.set_meta("gameplay_input_blocked", atlas_open)
	if expedition_draft_panel != null:
		expedition_draft_panel.set_meta("gameplay_input_blocked", draft_open)
	if campaign_choice_panel != null:
		campaign_choice_panel.set_meta("gameplay_input_blocked", campaign_choice_open)
	status_panel.visible = not modal_open
	quest_panel.visible = not modal_open or dialogue_panel.visible
	tutorial_panel.set_meta("gameplay_input_blocked", tutorial_panel.visible)
	dialogue_panel.set_meta("gameplay_input_blocked", dialogue_panel.visible)
	pause_panel.set_meta("gameplay_input_blocked", pause_panel.visible)
	minimap_panel.set_meta("gameplay_input_blocked", map_fullscreen)
	if nav_bar_panel != null:
		nav_bar_panel.visible = not modal_open
	quick_bar_panel.visible = not modal_open
	controls_hint.visible = not modal_open
	minimap_panel.visible = map_open and not inventory_panel.visible and not extra_modal and not tutorial_panel.visible and not dialogue_panel.visible and not pause_panel.visible and not death_recovery_open
	if map_fullscreen:
		minimap_panel.add_theme_stylebox_override("panel", UiKit.panel())
	else:
		minimap_panel.add_theme_stylebox_override("panel", StyleBoxEmpty.new())
	if minimap_title != null:
		minimap_title.visible = map_fullscreen
		minimap_title.text = "地圖　　M／Esc 關閉"
	minimap_panel.z_index = 60 if map_fullscreen else 0
	modal_scrim.visible = modal_open and not dialogue_panel.visible
	combat_overlay.visible = not modal_open
	stats_label.visible = not modal_open
	if map_view != null:
		map_view.set_full_screen(map_fullscreen)
	_update_notice_visibility()
	_refresh_campaign_status()
	_layout()

func _refresh_campaign_status() -> void:
	if campaign_status_label == null:
		return
	var providers := get_tree().get_nodes_in_group("campaign_action")
	var blocked: bool = _campaign_status_blocked or SceneRouter.is_transition_pending() or GameState.current_scene_id != "wasteland" or GameState.death_pending or GameState.hp <= 0 or not GameState.has_authored_campaign()
	var occluders: Array[Control] = [status_panel, quest_panel, minimap_panel, nav_bar_panel, quick_bar_panel, notice_label, controls_hint]
	for provider: Node in providers:
		if is_instance_valid(provider) and get_parent().is_ancestor_of(provider) and provider.has_method("set_hud_presentation"):
			provider.call("set_hud_presentation", blocked, occluders)
	if blocked:
		_set_campaign_status({})
		return
	for definition: Dictionary in GameState.campaign_outing().get("actions", []):
		var action_id := String(definition.get("id", ""))
		if GameState.campaign_action_status(action_id) not in ["ready", "active"]:
			continue
		for provider: Node in providers:
			if not is_instance_valid(provider) or not get_parent().is_ancestor_of(provider) or String(provider.get_meta("campaign_action_id", "")) != action_id or not provider.has_method("presentation_state"):
				continue
			_set_campaign_status(provider.call("presentation_state"))
			return
	_set_campaign_status({})

func _set_campaign_status(state: Dictionary) -> void:
	if campaign_status_label == null or campaign_progress_bar == null:
		return
	var show_status := not state.is_empty()
	var text := ""
	var waiting := bool(state.get("waiting", false))
	if show_status:
		text = "%s\n%s" % [String(state.get("name", "這一趟")), String(state.get("text", ""))]
		var progress := String(state.get("progress_text", ""))
		if waiting and not progress.is_empty():
			text += "\n" + progress
	var show_progress := show_status and float(state.get("maximum", 0.0)) > 0.0
	var needs_layout := campaign_status_label.visible != show_status or campaign_status_label.text != text or campaign_progress_bar.visible != show_progress
	campaign_status_label.visible = show_status
	campaign_status_label.text = text
	campaign_status_label.add_theme_color_override("font_color", UI_AMBER if waiting else Color(0.65, 0.91, 0.82))
	campaign_progress_bar.visible = show_progress
	if show_progress:
		campaign_progress_bar.max_value = float(state["maximum"])
		campaign_progress_bar.value = clampf(float(state.get("value", 0.0)), 0.0, campaign_progress_bar.max_value)
	if needs_layout:
		call_deferred("_layout")

func _refresh() -> void:
	var route: Dictionary = DataRegistry.get_wasteland_route(GameState.current_route_id)
	var route_name: String = String(route.get("name", "村莊"))
	var max_hp: int = GameState.get_max_hp()
	var max_ep: int = GameState.get_max_ep()
	hp_gauge.set_value(GameState.hp, max_hp)
	ep_gauge.set_value(GameState.ep, max_ep)
	xp_bar.max_value = GameState.xp_to_next_level()
	xp_bar.value = GameState.xp
	stats_label.text = "等級 %d　碎鐵 %d　穢核 %d" % [GameState.level, GameState.quest_item_count("scrap"), GameState.quest_item_count("mutant_core")]
	_refresh_weapon_label()
	repair_slot.visible = GameState.has_active_expedition()
	repair_label.text = ("%d" if repair_slot.get_child_count() > 1 else "R\n%d") % GameState.repair_charges()
	repair_label.add_theme_color_override("font_color", UiKit.WATER_LIGHT if GameState.repair_charges() > 0 else UiKit.DISABLED)
	if quest_header_label != null:
		quest_header_label.text = _last_world_region if not _last_world_region.is_empty() else (route_name if GameState.current_scene_id == "wasteland" else _scene_name(GameState.current_scene_id))
	if quest_label != null:
		var quest := DataRegistry.get_quest(GameState.active_quest_id)
		quest_label.text = "%s\n%s" % [String(quest.get("name", "身上沒有差事")), GameState.get_journey_hint()]
		_refresh_quest_goals()
	_update_death_recovery_panel()
	_layout()
	if codex_panel != null and codex_panel.visible and _journal_signature != str(GameState.discovered_events) + str(GameState.completed_quests) + GameState.active_quest_id:
		_refresh_codex()
	if atlas_panel != null and atlas_panel.visible:
		atlas_panel.call("refresh")


func _refresh_weapon_label() -> void:
	if weapon_label == null:
		return
	var item_id := GameState.active_attack_item_id()
	var text := GameState.item_display_name(item_id)
	if GameState.active_attack_mode() == "ranged":
		text += "　矢彈 %d" % GameState.ammo
	weapon_label.text = text
	weapon_label.add_theme_color_override("font_color", UiKit.DANGER if GameState.active_attack_mode() == "ranged" and GameState.ammo <= 0 else UI_PAPER)


# Only unfinished requirements stay on the battlefield; J keeps the full work order.
func _refresh_quest_goals() -> void:
	var lines: Array[Dictionary] = []
	if not GameState.active_quest_id.is_empty():
		for requirement: Dictionary in GameState.active_quest_requirements():
			if not bool(requirement.get("optional", false)):
				lines.append({"text": String(requirement.get("text", "")), "ready": bool(requirement.get("ready", false))})
	if GameState.has_active_expedition():
		var haul := GameState.expedition_haul_summary()
		if not haul.is_empty():
			lines.append({"text": "身上：%s" % haul, "haul": true})
	var signature := str(lines)
	if signature == _quest_goal_signature:
		return
	_quest_goal_signature = signature
	for child: Node in quest_goals.get_children():
		quest_goals.remove_child(child)
		child.queue_free()
	for line: Dictionary in lines:
		var color := UiKit.ASH
		var prefix := "○ "
		if line.has("haul"):
			color = UI_AMBER
			prefix = ""
		elif line["ready"]:
			color = UiKit.GOOD
			prefix = "✓ "
		var goal := UiKit.over_world(UiKit.wrap(UiKit.label(prefix + String(line["text"]), UiKit.SIZE_CAPTION, color)))
		goal.custom_minimum_size.x = quest_label.custom_minimum_size.x
		quest_goals.add_child(goal)


func _scene_name(scene_id: String) -> String:
	match scene_id:
		"village":
			return "井畔村"
		"guild":
			return "井約公會"
		"wasteland":
			return "六地"
		"main":
			return "主選單"
		_:
			return "未知區域"

func _refresh_hotbar() -> void:
	for child: Node in quick_bar.get_children():
		child.queue_free()
	for i: int in range(GameState.quick_slots.size()):
		var item_id: String = String(GameState.quick_slots[i])
		var is_active: bool = (i == GameState.active_quick_slot)
		var button: Button = Button.new()
		button.add_to_group("hotbar_slot")
		button.set_meta("quick_slot_index", i)
		button.custom_minimum_size = Vector2(SLOT_SIZE, SLOT_SIZE)
		var equip_data := DataRegistry.get_equipment(item_id)
		var slot_type := String(equip_data.get("slot", ""))
		button.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
		var key := UiKit.over_world(UiKit.label(str(i + 1), UiKit.SIZE_CAPTION, UI_AMBER if is_active else UiKit.ASH))
		key.position = Vector2(5, 0)
		button.add_child(key)
		if slot_type in ["weapon", "ranged"] and GameState.get_weapon_level(item_id) > 1:
			var level_tag := UiKit.over_world(UiKit.label("+%d" % (GameState.get_weapon_level(item_id) - 1), UiKit.SIZE_CAPTION, UiKit.WATER_LIGHT))
			level_tag.position = Vector2(SLOT_SIZE - 25.0, SLOT_SIZE - 21.0)
			button.add_child(level_tag)
		if not item_id.is_empty():
			button.icon = _item_icon(item_id)
			button.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
			if item_id == "ammo":
				var banked_ammo := int(GameState.inventory.get("ammo", 0))
				var available_ammo := GameState.quest_item_count("ammo")
				var outing_ammo := maxi(0, available_ammo - banked_ammo)
				if GameState.has_active_expedition():
					button.tooltip_text = "矢彈 %d（庫存 %d，身上 %d）" % [available_ammo, banked_ammo, outing_ammo]
				else:
					button.tooltip_text = "矢彈 %d" % available_ammo
			elif not DataRegistry.get_resource(item_id).is_empty():
				var resource := DataRegistry.get_resource(item_id)
				button.tooltip_text = "%s x%d" % [String(resource.get("name", GameState.item_display_name(item_id))), GameState.quest_item_count(item_id)]
			else:
				button.tooltip_text = GameState.item_display_name(item_id)
		button.expand_icon = true
		button.focus_mode = Control.FOCUS_NONE # Space is melee in the field, never a slot click.
		button.add_theme_stylebox_override("normal", UiKit.slot("active" if is_active else "normal"))
		button.add_theme_stylebox_override("hover", UiKit.slot("hover"))
		button.add_theme_stylebox_override("pressed", UiKit.slot("active"))
		button.pressed.connect(func() -> void: GameState.use_quick_slot(i))
		quick_bar.add_child(button)

func _refresh_inventory() -> void:
	if inventory_list == null or not inventory_panel.visible:
		return
	_refresh_modal_navigation(inventory_panel, "inventory")
	for child: Node in inventory_list.get_children():
		inventory_list.remove_child(child)
		child.queue_free()
	var side_by_side := _inventory_available_display_width() >= 940.0
	_inventory_stacked_layout = not side_by_side
	var available := maxf(1.0, inventory_panel.size.x - 64.0)
	var top: BoxContainer = HBoxContainer.new() if side_by_side else VBoxContainer.new()
	top.name = "InventoryEquipmentRow"
	top.add_theme_constant_override("separation", 18)
	inventory_list.add_child(top)
	var profile := _build_profile_card()
	profile.name = "InventoryProfileCard"
	top.add_child(profile)
	var equipment := VBoxContainer.new()
	equipment.name = "InventoryEquipmentList"
	equipment.add_theme_constant_override("separation", 8)
	var equipment_width := 306.0 if side_by_side else available
	equipment.custom_minimum_size = Vector2(equipment_width, 0)
	top.add_child(equipment)
	for entry: Array in [["weapon", "近戰武器"], ["ranged", "遠程武器"], ["armor", "護甲"], ["tool", "工具"]]:
		_add_equipment_card(equipment, String(entry[0]), String(entry[1]), equipment_width)
	var bag_width := available - 236.0 - 306.0 - 36.0 if side_by_side else available
	top.add_child(_build_bag(bag_width))
	_build_inventory_notes()


func _build_inventory_notes() -> void:
	var haul_text := "東西都在庫裡。"
	if GameState.is_legacy_expedition():
		haul_text = "這一趟撿到的都已入庫。"
	elif GameState.has_active_expedition():
		haul_text = "身上，還沒帶回去：%s" % GameState.expedition_haul_summary()
	inventory_list.add_child(UiKit.wrap(UiKit.label(haul_text, UiKit.SIZE_BODY, UI_AMBER)))
	if GameState.has_active_expedition():
		inventory_list.add_child(UiKit.wrap(UiKit.label(GameState.expedition_build_summary(), UiKit.SIZE_BODY, UiKit.WATER_LIGHT)))
	var rules := "路上得到的東西，走回村門才入庫，倒下就留在外面。撿到的矢彈可以馬上用。路上找到的裝備，帶回村才能穿。"
	if GameState.is_legacy_expedition():
		rules = "這一趟撿到的都已入庫。下一趟起，走回村門才算數。"
	if GameState.current_scene_id == "wasteland":
		rules += "強化與打造要回村裡。"
	_add_journal_record(inventory_list, "InventoryRules", "關於行囊", rules, "Inventory")


func _build_bag(width: float) -> VBoxContainer:
	var bag := VBoxContainer.new()
	bag.name = "InventoryBag"
	bag.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	bag.add_theme_constant_override("separation", 8)
	bag.add_child(UiKit.label("庫存", UiKit.SIZE_LEAD, UI_PAPER, true))
	var gear: Array[String] = []
	var materials: Array[String] = []
	for raw_id: Variant in GameState.inventory.keys():
		var item_id := String(raw_id)
		if int(GameState.inventory[raw_id]) <= 0:
			continue
		if DataRegistry.get_equipment(item_id).is_empty():
			materials.append(item_id)
		else:
			gear.append(item_id)
	if not gear.has(_selected_bag_item) and not materials.has(_selected_bag_item):
		_selected_bag_item = gear[0] if not gear.is_empty() else (materials[0] if not materials.is_empty() else "")
	var columns := maxi(4, int((width + 6.0) / (SLOT_SIZE + 6.0)))
	for group: Array[String] in [gear, materials]:
		if group.is_empty():
			continue
		var grid := GridContainer.new()
		grid.columns = columns
		grid.add_theme_constant_override("h_separation", 6)
		grid.add_theme_constant_override("v_separation", 6)
		bag.add_child(grid)
		for item_id: String in group:
			_add_bag_button(grid, item_id, int(GameState.inventory[item_id]), SLOT_SIZE)
	if not _selected_bag_item.is_empty():
		bag.add_child(_build_item_detail(_selected_bag_item))
	return bag


func _build_item_detail(item_id: String) -> PanelContainer:
	var card := PanelContainer.new()
	card.name = "InventoryItemDetail"
	card.add_theme_stylebox_override("panel", UiKit.inset())
	var content := VBoxContainer.new()
	content.add_theme_constant_override("separation", 5)
	card.add_child(content)
	var equipment := DataRegistry.get_equipment(item_id)
	content.add_child(UiKit.wrap(UiKit.label(GameState.item_display_name(item_id), 19, UI_PAPER, true)))
	if equipment.is_empty():
		var resource := DataRegistry.get_resource(item_id)
		content.add_child(UiKit.wrap(UiKit.label(String(resource.get("description", "打造用的材料，有些差事也要。")), UiKit.SIZE_BODY, UiKit.ASH)))
		return card
	var slot := String(equipment.get("slot", ""))
	var worn_id := String(GameState.equipment.get(slot, ""))
	var is_worn := worn_id == item_id
	var worn := DataRegistry.get_equipment(worn_id)
	var kind := "%s｜%s" % [{"weapon": "近戰武器", "ranged": "遠程武器", "armor": "護甲", "tool": "工具"}.get(slot, "裝備"), _source_short_text(equipment)]
	content.add_child(UiKit.label(kind, UiKit.SIZE_CAPTION, UiKit.ASH))
	for stat: Array in [["attack", "攻擊"], ["defense", "防禦"], ["speed", "速度"]]:
		var value := int(equipment.get("stats", {}).get(stat[0], 0))
		var change := value - int(worn.get("stats", {}).get(stat[0], 0))
		content.add_child(_stat_line(String(stat[1]), "%+d" % value, 0 if is_worn else change))
	if float(equipment.get("cooldown", 0.0)) > 0.0:
		var pace := 1.0 / float(equipment["cooldown"])
		var worn_pace := 1.0 / float(worn["cooldown"]) if float(worn.get("cooldown", 0.0)) > 0.0 else pace
		content.add_child(_stat_line("每秒出手", "%.1f 次" % pace, 0 if is_worn else signi(roundi((pace - worn_pace) * 10.0)), "%+.1f" % (pace - worn_pace)))
	var action := Button.new()
	action.name = "InventoryEquipButton"
	action.text = "裝備中" if is_worn else "換上"
	action.disabled = is_worn or not GameState.can_equip(item_id)
	action.custom_minimum_size = Vector2(0, 38)
	UiKit.style_button(action, "primary")
	action.pressed.connect(_equip_from_inventory.bind(item_id))
	content.add_child(action)
	return card


func _stat_line(title: String, value: String, change: int, change_text := "") -> HBoxContainer:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 8)
	var name_label := UiKit.label(title, UiKit.SIZE_BODY, UiKit.ASH)
	name_label.custom_minimum_size.x = 72
	row.add_child(name_label)
	row.add_child(UiKit.label(value, UiKit.SIZE_BODY, UI_PAPER))
	if change != 0:
		var delta_text := change_text if not change_text.is_empty() else "%+d" % change
		row.add_child(UiKit.label("%s %s" % ["▲" if change > 0 else "▽", delta_text], UiKit.SIZE_BODY, UiKit.GOOD if change > 0 else UiKit.DANGER))
	return row

func _refresh_workshop_after_layout() -> void:
	if workshop_panel == null or not workshop_panel.visible:
		return
	if is_equal_approx(workshop_panel.custom_minimum_size.x, _workshop_layout_source_width) or _workshop_resize_refresh_queued:
		return
	_workshop_resize_refresh_queued = true
	call_deferred("_reflow_workshop_after_layout")

func _reflow_workshop_after_layout() -> void:
	_workshop_resize_refresh_queued = false
	if workshop_panel == null or not workshop_panel.visible:
		return
	_refresh_workshop()
	call_deferred("_layout")

func _update_workshop_card_layout() -> void:
	var content_width := maxf(1.0, workshop_panel.custom_minimum_size.x)
	content_width -= workshop_panel.get_theme_stylebox("panel").get_minimum_size().x
	var scroll := workshop_list.get_parent() as ScrollContainer
	if scroll != null:
		content_width -= maxf(12.0, scroll.get_v_scroll_bar().get_combined_minimum_size().x)
	content_width = maxf(1.0, content_width)
	_workshop_layout_source_width = workshop_panel.custom_minimum_size.x
	_workshop_card_columns = 2 if content_width >= WORKSHOP_MIN_CARD_WIDTH * 2.0 + WORKSHOP_CARD_GAP else 1
	_workshop_card_width = floorf((content_width - WORKSHOP_CARD_GAP * float(_workshop_card_columns - 1)) / float(_workshop_card_columns))

func _make_workshop_grid(h_separation: int = 12, v_separation: int = 10) -> GridContainer:
	var grid := GridContainer.new()
	grid.columns = _workshop_card_columns
	grid.add_theme_constant_override("h_separation", h_separation)
	grid.add_theme_constant_override("v_separation", v_separation)
	grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return grid

func _size_workshop_card(card: PanelContainer, height: float) -> void:
	card.custom_minimum_size = Vector2(_workshop_card_width, height)
	card.size_flags_horizontal = Control.SIZE_EXPAND_FILL

func _wrap_workshop_label(label: Label) -> void:
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	label.size_flags_horizontal = Control.SIZE_EXPAND_FILL

func _refresh_workshop() -> void:
	if workshop_list == null or workshop_panel == null or not workshop_panel.visible:
		return
	_refresh_modal_navigation(workshop_panel, "workshop")
	if _workshop_scroll_tab != workshop_active_tab:
		var scroll := workshop_list.get_parent() as ScrollContainer
		if scroll != null:
			scroll.scroll_vertical = 0
		_workshop_scroll_tab = workshop_active_tab
	_update_workshop_card_layout()
	for child: Node in workshop_list.get_children():
		workshop_list.remove_child(child)
		child.queue_free()
	_build_workshop_content_inner()


func _on_workshop_forge() -> void:
	INVENTORY_SYSTEM.forge_ammo_pack()
	_refresh_workshop()


func _on_workshop_shop() -> void:
	INVENTORY_SYSTEM.shop_buy_ammo()
	_refresh_workshop()


func _on_workshop_craft() -> void:
	if INVENTORY_SYSTEM.craft_basic_upgrade():
		for item_id in ["breaker_hammer", "melee_axe", "melee_sword", "crystal_guard", "light_reinforced_armor", "patched_armor", "spark_cutter"]:
			if GameState.can_equip(item_id):
				GameState.equip_item(item_id)
				break
	_refresh_workshop()


func _on_workshop_mod() -> void:
	if INVENTORY_SYSTEM.craft_mod_upgrade():
		for item_id in ["ranged_explosive", "ranged_crossbow", "ranged_revolver", "ranged_shotgun", "ranged_smg", "ranged_pistol", "coil_launcher"]:
			if GameState.can_equip(item_id):
				GameState.equip_item(item_id)
				break
	_refresh_workshop()


func _on_workshop_recycle() -> void:
	INVENTORY_SYSTEM.recycle_core()
	_refresh_workshop()


func _on_workshop_save() -> void:
	if not GameState.can_deliver_quest_here():
		GameState.notify("走回村門再歇。")
		return
	GameState.heal_full()
	SaveManager.save_game(true)
	_refresh_workshop()


func _build_workshop_content_inner() -> void:
	var resources := HFlowContainer.new()
	resources.add_theme_constant_override("h_separation", 20)
	for item_id: String in ["scrap", "mutant_core", "bio_crystal", "ammo"]:
		resources.add_child(_resource_chip(item_id, str(int(GameState.inventory.get(item_id, 0)))))
	resources.add_child(UiKit.label("升級點 %d" % GameState.upgrade_points, UiKit.SIZE_BODY, UI_AMBER if GameState.upgrade_points > 0 else UiKit.ASH))
	workshop_list.add_child(resources)
	var subtab_row := HBoxContainer.new()
	subtab_row.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	subtab_row.add_theme_constant_override("separation", 0)
	workshop_list.add_child(subtab_row)
	for tab_info: Array in [["craft", "打造"], ["mod", "磨礪"], ["forge", "補給"], ["perks", "誓印"], ["recycle", "熔解"]]:
		var tab_id := String(tab_info[0])
		var is_active := tab_id == workshop_active_tab
		var btn := Button.new()
		btn.text = String(tab_info[1])
		btn.custom_minimum_size = Vector2(90, 36)
		btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		btn.add_theme_color_override("font_color", UI_PAPER if is_active else UiKit.ASH)
		btn.add_theme_stylebox_override("normal", UiKit.tab(is_active))
		btn.add_theme_stylebox_override("hover", UiKit.tab(is_active, true))
		btn.add_theme_stylebox_override("pressed", UiKit.tab(true))
		btn.pressed.connect(func() -> void:
			workshop_active_tab = tab_id
			_refresh_workshop()
		)
		subtab_row.add_child(btn)
	match workshop_active_tab:
		"recycle":
			_build_workshop_tab_recycle()
		"mod":
			_build_workshop_tab_mod()
		"forge":
			_build_workshop_tab_forge()
		"perks":
			_build_workshop_tab_perks()
		_:
			_build_workshop_tab_craft()


func _resource_chip(item_id: String, text: String, color := UI_PAPER) -> HBoxContainer:
	var chip := HBoxContainer.new()
	chip.add_theme_constant_override("separation", 5)
	chip.tooltip_text = GameState.item_display_name(item_id)
	chip.add_child(_fit_texture_rect(_item_icon(item_id), Vector2(24, 24)))
	chip.add_child(UiKit.label("%s %s" % [GameState.item_display_name(item_id), text], UiKit.SIZE_CAPTION, color))
	return chip


## One bench card: icon, name, a line of facts, its cost and exactly one action.
func _bench_card(grid: GridContainer, item_id: String, title: String, tag: String, facts: String, cost: Dictionary, action_text: String, enabled: bool, action: Callable) -> void:
	var card := PanelContainer.new()
	_size_workshop_card(card, 104)
	card.add_theme_stylebox_override("panel", UiKit.inset())
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 14)
	card.add_child(row)
	if not item_id.is_empty():
		row.add_child(_fit_texture_rect(_item_icon(item_id), Vector2(72, 72)))
	var text := VBoxContainer.new()
	text.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	text.alignment = BoxContainer.ALIGNMENT_CENTER
	text.add_theme_constant_override("separation", 3)
	row.add_child(text)
	var heading := HBoxContainer.new()
	heading.add_theme_constant_override("separation", 10)
	text.add_child(heading)
	heading.add_child(UiKit.wrap(UiKit.label(title, UiKit.SIZE_LEAD, UI_PAPER, true)))
	if not tag.is_empty():
		var tag_label := UiKit.label(tag, UiKit.SIZE_CAPTION, UiKit.WATER_LIGHT)
		tag_label.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		heading.add_child(tag_label)
	if not facts.is_empty():
		text.add_child(UiKit.wrap(UiKit.label(facts, UiKit.SIZE_CAPTION, UiKit.ASH)))
	if not cost.is_empty():
		var costs := HFlowContainer.new()
		costs.add_theme_constant_override("h_separation", 12)
		text.add_child(costs)
		for cost_id: Variant in cost:
			var have := int(GameState.inventory.get(String(cost_id), 0))
			var need := int(cost[cost_id])
			costs.add_child(_resource_chip(String(cost_id), "%d／%d" % [have, need], UiKit.GOOD if have >= need else UiKit.DANGER))
	var button := Button.new()
	button.text = action_text
	button.disabled = not enabled
	button.custom_minimum_size = Vector2(88, 40)
	button.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	UiKit.style_button(button, "primary")
	button.pressed.connect(action)
	row.add_child(button)
	grid.add_child(card)

func _build_workshop_tab_recycle() -> void:
	var desc := Label.new()
	desc.text = "多出來的裝備和穢核可以熔回材料。穿在身上的那件不會動。"
	_wrap_workshop_label(desc)
	desc.add_theme_font_size_override("font_size", 14)
	desc.add_theme_color_override("font_color", Color(0.72, 0.88, 0.78))
	workshop_list.add_child(desc)

	var batch_row := HBoxContainer.new()
	batch_row.add_theme_constant_override("separation", 10)
	workshop_list.add_child(batch_row)

	var btn_batch := Button.new()
	btn_batch.text = "熔掉所有重複的裝備"
	btn_batch.custom_minimum_size = Vector2(230, 36)
	btn_batch.add_theme_stylebox_override("normal", _button_style(true))
	btn_batch.add_theme_stylebox_override("hover", _button_style(true))
	btn_batch.pressed.connect(func() -> void:
		GameState.batch_recycle_duplicates()
		_refresh_workshop()
	)
	batch_row.add_child(btn_batch)

	var hint := Label.new()
	hint.text = "每種至少留一件。"
	_wrap_workshop_label(hint)
	hint.add_theme_font_size_override("font_size", 12)
	hint.add_theme_color_override("font_color", Color(0.65, 0.72, 0.68))
	batch_row.add_child(hint)

	var grid := _make_workshop_grid()
	workshop_list.add_child(grid)

	var has_any := false
	for item_id in GameState.inventory.keys():
		var count: int = int(GameState.inventory[item_id])
		if count <= 0:
			continue
		var yields: Dictionary = GameState.get_disassemble_yield(String(item_id))
		if yields.is_empty():
			continue
		has_any = true

		var is_equipped := false
		for slot_item in GameState.equipment.values():
			if String(slot_item) == String(item_id):
				is_equipped = true
				break

		var card := PanelContainer.new()
		_size_workshop_card(card, 88)
		card.add_theme_stylebox_override("panel", _panel_style(Color(0.055, 0.065, 0.078, 0.94), Color(0.38, 0.62, 0.48, 0.90), 1))

		var hb := HBoxContainer.new()
		hb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		hb.add_theme_constant_override("separation", 12)
		card.add_child(hb)

		var icon := _fit_texture_rect(_item_icon(String(item_id)), Vector2(64, 64))
		hb.add_child(icon)

		var vb := VBoxContainer.new()
		vb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		vb.add_theme_constant_override("separation", 3)
		hb.add_child(vb)

		var title_row := HBoxContainer.new()
		title_row.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		title_row.add_theme_constant_override("separation", 8)
		vb.add_child(title_row)

		var name_lbl := Label.new()
		name_lbl.text = "%s x%d" % [GameState.item_display_name(String(item_id)), count]
		_wrap_workshop_label(name_lbl)
		name_lbl.add_theme_font_size_override("font_size", 16)
		name_lbl.add_theme_color_override("font_color", Color(0.96, 0.88, 0.52))
		title_row.add_child(name_lbl)

		if is_equipped:
			var eq_tag := Label.new()
			eq_tag.text = "裝備中"
			eq_tag.add_theme_font_size_override("font_size", 12)
			eq_tag.add_theme_color_override("font_color", Color(0.42, 0.88, 0.98))
			title_row.add_child(eq_tag)

		var yield_parts: Array[String] = []
		for yk in yields.keys():
			yield_parts.append("%s +%d" % [GameState.item_display_name(String(yk)), int(yields[yk])])
		var yield_lbl := Label.new()
		yield_lbl.text = "可得：%s" % "　".join(yield_parts)
		_wrap_workshop_label(yield_lbl)
		yield_lbl.add_theme_font_size_override("font_size", 13)
		yield_lbl.add_theme_color_override("font_color", Color(0.72, 0.92, 0.82))
		vb.add_child(yield_lbl)

		var btn_dis := Button.new()
		var can_dis := not (is_equipped and count <= 1)
		btn_dis.text = "熔掉一件" if can_dis else "裝備中"
		btn_dis.disabled = not can_dis
		btn_dis.custom_minimum_size = Vector2(110, 36)
		btn_dis.add_theme_stylebox_override("normal", _button_style(can_dis))
		btn_dis.add_theme_stylebox_override("hover", _button_style(true))
		var current_item_id: String = String(item_id)
		btn_dis.pressed.connect(func() -> void:
			GameState.disassemble_item(current_item_id, 1)
			_refresh_workshop()
		)
		hb.add_child(btn_dis)

		grid.add_child(card)

	if not has_any:
		var empty_lbl := Label.new()
		empty_lbl.text = "沒有東西可以熔。"
		_wrap_workshop_label(empty_lbl)
		empty_lbl.add_theme_font_size_override("font_size", 15)
		empty_lbl.add_theme_color_override("font_color", Color(0.65, 0.70, 0.75))
		workshop_list.add_child(empty_lbl)

func _build_workshop_tab_craft() -> void:
	var ready: Array[Dictionary] = []
	var missing: Array[Dictionary] = []
	for recipe: Dictionary in DataRegistry.recipes:
		var result: Dictionary = recipe.get("result", {})
		if String(recipe.get("station", "")) == "shop" or String(recipe.get("id", "")) in ["ammo_pack", "recycle_core"] or result.is_empty():
			continue
		var affordable := true
		for cost_id: Variant in recipe.get("cost", {}):
			affordable = affordable and int(GameState.inventory.get(String(cost_id), 0)) >= int(recipe["cost"][cost_id])
		(ready if affordable else missing).append(recipe)
	# What can be built right now comes first.
	for group: Array in [["材料齊全", ready, true], ["還缺材料", missing, false]]:
		if (group[1] as Array).is_empty():
			continue
		workshop_list.add_child(UiKit.label(String(group[0]), UiKit.SIZE_LEAD, UI_PAPER, true))
		var grid := _make_workshop_grid()
		workshop_list.add_child(grid)
		for recipe: Dictionary in group[1]:
			var item_id := String((recipe["result"] as Dictionary).keys()[0])
			var equipment := DataRegistry.get_equipment(item_id)
			var owned := int(GameState.inventory.get(item_id, 0))
			var facts := _equipment_stats_text(equipment) if not equipment.is_empty() else String(DataRegistry.get_resource(item_id).get("description", "打造用的材料，有些差事也要。"))
			_bench_card(grid, item_id, String(recipe.get("name", GameState.item_display_name(item_id))), "已有 %d" % owned if owned > 0 else "", facts, recipe.get("cost", {}), "打造" if group[2] else "缺材料", group[2], _craft_from_bench.bind(String(recipe.get("id", "")), item_id))


func _craft_from_bench(recipe_id: String, item_id: String) -> void:
	if INVENTORY_SYSTEM.craft_recipe(recipe_id) and GameState.can_equip(item_id):
		GameState.equip_item(item_id)
	_refresh_workshop()

func _build_workshop_tab_mod() -> void:
	var grid := _make_workshop_grid()
	workshop_list.add_child(grid)
	for raw_id: Variant in GameState.inventory.keys():
		var item_id := String(raw_id)
		var equipment := DataRegistry.get_equipment(item_id)
		if int(GameState.inventory[raw_id]) <= 0 or String(equipment.get("slot", "")) not in ["weapon", "ranged"]:
			continue
		var level := GameState.get_weapon_level(item_id)
		var maxed := level >= 5
		var cost := GameState.get_weapon_upgrade_cost(item_id)
		var quicker := int((1.0 - GameState.get_weapon_cooldown_multiplier(item_id)) * 100.0)
		var facts := "目前：攻擊 +%d、出手快 %d%%" % [(level - 1) * 3, quicker]
		if not maxed:
			facts += "\n強化後：攻擊 +%d" % (level * 3)
		_bench_card(grid, item_id, GameState.item_display_name(item_id), "強化 %d／4" % (level - 1), facts, {} if maxed else {"scrap": cost}, "已滿" if maxed else "強化", not maxed and GameState.scrap >= cost, func() -> void:
			GameState.upgrade_weapon_level(item_id)
			_refresh_workshop()
		)

func _build_workshop_tab_forge() -> void:
	var grid := _make_workshop_grid()
	workshop_list.add_child(grid)
	var scrap := int(GameState.inventory.get("scrap", 0))
	_bench_card(grid, "ammo", "爐邊打矢彈", "+12", "老陳的爐子還熱著。", {"scrap": 8}, "打造", scrap >= 8, _on_workshop_forge)
	_bench_card(grid, "ammo", "跟阿洛換矢彈", "+8", "便宜一點，一次 8 發。", {"scrap": 4}, "交換", scrap >= 4, _on_workshop_shop)
	_bench_card(grid, "mutant_core", "熔穢核", "", "得到碎鐵 14 與穢晶 1。", {"mutant_core": 1}, "熔掉", int(GameState.inventory.get("mutant_core", 0)) >= 1, _on_workshop_recycle)
	_bench_card(grid, "", "在井畔歇一歇", "", "生命與氣力回滿，裝滿井水瓶，並存檔。", {}, "歇息", GameState.can_deliver_quest_here(), _on_workshop_save)

func _build_workshop_tab_perks() -> void:
	workshop_list.add_child(UiKit.wrap(UiKit.label("等級提升時得到升級點。誓印永遠都在；路上承接的殘誓，會在那一趟再往上疊。", UiKit.SIZE_BODY, UiKit.ASH)))
	var grid := _make_workshop_grid()
	workshop_list.add_child(grid)
	for raw_id: Variant in GameState.PERKS_CATALOG.keys():
		var perk_id := String(raw_id)
		var perk: Dictionary = GameState.PERKS_CATALOG[raw_id]
		var level := GameState.get_perk_level(perk_id)
		var limit := int(perk.get("max_level", 3))
		var maxed := level >= limit
		var title := String(perk.get("name", perk_id)).split(" ")[0]
		_bench_card(grid, "", title, "%d／%d" % [level, limit], String(perk.get("desc", "")), {}, "已滿" if maxed else ("立誓" if level == 0 else "升級"), not maxed and GameState.upgrade_points > 0, func() -> void:
			GameState.unlock_perk(perk_id)
			_refresh_workshop()
		)

func _refresh_contracts() -> void:
	if contract_list == null or contract_panel == null or not contract_panel.visible:
		return
	_refresh_modal_navigation(contract_panel, "contract")
	for child: Node in contract_list.get_children():
		contract_list.remove_child(child)
		child.queue_free()
	var active_quest := DataRegistry.get_quest(GameState.active_quest_id)
	_add_current_contract_card(contract_list, active_quest)

	var available_quests: Array[String] = []
	var waiting_quests: Array[String] = []
	var completed_quests: Array[String] = []
	var locked_quests: Array[String] = []
	for raw_quest_id in DataRegistry.quest_ids():
		var quest_id := String(raw_quest_id)
		if quest_id == GameState.active_quest_id:
			continue
		if GameState.completed_quests.has(quest_id):
			completed_quests.append(quest_id)
		elif GameState.is_quest_available(quest_id):
			available_quests.append(quest_id)
		elif not GameState.active_quest_id.is_empty() and GameState.quest_prerequisites_met(quest_id):
			waiting_quests.append(quest_id)
		else:
			locked_quests.append(quest_id)
	var expand_available := GameState.active_quest_id.is_empty() and GameState.can_deliver_quest_here()
	_add_contract_catalog_group(contract_list, "Available", "可以接下", available_quests, expand_available)
	_add_contract_catalog_group(contract_list, "Waiting", "交了手上的才能接", waiting_quests)
	_add_contract_catalog_group(contract_list, "Completed", "已經交差", completed_quests)
	_add_contract_catalog_group(contract_list, "Locked", "還不到時候", locked_quests)

	if not active_quest.is_empty():
		var story_details := String(active_quest.get("story_step", "")).strip_edges()
		var description := String(active_quest.get("description", "")).strip_edges()
		if not description.is_empty():
			if not story_details.is_empty():
				story_details += "\n\n"
			story_details += description
		if not story_details.is_empty():
			_add_journal_record(contract_list, "ActiveQuestBriefing", "前因", story_details, "Contract")
		_add_campaign_field_notes(contract_list, GameState.active_quest_id)
	var outing_details := _campaign_outing_details_text()
	if not outing_details.is_empty():
		_add_journal_record(contract_list, "ActiveCampaignOuting", "這一趟要做的事", outing_details, "Contract")
	if not GameState.get_story_summary().is_empty():
		_add_journal_record(contract_list, "MainStorySummary", "主線", GameState.get_story_summary(), "Contract")
	_add_journal_record(contract_list, "DeliveryRules", "井約的規矩", _contract_rules_text(), "Contract")

## The active contract is a guild work order on paper: what to do now, what is still
## missing, what it pays, and a seal once every requirement is met.
func _add_current_contract_card(container: VBoxContainer, active_quest: Dictionary) -> void:
	var active := not active_quest.is_empty()
	var ready := active and GameState.is_active_quest_ready()
	var at_guild := GameState.can_deliver_quest_here()
	var card := PanelContainer.new()
	card.name = "CurrentContractCard"
	card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	card.add_theme_stylebox_override("panel", UiKit.paper())
	container.add_child(card)
	var content := VBoxContainer.new()
	content.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	content.add_theme_constant_override("separation", 8)
	card.add_child(content)
	var header := HBoxContainer.new()
	header.add_theme_constant_override("separation", 16)
	content.add_child(header)
	var titles := VBoxContainer.new()
	titles.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	titles.add_theme_constant_override("separation", 0)
	header.add_child(titles)
	var place := "井約公會"
	if active:
		var route_id := String(active_quest.get("route", ""))
		place = "%s　建議等級 %d" % [String(DataRegistry.get_wasteland_route(route_id).get("name", route_id)), int(active_quest.get("recommended_level", 1))]
	titles.add_child(_make_contract_label(place, 14, UiKit.PAPER_FADED))
	var title := _make_contract_label(String(active_quest.get("name", "手上沒有差事")), 26, UiKit.PAPER_INK)
	title.name = "CurrentContractTitle"
	title.add_theme_font_override("font", UiKit.display_font())
	titles.add_child(title)
	header.add_child(_contract_seal("可交差" if ready else ("進行中" if active else "空白"), UiKit.SEAL if ready else UiKit.PAPER_FADED))

	var hint := GameState.get_journey_hint()
	if at_guild and ready:
		hint = "東西齊了。"
	var next_step := _make_contract_label("%s" % hint, 17, UiKit.PAPER_INK)
	next_step.name = "ContractNextStep"
	content.add_child(next_step)
	content.add_child(HSeparator.new())

	var columns: BoxContainer = HBoxContainer.new() if contract_panel.size.x * _window_scale_x() >= 860.0 else VBoxContainer.new()
	columns.add_theme_constant_override("separation", 28)
	content.add_child(columns)
	var left := VBoxContainer.new()
	left.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	left.size_flags_stretch_ratio = 1.5
	left.add_theme_constant_override("separation", 4)
	columns.add_child(left)
	var done := 0
	var needed: Array[String] = []
	var extras: Array[String] = []
	if active:
		for requirement: Dictionary in GameState.active_quest_requirements():
			var line := String(requirement.get("text", ""))
			if bool(requirement.get("optional", false)):
				extras.append("·　" + line)
			else:
				done += 1 if bool(requirement.get("ready", false)) else 0
				needed.append("%s　%s" % ["✓" if bool(requirement.get("ready", false)) else "□", line])
		var progress := _make_contract_label("要做的事　%d／%d" % [done, needed.size()], 16, UiKit.PAPER_INK)
		progress.name = "ContractProgress"
		progress.add_theme_font_override("font", UiKit.display_font())
		left.add_child(progress)
	var requirement_text := "從下面挑一樁。去哪裡、做什麼、給什麼，都寫在上面。"
	if active:
		requirement_text = "\n".join(needed) if not needed.is_empty() else "沒有要做的事。"
	var requirements := _make_contract_label(requirement_text, 15, UiKit.PAPER_INK)
	requirements.name = "ContractRequirements"
	requirements.add_theme_constant_override("line_spacing", 7)
	left.add_child(requirements)
	if not extras.is_empty():
		var optional := _make_contract_label("可以順便找找\n%s" % "\n".join(extras), 14, UiKit.PAPER_FADED)
		optional.name = "ContractOptionalObjectives"
		left.add_child(optional)

	var right := VBoxContainer.new()
	right.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	right.add_theme_constant_override("separation", 6)
	columns.add_child(right)
	if active:
		var pay_title := _make_contract_label("酬勞", 16, UiKit.PAPER_INK)
		pay_title.add_theme_font_override("font", UiKit.display_font())
		right.add_child(pay_title)
		right.add_child(_make_contract_label(GameState.quest_reward_summary(GameState.active_quest_id), 15, UiKit.PAPER_INK))
	var note := ""
	if active and GameState.has_active_expedition():
		note = "走回村門才算數。"
	elif active and not ready:
		note = "齊了就回村交差，材料會從庫存拿走。"
	if not note.is_empty():
		right.add_child(_make_contract_label(note, 14, UiKit.PAPER_FADED))
	var claim_button := Button.new()
	claim_button.name = "ContractClaim"
	claim_button.text = "簽名交差"
	if not active:
		claim_button.text = "先接一樁差事"
	elif not at_guild:
		claim_button.text = "回村交差"
	elif not ready:
		claim_button.text = "還差 %d 樣" % (needed.size() - done)
	claim_button.disabled = not at_guild or not ready
	claim_button.custom_minimum_size = Vector2(230, 42)
	_set_contract_font_size(claim_button, 16)
	UiKit.style_button(claim_button, "primary")
	claim_button.focus_entered.connect(func() -> void: _ensure_scroll_control_visible(claim_button))
	claim_button.pressed.connect(func() -> void:
		if GameState.complete_active_quest():
			_set_contract_visible(false)
		else:
			_refresh_contracts()
	)
	right.add_child(claim_button)


func _contract_seal(text: String, color: Color) -> PanelContainer:
	var seal := PanelContainer.new()
	seal.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var frame := StyleBoxFlat.new()
	frame.draw_center = false
	frame.border_color = color
	frame.set_border_width_all(3)
	frame.set_content_margin_all(8)
	frame.content_margin_left = 14
	frame.content_margin_right = 14
	seal.add_theme_stylebox_override("panel", frame)
	seal.add_child(UiKit.label(text, 20, color, true))
	seal.rotation = -0.06
	return seal

func _contract_rules_text() -> String:
	var expedition_rules := "路上得到的東西，走回村門才入庫。"
	if GameState.is_legacy_expedition():
		expedition_rules = "這一趟撿到的都已入庫；下一趟起，走回村門才算數。"
	return "一次接一樁，在村裡或公會接、也在那裡交。接下之後擊倒的才算，而且要在那條路上。交出去的材料從庫存拿走。\n%s" % expedition_rules


func _make_contract_label(text: String, font_size: int, font_color: Color) -> Label:
	var label := Label.new()
	label.text = text
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_set_contract_font_size(label, font_size)
	label.add_theme_color_override("font_color", font_color)
	return label


func _add_contract_catalog_group(container: VBoxContainer, group_id: String, title: String, quest_ids: Array[String], expanded := false) -> void:
	if quest_ids.is_empty():
		return
	var toggle := Button.new()
	toggle.name = "ContractCatalogGroup_%s" % group_id
	toggle.text = "%s %s（%d）" % ["▾" if expanded else "▸", title, quest_ids.size()]
	_set_contract_font_size(toggle, 15)
	toggle.toggle_mode = true
	toggle.button_pressed = expanded
	toggle.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	toggle.alignment = HORIZONTAL_ALIGNMENT_LEFT
	toggle.add_theme_font_override("font", UiKit.display_font())
	for state: String in ["normal", "hover", "pressed"]:
		toggle.add_theme_stylebox_override(state, UiKit.tab(false, state != "normal"))
	toggle.focus_entered.connect(func() -> void: _ensure_scroll_control_visible(toggle))
	container.add_child(toggle)
	var grid := GridContainer.new()
	grid.name = "ContractCatalog_%s" % group_id
	grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	grid.add_theme_constant_override("h_separation", 12)
	grid.add_theme_constant_override("v_separation", 8)
	var available_width := (contract_panel.size.x - 48.0) * _window_scale_x()
	grid.columns = 2 if available_width >= 760.0 else 1
	grid.visible = expanded
	container.add_child(grid)
	toggle.toggled.connect(func(is_expanded: bool) -> void:
		grid.visible = is_expanded
		toggle.text = "%s %s（%d）" % ["▾" if is_expanded else "▸", title, quest_ids.size()]
	)
	for quest_id: String in quest_ids:
		_add_contract_catalog_entry(grid, quest_id)


func _add_contract_catalog_entry(grid: GridContainer, quest_id: String) -> void:
	var quest := DataRegistry.get_quest(quest_id)
	if quest.is_empty():
		return
	var is_done := GameState.completed_quests.has(quest_id)
	var available := GameState.is_quest_available(quest_id)
	var status_tag := "已交差" if is_done else ("可接下" if available else ("先交手上的" if GameState.quest_prerequisites_met(quest_id) else "還不到時候"))
	if available and quest_id == GameState.next_story_quest_id():
		status_tag = "主線"
	var card := PanelContainer.new()
	card.name = "ContractEntry_%s" % quest_id
	card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	card.add_theme_stylebox_override("panel", _panel_style(UI_CHARCOAL, UI_BRONZE, 1))
	var content := VBoxContainer.new()
	content.add_theme_constant_override("separation", 4)
	card.add_child(content)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 6)
	content.add_child(row)
	var details_button := Button.new()
	details_button.name = "ContractDetails_%s" % quest_id
	details_button.text = "▸　%s　%s" % [String(quest.get("name", quest_id)), status_tag]
	details_button.alignment = HORIZONTAL_ALIGNMENT_LEFT
	details_button.toggle_mode = true
	details_button.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	details_button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_set_contract_font_size(details_button, 15)
	details_button.focus_entered.connect(func() -> void: _ensure_scroll_control_visible(details_button))
	details_button.add_theme_stylebox_override("normal", _button_style(false))
	details_button.add_theme_color_override("font_color", Color(0.62, 0.96, 0.68) if is_done else UI_PAPER)
	row.add_child(details_button)
	if not is_done:
		var accept_button := Button.new()
		accept_button.name = "ContractAccept_%s" % quest_id
		accept_button.text = "接下" if GameState.can_deliver_quest_here() else "回村再接"
		accept_button.disabled = is_done or not available or not GameState.active_quest_id.is_empty() or not GameState.can_deliver_quest_here()
		accept_button.custom_minimum_size = Vector2(104, 32)
		_set_contract_font_size(accept_button, 15)
		accept_button.focus_entered.connect(func() -> void: _ensure_scroll_control_visible(accept_button))
		UiKit.style_button(accept_button, "primary")
		var current_quest_id := quest_id
		accept_button.pressed.connect(func() -> void:
			if GameState.start_quest(current_quest_id):
				_set_contract_visible(false)
			else:
				_refresh_contracts()
		)
		row.add_child(accept_button)
	var route_id := String(quest.get("route", ""))
	var route_name := String(DataRegistry.get_wasteland_route(route_id).get("name", "六地"))
	var detail_text := "%s　建議等級 %d\n%s\n要做的事：%s\n酬勞：%s" % [route_name, int(quest.get("recommended_level", 1)), String(quest.get("story_step", "")), GameState.quest_objectives_summary(quest_id), GameState.quest_reward_summary(quest_id)]
	var description := String(quest.get("description", "")).strip_edges()
	if not description.is_empty():
		detail_text += "\n\n" + description
	var field: Variant = quest.get("field_objective", {})
	if field is Dictionary and not field.is_empty():
		detail_text += "\n途中：%s" % String(field.get("purpose", field.get("pending_dialogue", "")))
	if is_done and bool(quest.get("main_campaign", false)):
		var consequence := _campaign_consequence_summary(quest_id)
		if not consequence.is_empty():
			detail_text += "\n後來：%s" % consequence
	if not available and not is_done:
		var prerequisite_names: Array[String] = []
		for prerequisite in quest.get("prerequisites", []):
			prerequisite_names.append(String(DataRegistry.get_quest(String(prerequisite)).get("name", prerequisite)))
		if not prerequisite_names.is_empty():
			detail_text += "\n先完成：%s" % "、".join(prerequisite_names)
		elif not GameState.active_quest_id.is_empty():
			detail_text += "\n先把手上的差事交了。"
	if is_done and GameState.has_method("campaign_field_notes"):
		var field_notes := String(GameState.call("campaign_field_notes", quest_id))
		if not field_notes.is_empty():
			detail_text += "\n\n記下的事：\n" + field_notes
	var details := _make_contract_label(detail_text, 13, UI_PAPER)
	details.name = "ContractDetailsText_%s" % quest_id
	details.visible = false
	content.add_child(details)
	details_button.toggled.connect(func(open: bool) -> void:
		details.visible = open
		details_button.text = "%s　%s　%s" % ["▾" if open else "▸", String(quest.get("name", quest_id)), status_tag]
	)
	grid.add_child(card)

func _refresh_codex() -> void:
	if codex_list == null or codex_panel == null or not codex_panel.visible:
		return
	_refresh_modal_navigation(codex_panel, "codex")
	_journal_signature = str(GameState.discovered_events) + str(GameState.completed_quests) + GameState.active_quest_id
	for child: Node in codex_list.get_children():
		codex_list.remove_child(child)
		child.queue_free()
	var title := Label.new()
	title.text = "手記"
	title.add_theme_font_size_override("font_size", 23)
	title.add_theme_color_override("font_color", Color(0.98, 0.86, 0.44))
	codex_list.add_child(title)
	_build_story_journal()
	var equipment_title := Label.new()
	equipment_title.text = "兵器與護甲"
	equipment_title.add_theme_font_size_override("font_size", 20)
	codex_list.add_child(equipment_title)

	var grid := GridContainer.new()
	grid.name = "CodexEquipmentGrid"
	grid.columns = 2 if get_viewport().get_visible_rect().size.x < 1180.0 else 3
	grid.add_theme_constant_override("h_separation", 12)
	grid.add_theme_constant_override("v_separation", 10)
	codex_list.add_child(grid)
	for item_id in DataRegistry.equipment.keys():
		var eq := DataRegistry.get_equipment(String(item_id))
		var card := PanelContainer.new()
		card.custom_minimum_size = Vector2(335, 96)
		card.add_theme_stylebox_override("panel", _panel_style(Color(0.055, 0.065, 0.078, 0.94), Color(0.52, 0.44, 0.28, 0.90), 1))
		var hb := HBoxContainer.new()
		hb.add_theme_constant_override("separation", 10)
		card.add_child(hb)
		var icon := _fit_texture_rect(_item_icon(String(item_id)), Vector2(72, 64))
		hb.add_child(icon)
		var vb := VBoxContainer.new()
		vb.add_theme_constant_override("separation", 2)
		vb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		hb.add_child(vb)
		var n_lbl := Label.new()
		n_lbl.text = String(eq.get("name", item_id))
		n_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		n_lbl.add_theme_font_size_override("font_size", 15)
		n_lbl.add_theme_color_override("font_color", Color(0.98, 0.92, 0.68))
		vb.add_child(n_lbl)
		var s_lbl := Label.new()
		s_lbl.text = "%s｜%s" % [_equipment_stats_text(eq), _source_short_text(eq)]
		s_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		s_lbl.add_theme_font_size_override("font_size", 12)
		s_lbl.add_theme_color_override("font_color", Color(0.76, 0.90, 0.88))
		vb.add_child(s_lbl)
		var h_lbl := Label.new()
		h_lbl.text = String(eq.get("obtain_hint", ""))
		h_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		h_lbl.custom_minimum_size = Vector2(220, 32)
		h_lbl.add_theme_font_size_override("font_size", 11)
		h_lbl.add_theme_color_override("font_color", Color(0.78, 0.78, 0.72))
		vb.add_child(h_lbl)
		grid.add_child(card)

func _build_story_journal() -> void:
	var summary := Label.new()
	summary.name = "StorySummary"
	summary.text = GameState.get_story_summary()
	summary.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	summary.add_theme_font_size_override("font_size", 16)
	summary.add_theme_color_override("font_color", Color(0.62, 0.91, 0.84))
	codex_list.add_child(summary)
	var premise := Label.new()
	premise.name = "StoryPremise"
	premise.text = "二十一年前的一夜，五道閘同時關上。水斷了，外圍六地的人留在門外。你在井底醒來，不記得自己的名字。"
	if GameState.completed_quests.has("facility_memory"):
		premise.text = GameState.quest_completion_story("facility_memory")
	premise.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	premise.add_theme_font_size_override("font_size", 15)
	premise.add_theme_color_override("font_color", UI_PAPER)
	codex_list.add_child(premise)
	var last_report := GameState.last_expedition_report()
	if not last_report.is_empty():
		_add_journal_record(codex_list, "Latest", "上一次出征", last_report, "Expedition")
	var consequences := _campaign_completed_consequences_text()
	if not consequences.is_empty():
		var consequence_label := Label.new()
		consequence_label.name = "CampaignConsequences"
		consequence_label.text = "你的抉擇\n%s" % consequences
		consequence_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		consequence_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		consequence_label.add_theme_font_size_override("font_size", 14)
		consequence_label.add_theme_color_override("font_color", Color(0.74, 0.90, 0.80))
		codex_list.add_child(consequence_label)
	for quest: Dictionary in DataRegistry.quests:
		if bool(quest.get("main_campaign", false)):
			var quest_id := String(quest["id"])
			if GameState.has_completed_campaign(quest_id):
				_add_journal_record(codex_list, quest_id, "%s" % String(quest.get("name", quest_id)), GameState.quest_completion_story(quest_id), "Chapter")
			_add_campaign_field_notes(codex_list, String(quest["id"]))
	for event in DataRegistry.events:
		if not bool(event.get("story", false)):
			continue
		var route_id := String(event.get("route", ""))
		var event_id := String(event.get("id", ""))
		var discovered := GameState.has_story_discovery(route_id, event_id)
		var unlocked := GameState.is_story_event_unlocked(event_id)
		var card := PanelContainer.new()
		card.name = "StoryEntry_%s" % event_id
		card.set_meta("discovered", discovered)
		card.add_theme_stylebox_override("panel", _panel_style(Color(0.045, 0.060, 0.070, 0.995), Color(0.35, 0.66, 0.62) if discovered else Color(0.29, 0.32, 0.36), 1))
		var text := Label.new()
		text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		text.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		text.custom_minimum_size = Vector2(0, 76)
		text.add_theme_font_size_override("font_size", 15)
		var route_name := String(DataRegistry.get_wasteland_route(route_id).get("name", route_id))
		var heading := "%02d｜%s｜%s" % [int(event.get("chapter", 0)), route_name, String(event.get("name", event_id))]
		var entry := "%s\n%s" % [String(event.get("description", "")), String(event.get("revelation", ""))] if discovered else "%s\n%s" % [String(event.get("objective", "還沒找到。")), String(event.get("location_hint", "地圖 [M] 上有橘色標記，靠近按 E。"))]
		if not discovered and not unlocked:
			heading = "%02d｜%s" % [int(event.get("chapter", 0)), route_name]
			entry = "還不到時候。"
		if discovered and not String(event.get("follow_up", "")).is_empty():
			entry += "\n%s" % String(event["follow_up"])
		if discovered and GameState.story_discovery_needs_extraction(route_id, event_id):
			entry += "\n走回村門，差事才認。"
		text.text = "%s\n%s" % [heading, entry]
		card.add_child(text)
		codex_list.add_child(card)
	var lead := Label.new()
	lead.name = "StoryNextAction"
	lead.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	lead.add_theme_font_size_override("font_size", 16)
	lead.text = "%s" % GameState.get_journey_hint()
	codex_list.add_child(lead)

func _campaign_summary_text() -> String:
	if not GameState.has_method("has_authored_campaign") or not bool(GameState.call("has_authored_campaign")) or not GameState.has_method("campaign_summary"):
		return ""
	var summary := String(GameState.call("campaign_summary")).strip_edges()
	if summary.is_empty():
		return ""
	var lines := summary.split("\n", false)
	var heading := String(lines[0]) if not lines.is_empty() else summary
	if not GameState.has_method("campaign_outing") or not GameState.has_method("campaign_action_status"):
		return heading
	var outing_value: Variant = GameState.call("campaign_outing")
	if not outing_value is Dictionary or outing_value.is_empty():
		return heading
	var actions: Variant = outing_value.get("actions", [])
	if not actions is Array:
		return heading
	var total := 0
	var completed := 0
	for action_value in actions:
		if not action_value is Dictionary:
			continue
		var action_id := String(action_value.get("id", ""))
		if action_id.is_empty():
			continue
		total += 1
		if String(GameState.call("campaign_action_status", action_id)) == "done":
			completed += 1
	return "%s　%d/%d" % [heading, completed, total] if total > 0 else heading

func _campaign_outing_details_text() -> String:
	if not GameState.has_method("has_authored_campaign") or not bool(GameState.call("has_authored_campaign")) or not GameState.has_method("campaign_outing"):
		return ""
	var value: Variant = GameState.call("campaign_outing")
	if not value is Dictionary or value.is_empty():
		return ""
	var outing: Dictionary = value
	var outing_name := String(outing.get("name", ""))
	if outing_name.is_empty():
		return ""
	var lines: Array[String] = ["%s" % outing_name]
	lines.append("做完的事，走回村門才算數。")
	var briefing := String(outing.get("briefing", "")).strip_edges()
	if not briefing.is_empty():
		lines.append(briefing)
	var actions: Variant = outing.get("actions", [])
	var all_done: bool = actions is Array and not actions.is_empty()
	var action_count := 0
	if actions is Array:
		for action_value in actions:
			if not action_value is Dictionary:
				continue
			var action_id := String(action_value.get("id", ""))
			if action_id.is_empty():
				continue
			action_count += 1
			var status := String(GameState.call("campaign_action_status", action_id)) if GameState.has_method("campaign_action_status") else "ready"
			var status_text := "未做"
			match status:
				"locked":
					status_text = "還不到時候"
				"ready":
					status_text = "未做"
				"active":
					status_text = "進行中"
				"done":
					status_text = "已完成"
			lines.append("%s：%s" % [String(action_value.get("name", action_id)), status_text])
			if GameState.has_method("campaign_action_hint"):
				var action_hint := String(GameState.call("campaign_action_hint", action_id))
				if not action_hint.is_empty():
					lines.append("　" + action_hint)
			if status != "done":
				all_done = false
	if action_count == 0:
		all_done = false
	var return_text := String(outing.get("return_text", "")).strip_edges()
	if all_done and not return_text.is_empty():
		lines.append("%s" % return_text)
	return "\n".join(lines)

func _add_campaign_field_notes(container: VBoxContainer, quest_id: String) -> void:
	if not GameState.has_method("campaign_field_notes"):
		return
	var text := String(GameState.call("campaign_field_notes", quest_id))
	if text.is_empty():
		return
	var quest_name := String(DataRegistry.get_quest(quest_id).get("name", quest_id))
	_add_journal_record(container, quest_id, "%s" % quest_name, text)

func _add_journal_record(container: VBoxContainer, record_id: String, title: String, text: String, prefix := "Campaign") -> void:
	var toggle := Button.new()
	toggle.name = "%sNotes_%s" % [prefix, record_id]
	toggle.text = "▸　" + title
	toggle.toggle_mode = true
	toggle.alignment = HORIZONTAL_ALIGNMENT_LEFT
	toggle.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	for state: String in ["normal", "hover", "pressed"]:
		toggle.add_theme_stylebox_override(state, UiKit.tab(false, state != "normal"))
	container.add_child(toggle)
	var notes := UiKit.wrap(UiKit.label(text, UiKit.SIZE_BODY, UI_PAPER))
	notes.name = "%sFieldNotes_%s" % [prefix, record_id]
	notes.add_theme_constant_override("line_spacing", 7)
	notes.visible = false
	container.add_child(notes)
	toggle.toggled.connect(func(expanded: bool) -> void:
		notes.visible = expanded
		toggle.text = ("▾　" if expanded else "▸　") + title
	)

func _campaign_consequence_summary(quest_id: String) -> String:
	if not GameState.has_method("campaign_consequence_summary"):
		return ""
	return String(GameState.call("campaign_consequence_summary", quest_id)).strip_edges()

func _campaign_completed_consequences_text() -> String:
	var lines: Array[String] = []
	for quest_id: String in DataRegistry.quest_ids():
		if not GameState.completed_quests.has(quest_id):
			continue
		var quest: Dictionary = DataRegistry.get_quest(quest_id)
		if not bool(quest.get("main_campaign", false)):
			continue
		var consequence := _campaign_consequence_summary(quest_id)
		if not consequence.is_empty():
			lines.append("%s｜%s" % [String(quest.get("name", quest_id)), consequence])
	return "\n".join(lines)

func _refresh_terminal() -> void:
	if terminal_list == null or terminal_panel == null or not terminal_panel.visible:
		return
	_refresh_modal_navigation(terminal_panel, "terminal")
	for child: Node in terminal_list.get_children():
		child.queue_free()
	var has_controller: bool = GameState.has_terminal_controller()

	if not has_controller:
		terminal_list.size_flags_vertical = Control.SIZE_EXPAND_FILL
		var missing_box := PanelContainer.new()
		missing_box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		missing_box.custom_minimum_size.y = 92.0
		missing_box.add_theme_stylebox_override("panel", _panel_style(Color("171518"), UI_BRONZE, 1))
		var missing_stack := VBoxContainer.new()
		missing_stack.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		missing_stack.alignment = BoxContainer.ALIGNMENT_CENTER
		missing_stack.add_theme_constant_override("separation", 8)
		missing_box.add_child(missing_stack)

		var missing_title := Label.new()
		missing_title.text = "還沒有閘鑰"
		missing_title.add_theme_font_size_override("font_size", 18)
		missing_title.add_theme_color_override("font_color", UI_AMBER)
		missing_stack.add_child(missing_title)

		var missing_text := Label.new()
		missing_text.text = "老陳能打一把。有了閘鑰，才讀得懂閘圖上六地的情形。"
		missing_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		missing_text.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		missing_text.add_theme_font_size_override("font_size", 14)
		missing_stack.add_child(missing_text)
		terminal_list.add_child(missing_box)

		var locked_grid := GridContainer.new()
		locked_grid.name = "TerminalLockedGrid"
		locked_grid.columns = _terminal_grid_columns()
		locked_grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		locked_grid.size_flags_vertical = Control.SIZE_FILL
		locked_grid.add_theme_constant_override("h_separation", 12)
		locked_grid.add_theme_constant_override("v_separation", 10)
		terminal_list.add_child(locked_grid)

		var recipe_box := PanelContainer.new()
		recipe_box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		recipe_box.add_theme_stylebox_override("panel", _panel_style(Color("171518"), UI_BRONZE, 1))
		var recipe_stack := VBoxContainer.new()
		recipe_stack.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		recipe_stack.add_theme_constant_override("separation", 8)
		recipe_box.add_child(recipe_stack)
		var recipe: Dictionary = DataRegistry.get_recipe("craft_terminal_controller")
		var recipe_title := Label.new()
		recipe_title.text = "%s" % String(recipe.get("name", "閘鑰"))
		recipe_title.add_theme_font_size_override("font_size", 16)
		recipe_title.add_theme_color_override("font_color", UI_AMBER)
		recipe_stack.add_child(recipe_title)

		var recipe_cost: Dictionary = recipe.get("cost", {})
		var material_lines: Array[String] = []
		var can_craft := not recipe_cost.is_empty()
		for material_value in recipe_cost:
			var material_id := String(material_value)
			var required := int(recipe_cost.get(material_id, 0))
			var owned := int(GameState.inventory.get(material_id, 0))
			if owned < required:
				can_craft = false
			material_lines.append("%s　%d／%d" % [GameState.item_display_name(material_id), owned, required])

		var materials_label := Label.new()
		materials_label.text = "要用到：\n%s" % ("\n".join(material_lines) if not material_lines.is_empty() else "還不知道要什麼材料。")
		materials_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		materials_label.add_theme_font_size_override("font_size", 14)
		recipe_stack.add_child(materials_label)

		var craft_status := Label.new()
		if recipe_cost.is_empty():
			craft_status.text = "還不知道要什麼材料。"
		else:
			craft_status.text = "料齊了，去鐵匠鋪。" if can_craft else "料還不夠。"
		craft_status.add_theme_font_size_override("font_size", 14)
		craft_status.add_theme_color_override("font_color", Color(0.55, 0.92, 0.68) if can_craft else Color(0.88, 0.78, 0.62))
		recipe_stack.add_child(craft_status)

		var craft_at_hub := GameState.can_deliver_quest_here()
		var craft_button := Button.new()
		craft_button.text = "去鐵匠鋪 [C]" if craft_at_hub else "回村再打"
		craft_button.tooltip_text = "在鐵匠鋪打造。"
		craft_button.disabled = not craft_at_hub
		craft_button.custom_minimum_size = Vector2(0, 40)
		craft_button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		craft_button.add_theme_stylebox_override("normal", _button_style(craft_at_hub))
		craft_button.add_theme_stylebox_override("hover", _button_style(true))
		craft_button.pressed.connect(func() -> void:
			if not GameState.can_deliver_quest_here():
				GameState.notify("回村裡的鐵匠鋪才能打。")
				return
			AudioManager.play_sfx("ui")
			open_workshop("craft")
		)
		recipe_stack.add_child(craft_button)
		locked_grid.add_child(recipe_box)

		var journey_box := PanelContainer.new()
		journey_box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		journey_box.add_theme_stylebox_override("panel", _panel_style(Color("171518"), UI_BRONZE, 1))
		var journey_stack := VBoxContainer.new()
		journey_stack.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		journey_stack.add_theme_constant_override("separation", 8)
		journey_box.add_child(journey_stack)
		var journey_title := Label.new()
		journey_title.text = "眼前的事"
		journey_title.add_theme_font_size_override("font_size", 18)
		journey_title.add_theme_color_override("font_color", UI_AMBER)
		journey_stack.add_child(journey_title)
		var journey_summary := Label.new()
		journey_summary.text = GameState.get_story_summary()
		journey_summary.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		journey_summary.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		journey_summary.add_theme_font_size_override("font_size", 14)
		journey_stack.add_child(journey_summary)
		var journey_next_step := Label.new()
		journey_next_step.text = "%s" % GameState.get_journey_hint()
		journey_next_step.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		journey_next_step.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		journey_next_step.add_theme_font_size_override("font_size", 15)
		journey_next_step.add_theme_color_override("font_color", UI_PAPER)
		journey_stack.add_child(journey_next_step)
		var notes_prompt := Label.new()
		notes_prompt.text = "讀過的東西都在手記 [K]。"
		notes_prompt.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		notes_prompt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		notes_prompt.add_theme_font_size_override("font_size", 14)
		journey_stack.add_child(notes_prompt)
		locked_grid.add_child(journey_box)
	else:
		terminal_list.size_flags_vertical = Control.SIZE_FILL
		var route_intro_box := PanelContainer.new()
		route_intro_box.add_theme_stylebox_override("panel", _panel_style(Color("171518"), UI_BRONZE, 1))
		var route_intro_stack := VBoxContainer.new()
		route_intro_stack.add_theme_constant_override("separation", 6)
		route_intro_box.add_child(route_intro_stack)
		var route_title := Label.new()
		route_title.text = "六地"
		route_title.add_theme_font_size_override("font_size", 18)
		route_title.add_theme_color_override("font_color", UI_AMBER)
		route_intro_stack.add_child(route_title)
		var route_intro := Label.new()
		route_intro.text = "閘鑰插進石盤，六條渠線亮了起來。"
		route_intro.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		route_intro.add_theme_font_size_override("font_size", 14)
		route_intro_stack.add_child(route_intro)
		terminal_list.add_child(route_intro_box)

		var action_row := HBoxContainer.new()
		action_row.add_theme_constant_override("separation", 8)
		terminal_list.add_child(action_row)

		var map_button := Button.new()
		map_button.name = "TerminalMapButton"
		map_button.text = "地圖 [M]"
		map_button.tooltip_text = "打開地圖。"
		map_button.custom_minimum_size = Vector2(0, 42)
		map_button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		map_button.add_theme_stylebox_override("normal", _button_style(true))
		map_button.add_theme_stylebox_override("hover", _button_style(true))
		map_button.pressed.connect(func() -> void:
			AudioManager.play_sfx("ui")
			_set_terminal_visible(false)
			set_fullscreen_map(true)
		)
		action_row.add_child(map_button)

		var notes_button := Button.new()
		notes_button.text = "手記 [K]"
		notes_button.tooltip_text = "打開手記。"
		notes_button.custom_minimum_size = Vector2(0, 42)
		notes_button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		notes_button.add_theme_stylebox_override("normal", _button_style(true))
		notes_button.add_theme_stylebox_override("hover", _button_style(true))
		notes_button.pressed.connect(func() -> void:
			AudioManager.play_sfx("ui")
			_set_codex_visible(true)
		)
		action_row.add_child(notes_button)

		var supply_at_hub := GameState.can_deliver_quest_here()
		var can_supply := supply_at_hub and GameState.scrap >= 20
		var supply_button := Button.new()
		supply_button.text = "換補給（碎鐵 20）" if supply_at_hub else "回村再換補給"
		supply_button.tooltip_text = "碎鐵 20 換矢彈 16 與鍛鋼板 1。"
		if not supply_at_hub:
			supply_button.tooltip_text = "回村才能換：碎鐵 20 換矢彈 16 與鍛鋼板 1。"
		elif not can_supply:
			supply_button.tooltip_text = "要碎鐵 20，手上有 %d。可換矢彈 16 與鍛鋼板 1。" % GameState.scrap
		supply_button.disabled = not can_supply
		supply_button.custom_minimum_size = Vector2(0, 42)
		supply_button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		supply_button.add_theme_stylebox_override("normal", _button_style(can_supply))
		supply_button.add_theme_stylebox_override("hover", _button_style(true))
		supply_button.pressed.connect(func() -> void:
			if not GameState.can_deliver_quest_here():
				GameState.notify("回村裡才能換。")
				_refresh_terminal()
				return
			if not GameState.consume_item("scrap", 20):
				GameState.notify("碎鐵不到 20。")
				_refresh_terminal()
				return
			GameState.add_item("ammo", 16)
			GameState.add_item("alloy_plate", 1)
			AudioManager.play_sfx("pickup")
			GameState.notify("換到矢彈 16、鍛鋼板 1。")
			_refresh_terminal()
		)
		action_row.add_child(supply_button)

		var route_grid_title := Label.new()
		route_grid_title.text = "主線"
		route_grid_title.add_theme_font_size_override("font_size", 16)
		route_grid_title.add_theme_color_override("font_color", UI_AMBER)
		terminal_list.add_child(route_grid_title)

		var route_grid := GridContainer.new()
		route_grid.name = "TerminalRouteGrid"
		route_grid.columns = _terminal_grid_columns()
		route_grid.add_theme_constant_override("h_separation", 12)
		route_grid.add_theme_constant_override("v_separation", 8)
		route_grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		terminal_list.add_child(route_grid)

		for quest_value in DataRegistry.quests:
			if not (quest_value is Dictionary):
				continue
			var quest: Dictionary = quest_value
			if not bool(quest.get("main_campaign", false)):
				continue
			var quest_id := String(quest.get("id", ""))
			var route_id := String(quest.get("route", ""))
			var route: Dictionary = DataRegistry.get_wasteland_route(route_id)
			var quest_status := "還不到時候"
			var quest_status_color := Color(0.76, 0.78, 0.80)
			if GameState.completed_quests.has(quest_id):
				quest_status = "已完成"
				quest_status_color = Color(0.55, 0.92, 0.68)
			elif GameState.active_quest_id == quest_id:
				quest_status = "手上的差事"
				quest_status_color = UI_AMBER
			elif GameState.quest_prerequisites_met(quest_id):
				quest_status = "可接下"
				quest_status_color = Color(0.60, 0.82, 0.86)

			var route_card := PanelContainer.new()
			route_card.custom_minimum_size = Vector2(280, 0)
			route_card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			route_card.add_theme_stylebox_override("panel", _panel_style(Color("171518"), UI_BRONZE, 1))
			var card_stack := VBoxContainer.new()
			card_stack.add_theme_constant_override("separation", 4)
			route_card.add_child(card_stack)

			var quest_name_label := Label.new()
			quest_name_label.text = String(quest.get("name", quest_id))
			quest_name_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			quest_name_label.add_theme_font_size_override("font_size", 16)
			quest_name_label.add_theme_color_override("font_color", UI_AMBER)
			card_stack.add_child(quest_name_label)

			var quest_status_label := Label.new()
			quest_status_label.text = "%s" % quest_status
			quest_status_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			quest_status_label.add_theme_font_size_override("font_size", 14)
			quest_status_label.add_theme_color_override("font_color", quest_status_color)
			card_stack.add_child(quest_status_label)

			var route_details := Label.new()
			route_details.text = "%s　建議等級 %d" % [String(route.get("name", route_id)), int(quest.get("recommended_level", 1))]
			route_details.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			route_details.add_theme_font_size_override("font_size", 14)
			card_stack.add_child(route_details)

			var resource_names: Array[String] = []
			var seen_resources: Dictionary = {}
			var resource_mix: Variant = route.get("resource_mix", [])
			if resource_mix is Array:
				for material_value in resource_mix:
					var material_id := String(material_value)
					if material_id.is_empty() or seen_resources.has(material_id):
						continue
					seen_resources[material_id] = true
					resource_names.append(GameState.item_display_name(material_id))
			var resource_label := Label.new()
			resource_label.text = "出產：%s" % ("、".join(resource_names) if not resource_names.is_empty() else "不詳")
			resource_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			resource_label.add_theme_font_size_override("font_size", 14)
			card_stack.add_child(resource_label)

			var enemy_names: Array[String] = []
			var seen_enemies: Dictionary = {}
			var enemy_mix: Variant = route.get("enemy_mix", [])
			if enemy_mix is Array:
				for enemy_value in enemy_mix:
					var enemy_id := String(enemy_value)
					if enemy_id.is_empty() or seen_enemies.has(enemy_id):
						continue
					seen_enemies[enemy_id] = true
					var enemy: Dictionary = DataRegistry.get_enemy(enemy_id)
					enemy_names.append(String(enemy.get("name", enemy_id)))
			var enemy_label := Label.new()
			enemy_label.text = "出沒：%s" % ("、".join(enemy_names) if not enemy_names.is_empty() else "不詳")
			enemy_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			enemy_label.add_theme_font_size_override("font_size", 14)
			card_stack.add_child(enemy_label)
			route_grid.add_child(route_card)

	if has_controller:
		var journey_box := PanelContainer.new()
		journey_box.add_theme_stylebox_override("panel", _panel_style(Color("171518"), UI_BRONZE, 1))
		var journey_stack := VBoxContainer.new()
		journey_stack.add_theme_constant_override("separation", 4)
		journey_box.add_child(journey_stack)
		var journey_title := Label.new()
		journey_title.text = "眼前的事"
		journey_title.add_theme_font_size_override("font_size", 16)
		journey_title.add_theme_color_override("font_color", UI_AMBER)
		journey_stack.add_child(journey_title)
		var journey_summary := Label.new()
		journey_summary.text = GameState.get_story_summary()
		journey_summary.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		journey_summary.add_theme_font_size_override("font_size", 14)
		journey_stack.add_child(journey_summary)
		var notes_prompt := Label.new()
		notes_prompt.text = "讀過的東西都在手記 [K]。"
		notes_prompt.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		notes_prompt.add_theme_font_size_override("font_size", 14)
		journey_stack.add_child(notes_prompt)
		terminal_list.add_child(journey_box)

func _build_profile_card() -> PanelContainer:
	var card := PanelContainer.new()
	card.custom_minimum_size = Vector2(236, 0)
	card.add_theme_stylebox_override("panel", UiKit.inset())
	var stack := VBoxContainer.new()
	stack.add_theme_constant_override("separation", 6)
	card.add_child(stack)
	var name_label := UiKit.label("井騎士", UiKit.SIZE_TITLE, UI_PAPER, true)
	name_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	stack.add_child(name_label)
	var mirror := KNIGHT_MIRROR.new()
	mirror.custom_minimum_size = Vector2(196, 216)
	stack.add_child(mirror)
	mirror.ready.connect(func() -> void:
		if not mirror.is_available():
			mirror.add_child(_fit_texture_rect(_player_preview_texture(), Vector2(196, 208))), CONNECT_ONE_SHOT)
	for line: Array in [["生命", "%d / %d" % [GameState.hp, GameState.get_max_hp()], "hp"], ["氣力", "%d / %d" % [GameState.ep, GameState.get_max_ep()], "ep"], ["攻擊", "%+d" % GameState.get_stat_bonus("attack"), "attack"], ["防禦", "%+d" % GameState.get_stat_bonus("defense"), "defense"], ["速度", "%+d" % GameState.get_stat_bonus("speed"), ""]]:
		var row := _stat_line(String(line[0]), String(line[1]), 0)
		(row.get_child(1) as Label).size_flags_horizontal = Control.SIZE_EXPAND_FILL
		if GameState.upgrade_points > 0 and not String(line[2]).is_empty():
			_add_upgrade_button(row, "+", String(line[2]))
		stack.add_child(row)
	if GameState.upgrade_points > 0:
		stack.add_child(UiKit.wrap(UiKit.label("升級點 %d" % GameState.upgrade_points, UiKit.SIZE_BODY, UI_AMBER)))
	var active_perks: Array[String] = []
	for perk_id: Variant in GameState.perks.keys():
		var level := int(GameState.perks[perk_id])
		if level > 0 and GameState.PERKS_CATALOG.has(perk_id):
			active_perks.append("%s %d" % [String(GameState.PERKS_CATALOG[perk_id].get("name", perk_id)).split(" ")[0], level])
	if not active_perks.is_empty():
		stack.add_child(UiKit.wrap(UiKit.label("誓印\n%s" % "\n".join(active_perks), UiKit.SIZE_CAPTION, UiKit.WATER_LIGHT)))
	return card

func _add_equipment_card(container: VBoxContainer, slot: String, label: String, width: float = 306.0) -> void:
	var item_id := String(GameState.equipment.get(slot, ""))
	var equipment := DataRegistry.get_equipment(item_id)
	var card := PanelContainer.new()
	card.custom_minimum_size = Vector2(width, 0)
	card.add_theme_stylebox_override("panel", UiKit.slot("active" if item_id == GameState.active_attack_item_id() else "normal"))
	card.tooltip_text = String(equipment.get("obtain_hint", ""))
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 12)
	card.add_child(row)
	row.add_child(_fit_texture_rect(_item_icon(item_id), Vector2(70, 70)))
	var text := VBoxContainer.new()
	text.alignment = BoxContainer.ALIGNMENT_CENTER
	text.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	text.add_theme_constant_override("separation", 1)
	row.add_child(text)
	var level := GameState.get_weapon_level(item_id) if slot in ["weapon", "ranged"] else 1
	text.add_child(UiKit.label(label, UiKit.SIZE_CAPTION, UiKit.ASH))
	text.add_child(UiKit.wrap(UiKit.label(String(equipment.get("name", item_id)) + ("　+%d" % (level - 1) if level > 1 else ""), UiKit.SIZE_LEAD, UI_PAPER, true)))
	text.add_child(UiKit.label(_equipment_stats_text(equipment), UiKit.SIZE_CAPTION, UiKit.WATER_LIGHT))
	if slot in ["weapon", "ranged"]:
		_add_weapon_forge_button(text, slot, "強化")
	container.add_child(card)

func _fit_texture_rect(texture: Texture2D, box_size: Vector2) -> TextureRect:
	var rect: TextureRect = TextureRect.new()
	rect.custom_minimum_size = box_size
	rect.size = box_size
	rect.texture = texture
	rect.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	rect.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	rect.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return rect

func _equipment_stats_text(equipment: Dictionary) -> String:
	var parts: Array[String] = []
	for stat: Array in [["attack", "攻擊"], ["defense", "防禦"], ["speed", "速度"]]:
		var value := int(equipment.get("stats", {}).get(stat[0], 0))
		if value != 0:
			parts.append("%s %+d" % [stat[1], value])
	return "　".join(parts) if not parts.is_empty() else "沒有加成"

func _source_short_text(equipment: Dictionary) -> String:
	match String(equipment.get("progression", "")):
		"base":
			return "原有"
		"craftable":
			return "打造"
		"guild_reward":
			return "酬勞"
		_:
			return "裝備"

func _add_upgrade_button(container: Container, label: String, kind: String) -> void:
	var button: Button = Button.new()
	button.text = label
	button.custom_minimum_size = Vector2(34, 28)
	var field_locked := GameState.current_scene_id == "wasteland"
	button.disabled = GameState.upgrade_points <= 0 or field_locked
	if field_locked:
		button.tooltip_text = "回村裡才能升級。"
	button.add_theme_stylebox_override("normal", _button_style(false))
	button.add_theme_stylebox_override("hover", _button_style(true))
	button.pressed.connect(func() -> void:
		if GameState.spend_upgrade_point(kind):
			_refresh_inventory()
	)
	container.add_child(button)

func _add_weapon_forge_button(container: Container, slot: String, prefix: String) -> void:
	var item_id := String(GameState.equipment.get(slot, ""))
	var lvl := GameState.get_weapon_level(item_id)
	var cost := GameState.get_weapon_upgrade_cost(item_id)
	var button: Button = Button.new()
	button.text = "已到極限" if lvl >= 5 else "%s　碎鐵 %d／%d" % [prefix, GameState.scrap, cost]
	button.custom_minimum_size = Vector2(0, 28)
	button.add_theme_font_size_override("font_size", UiKit.SIZE_CAPTION)
	var field_locked := GameState.current_scene_id == "wasteland"
	button.disabled = lvl >= 5 or GameState.scrap < cost or field_locked
	if field_locked:
		button.tooltip_text = "回村裡才能強化。"
	button.add_theme_stylebox_override("normal", _button_style(false))
	button.add_theme_stylebox_override("hover", _button_style(true))
	button.pressed.connect(func() -> void:
		if GameState.upgrade_weapon_level(item_id):
			_refresh_inventory()
	)
	container.add_child(button)

func _add_bag_button(container: GridContainer, item_id: String, amount: int, button_width: float = 62.0) -> void:
	var equipment := DataRegistry.get_equipment(item_id)
	var worn := GameState.equipment.values().has(item_id)
	var button := Button.new()
	button.name = "BagItem_%s" % item_id
	button.custom_minimum_size = Vector2(button_width, button_width)
	button.icon = _item_icon(item_id)
	button.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	button.expand_icon = true
	button.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
	button.tooltip_text = "%s x%d%s" % [GameState.item_display_name(item_id), amount, "" if equipment.is_empty() else "\n點選比較，連點兩下換上"]
	var state := "active" if item_id == _selected_bag_item else ("good" if worn else "normal")
	button.add_theme_stylebox_override("normal", UiKit.slot(state))
	button.add_theme_stylebox_override("hover", UiKit.slot("hover" if state == "normal" else state))
	button.add_theme_stylebox_override("pressed", UiKit.slot("active"))
	if amount > 1:
		var count := UiKit.over_world(UiKit.label(str(amount), UiKit.SIZE_CAPTION, UI_PAPER))
		count.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
		count.grow_horizontal = Control.GROW_DIRECTION_BEGIN
		count.grow_vertical = Control.GROW_DIRECTION_BEGIN
		count.position += Vector2(-5, -1)
		button.add_child(count)
	if worn:
		var tag := UiKit.over_world(UiKit.label("著", 12, UiKit.WATER_LIGHT, true))
		tag.position = Vector2(4, 0)
		button.add_child(tag)
	button.gui_input.connect(func(event: InputEvent) -> void:
		if event is InputEventMouseButton and event.double_click and event.button_index == MOUSE_BUTTON_LEFT and not equipment.is_empty():
			_equip_from_inventory(item_id)
	)
	button.pressed.connect(func() -> void:
		_selected_bag_item = item_id
		_refresh_inventory_keeping_place(button.name)
	)
	container.add_child(button)


# Rebuilding the page must not throw away the reader's scroll position or focus.
func _refresh_inventory_keeping_place(focus_name: String) -> void:
	var scroll := inventory_list.get_parent() as ScrollContainer
	var offset := scroll.scroll_vertical
	_refresh_inventory()
	await get_tree().process_frame
	scroll.scroll_vertical = offset
	var target := inventory_list.find_child(focus_name, true, false) as Control
	if target != null:
		target.grab_focus()

func _item_icon(item_id: String) -> Texture2D:
	var art: Texture2D = ASSET_LOADER.item_icon(item_id)
	if art != null:
		return art
	var resource: Dictionary = DataRegistry.get_resource(item_id)
	var equipment: Dictionary = DataRegistry.get_equipment(item_id)
	var asset_id: String = String(resource.get("icon_asset_id", equipment.get("icon_asset_id", "")))
	if not asset_id.is_empty():
		var path: String = DataRegistry.asset_path(asset_id)
		if not path.is_empty():
			var texture: Texture2D = ASSET_LOADER.load_png(path)
			if texture != null:
				return texture
	return PIXEL.new().item_texture(item_id)

func _player_preview_texture() -> Texture2D:
	var sheet: Texture2D = ASSET_LOADER.load_png("res://assets/sprites/player/redesign_v2/source/r17_blade_idle_v011.png")
	if sheet != null and sheet.get_width() >= 1152:
		var view := AtlasTexture.new()
		view.atlas = sheet
		view.region = Rect2(768, 60, 384, 420)
		return view
	return PIXEL.new().player_texture(2, 0, 0)

func _equip_from_inventory(item_id: String) -> void:
	if DataRegistry.get_equipment(item_id).is_empty():
		GameState.notify("%s 是材料，穿不了。" % GameState.item_display_name(item_id))
		return
	_selected_bag_item = item_id
	GameState.equip_item(item_id)
	_refresh_inventory_keeping_place("BagItem_%s" % item_id)
	_refresh_hotbar()

func _show_npc_dialogue(owner: Node, speaker: String, role: String, message: String) -> void:
	_show_dialogue_with_owner(speaker, role, message, owner)

func _set_dialogue_npc_owner(owner: Node) -> void:
	var next_owner: Node = owner if is_instance_valid(owner) else null
	if is_instance_valid(_dialogue_npc_owner) and _dialogue_npc_owner == next_owner:
		if dialogue_panel != null:
			dialogue_panel.set_meta("dialogue_npc_owner_id", _dialogue_npc_owner.get_instance_id())
		return
	_clear_dialogue_npc_owner()
	_dialogue_npc_owner = next_owner
	if dialogue_panel != null:
		dialogue_panel.set_meta("dialogue_npc_owner_id", _dialogue_npc_owner.get_instance_id() if is_instance_valid(_dialogue_npc_owner) else 0)

func _clear_dialogue_npc_owner() -> void:
	var previous_owner: Node = _dialogue_npc_owner
	_dialogue_npc_owner = null
	if dialogue_panel != null:
		dialogue_panel.set_meta("dialogue_npc_owner_id", 0)
	if is_instance_valid(previous_owner) and previous_owner.has_method("reset_dialogue_state"):
		previous_owner.call("reset_dialogue_state")

func _show_dialogue(speaker: String, role: String, message: String) -> void:
	_show_dialogue_with_owner(speaker, role, message, null)

func _show_dialogue_with_owner(speaker: String, role: String, message: String, npc_owner: Node) -> void:
	_set_dialogue_npc_owner(npc_owner)
	for panel: Control in [inventory_panel, workshop_panel, contract_panel, terminal_panel, codex_panel, tutorial_panel, atlas_panel, expedition_draft_panel, campaign_choice_panel]:
		if panel != null:
			panel.visible = false
	map_fullscreen = false
	if _journal_paused_tree or _atlas_paused_tree or _tutorial_paused_tree or _draft_paused_tree or _campaign_choice_paused_tree:
		_journal_paused_tree = false
		_atlas_paused_tree = false
		_tutorial_paused_tree = false
		_draft_paused_tree = false
		_campaign_choice_paused_tree = false
		get_tree().paused = _story_paused_tree or pause_panel.visible
	if role.begins_with("舊物") and not get_tree().paused:
		_story_paused_tree = true
		get_tree().paused = true
	dialogue_speaker.text = speaker
	dialogue_role.text = role
	if dialogue_hint != null:
		if is_instance_valid(_dialogue_npc_owner):
			var e_hint := "[E] 結束對話"
			if _dialogue_npc_owner.has_method("is_dialogue_final_page") and not bool(_dialogue_npc_owner.call("is_dialogue_final_page")):
				e_hint = "[E] 下一段"
			dialogue_hint.text = "%s　　[Esc] 關閉" % e_hint
		elif role.begins_with("舊物"):
			dialogue_hint.text = "滾輪翻閱　　[Esc] 關閉　　[K] 手記"
		elif role in ["平安歸來", "歸井", "差事回報"]:
			dialogue_hint.text = "滾輪翻閱　　[Esc] 關閉"
		else:
			dialogue_hint.text = "滾輪翻閱　　[Esc] 關閉"
	dialogue_body.text = message
	var scroll := dialogue_body.get_parent() as ScrollContainer
	if scroll != null:
		scroll.scroll_vertical = 0
	dialogue_portrait.texture = _npc_portrait_texture(speaker)
	dialogue_panel.visible = true
	if dialogue_timer != null:
		dialogue_timer.stop()
	_refresh_overlay_visibility()

func _hide_dialogue() -> void:
	if dialogue_panel == null:
		return
	_clear_dialogue_npc_owner()
	if _story_paused_tree:
		_story_paused_tree = false
		get_tree().paused = _journal_paused_tree or _atlas_paused_tree or _tutorial_paused_tree or _draft_paused_tree or _campaign_choice_paused_tree or pause_panel.visible
	dialogue_panel.visible = false
	if dialogue_timer != null:
		dialogue_timer.stop()
	_refresh_overlay_visibility()
	if not pause_panel.visible:
		call_deferred("_sync_campaign_choice")
	if _epilogue_due:
		_epilogue_due = false
		add_child(EPILOGUE.new())

func _on_expedition_settled(result: Dictionary) -> void:
	settlement_card.present(result)
	_layout.call_deferred()


func _on_npc_dialogue_closed(owner: Node) -> void:
	if not dialogue_panel.visible or not is_instance_valid(owner) or not is_instance_valid(_dialogue_npc_owner):
		return
	if _dialogue_npc_owner != owner or int(dialogue_panel.get_meta("dialogue_npc_owner_id", 0)) != owner.get_instance_id():
		return
	_hide_dialogue()

func _npc_portrait_texture(speaker: String) -> Texture2D:
	for npc: Dictionary in DataRegistry.npcs:
		var npc_name := String(npc.get("name", ""))
		if npc_name == speaker or npc_name.ends_with(" " + speaker):
			var portrait_id: String = String(npc.get("portrait_asset_id", npc.get("sprite_asset_id", "")))
			var path: String = DataRegistry.asset_portrait_path(portrait_id, DataRegistry.asset_path(portrait_id))
			if not path.is_empty():
				var texture: Texture2D = ASSET_LOADER.load_png(path)
				if texture != null:
					return texture
	for event in DataRegistry.events:
		if bool(event.get("story", false)) and String(event.get("name", "")) == speaker:
			var route := DataRegistry.get_wasteland_route(String(event.get("route", "")))
			var relic: Texture2D = WORLD_PROP.landmark_texture(String(route.get("landmark_prop", "")))
			if relic != null:
				return relic
	return PIXEL.new().make_texture(Vector2i(72, 96), [Color8(49, 58, 56), Color8(104, 132, 126), Color8(178, 216, 204)], speaker.length())

func _show_notice(message: String) -> void:
	if notice_label == null:
		return
	if message.begins_with("拾取：") and combat_overlay != null and combat_overlay.visible:
		return # The loot feed already shows the item, its icon and the running total.
	notice_label.text = message
	notice_label.modulate.a = 0.0
	notice_label.custom_minimum_size.x = 260.0 # A zero-width wrapped label asks for one glyph per line.
	create_tween().tween_property(notice_label, "modulate:a", 1.0, 0.14)
	if notice_timer != null:
		notice_timer.start(clampf(2.0 + message.length() * 0.07, 3.0, 6.5))
	_update_notice_visibility()
	call_deferred("_layout_after_notice")

func _update_notice_visibility() -> void:
	if notice_label == null:
		return
	var modal_covers_notice: bool = inventory_panel != null and inventory_panel.visible
	modal_covers_notice = modal_covers_notice or (workshop_panel != null and workshop_panel.visible)
	modal_covers_notice = modal_covers_notice or (contract_panel != null and contract_panel.visible)
	modal_covers_notice = modal_covers_notice or (terminal_panel != null and terminal_panel.visible)
	modal_covers_notice = modal_covers_notice or (codex_panel != null and codex_panel.visible)
	modal_covers_notice = modal_covers_notice or (atlas_panel != null and atlas_panel.visible)
	modal_covers_notice = modal_covers_notice or (expedition_draft_panel != null and expedition_draft_panel.visible)
	modal_covers_notice = modal_covers_notice or (campaign_choice_panel != null and campaign_choice_panel.visible)
	modal_covers_notice = modal_covers_notice or (tutorial_panel != null and tutorial_panel.visible)
	modal_covers_notice = modal_covers_notice or (pause_panel != null and pause_panel.visible)
	modal_covers_notice = modal_covers_notice or (death_recovery_panel != null and death_recovery_panel.visible)
	modal_covers_notice = modal_covers_notice or map_fullscreen
	modal_covers_notice = modal_covers_notice or (dialogue_panel != null and dialogue_panel.visible)
	modal_covers_notice = modal_covers_notice or SceneRouter.is_transition_pending()
	# Keep the current notice (including save failures) readable after a story panel.
	if notice_timer != null:
		notice_timer.paused = modal_covers_notice
	var notice_active: bool = notice_timer != null and not notice_timer.is_stopped()
	notice_label.visible = notice_active and not modal_covers_notice

func _on_notice_timeout() -> void:
	if notice_label != null:
		notice_label.visible = false

func _layout_after_notice() -> void:
	await get_tree().process_frame
	_layout()

func _attack_mode_label(mode: String) -> String:
	match mode:
		"ranged":
			return "遠程"
		"tool":
			return "工具"
		_:
			return "近戰"

func _make_bar(fill: Color, background: Color) -> ProgressBar:
	var bar: ProgressBar = ProgressBar.new()
	bar.show_percentage = false
	bar.custom_minimum_size = Vector2(216, 13)
	var fill_style: StyleBoxFlat = StyleBoxFlat.new()
	fill_style.bg_color = fill
	fill_style.border_color = fill.lightened(0.28)
	fill_style.border_width_top = 1
	fill_style.corner_radius_top_left = 3
	fill_style.corner_radius_top_right = 3
	fill_style.corner_radius_bottom_left = 3
	fill_style.corner_radius_bottom_right = 3
	var bg_style: StyleBoxFlat = StyleBoxFlat.new()
	bg_style.bg_color = background
	bg_style.border_color = Color(0.28, 0.34, 0.38, 0.85)
	bg_style.border_width_left = 1
	bg_style.border_width_right = 1
	bg_style.border_width_top = 1
	bg_style.border_width_bottom = 1
	bg_style.corner_radius_top_left = 3
	bg_style.corner_radius_top_right = 3
	bg_style.corner_radius_bottom_left = 3
	bg_style.corner_radius_bottom_right = 3
	bar.add_theme_stylebox_override("fill", fill_style)
	bar.add_theme_stylebox_override("background", bg_style)
	return bar

func _panel_style(bg: Color, border: Color, border_width: int) -> StyleBoxFlat:
	var style: StyleBoxFlat = StyleBoxFlat.new()
	style.bg_color = Color(bg.lerp(Color("181c1f"), 0.75), bg.a)
	var warm := border.r > 0.7 and border.g > 0.5
	style.border_color = UI_AMBER if warm else Color(UiKit.IRON_LIGHT, 0.55)
	style.set_border_width_all(0 if warm else mini(border_width, 1))
	if warm:
		style.border_width_left = 3
	style.set_corner_radius_all(0)
	style.content_margin_left = 14
	style.content_margin_right = 14
	style.content_margin_top = 10
	style.content_margin_bottom = 10
	return style

func _button_style(active: bool) -> StyleBox:
	return UiKit.button("hover" if active else "normal")

