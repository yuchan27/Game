extends Node
## Plays the Dry Well Knight score. A cue is one or more stems of identical length that start
## together, so exploration becomes battle by moving volumes instead of changing the song.
## Everything degrades to silence when a file is missing; AudioManager then uses older music.

const FOLDER := "res://assets/audio/score/"
const CUES := {
	"title": ["title"],
	"prologue": ["prologue"],
	"village": ["village_0", "village_1", "village_2"],
	"guild": ["guild"],
	"scrap_highway": ["highway_explore", "highway_combat"],
	"toxic_marsh": ["marsh_explore", "marsh_combat"],
	"crystal_scar": ["crystal_explore", "crystal_combat"],
	"old_factory": ["factory_explore", "factory_combat"],
	"ruined_metropolis": ["metropolis_explore", "metropolis_combat"],
	"underground_facility": ["facility_explore", "facility_combat"],
	"boss": ["boss_1", "boss_2"],
	"ending": ["ending"]
}
const AMBIENCE := {
	"village": "amb_village", "scrap_highway": "amb_wind_road", "toxic_marsh": "amb_marsh",
	"crystal_scar": "amb_crystal", "old_factory": "amb_furnace",
	"ruined_metropolis": "amb_city_wind", "underground_facility": "amb_deep_water"
}
const ONE_SHOT := ["ending"]
const SILENT_DB := -60.0
const FADE_SECONDS := 2.6
const RISE := 0.9 # Battle arrives within a second and lets go slowly.
const FALL := 0.16
const DANGER_HEARING := 440.0
const BOSS_HEARING := 820.0
const OPEN_CUTOFF := 20500.0
const FAINT_CUTOFF := 620.0

var cue := ""
var tension := 0.0
var _wanted_tension := 0.0
var _layers := 0
var _boss_stage := 0
var _home_cue := ""
var _rest := 0.0
var _duck := 0.0
var _faint := 0.0
var _decks: Array[AudioStreamPlayer] = []
var _levels: Array[float] = [0.0, 0.0]
var _active := 0
var _ambience: AudioStreamPlayer
var _ambience_id := ""
var _sting: AudioStreamPlayer
var _filter: AudioEffectLowPassFilter
var _cache: Dictionary = {}
var _listen := 0.0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	if AudioServer.get_bus_index("Score") < 0:
		AudioServer.add_bus()
		AudioServer.set_bus_name(AudioServer.bus_count - 1, "Score")
	var bus := AudioServer.get_bus_index("Score")
	if AudioServer.get_bus_effect_count(bus) == 0:
		AudioServer.add_bus_effect(bus, AudioEffectLowPassFilter.new())
	_filter = AudioServer.get_bus_effect(bus, 0)
	_filter.cutoff_hz = OPEN_CUTOFF
	for index in 2:
		_decks.append(_make_player("Score"))
	_ambience = _make_player("Score")
	_sting = _make_player("Master")
	GameState.feedback_requested.connect(_on_feedback)
	GameState.expedition_settled.connect(_on_expedition_settled)


func _make_player(bus: String) -> AudioStreamPlayer:
	var player := AudioStreamPlayer.new()
	player.bus = bus
	player.volume_db = SILENT_DB
	add_child(player)
	return player


func has_file(id: String) -> bool:
	return not _path(id).is_empty()


func _path(id: String) -> String:
	for extension: String in [".ogg", ".wav"]:
		if ResourceLoader.exists(FOLDER + id + extension) or FileAccess.file_exists(FOLDER + id + extension):
			return FOLDER + id + extension
	return ""


func load_stream(id: String, looped := false) -> AudioStream:
	if _cache.has(id):
		return _cache[id]
	var path := _path(id)
	if path.is_empty():
		_cache[id] = null # Ask the disk once, not on every blow.
		return null
	var stream: AudioStream = load(path) if ResourceLoader.exists(path) else null
	if stream == null:
		stream = AudioStreamOggVorbis.load_from_file(path) if path.ends_with(".ogg") else AudioStreamWAV.load_from_file(path)
	if stream is AudioStreamOggVorbis:
		stream.loop = looped
	_cache[id] = stream
	return stream


## Returns false when the cue has no recorded stem, so the caller can fall back.
func play_cue(id: String) -> bool:
	if not CUES.has(id) or not has_file(CUES[id][0]):
		return false
	_home_cue = id if id != "boss" else _home_cue
	if id != "boss":
		_boss_stage = 0
	if cue == id:
		return true
	cue = id
	var sync := AudioStreamSynchronized.new()
	var stems: Array = CUES[id].filter(func(stem: String) -> bool: return has_file(stem))
	sync.stream_count = stems.size()
	for index in stems.size():
		sync.set_sync_stream(index, load_stream(stems[index], id not in ONE_SHOT))
		sync.set_sync_stream_volume(index, 0.0 if index == 0 else SILENT_DB)
	_active = 1 - _active
	_decks[_active].stream = sync
	_decks[_active].play()
	return true


func set_ambience(id: String) -> void:
	var file := String(AMBIENCE.get(id, ""))
	if file == _ambience_id:
		return
	_ambience_id = file
	var stream := load_stream(file, true) if not file.is_empty() else null
	_ambience.stream = stream
	if stream != null:
		_ambience.play()


## 0 walking alone, 1 surrounded. Village cues read it as how much water has come home.
func set_tension(value: float) -> void:
	_wanted_tension = clampf(value, 0.0, 1.0)


func set_water(stage: int) -> void:
	_layers = clampi(stage, 0, 2)


