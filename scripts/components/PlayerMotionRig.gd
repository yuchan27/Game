extends Node2D
## Composites R-17 from independent cape, leg and upper-body layers. Legs follow travel,
## the torso follows the aim, so attacks never interrupt footwork. Presentation only:
## collision, damage timing and aim all stay in Player.gd.

const MotionAtlas := preload("res://scripts/utils/MotionAtlas.gd")
const MOTION_PATH := "res://assets/sprites/player/motion_v3/r17_motion_v3.json"
## Version 4 draws every weapon as its own layer over an empty-handed body.
const ARMED_PATH := "res://assets/sprites/player/motion_v4/r17_motion_v4.json"
const LEG_TURN_SPEED := 15.0
const TORSO_TURN_SPEED := 26.0
const MAX_TWIST := 1.45
const TRAIL_SECONDS := 0.13
const TRAIL_WINDOW := Vector2(0.30, 0.66)
const BACKPEDAL_ENTER := 1.95
const BACKPEDAL_EXIT := 1.70
const WALK_CYCLE := 112.0
const RUN_CYCLE := 150.0
const REQUIRED_CLIPS := ["legs/idle", "legs/walk", "cape/idle", "cape/move", "upper/blade/idle", "upper/blade/move", "upper/blade/slash_a"]

var motion: MotionAtlas
var phase := 0.0
var leg_angle := 0.0
var torso_angle := 0.0
var backpedal := false
var hand := Vector2(0, -52)
var tip := Vector2(30, -52)
var active_clips := {"legs": "", "cape": "", "upper": "", "full": ""}

var _cape: Sprite2D
var _legs: Sprite2D
var _upper: Sprite2D
var _full: Sprite2D
var _weapon: Sprite2D
var _weapon_id := ""
var _leg_facing := -1
var _torso_facing := -1
var _clock := 0.0
var _order_key := ""
var _speed_blend := 0.0
var trail_color := Color(0.93, 0.89, 0.78)
var _trail: Array[Dictionary] = []


func setup() -> bool:
	motion = MotionAtlas.load_motion(ARMED_PATH)
	if motion == null:
		motion = MotionAtlas.load_motion(MOTION_PATH)
	if motion == null:
		return false
	for clip_id: String in REQUIRED_CLIPS:
		if not motion.has_clip(clip_id):
			motion = null
			return false
	_cape = MotionAtlas.make_sprite("Cape")
	_legs = MotionAtlas.make_sprite("Legs")
	_upper = MotionAtlas.make_sprite("Upper")
	_full = MotionAtlas.make_sprite("Full")
	_weapon = MotionAtlas.make_sprite("Weapon")
	for layer: Sprite2D in [_cape, _legs, _upper, _full, _weapon]:
		add_child(layer)
	_weapon.visible = false
	return true


## The first shot must leave the barrel, not wherever the previous weapon's tip was drawn.
func ready_shot(angle: float, item_id := "") -> void:
	if not item_id.is_empty():
		hold(item_id)
	torso_angle = angle
	_torso_facing = -1
	_draw_upper({"family": "rifle", "progress": 0.0}, "fire", false, false)


## The weapon in hand is the equipped item itself, not a stand-in for its family.
func hold(item_id: String) -> void:
	if item_id == _weapon_id:
		return
	_weapon_id = item_id
	motion.prepare("weapon/%s/" % item_id)


func _draw_weapon(clip: String, facing: int, frame: int, at: Vector2) -> Array:
	var layer := "weapon/%s/%s" % [_weapon_id, clip.replace("full/", "full_") if clip.begins_with("full/") else clip.get_slice("/", 2)]
	if not motion.has_clip(layer):
		_weapon.visible = false
		return []
	_weapon.position = at
	return motion.apply(_weapon, layer, facing, frame)


func snap_to(angle: float) -> void:
	leg_angle = angle
	torso_angle = angle
	_leg_facing = -1
	_torso_facing = -1


