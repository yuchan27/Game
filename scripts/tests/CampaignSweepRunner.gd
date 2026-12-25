extends Node
## Plays every authored outing of the campaign in the real scenes: real transitions, real
## actions, real waves, real settlement and hand-in. The knight is placed beside each site and
## cannot die, so this proves the chapters complete; it says nothing about walking or balance.
## Arguments: --quest <id> (default: all six), --option <0|1> which choice to take.

const CAMPAIGN := preload("res://scripts/systems/CampaignProgress.gd")
const CHAPTERS := ["clear_scrap_route", "toxic_sample", "crystal_scar_recon", "old_factory_core", "metropolis_archive", "facility_memory"]
const STEP_TIMEOUT := 150.0 # Game seconds.

var failures: Array[String] = []
var checks := 0
var output_dir := "user://qa"
var option_index := 0
var wanted := ""
var log_lines: Array[String] = []


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	var arguments := OS.get_cmdline_user_args()
	for index in range(arguments.size() - 1):
		match arguments[index]:
			"--qa-output": output_dir = arguments[index + 1]
			"--quest": wanted = arguments[index + 1]
			"--option": option_index = int(arguments[index + 1])
	_run.call_deferred()


func _run() -> void:
	get_tree().current_scene = null
	Engine.time_scale = 3.0
	SaveManager.default_save_path = output_dir.path_join("sweep-%s-%d.json" % [wanted, option_index])
	for quest_id: String in CHAPTERS:
		if wanted.is_empty() or wanted == quest_id:
			await _play_chapter(quest_id)
	Engine.time_scale = 1.0
	AudioManager.stop_all()
	print("[SWEEP] quest=%s option=%d checks=%d failures=%s" % [wanted, option_index, checks, str(failures)])
	for line in log_lines:
		print("[SWEEP][TEXT] ", line)
	get_tree().quit(0 if failures.is_empty() else 1)


func _expect(condition: bool, message: String) -> bool:
	checks += 1
	if not condition:
		failures.append(message)
		push_error("[FAIL] " + message)
	return condition


func _play_chapter(quest_id: String) -> void:
	GameState.reset_new_run(false)
	var quest := DataRegistry.get_quest(quest_id)
	for done: String in quest.get("prerequisites", []):
		GameState.completed_quests.append(done)
	GameState.current_scene_id = "village"
	SceneRouter.change_to("village", "default", SaveManager.default_save_path)
	await _arrive("village")
	if not _expect(GameState.start_quest(quest_id), quest_id + " can be accepted"):
		return
	var outings: Array = quest["campaign_outings"]
	for outing: Dictionary in outings:
		GameState.set_current_route(String(quest["route"]))
		SceneRouter.change_to("wasteland", "from_village", SaveManager.default_save_path)
		if not _expect(await _arrive("wasteland"), "%s reaches its road" % outing["id"]):
			return
		_expect(String(GameState.campaign_outing().get("id", "")) == String(outing["id"]), "%s is the outing in progress" % outing["id"])
		for definition: Dictionary in outing["actions"]:
			var finished: bool = await _perform(String(definition["id"]))
			if not _expect(finished, "%s completes" % definition["id"]):
				log_lines.append("stuck: %s" % GameState.campaign_action_status(String(definition["id"])))
				return
		if outing == outings.back():
			await _gather(quest)
		var hint := GameState.get_journey_hint()
		_expect(hint.contains("村門"), "%s ends by pointing at the gate: %s" % [outing["id"], hint])
		await _walk_out()
		if not _expect(await _arrive("village"), "%s returns to the village" % outing["id"]):
			return
		_dismiss()
	_expect(GameState.complete_active_quest(), quest_id + " can be handed in")
	_expect(GameState.completed_quests.has(quest_id), quest_id + " is recorded as complete")
	log_lines.append(GameState.quest_completion_story(quest_id).replace("\n", " / ").left(420))
	_dismiss()


func _arrive(scene_id: String) -> bool:
	var deadline := Time.get_ticks_msec() + 25000
	while Time.get_ticks_msec() < deadline:
		await get_tree().process_frame
		if GameState.current_scene_id == scene_id and not SceneRouter.is_transition_pending() and not SceneRouter.transition_active and get_tree().get_first_node_in_group("player") != null:
			for _index in 6:
				await get_tree().physics_frame
			_dismiss()
			return true
	return false


