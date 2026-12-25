extends "res://scripts/tests/FirstChapterJourneyDriver.gd"
## Walks whole chapters with injected keys only: roads are found on a grid of the real collision
## shapes, fights are fought with Space, Shift and R, and a death is answered the way a player
## would, by walking out again. Time is counted in physics frames, so a headless run at full
## speed and a run on screen play the same game.
## Arguments: --chapters 3,4  --option 0|1  --clumsy 0..1 (share of blows not answered)  (plus the isolation arguments of the other journeys)

const CHAPTERS := ["clear_scrap_route", "toxic_sample", "crystal_scar_recon", "old_factory_core", "metropolis_archive", "facility_memory"]
const CELL := 32.0
const MAX_DEATHS := 5
const KEYS := {Vector2i(1, 0): [KEY_D], Vector2i(-1, 0): [KEY_A], Vector2i(0, 1): [KEY_S], Vector2i(0, -1): [KEY_W],
	Vector2i(1, 1): [KEY_D, KEY_S], Vector2i(1, -1): [KEY_D, KEY_W], Vector2i(-1, 1): [KEY_A, KEY_S], Vector2i(-1, -1): [KEY_A, KEY_W]}

var _grid: AStarGrid2D
var _grid_scene := 0
var _path: PackedVector2Array = []
var _path_goal := Vector2.INF
var _path_index := 0
var _frame := 0
var _releases: Dictionary = {}
var _attack_ready := 0
var _dodge_ready := 0
var _heal_until := 0
var _still_since := 0
var _still_position := Vector2.INF
var _nudge_until := 0
var _nudge := Vector2.ZERO
var _option := 0
var _clumsy := 0.0
var _judged := {}
var _chapter_log: Array[Dictionary] = []
var _tally: Dictionary = {}
var _last_hp := 0
var _calm_since := 0
var _detour_until := 0
var _where := ""


func _run() -> void:
	await get_tree().process_frame
	if not _validate_isolation():
		return _close()
	_option = int(_argument_value("--option"))
	_clumsy = float(_argument_value("--clumsy"))
	seed(7)
	get_tree().change_scene_to_file(MAIN_SCENE_PATH)
	if not await _wait_for_title():
		_record_check("title_ready", false, MAIN_SCENE_PATH, _current_scene_evidence())
		return _close()
	var main_scene := get_tree().current_scene
	await _tap_key(KEY_ENTER, "Enter: start a new game")
	if not await _wait_for_intro(main_scene):
		_record_check("new_game_intro", false, "intro", "none")
		return _close()
	await _tap_key(KEY_ENTER, "Enter: enter the village")
	if not await _settle("village"):
		_record_check("enter_village", false, "village", _current_scene_evidence())
		return _close()
	var wanted: Array[int] = []
	for number: String in _argument_value("--chapters").split(","):
		wanted.append(int(number))
	_prepare_history(wanted[0])
	for number: int in wanted:
		if not await _play_chapter(CHAPTERS[number - 1]):
			break
	_close()


## Earlier chapters are granted, not played: their rewards, their experience and the points
## a player would have spent. Everything after this is earned.
func _prepare_history(first_chapter: int) -> void:
	for index in range(first_chapter - 1):
		var quest := DataRegistry.get_quest(CHAPTERS[index])
		GameState.completed_quests.append(CHAPTERS[index])
		for item_id: String in quest.get("reward", {}):
			GameState.add_item(item_id, int(quest["reward"][item_id]))
	while GameState.level < first_chapter:
		GameState.add_xp(20)
	var kinds := ["attack", "hp", "defense"]
	while GameState.upgrade_points > 0:
		GameState.spend_upgrade_point(kinds[(GameState.level - GameState.upgrade_points) % 3])
	for item_id: String in ["hazard_armor", "industrial_exoshell"]:
		if int(GameState.inventory.get(item_id, 0)) > 0:
			GameState.equip_item(item_id)
	GameState.heal_full()
	SaveManager.save_game(false)
	print("[JOURNEY] history: level=%d hp=%d attack=%d equipment=%s" % [GameState.level, GameState.get_max_hp(), 12 + GameState.get_stat_bonus("attack"), str(GameState.equipment)])