## pose: family, action, progress (0..1), aim (Vector2), aiming (bool), travel (Vector2 px
## actually moved this tick), sprinting (bool), recoil (0..1), turn_rate (optional).
func advance(delta: float, pose: Dictionary) -> void:
	var strain := float(pose.get("strain", 0.0))
	_clock += delta * (1.0 + strain * 1.1) # A failing frame labours for breath.
	hold(String(pose.get("weapon", _weapon_id)))
	var action := String(pose.get("action", ""))
	var travel: Vector2 = pose.get("travel", Vector2.ZERO)
	var speed := travel.length() / maxf(delta, 0.0001)
	var moving := speed > 20.0
	_speed_blend = move_toward(_speed_blend, 1.0 if moving else 0.0, delta * 9.0)
	var aim_angle: float = (pose.get("aim", Vector2.RIGHT) as Vector2).angle()
	if action == "knockdown":
		var t := float(pose.get("progress", 0.0))
		if motion.has_clip("full/knockdown") and motion.has_clip("full/getup"):
			_advance_full("knockdown" if t < 0.58 else "getup", aim_angle, t / 0.58 if t < 0.58 else (t - 0.58) / 0.42)
		else: # Fall with the collapse clip, lie still, then rise through it backwards.
			_advance_full("dead", aim_angle, clampf(minf(t / 0.26, (1.0 - t) / 0.42), 0.0, 0.9999))
		return
	if action in ["dodge", "dead", "critical"]:
		_advance_full(action, aim_angle, float(pose.get("progress", 0.0)))
		return
	_full.visible = false
	active_clips["full"] = ""
	for layer: Sprite2D in [_cape, _legs, _upper]:
		layer.visible = true
	if action in ["hit", "hit_back"] and motion.has_clip("legs/stagger"):
		moving = false # The shove moves the body; the feet only try to catch it.
	_turn(delta, travel, moving, aim_angle, bool(pose.get("aiming", false)))
	var running := bool(pose.get("sprinting", false)) and moving and not bool(pose.get("aiming", false)) and motion.has_clip("legs/run")
	_draw_legs(travel, moving, running, float(pose.get("progress", 0.0)) if action in ["hit", "hit_back"] else -1.0)
	_draw_upper(pose, action, moving, running)
	_record_trail(delta, action, float(pose.get("progress", 0.0)))


func _turn(delta: float, travel: Vector2, moving: bool, aim_angle: float, aiming: bool) -> void:
	var travel_angle := travel.angle() if moving else leg_angle
	if not aiming:
		aim_angle = travel_angle if moving else aim_angle
	torso_angle = rotate_toward(torso_angle, aim_angle, _turn_step(torso_angle, aim_angle, TORSO_TURN_SPEED, delta))
	var twist := absf(angle_difference(aim_angle, travel_angle))
	backpedal = moving and aiming and twist > (BACKPEDAL_EXIT if backpedal else BACKPEDAL_ENTER)
	var leg_target := aim_angle
	if moving:
		leg_target = travel_angle + (PI if backpedal else 0.0)
	leg_angle = rotate_toward(leg_angle, leg_target, _turn_step(leg_angle, leg_target, LEG_TURN_SPEED, delta))
	# A waist only turns so far; past that the feet follow the torso.
	var over := angle_difference(leg_angle, torso_angle)
	if absf(over) > MAX_TWIST:
		leg_angle += over - signf(over) * MAX_TWIST


# Quarter turns settle in about five ticks and reversals stay under a tenth of a second.
func _turn_step(from: float, to: float, rate: float, delta: float) -> float:
	return (rate + absf(angle_difference(from, to)) * 9.0) * delta


func _draw_legs(travel: Vector2, moving: bool, running: bool, stagger := -1.0) -> void:
	var clip := "legs/idle"
	if moving:
		clip = "legs/run" if running else "legs/walk"
		var cycle := float(motion.clips[clip].get("stride", RUN_CYCLE if running else WALK_CYCLE))
		phase = fposmod(phase + travel.length() / cycle * (-1.0 if backpedal else 1.0), 1.0)
	elif _speed_blend > 0.0:
		clip = "legs/walk" # Hold the last contact briefly instead of snapping to attention.
	if stagger >= 0.0 and motion.has_clip("legs/stagger"):
		clip = "legs/stagger"
	active_clips["legs"] = clip
	_leg_facing = motion.facing_for_angle(leg_angle, _leg_facing)
	var count := motion.frame_count(clip)
	var frame := int((stagger if clip == "legs/stagger" else phase) * count) % count
	motion.apply(_legs, clip, _leg_facing, frame)
	var bob := motion.bob(clip, frame)
	_upper.position.y = bob
	_cape.position.y = bob


func _draw_upper(pose: Dictionary, action: String, moving: bool, running: bool) -> void:
	var family := String(pose.get("family", "blade"))
	_torso_facing = motion.facing_for_angle(torso_angle, _torso_facing)
	var clip := _upper_clip(family, action, moving)
	active_clips["upper"] = clip
	var frame := _frame_for(clip, action, float(pose.get("progress", 0.0)), moving)
	var cell := motion.apply(_upper, clip, _torso_facing, frame)
	var forward := Vector2.from_angle(torso_angle)
	var kick := forward * -4.0 * float(pose.get("recoil", 0.0)) if not clip.ends_with("/fire") else Vector2.ZERO
	_upper.position.x = roundf(kick.x)
	_upper.position.y = roundf(_upper.position.y + kick.y * 0.6)
	var armed := _draw_weapon(clip, _torso_facing, frame, _upper.position)
	if armed.size() >= 10 and float(armed[2]) > 0.0:
		cell = armed
	if cell.size() >= 10:
		hand = _upper.position + Vector2(cell[6], cell[7])
		tip = _upper.position + Vector2(cell[8], cell[9])
	var cape_clip := "cape/idle"
	if moving:
		cape_clip = "cape/run" if running and motion.has_clip("cape/run") else "cape/move"
	active_clips["cape"] = cape_clip
	motion.apply(_cape, cape_clip, _torso_facing, _loop_frame(cape_clip, moving, 7.0))
	# Facing the viewer the cape hangs behind the legs; facing away it covers the back.
	var facing_away := sin(torso_angle) < -0.12
	_order_layers(facing_away)


