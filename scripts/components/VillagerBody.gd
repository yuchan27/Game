extends Sprite2D
## An animated villager drawn from the same motion contract as the enemies. The owner decides
## where to look and whether to speak; walking is read from the ground actually covered.

const MotionAtlas := preload("res://scripts/utils/MotionAtlas.gd")
const MOTION_PATH := "res://assets/sprites/npcs/motion_v3/villagers_motion.json"

var look := Vector2(0.4, 1.0)
var talking := false
var afraid := false
var _motion: MotionAtlas
var _facing := -1
var _clock := 0.0
var _stride := 0.0
var _walking := 0.0
var _last := Vector2.ZERO


## Returns null while the art for this person has not been delivered.
static func create(id: String) -> Sprite2D:
	var atlas: MotionAtlas = MotionAtlas.load_motion(MOTION_PATH, id)
	if atlas == null:
		return null
	var body: Sprite2D = (load("res://scripts/components/VillagerBody.gd") as GDScript).new()
	body._motion = atlas
	body._clock = randf() * 4.0
	body._stride = randf() # Nobody walks in step with the person beside them.
	body.centered = false
	body.region_enabled = true
	body.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	return body


func _ready() -> void:
	_last = global_position
	_present("idle", 0.0)


func _process(delta: float) -> void:
	_clock += delta
	var step := global_position - _last
	_last = global_position
	_walking = 0.12 if step.length() > 0.2 else _walking - delta
	if _walking > 0.0 and _motion.has_clip("move"):
		look = step if step.length() > 0.2 else look
		_stride = fposmod(_stride + step.length() / maxf(1.0, float(_motion.clips["move"].get("stride", 56.0))), 1.0)
		_present("move", _stride)
	elif afraid and _motion.has_clip("fear"):
		_present("fear", minf(0.999, _clock * 2.0))
	elif talking and _motion.has_clip("talk"):
		_present("talk", fposmod(_clock * 0.9, 1.0))
	else:
		_present("idle", fposmod(_clock * 0.42, 1.0))


func _present(clip: String, progress: float) -> void:
	_facing = _motion.facing_for_angle(look.angle(), _facing)
	_motion.apply(self, clip, _facing, int(progress * _motion.frame_count(clip)))
