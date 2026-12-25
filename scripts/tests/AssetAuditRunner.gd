extends Node
## Proves that delivered art and sound are what the running game shows and plays. It asks the
## game's own loaders, writes down every file they return, and fails on any old stand-in.
## Output: <--qa-output>/asset-audit.json

const VILLAGER := preload("res://scripts/components/VillagerBody.gd")
const ENEMY := preload("res://scripts/components/Enemy.gd")
const RIG := preload("res://scripts/components/PlayerMotionRig.gd")
const WORLD_PROP := preload("res://scripts/components/WorldProp.gd")
const LOADER := preload("res://scripts/utils/RuntimeAssetLoader.gd")
const HUD_SCENE := preload("res://scenes/ui/HUD.tscn")

var used: Dictionary = {}
var failures: Array[String] = []


func _ready() -> void:
	_run.call_deferred()


func _expect(ok: bool, what: String) -> void:
	if not ok:
		failures.append(what)


func _note(kind: String, id: String, resource: Resource, folder: String) -> void:
	var path := _file_of(resource)
	used["%s/%s" % [kind, id]] = path
	_expect(path.begins_with(folder), "%s %s uses %s" % [kind, id, path if not path.is_empty() else "nothing"])


func _file_of(resource: Resource) -> String:
	if resource is AtlasTexture:
		return _file_of((resource as AtlasTexture).atlas)
	if resource == null:
		return ""
	if not resource.resource_path.is_empty():
		return resource.resource_path
	var loaded: Variant = LOADER._texture_cache.find_key(resource) # Pictures are decoded at run time.
	return String(loaded) if loaded != null else ""


func _run() -> void:
	var player := Node2D.new()
	add_child(player)
	for npc: Dictionary in DataRegistry.npcs:
		var body := VILLAGER.create(String(npc["id"]))
		_expect(body != null, "%s has an animated body" % npc["id"])
		if body != null:
			add_child(body)
			_note("villager", npc["id"], body.texture, "res://assets/sprites/npcs/motion_v3/")
	for id: String in ["well_worker_a", "well_worker_b"]:
		var worker := VILLAGER.create(id)
		_expect(worker != null, id + " exists")
		if worker != null:
			add_child(worker)
			_note("villager", id, worker.texture, "res://assets/sprites/npcs/motion_v3/")
	var hud := HUD_SCENE.instantiate()
	add_child(hud)
	await get_tree().process_frame
	for npc: Dictionary in DataRegistry.npcs:
		_note("portrait", npc["id"], hud.call("_npc_portrait_texture", String(npc["name"])), "res://assets/sprites/npcs/motion_v3/portrait_")
	for enemy_id: String in DataRegistry.enemies:
		var enemy: CharacterBody2D = ENEMY.new()
		enemy.setup(enemy_id, DataRegistry.get_enemy(enemy_id), player)
		add_child(enemy)
		enemy.set_physics_process(false)
		enemy.call("_update_presentation")
		_note("enemy", enemy_id, (enemy.get("_sprite") as Sprite2D).texture, "res://assets/sprites/enemies/motion_v3/")
	var rig: Node2D = RIG.new()
	add_child(rig)
	_expect(bool(rig.call("setup")), "the knight's rig loads")
	var motion: RefCounted = rig.get("motion")
	for clip_id: String in motion.get("clips"):
		if not clip_id.begins_with("weapon/"):
			_note("knight", clip_id, motion.call("_texture", String(motion.get("clips")[clip_id].get("page", "main"))), "res://assets/sprites/player/motion_v4/")
	for item_id: String in DataRegistry.equipment:
		var slot := String(DataRegistry.get_equipment(item_id).get("slot", ""))
		_note("icon", item_id, LOADER.item_icon(item_id), "res://assets/sprites/items/drywell/")
		if slot in ["weapon", "ranged"]:
			var held: Array = (motion.get("clips") as Dictionary).keys().filter(func(id: String) -> bool: return id.begins_with("weapon/%s/" % item_id))
			_expect(not held.is_empty(), item_id + " is drawn in the hand")
			for clip_id: String in held:
				_note("held", clip_id.trim_prefix("weapon/"), motion.call("_texture", String(motion.get("clips")[clip_id].get("page", "main"))), "res://assets/sprites/player/motion_v4/weapon_" + item_id)
	for route_id: String in DataRegistry.wasteland_routes:
		_note("landmark", route_id, WORLD_PROP.landmark_texture(String(DataRegistry.get_wasteland_route(route_id).get("landmark_prop", ""))), "res://assets/")
	var score: Node = AudioManager.score
	var folder := "res://assets/audio/score/"
	for cue: String in score.CUES:
		score.call("play_cue", cue)
		var deck: AudioStreamPlayer = score.get("_decks")[int(score.get("_active"))]
		var sync := deck.stream as AudioStreamSynchronized
		_expect(deck.playing and sync != null and sync.stream_count == score.CUES[cue].size(), cue + " plays every stem")
		var length := -1.0
		for index in sync.stream_count:
			var stem := sync.get_sync_stream(index)
			_note("music", "%s/%d" % [cue, index], stem, folder)
			_expect(length < 0.0 or absf(stem.get_length() - length) < 0.001, cue + " stems stay in step")
			length = stem.get_length()
	for region: String in score.AMBIENCE:
		_note("ambience", region, score.call("load_stream", score.AMBIENCE[region], true), folder)
	for sting: String in ["death", "return", "boss_intro", "boss_felled", "contract", "discovery", "region"]:
		_note("sting", sting, score.call("load_stream", "sting_" + sting), folder)
	for effect: String in AudioManager.RECORDED:
		for take in range(1, 4):
			_note("effect", "%s/%d" % [effect, take], score.call("load_stream", "%s_%d" % [AudioManager.RECORDED[effect][0], take]), folder)
	AudioManager.stop_all()
	var arguments := OS.get_cmdline_user_args()
	var output := arguments[arguments.find("--qa-output") + 1] if arguments.has("--qa-output") else "user://qa"
	DirAccess.make_dir_recursive_absolute(output)
	var file := FileAccess.open(output.path_join("asset-audit.json"), FileAccess.WRITE)
	file.store_string(JSON.stringify({"used": used, "failures": failures}, "\t"))
	file.close()
	for failure in failures:
		push_error("[FAIL] " + failure)
	print("[AUDIT] checked=%d files=%d failures=%d" % [used.size(), used.values().reduce(func(seen: Dictionary, path: String) -> Dictionary: seen[path] = true; return seen, {}).size(), failures.size()])
	get_tree().quit(0 if failures.is_empty() else 1)