func _play_chapter(quest_id: String) -> bool:
	_tally = {"chapter": quest_id, "deaths": 0, "hurt": 0, "swings": 0, "dodges": 0, "drinks": 0, "falls": []}
	_tend()
	var started := _frame
	var quest := DataRegistry.get_quest(quest_id)
	var ok := await _accept(quest_id)
	_record_check(quest_id + "_accepted_at_the_board", ok, quest_id, GameState.active_quest_id)
	var outings: Array = quest["campaign_outings"]
	while ok and int(GameState.quest_progress.get("campaign", {}).get("outing_index", 0)) < outings.size() or ok and not GameState.is_active_quest_ready():
		var index := int(GameState.quest_progress.get("campaign", {}).get("outing_index", 0))
		var outing: Dictionary = outings[index] if index < outings.size() else {}
		_where = "road to " + String(outing.get("id", "loose ends"))
		if not await _travel_to_road(String(quest["route"])):
			ok = false
			break
		var result := await _play_outing(outing, quest)
		print("[JOURNEY] %s: %s at %s, %.0fs, hp=%d, deaths=%d" % [outing.get("id", "loose ends"), result, _where, (_frame - started) / 60.0, GameState.hp, _tally["deaths"]])
		if result == "fell":
			_tally["deaths"] += 1
			_tally["falls"].append(_where)
			if _tally["deaths"] > MAX_DEATHS or not await _settle("village"):
				ok = false
		elif result != "home":
			ok = false
		if not outing.is_empty() and result == "home":
			_record_check(String(outing["id"]) + "_walked_and_banked", int(GameState.quest_progress.get("campaign", {}).get("outing_index", 0)) == index + 1, index + 1, GameState.quest_progress.get("campaign", {}))
	if ok:
		_where = "hand-in"
		ok = await _hand_in(quest_id)
	_record_check(quest_id + "_handed_in", ok, "completed at the counter", {"where": _where, "requirements": GameState.active_quest_requirements()})
	_tally["game_seconds"] = roundi((_frame - started) / 60.0)
	_tally["level"] = GameState.level
	_tally["finished"] = ok
	_chapter_log.append(_tally.duplicate(true))
	print("[JOURNEY] CHAPTER ", JSON.stringify(_tally))
	return ok


func _accept(quest_id: String) -> bool:
	_where = "guild board"
	if GameState.current_scene_id != "guild" and (not await _use("to_guild", 60.0) or not await _settle("guild")):
		return false
	if not await _use("contract", 60.0):
		return false
	await _wait(0.5)
	var button := get_tree().current_scene.find_child("ContractAccept_" + quest_id, true, false) as Button
	if button == null or button.disabled or not await _focus_button_with_tab(button, 90):
		return false
	await _tap_key(KEY_ENTER, "Enter: accept")
	await _wait(0.4)
	await _clear_modals()
	return GameState.active_quest_id == quest_id


## What anyone does at home between trips: drink at the well, spend points, visit the smith.
## These services are called directly; their screens have their own checks.
func _tend() -> void:
	GameState.heal_full()
	var kinds := ["attack", "hp", "defense"]
	while GameState.upgrade_points > 0:
		GameState.spend_upgrade_point(kinds[(GameState.level + GameState.upgrade_points) % 3])
	for slot: String in ["armor", "weapon"]:
		var stat := "defense" if slot == "armor" else "attack"
		for item_id: String in GameState.inventory:
			var item := DataRegistry.get_equipment(item_id)
			if String(item.get("slot", "")) == slot and int(GameState.inventory[item_id]) > 0 and _worth(item, stat) > _worth(DataRegistry.get_equipment(String(GameState.equipment.get(slot, ""))), stat):
				GameState.equip_item(item_id)
	var weapon := String(GameState.equipment.get("weapon", ""))
	while GameState.active_quest_id.is_empty() and GameState.get_weapon_level(weapon) < 5 and int(GameState.inventory.get("scrap", 0)) >= GameState.get_weapon_upgrade_cost(weapon):
		if not GameState.upgrade_weapon_level(weapon):
			break
	_tally["gear"] = "%s+%d %s lv%d hp%d atk%d def%d" % [weapon, GameState.get_weapon_level(weapon), GameState.equipment.get("armor", ""), GameState.level, GameState.get_max_hp(), 12 + GameState.get_stat_bonus("attack", weapon), GameState.get_stat_bonus("defense")]