func set_boss(stage: int) -> void:
	if stage == _boss_stage:
		return
	var was_fighting := _boss_stage > 0
	_boss_stage = stage
	if stage > 0:
		play_cue("boss")
	elif was_fighting:
		# The silence after a great enemy falls belongs to the player.
		_rest = 3.2
		cue = ""


## The world narrows when the body is failing: highs leave the score, not the danger sounds.
func set_faint(amount: float) -> void:
	_faint = clampf(amount, 0.0, 1.0)


func sting(id: String) -> bool:
	var stream := load_stream(id)
	if stream == null:
		return false
	_sting.stream = stream
	_sting.play()
	_duck = 1.0
	return true


func silence() -> void:
	for player: AudioStreamPlayer in _decks + [_ambience, _sting]:
		player.stop()
		player.stream = null
	cue = ""
	_ambience_id = ""
	_boss_stage = 0
	_rest = 0.0
	_cache.clear()


## The score hears the world itself: how close the danger is, who leads it, how much life is left.
func _hear_the_world() -> void:
	var player := get_tree().get_first_node_in_group("player") as Node2D
	if player == null or GameState.current_scene_id != "wasteland":
		set_tension(0.0)
		set_faint(0.0)
		if _boss_stage > 0 and GameState.current_scene_id != "wasteland":
			_boss_stage = 0
		set_water(GameState.get_village_water_stage())
		return
	var danger := 0.0
	var boss := 0
	for enemy: Node in get_tree().get_nodes_in_group("enemy"):
		if not enemy is Node2D or bool(enemy.get("is_dead")):
			continue
		var distance := (enemy as Node2D).global_position.distance_to(player.global_position)
		if enemy.is_in_group("boss") and distance < BOSS_HEARING:
			boss = 2 if bool(enemy.get("_enraged")) else 1
		elif distance < DANGER_HEARING:
			danger += 0.55 if danger <= 0.0 else 0.15
	set_tension(danger)
	set_boss(boss)
	var life := float(GameState.hp) / maxf(1.0, GameState.get_max_hp())
	set_faint(clampf((0.32 - life) / 0.24, 0.0, 1.0))


func _on_feedback(kind: String, _strength: float) -> void:
	match kind:
		"player_dead":
			sting("sting_death")
		"boss_felled":
			sting("sting_boss_felled")
		"boss_arrives":
			sting("sting_boss_intro")
		"contract":
			sting("sting_contract")
		"discovery":
			sting("sting_discovery")
		"region":
			if tension < 0.2: # A new name is only worth a chord when it is quiet.
				sting("sting_region")


func _on_expedition_settled(result: Dictionary) -> void:
	if String(result.get("outcome", "")) == "extracted":
		sting("sting_return")


func _process(delta: float) -> void:
	_listen -= delta
	if _listen <= 0.0:
		_listen = 0.2
		_hear_the_world()
	tension = move_toward(tension, _wanted_tension, delta * (RISE if _wanted_tension > tension else FALL))
	if _rest > 0.0:
		_rest -= delta
		if _rest <= 0.0 and not _home_cue.is_empty() and cue.is_empty():
			play_cue(_home_cue)
	_duck = move_toward(_duck, 1.0 if _sting.playing else 0.0, delta * (4.0 if _sting.playing else 0.7))
	var target := OPEN_CUTOFF * pow(FAINT_CUTOFF / OPEN_CUTOFF, _faint)
	_filter.cutoff_hz = lerpf(_filter.cutoff_hz, target, 1.0 - exp(-delta * 3.0))
	var base: float = AudioManager.music_volume_db + AudioManager.master_volume_db + 6.0
	for index in 2:
		var wanted := 1.0 if index == _active and not cue.is_empty() else 0.0
		_levels[index] = move_toward(_levels[index], wanted, delta / (FADE_SECONDS if _rest <= 0.0 else 1.1))
		var deck := _decks[index]
		if _levels[index] <= 0.0 and wanted <= 0.0:
			if deck.playing:
				deck.stop()
			continue
		deck.volume_db = base + linear_to_db(maxf(0.001, sin(_levels[index] * PI * 0.5))) - 9.0 * _duck
	_ambience.volume_db = base - 5.0 - 4.0 * tension
	_sting.volume_db = base + 2.0
	_balance_stems()


func _balance_stems() -> void:
	var sync := _decks[_active].stream as AudioStreamSynchronized
	if sync == null or sync.stream_count < 2:
		return
	match cue:
		"village":
			for index in range(1, sync.stream_count):
				_ease_stem(sync, index, 1.0 if _layers >= index else 0.0)
		"boss":
			_ease_stem(sync, 1, 1.0 if _boss_stage > 1 else 0.0)
			var second := db_to_linear(sync.get_sync_stream_volume(1))
			sync.set_sync_stream_volume(0, linear_to_db(maxf(0.001, sqrt(maxf(0.0, 1.0 - second * second)))))
		_:
			var heat := smoothstep(0.0, 1.0, tension)
			# Each stem is a finished mix, so one hands over to the other at equal power.
			sync.set_sync_stream_volume(0, linear_to_db(maxf(0.001, cos(heat * PI * 0.5))))
			sync.set_sync_stream_volume(1, linear_to_db(maxf(0.001, sin(heat * PI * 0.5))))


func _ease_stem(sync: AudioStreamSynchronized, index: int, wanted: float) -> void:
	var level := db_to_linear(sync.get_sync_stream_volume(index))
	sync.set_sync_stream_volume(index, linear_to_db(maxf(0.001, move_toward(level, wanted, 0.012))))
