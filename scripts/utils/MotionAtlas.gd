extends RefCounted
## Reads the v3 motion contract: named clips of trimmed cells sharing one ground origin.
## A cell is [x, y, w, h, ox, oy, ...anchors]; ox/oy place its top-left relative to that origin.

const ASSET_LOADER := preload("res://scripts/utils/RuntimeAssetLoader.gd")
static var _cache: Dictionary = {}

var facings := 0
var clips: Dictionary = {}
var _pages: Dictionary = {}
var _deferred: Dictionary = {} # Weapon pages: only what is in hand occupies memory.


static func load_motion(json_path: String, section := "") -> RefCounted:
	var key := json_path + "|" + section
	if not _cache.has(key):
		var atlas: RefCounted = (load("res://scripts/utils/MotionAtlas.gd") as GDScript).new()
		_cache[key] = atlas if bool(atlas.call("_read", json_path, section)) else null
	return _cache[key]


func _read(json_path: String, section: String) -> bool:
	if not FileAccess.file_exists(json_path):
		return false
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(json_path))
	if not parsed is Dictionary or int(parsed.get("version", 0)) not in [3, 4]:
		return false
	facings = int(parsed.get("facings", 0))
	var source: Dictionary = parsed
	var page_files: Dictionary = parsed.get("pages", {})
	if not section.is_empty():
		source = parsed.get("enemies", {}).get(section, {})
		page_files = source.get("pages", {"main": source.get("page", "")})
	var folder := json_path.get_base_dir()
	for page_id in page_files:
		if String(page_id).begins_with("weapon"):
			_deferred[page_id] = folder.path_join(String(page_files[page_id]))
			continue
		var texture := ASSET_LOADER.load_png(folder.path_join(String(page_files[page_id])))
		if texture == null:
			return false
		_pages[page_id] = texture
	for clip_id in source.get("clips", {}):
		var clip: Dictionary = source["clips"][clip_id]
		var cells: Array = clip.get("cells", [])
		var page := String(clip.get("page", "main"))
		var page_size: Vector2 = _pages[page].get_size() if _pages.has(page) else (Vector2(4096, 4096) if _deferred.has(page) else Vector2.ZERO)
		if cells.size() != facings or not _cells_are_valid(cells, int(clip.get("frames", 0)), page_size):
			push_warning("Motion clip skipped: %s in %s" % [clip_id, json_path])
			continue
		clips[clip_id] = clip
	return facings > 0 and not clips.is_empty()


func _cells_are_valid(cells: Array, frame_count: int, page_size: Vector2) -> bool:
	if frame_count <= 0:
		return false
	var bounds := Rect2(Vector2.ZERO, page_size)
	for row: Variant in cells:
		if not row is Array or row.size() != frame_count:
			return false
		for cell: Variant in row:
			if not cell is Array or cell.size() < 6 or not bounds.encloses(Rect2(cell[0], cell[1], cell[2], cell[3])):
				return false
	return true


func has_clip(clip_id: String) -> bool:
	return clips.has(clip_id)


func _texture(page: String) -> Texture2D:
	if not _pages.has(page) and _deferred.has(page):
		_pages[page] = ASSET_LOADER.load_png(_deferred[page])
	return _pages.get(page)


## Loads the pages of one clip family ahead of its first frame.
func prepare(prefix: String) -> void:
	for clip_id: String in clips:
		if clip_id.begins_with(prefix):
			_texture(String(clips[clip_id].get("page", "main")))


func frame_count(clip_id: String) -> int:
	return int(clips[clip_id]["frames"])


## Facing nearest to a screen angle. The current facing is kept until the angle is clearly
## inside its neighbour, so an aim resting on a boundary cannot flicker between two views.
func facing_for_angle(angle: float, current := -1) -> int:
	var step := TAU / float(facings)
	if current >= 0 and absf(angle_difference(float(current) * step, angle)) < step * 0.62:
		return current
	return posmod(roundi(angle / step), facings)


func apply(sprite: Sprite2D, clip_id: String, facing: int, frame: int) -> Array:
	var clip: Dictionary = clips[clip_id]
	var cell: Array = clip["cells"][facing][clampi(frame, 0, int(clip["frames"]) - 1)]
	sprite.texture = _texture(String(clip.get("page", "main")))
	sprite.visible = float(cell[2]) > 0.0
	sprite.region_rect = Rect2(cell[0], cell[1], cell[2], cell[3])
	sprite.offset = Vector2(cell[4], cell[5])
	return cell


func bob(clip_id: String, frame: int) -> float:
	var values: Array = clips[clip_id].get("bob", [])
	return float(values[frame % values.size()]) if not values.is_empty() else 0.0


static func make_sprite(node_name: String) -> Sprite2D:
	var sprite := Sprite2D.new()
	sprite.name = node_name
	sprite.centered = false
	sprite.region_enabled = true
	sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	return sprite