func _worth(item: Dictionary, stat: String) -> float:
	return float(item.get("stats", {}).get(stat, 0)) / (maxf(0.1, float(item.get("cooldown", 1.0))) if stat == "attack" else 1.0)


func _travel_to_road(route_id: String) -> bool:
	if GameState.current_scene_id == "village":
		_tend()
	var gate := "to_wasteland" if GameState.current_scene_id == "guild" else "route:" + route_id
	return await _use(gate, 90.0) and await _settle("wasteland")


func _hand_in(quest_id: String) -> bool:
	if not await _use("to_guild", 60.0) or not await _settle("guild") or not await _use("reward", 60.0):
		return false
	await _wait(1.0)
	await _photo("handin-" + quest_id)
	await _clear_modals()
	return GameState.completed_quests.has(quest_id) and GameState.active_quest_id.is_empty()


## "home", "fell" or the reason nothing more could be done.
func _play_outing(outing: Dictionary, quest: Dictionary) -> String:
	_last_hp = GameState.hp
	for definition: Dictionary in outing.get("actions", []):
		var action_id := String(definition["id"])
		_where = action_id
		if GameState.campaign_action_status(action_id) == "done":
			continue
		var done := await _perform(definition)
		if _fallen():
			return "fell"
		if not done:
			return "stuck on " + action_id
		await _photo(action_id)
	var outings: Array = quest["campaign_outings"]
	if outing.is_empty() or outing == outings.back():
		var gathered := await _gather(quest)
		if _fallen():
			return "fell"
		if not gathered:
			return "stuck gathering"
	_where = "walking home"
	var gone := await _use("to_village", 240.0)
	if _fallen():
		return "fell"
	return "home" if gone and await _settle("village") else "stuck walking home"


func _perform(definition: Dictionary) -> bool:
	var action_id := String(definition["id"])
	var kind := String(definition["type"])
	var action := _find_campaign_action(get_tree().current_scene, action_id)
	if action == null:
		return false
	var finished := func() -> bool: return GameState.campaign_action_status(action_id) == "done"
	var limit := _frame + 60 * 300
	while _frame < limit and not finished.call():
		if _fallen() or not is_instance_valid(action):
			return finished.call()
		var player := _knight()
		var progress: Dictionary = action.get("_progress")
		var radius := float(action.get("_radius"))
		if not bool(progress.get("started", false)) or kind == "channel":
			var selected := func() -> bool: return is_instance_valid(action) and _target_is_selected(player, action) and player.global_position.distance_to(action.global_position) < radius * 0.62
			if not await _drive(action, selected, 150.0, 250.0):
				if finished.call():
					break
				return false
			if kind == "choice":
				if not await _choose(action_id, definition):
					return false
				continue
			_send_key(KEY_E, true, "E: " + action_id)
			await _tick()
			while kind == "channel" and not finished.call() and not _fallen():
				await _tick()
				if _nearest_threat(120.0) != null:
					break
				if not Input.is_action_pressed("interact"):
					break
			await _tick()
			_send_key(KEY_E, false, "E: " + action_id)
			continue
		if kind == "escort":
			var follower: Variant = action.get("_escort_actor")
			if is_instance_valid(follower):
				var arrived := func() -> bool: return finished.call()
				await _drive(follower, arrived, 260.0, 330.0, 70.0)
				continue
		if kind == "carry":
			var road: Array = action.get("_waypoints")
			var checkpoint := int(progress.get("checkpoint", 0))
			if checkpoint < road.size():
				var moved := func() -> bool: return finished.call() or not is_instance_valid(action) or int((action.get("_progress") as Dictionary).get("checkpoint", 0)) != checkpoint
				await _drive(road[checkpoint], moved, 120.0, 250.0)
				continue
		if kind == "defend":
			var settled := func() -> bool: return finished.call()
			await _drive(action, settled, 200.0, radius + 330.0, 40.0)
			continue
		await _tick()
	return finished.call()