func _dismiss() -> void:
	GameState.close_dialogue()
	get_tree().paused = false


func _player() -> Node2D:
	return get_tree().get_first_node_in_group("player") as Node2D


func _keep_alive() -> void:
	GameState.hp = GameState.get_max_hp()


func _strike_down(within: float) -> void:
	for enemy: Node in get_tree().get_nodes_in_group("enemy"):
		if enemy is Node2D and not bool(enemy.get("is_dead")) and (enemy as Node2D).global_position.distance_to(_player().global_position) < within:
			enemy.call("take_damage", 99999, true)


func _find_action(action_id: String) -> Node2D:
	for node: Node in get_tree().get_nodes_in_group("campaign_action"):
		if String(node.get("action_id")) == action_id:
			return node as Node2D
	return null


func _perform(action_id: String) -> bool:
	var action := _find_action(action_id)
	if action == null:
		return false
	var spent := 0.0
	var kind := String(action.get("action_type"))
	while spent < STEP_TIMEOUT:
		await get_tree().physics_frame
		spent += get_physics_process_delta_time()
		_keep_alive()
		if GameState.campaign_action_status(action_id) == "done":
			Input.action_release("interact")
			return true
		if not is_instance_valid(action):
			return false
		var progress: Dictionary = action.get("_progress")
		var started := bool(progress.get("started", false))
		if kind == "choice":
			_player().global_position = action.global_position
			if action.call("can_interact"):
				action.call("interact")
				var options: Array = GameState.campaign_choice_state().get("options", [])
				_expect(options.size() == 2, action_id + " offers two options")
				var picked: Dictionary = options[mini(option_index, options.size() - 1)]
				log_lines.append("%s -> %s" % [action_id, picked.get("name", "")])
				GameState.complete_campaign_action(action_id, String(picked["id"]))
				_dismiss()
			continue
		_strike_down(420.0)
		if not started:
			_player().global_position = action.global_position + Vector2(0, 24)
			if action.call("can_interact"):
				Input.action_press("interact")
				action.call("interact")
			continue
		match kind:
			"channel", "defend":
				_player().global_position = action.global_position + Vector2(0, 24)
			"carry":
				var road: Array = action.get("_waypoints")
				_player().global_position = road[mini(int(progress.get("checkpoint", 0)), road.size() - 1)]
			"escort":
				var follower: Variant = action.get("_escort_actor")
				if is_instance_valid(follower):
					_player().global_position = (follower as Node2D).global_position + Vector2(30, 0)
	Input.action_release("interact")
	log_lines.append("waiting on: %s" % action.get("_wait_reason"))
	return false


## The original objectives: enemies, the great enemy, materials and the thing worth reading.
func _gather(quest: Dictionary) -> void:
	var scene := get_tree().current_scene
	for objective: Dictionary in quest["objectives"]:
		match String(objective["type"]):
			"collect":
				GameState.add_field_item(String(objective["item"]), int(objective["amount"]))
			"discover":
				scene.call("_on_event_interacted", "event:%s:%s" % [objective["route"], objective["event"]])
				_expect(GameState.has_story_discovery(String(objective["route"]), String(objective["event"])), "%s can be read" % objective["event"])
				_dismiss()
	for _index in 900:
		await get_tree().physics_frame
		_keep_alive()
		var living := get_tree().get_nodes_in_group("enemy").filter(func(node: Node) -> bool: return not bool(node.get("is_dead")))
		if living.is_empty() and _index > 60:
			break
		if _index % 20 == 0:
			_strike_down(99999.0)
	_dismiss()


func _walk_out() -> void:
	var scene := get_tree().current_scene
	_player().global_position = scene.call("_return_gate_world_position")
	for _index in 8:
		await get_tree().physics_frame
	for node: Node in get_tree().get_nodes_in_group("map_gate"):
		if String(node.get("interaction_id")) == "to_village":
			node.emit_signal("interacted", "to_village")
			return
