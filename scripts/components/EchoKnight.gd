extends "res://scripts/components/Enemy.gd"
## What the well leaves behind: the knight's last death, kneeling where he fell. Put it to
## rest and half of what that journey lost comes back.

const RIG_SCRIPT := preload("res://scripts/components/PlayerMotionRig.gd")
const WAKE_DISTANCE := 215.0
const RISE_SECONDS := 1.0
const KNEEL_FRAME := 0.42
const FALL_SECONDS := 1.5
const SHADE := Color(0.34, 0.60, 0.66, 0.94)
const WINDUP := 0.38
const FOLLOW_THROUGH := 0.44

var _rig: RIG_SCRIPT
var _dormant := true
var _rising := 0.0
var _swing := 0
var _rig_last := Vector2.ZERO


func embody(player: Node2D) -> void:
	var level: int = GameState.level
	setup("echo_knight", {
		"name": "殘影", "type": "melee", "hp": 78 + level * 16, "speed": 104 + mini(level, 10) * 2,
		"damage": 11 + level * 2, "drop_table": {}, "rare_drop_table": {}
	}, player)
	contact_range = 78.0
	max_stance = 64.0
	stance = max_stance


func _ready() -> void:
	super()
	_sprite.visible = false
	_rig = RIG_SCRIPT.new()
	_rig.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_rig.position.y = 18.0
	add_child(_rig)
	if not _rig.setup():
		_sprite.visible = true
		_rig.queue_free()
		_rig = null
	_rig_last = global_position
	set_meta("map_label", "你的殘影")
	set_meta("map_marker", "boss")
	_health_bar.position.y = -96.0
	_pose(0.016)


func _physics_process(delta: float) -> void:
	if is_dead:
		return
	if _dormant:
		if is_instance_valid(target) and global_position.distance_to(target.global_position) < WAKE_DISTANCE:
			_wake()
		_pose(delta)
		return
	if _rising > 0.0:
		_rising -= delta
		if is_instance_valid(target):
			_update_facing(target.global_position - global_position)
		_pose(delta)
		return
	super(delta)
	_pose(delta)


func _wake() -> void:
	_dormant = false
	_is_alerted = true
	_rising = RISE_SECONDS
	AudioManager.play_sfx("getup")
	GameState.notify("你認得那身甲。")


func take_damage(amount: int, melee := false) -> void:
	if _dormant:
		_wake()
	super(amount, melee)


func _begin_attack(kind: String, direction: Vector2) -> void:
	super(kind, direction)
	windup_duration = WINDUP
	windup_timer = WINDUP
	attack_cooldown = 1.25
	_swing = 1 - _swing


func _resolve_attack() -> void:
	super()
	recovery_timer = FOLLOW_THROUGH
	AudioManager.play_sfx("sword_swing")


func _pose(delta: float) -> void:
	if _rig == null:
		return
	var travel := global_position - _rig_last
	_rig_last = global_position
	var action := ""
	var progress := 0.0
	if is_dead:
		return
	if _dormant or _rising > 0.0:
		action = "dead"
		progress = KNEEL_FRAME * (1.0 if _dormant else smoothstep(0.0, 1.0, _rising / RISE_SECONDS))
	elif broken_timer > 0.0:
		action = "dead"
		progress = KNEEL_FRAME * clampf(minf((BROKEN_SECONDS - broken_timer) / 0.25, broken_timer / 0.3), 0.0, 1.0)
	elif not pending_attack.is_empty():
		action = "slash_a" if _swing == 0 else "slash_b"
		progress = 0.40 * (1.0 - windup_timer / WINDUP)
	elif recovery_timer > 0.0:
		action = "slash_a" if _swing == 0 else "slash_b"
		progress = lerpf(0.40, 0.9999, 1.0 - recovery_timer / FOLLOW_THROUGH)
	elif stagger_timer > 0.0 or _hit_flash_timer > 0.0:
		action = "hit"
		progress = 1.0 - _hit_flash_timer / 0.12
	_rig.modulate = SHADE.lerp(Color(1.4, 1.5, 1.5), clampf(_hit_flash_timer / 0.12, 0.0, 1.0) * 0.6)
	_rig.advance(delta, {"family": "blade", "action": action, "progress": clampf(progress, 0.0, 0.9999), "aim": facing_direction, "aiming": true, "travel": travel, "sprinting": false})


func _die(_melee: bool) -> void:
	if is_dead:
		return
	is_dead = true
	pending_attack = ""
	queue_redraw()
	remove_from_group("enemy")
	remove_from_group("map_enemy")
	_health_bar.visible = false
	set_physics_process(false)
	for child in get_children():
		if child is CollisionShape2D:
			child.set_deferred("disabled", true)
	AudioManager.play_sfx("enemy_death")
	GameState.record_enemy_defeated(false, "")
	var regained: String = GameState.reclaim_echo()
	GameState.notify("他跪下，把東西還給你：%s" % regained if not regained.is_empty() else "他跪下，不再起來。")
	var tween := create_tween()
	if _rig != null:
		tween.tween_method(func(t: float) -> void: _rig.advance(0.016, {"family": "blade", "action": "dead", "progress": t, "aim": facing_direction}), 0.05, 0.9999, FALL_SECONDS)
	tween.tween_property(self, "modulate:a", 0.0, 1.6)
	tween.finished.connect(queue_free)