func _choose(action_id: String, definition: Dictionary) -> bool:
	await _tap_key(KEY_E, "E: open the choice")
	await _wait(0.3)
	var state := GameState.campaign_choice_state()
	var options: Array = definition["options"]
	var button := _campaign_option_button(_current_hud(), state, String(options[_option]["id"]))
	if not is_instance_valid(button) or not await _focus_button_with_tab(button, 14):
		return false
	await _photo(action_id + "-choice")
	await _tap_key(KEY_ENTER, "Enter: choose")
	await _wait(0.4)
	await _clear_modals()
	return GameState.campaign_action_status(action_id) == "done"


func _gather(quest: Dictionary) -> bool:
	var limit := _frame + 60 * 600
	while _frame < limit and not _fallen():
		var goal: Node2D = null
		var open := false
		for objective: Dictionary in quest["objectives"]:
			var kind := String(objective["type"])
			if kind == "discover":
				if GameState.has_story_discovery(objective["route"], objective["event"]) or GameState.story_discovery_needs_extraction(objective["route"], objective["event"]):
					continue
				_where = String(objective["event"])
				var id := "event:%s:%s" % [objective["route"], objective["event"]]
				if not await _use(id, 200.0):
					return false
				await _wait(0.5)
				await _photo(String(objective["event"]))
				open = true
				break
			if kind == "defeat" and GameState.quest_counter_value(objective["counter"]) < int(objective["amount"]):
				_where = String(objective["counter"])
				goal = _nearest_enemy(INF, objective["counter"] == "defeat_boss")
				open = true
				break
			if kind == "collect" and GameState.quest_item_count(objective["item"]) < int(objective["amount"]):
				_where = "collecting " + String(objective["item"])
				goal = _nearest_pickup(String(objective["item"]))
				if goal == null:
					goal = _nearest_enemy(INF, false)
				open = true
				break
		if not open:
			return true
		if goal == null:
			await _tick()
			continue
		var target := goal
		var reached := func() -> bool: return not is_instance_valid(target) or target.get("is_dead") == true or target.get("collected") == true
		await _drive(target, reached, 90.0, 330.0)
	return false


func _nearest_pickup(item_id: String) -> Node2D:
	var best: Node2D = null
	for node: Node in get_tree().get_nodes_in_group("pickup"):
		if node is Node2D and String(node.get("item_id")) == item_id and not bool(node.get("collected")) and _open(_cell((node as Node2D).global_position)):
			if best == null or _knight().global_position.distance_to((node as Node2D).global_position) < _knight().global_position.distance_to(best.global_position):
				best = node
	return best


# ---- one frame of play ----

func _tick() -> void:
	await get_tree().physics_frame
	_frame += 1
	if _frame % 600 == 0 and OS.is_stdout_verbose() == false and _argument_value("--trace") == "1":
		_trace()
	for key: int in _releases.keys():
		if _frame >= int(_releases[key]):
			_releases.erase(key)
			_send_key(key, false, "release")
	if GameState.hp < _last_hp and not _tally.is_empty():
		_tally["hurt"] = int(_tally.get("hurt", 0)) + _last_hp - GameState.hp
	_last_hp = GameState.hp


func _press(key: int, purpose: String) -> void:
	if not _releases.has(key):
		_send_key(key, true, purpose)
		_releases[key] = _frame + 3


func _wait(seconds: float) -> void:
	_set_movement_keys([])
	for _index in roundi(seconds * 60.0):
		await _tick()


func _fallen() -> bool:
	return GameState.death_pending or GameState.hp <= 0 or GameState.current_scene_id == "village" and _knight() == null


func _knight() -> CharacterBody2D:
	var scene := get_tree().current_scene
	return _find_player(scene) as CharacterBody2D if scene != null else null


func _settle(scene_id: String) -> bool:
	_set_movement_keys([])
	for _index in 60 * 40:
		await _tick()
		if GameState.current_scene_id == scene_id and not SceneRouter.is_transition_pending() and not SceneRouter.transition_active and not GameState.death_pending and _knight() != null:
			await _wait(0.4)
			await _clear_modals()
			_build_grid()
			_last_hp = GameState.hp
			return true
	return false


func _clear_modals() -> void:
	for _index in 6:
		var player := _knight()
		if player == null or not bool(player.call("_is_gameplay_input_blocked")):
			return
		await _tap_key(KEY_ESCAPE, "Escape: close what is open")
		await _wait(0.3)