# The ribbon follows the blade the sprites actually show. Between two frames the tip is
# swept around the shoulder, so a fast cut still reads as one curve.
func _record_trail(delta: float, action: String, progress: float) -> void:
	for mark: Dictionary in _trail:
		mark["age"] += delta
	_trail = _trail.filter(func(mark: Dictionary) -> bool: return float(mark["age"]) < TRAIL_SECONDS)
	if action.begins_with("slash") and progress > TRAIL_WINDOW.x and progress < TRAIL_WINDOW.y:
		var pivot := Vector2(0, -52)
		var arm := tip - pivot
		if not _trail.is_empty():
			var last: Vector2 = _trail[-1]["arm"]
			var sweep := angle_difference(last.angle(), arm.angle())
			var steps := clampi(int(absf(sweep) / 0.16), 0, 12)
			for step in range(1, steps + 1):
				var t := float(step) / float(steps + 1)
				_trail.append({"arm": Vector2.from_angle(last.angle() + sweep * t) * lerpf(last.length(), arm.length(), t), "age": delta * (1.0 - t)})
		_trail.append({"arm": arm, "age": 0.0})
	queue_redraw()


func _draw() -> void:
	var pivot := Vector2(0, -52)
	for index in range(1, _trail.size()):
		var a: Vector2 = _trail[index - 1]["arm"]
		var b: Vector2 = _trail[index]["arm"]
		if a.distance_to(b) < 0.8:
			continue
		var fade := 1.0 - float(_trail[index]["age"]) / TRAIL_SECONDS
		for band: Array in [[0.56, 0.30], [0.82, 0.55], [0.95, 0.95]]:
			var quad := PackedVector2Array([pivot + a * float(band[0]), pivot + a, pivot + b, pivot + b * float(band[0])])
			if not Geometry2D.triangulate_polygon(quad).is_empty():
				draw_colored_polygon(quad, Color(trail_color.lerp(Color.WHITE, float(band[0]) - 0.5), fade * float(band[1])))


# Tree order, not z_index, keeps the whole body in one y-sorted layer of the world.
func _order_layers(facing_away: bool) -> void:
	var key := str(facing_away)
	if key == _order_key:
		return
	_order_key = key
	var order: Array[Node] = [_cape, _legs, _upper, _weapon]
	if facing_away: # The cape was a holdout when the weapon was rendered, so it may lie on top.
		order = [_legs, _upper, _cape, _weapon]
	for index in order.size():
		move_child(order[index], index)


func _upper_clip(family: String, action: String, moving: bool) -> String:
	var candidates: Array[String] = []
	if not action.is_empty():
		candidates.append("upper/%s/%s" % [family, action])
		if action == "hit_back":
			candidates.append("upper/%s/hit" % family)
	if family == "rifle":
		candidates.append("upper/rifle/%s" % ("move" if moving else "aim"))
	candidates.append("upper/%s/%s" % [family, "move" if moving else "idle"])
	for clip in candidates:
		if motion.has_clip(clip):
			return clip
	return "upper/blade/move" if moving else "upper/blade/idle"


func _frame_for(clip: String, action: String, progress: float, moving: bool) -> int:
	if not action.is_empty() and (clip.ends_with("/" + action) or (action == "hit_back" and clip.ends_with("/hit"))):
		return mini(int(progress * motion.frame_count(clip)), motion.frame_count(clip) - 1)
	return _loop_frame(clip, moving, 5.0)


func _loop_frame(clip: String, moving: bool, idle_fps: float) -> int:
	var count := motion.frame_count(clip)
	return int(phase * count) % count if moving else int(_clock * idle_fps) % count


func _advance_full(action: String, aim_angle: float, progress: float) -> void:
	var clip := "full/" + action
	if not motion.has_clip(clip):
		return
	for layer: Sprite2D in [_cape, _legs, _upper]:
		layer.visible = false
	_full.visible = true
	active_clips["full"] = clip
	snap_to(aim_angle)
	_torso_facing = motion.facing_for_angle(aim_angle)
	var count := motion.frame_count(clip)
	var frame := mini(int(progress * count), count - 1)
	motion.apply(_full, clip, _torso_facing, frame)
	_draw_weapon(clip, _torso_facing, frame, _full.position)
