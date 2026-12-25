extends RefCounted
## Player preferences. Stored apart from the save file, so they never affect a journey.

const PATH := "user://settings.cfg"
const DEFAULTS := {"master": 80.0, "music": 70.0, "sfx": 80.0, "shake": 100.0, "fullscreen": false, "camera_lead": true}
const MUSIC_BASE_DB := -5.0
const SFX_BASE_DB := -3.0

static var values: Dictionary = {}


static func value(key: String) -> Variant:
	if values.is_empty():
		_load()
	return values.get(key, DEFAULTS.get(key))


static func shake_scale() -> float:
	return float(value("shake")) / 100.0


static func change(key: String, next: Variant) -> void:
	if values.is_empty():
		_load()
	values[key] = next
	var file := ConfigFile.new()
	for name: String in values:
		file.set_value("settings", name, values[name])
	file.save(PATH)
	apply()


static func apply() -> void:
	AudioServer.set_bus_volume_db(0, _to_db(float(value("master")), 2.0))
	AudioManager.music_volume_db = _to_db(float(value("music")), MUSIC_BASE_DB)
	AudioManager.sfx_volume_db = _to_db(float(value("sfx")), SFX_BASE_DB)
	if is_instance_valid(AudioManager.music_player):
		AudioManager.music_player.volume_db = AudioManager.music_volume_db
	if DisplayServer.get_name() == "headless":
		return
	var is_full := DisplayServer.window_get_mode() in [DisplayServer.WINDOW_MODE_FULLSCREEN, DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN]
	if is_full != bool(value("fullscreen")):
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if bool(value("fullscreen")) else DisplayServer.WINDOW_MODE_WINDOWED)


static func _to_db(percent: float, base_db: float) -> float:
	return -80.0 if percent <= 0.5 else base_db + linear_to_db(percent / 100.0)


static func _load() -> void:
	values = DEFAULTS.duplicate()
	var file := ConfigFile.new()
	if file.load(PATH) != OK:
		return
	for key: String in DEFAULTS:
		var stored: Variant = file.get_value("settings", key, DEFAULTS[key])
		if typeof(stored) == typeof(DEFAULTS[key]):
			values[key] = stored