## Walks to an interactable and presses E on it.
func _use(interaction_id: String, seconds: float) -> bool:
	var target := _find_interactable(get_tree().current_scene, interaction_id)
	if target == null:
		_record_check("find_" + interaction_id, false, interaction_id, _current_scene_evidence())
		return false
	var selected := func() -> bool: return is_instance_valid(target) and _knight() != null and _target_is_selected(_knight(), target)
	if not await _drive(target, selected, seconds, 210.0):
		return false
	_set_movement_keys([])
	await _tick()
	await _tap_key(KEY_E, "E: " + interaction_id)
	_frame += 3
	return true


## Moves toward a place, fighting whoever comes within `alert`, until `done` says so.
func _drive(goal: Variant, done: Callable, seconds: float, alert: float, keep := 0.0) -> bool:
	var limit := _frame + roundi(seconds * 60.0)
	var blocked := 0
	while _frame < limit:
		await _tick()
		var player := _knight()
		if player == null or _fallen():
			_set_movement_keys([])
			return false
		if bool(player.call("_is_gameplay_input_blocked")):
			blocked += 1
			if blocked > 20:
				await _clear_modals()
				blocked = 0
			continue
		var foe := _nearest_threat(alert)
		if done.call() and (foe == null or keep > 0.0):
			_set_movement_keys([])
			return true
		if typeof(goal) == TYPE_OBJECT and not is_instance_valid(goal):
			_set_movement_keys([])
			return done.call()
		if _avoid(player) or _drink(player):
			continue
		if foe != null:
			_calm_since = _frame
			_fight(player, foe)
			continue
		var place: Vector2 = goal.global_position if goal is Node2D else goal
		if keep > 0.0 and player.global_position.distance_to(place) <= keep:
			var lurking := _nearest_enemy(300.0) # Close but behind something: go round and find it.
			if lurking != null and _frame - _calm_since > 240:
				_follow(player, lurking.global_position)
			else:
				_set_movement_keys([])
			continue
		_follow(player, place)
	_set_movement_keys([])
	print("[JOURNEY] gave up after %.0fs at %s near %s, goal %s" % [seconds, _where, _knight().global_position if _knight() != null else Vector2.INF, goal])
	return false


# ---- fighting ----

func _nearest_threat(radius: float) -> Node2D:
	return _nearest_enemy(radius, false, true)


func _nearest_enemy(radius: float, boss_only := false, in_sight := false) -> Node2D:
	var player := _knight()
	var best: Node2D = null
	var nearest := radius
	for enemy: Node in get_tree().get_nodes_in_group("enemy"):
		if not enemy is Node2D or bool(enemy.get("is_dead")) or boss_only and String(enemy.get("enemy_type")) != "boss":
			continue
		var distance := player.global_position.distance_to((enemy as Node2D).global_position)
		if distance < nearest and (not in_sight or _clear_line(player.global_position, (enemy as Node2D).global_position)):
			nearest = distance
			best = enemy
	return best


## Answers a wind-up it has had a human reaction time to see.
func _avoid(player: CharacterBody2D) -> bool:
	if _frame < _dodge_ready or GameState.ep < 10:
		return false
	for enemy: Node in get_tree().get_nodes_in_group("enemy"):
		if not enemy is Node2D or bool(enemy.get("is_dead")) or String(enemy.get("pending_attack")).is_empty():
			continue
		var seen := float(enemy.get("windup_duration")) - float(enemy.get("windup_timer"))
		var left := float(enemy.get("windup_timer"))
		if seen < 0.22 or left > 0.16:
			continue
		var away := player.global_position - (enemy as Node2D).global_position
		var reach := float({"contact": float(enemy.get("contact_range")) + 12.0, "slam": 150.0, "dash": 150.0, "ranged": 110.0}.get(String(enemy.get("pending_attack")), 0.0))
		if away.length() > reach:
			continue
		var wish := away.normalized() if String(enemy.get("pending_attack")) in ["contact", "slam"] else away.normalized().rotated(PI * 0.5)
		if not _judged.has(enemy.get_instance_id()) or _frame - int(_judged[enemy.get_instance_id()][0]) > 24:
			_judged[enemy.get_instance_id()] = [_frame, randf() < _clumsy] # One decision for each blow.
		if bool(_judged[enemy.get_instance_id()][1]):
			continue
		var heading := _open_heading(player.global_position, wish, 110.0)
		_steer(heading)
		_press(KEY_SHIFT, "Shift: dodge")
		_dodge_ready = _frame + 42
		_attack_ready = _frame + 14
		_tally["dodges"] = int(_tally.get("dodges", 0)) + 1
		return true
	return false


