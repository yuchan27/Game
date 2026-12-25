extends Control
## The knight as he is equipped right now, turning slowly. Uses the same body and weapon art
## as the field, so what the page lists is what he holds.

const RIG := preload("res://scripts/components/PlayerMotionRig.gd")
const HEAVY := ["melee_axe", "breaker_hammer"]
const TURN := 0.42

var _rig: RIG
var _angle := PI * 0.36


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	clip_contents = true
	_rig = RIG.new()
	add_child(_rig)
	if not _rig.setup():
		_rig.queue_free()
		_rig = null


func is_available() -> bool:
	return _rig != null


func _process(delta: float) -> void:
	if _rig == null or not is_visible_in_tree():
		return
	_angle = wrapf(_angle + delta * TURN, 0.0, TAU)
	var weapon := String(GameState.equipment.get("weapon", "rust_blade"))
	_rig.scale = Vector2.ONE * 2.0
	_rig.position = Vector2(size.x * 0.5, size.y - 10.0)
	_rig.snap_to(_angle)
	_rig.advance(delta, {"weapon": weapon, "family": "heavy" if weapon in HEAVY else "blade", "action": "", "aim": Vector2.from_angle(_angle), "aiming": true})