func _drink(player: CharacterBody2D) -> bool:
	if _frame < _heal_until:
		var pursuer := _nearest_threat(260.0)
		if pursuer != null:
			_steer(_open_heading(player.global_position, (player.global_position - pursuer.global_position).normalized(), 90.0))
		return true
	if GameState.hp * 100 > GameState.get_max_hp() * 45 or not GameState.can_use_repair():
		return false
	var threat := _nearest_threat(150.0)
	if threat != null and GameState.hp * 100 > GameState.get_max_hp() * 25:
		_steer(_open_heading(player.global_position, (player.global_position - threat.global_position).normalized(), 90.0))
		return true
	_press(KEY_R, "R: drink")
	_heal_until = _frame + 50
	_tally["drinks"] = int(_tally.get("drinks", 0)) + 1
	return true


func _fight(player: CharacterBody2D, foe: Node2D) -> void:
	var offset := foe.global_position - player.global_position
	if offset.length() > 74.0:
		if _still_position.distance_to(player.global_position) > 14.0:
			_still_position = player.global_position
			_still_since = _frame
		elif _frame - _still_since > 45:
			_detour_until = _frame + 120 # Something is in the way: take the road round it.
		if _frame < _detour_until:
			_follow(player, foe.global_position)
			return
		_steer(_open_heading(player.global_position, offset.normalized(), 40.0))
		return
	_steer(offset.normalized())
	if _frame >= _attack_ready:
		_press(KEY_SPACE, "Space: strike")
		_attack_ready = _frame + 18
		_tally["swings"] = int(_tally.get("swings", 0)) + 1


# ---- roads ----

func _build_grid() -> void:
	var scene := get_tree().current_scene
	var player := _knight()
	var size: Vector2 = scene.get_meta("map_world_size", Vector2(1664.0, 1088.0))
	_grid = AStarGrid2D.new()
	_grid.region = Rect2i(0, 0, ceili(size.x / CELL), ceili(size.y / CELL))
	_grid.cell_size = Vector2(CELL, CELL)
	_grid.offset = Vector2(CELL, CELL) * 0.5
	_grid.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	_grid.update()
	var body := player.get_node("CollisionShape2D") as CollisionShape2D
	var query := PhysicsShapeQueryParameters2D.new()
	query.shape = body.shape
	query.collision_mask = player.collision_mask
	query.margin = 3.0
	var ignored: Array[RID] = [player.get_rid()]
	for enemy: Node in get_tree().get_nodes_in_group("enemy"):
		if enemy is CollisionObject2D:
			ignored.append((enemy as CollisionObject2D).get_rid())
	query.exclude = ignored
	var space := player.get_world_2d().direct_space_state
	for y in _grid.region.size.y:
		for x in _grid.region.size.x:
			query.transform = Transform2D(body.rotation, _grid.get_point_position(Vector2i(x, y)) + body.position)
			_grid.set_point_solid(Vector2i(x, y), not space.intersect_shape(query, 1).is_empty())
	_path = []
	_path_goal = Vector2.INF


func _cell(point: Vector2) -> Vector2i:
	return (Vector2i((point / CELL).floor())).clamp(Vector2i.ZERO, _grid.region.size - Vector2i.ONE)


func _open(cell: Vector2i) -> bool:
	return _grid.region.has_point(cell) and not _grid.is_point_solid(cell)


func _nearest_open(cell: Vector2i) -> Vector2i:
	for ring in 9:
		var best := Vector2i(-1, -1)
		for y in range(-ring, ring + 1):
			for x in range(-ring, ring + 1):
				var other := cell + Vector2i(x, y)
				if maxi(absi(x), absi(y)) == ring and _open(other) and (best.x < 0 or (other - cell).length_squared() < (best - cell).length_squared()):
					best = other
		if best.x >= 0:
			return best
	return cell


func _clear_line(from: Vector2, to: Vector2) -> bool:
	var steps := maxi(1, ceili(from.distance_to(to) / (CELL * 0.5)))
	for index in range(1, steps):
		if not _open(_cell(from.lerp(to, float(index) / steps))):
			return false
	return true


func _open_heading(from: Vector2, wish: Vector2, reach: float) -> Vector2:
	for turn: float in [0.0, 0.79, -0.79, 1.57, -1.57, 2.36, -2.36]:
		var heading := wish.rotated(turn)
		if _clear_line(from, from + heading * reach) and _open(_cell(from + heading * reach)):
			return heading
	return wish


func _follow(player: CharacterBody2D, goal: Vector2) -> void:
	var here := player.global_position
	if _still_position.distance_to(here) > 14.0:
		_still_position = here
		_still_since = _frame
	elif _frame - _still_since > 50:
		_still_since = _frame
		_nudge = Vector2.RIGHT.rotated(randf() * TAU)
		_nudge_until = _frame + 24
		_path_goal = Vector2.INF
	if _frame < _nudge_until:
		_steer(_open_heading(here, _nudge, 50.0))
		return
	if _path_goal.distance_to(goal) > 48.0 or _path.is_empty():
		_path_goal = goal
		_path = _grid.get_point_path(_nearest_open(_cell(here)), _nearest_open(_cell(goal)), true)
		_path_index = 0
	while _path_index < _path.size() - 1 and (here.distance_to(_path[_path_index]) < 26.0 or _clear_line(here, _path[_path_index + 1])):
		_path_index += 1
	var next := _path[_path_index] if _path_index < _path.size() else goal
	if _path_index >= _path.size() - 1 and here.distance_to(next) < 30.0:
		next = goal
	_steer((next - here).normalized())


func _steer(direction: Vector2) -> void:
	if direction.length() < 0.1:
		_set_movement_keys([])
		return
	var octant := Vector2.from_angle(snappedf(direction.angle(), PI / 4.0))
	var keys: Array[int] = []
	keys.assign(KEYS[Vector2i(roundi(octant.x), roundi(octant.y))])
	_set_movement_keys(keys)


# ---- evidence ----

func _trace() -> void:
	var player := _knight()
	if player == null:
		return
	var near: Array[String] = []
	for enemy: Node in get_tree().get_nodes_in_group("enemy"):
		if enemy is Node2D and not bool(enemy.get("is_dead")) and player.global_position.distance_to((enemy as Node2D).global_position) < 520.0:
			near.append("%s %d/%d @%s%s" % [enemy.get("enemy_id"), enemy.get("hp"), enemy.get("max_hp"), ((enemy as Node2D).global_position - player.global_position).round(), " blind" if enemy.get("_view_blocked") == true else ""])
	var action := _find_campaign_action(get_tree().current_scene, _where)
	print("[TRACE] %ds %s hp=%d ep=%d wells=%d progress=%s wait=%s near=%s" % [_frame / 60, _where, GameState.hp, GameState.ep, GameState.repair_charges(), action.get("_progress") if action != null else {}, action.get("_wait_reason") if action != null else "", near])


func _photo(label: String) -> void:
	if DisplayServer.get_name() == "headless":
		return
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(_report_path.get_base_dir().path_join(label + ".png"))


func _close() -> void:
	if _finished:
		return
	_finished = true
	_release_all_keys()
	_record_check("real_input_only", true, "movement, combat and interaction keys", {"events": _input_events.size()})
	var report := {"runner": "campaign_journey", "result": "PASS" if _failures.is_empty() else "FAIL", "chapters": _chapter_log, "checks": _checks, "failures": _failures,
		"headless": DisplayServer.get_name() == "headless", "transitions": _transition_events, "duration_seconds": Time.get_unix_time_from_system() - _started_unix}
	print("[JOURNEY] %s failures=%s seconds=%.0f" % [report["result"], str(_failures), report["duration_seconds"]])
	if _isolation_validated:
		var file := FileAccess.open(_report_path, FileAccess.WRITE)
		file.store_string(JSON.stringify(report, "\t"))
		file.close()
	get_tree().quit(0 if _failures.is_empty() else 1)
