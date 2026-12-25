extends CharacterBody2D
class_name WastelandEnemy

const PIXEL := preload("res://scripts/utils/PixelArtFactory.gd")
const PICKUP_SCRIPT := preload("res://scripts/components/Pickup.gd")
const DAMAGE_POPUP_SCRIPT := preload("res://scripts/components/DamagePopup.gd")
const HEALTH_BAR_SCRIPT := preload("res://scripts/components/EnemyHealthBar.gd")
const HIT_EFFECT_SCRIPT := preload("res://scripts/components/HitEffect.gd")
const ENEMY_ATLAS_PATH := "res://assets/sprites/enemies/polluted_enemy_six_types.png"
const TARGET_ACQUIRE_RANGE := 720.0
const TARGET_RELEASE_RANGE := 900.0
const HOME_ARRIVAL_RADIUS := 24.0
const MotionAtlas := preload("res://scripts/utils/MotionAtlas.gd")
const MOTION_PATH := "res://assets/sprites/enemies/motion_v3/enemies_motion_v3.json"
const HIT_STOP := 0.06
const SEPARATION_RADIUS := 84.0
const MAX_MELEE_ATTACKERS := 2
const TURN_GAP_FRAMES := 24 # A crowd strikes in turn, so every blow can be answered.
const CORPSE_SECONDS := 3.2
const SLAM_RADIUS := 132.0
const SLAM_COOLDOWN := 4.6
const SLAM_RANGE := 170.0
const VOLLEY_SHOTS := 5
## Posture: sustained pressure breaks a stance and opens the body to one critical strike.
const STANCE := {"melee": 46.0, "fast": 34.0, "ranged": 34.0, "flying": 30.0, "hybrid": 64.0, "heavy": 96.0, "boss": 190.0}
const STANCE_RECOVERY := 13.0
const STANCE_DELAY := 1.6
const BROKEN_SECONDS := 2.1
const CRITICAL_MULTIPLIER := 2.4
const RANGED_STANCE := 0.4
const BLAST_SCRIPT := preload("res://scripts/components/BlastWarning.gd")
const UiKit := preload("res://scripts/ui/UiKit.gd")
## Elite traits change how a fight is approached, not only how long it takes.
const ELITE_TRAITS := {
	"plated": {"prefix": "披鐵的", "hp": 2.6, "speed": 0.92, "damage": 1.15, "color": "8fb3c4"},
	"hasty": {"prefix": "飢餓的", "hp": 1.6, "speed": 1.38, "damage": 1.0, "color": "e6c45c"},
	"volatile": {"prefix": "將裂的", "hp": 1.8, "speed": 1.05, "damage": 1.1, "color": "ee7a3c"},
}
const ELITE_SCALE := 1.18
const BOSS_SCALE := 1.5
static var _directional_art_cache: Dictionary = {}
static var _melee_attackers: Array = []
static var _last_turn_frame := -1000

var enemy_id := "scrap_biter"
var enemy_name := "怪物"
var enemy_type := "melee"
var hp := 24
var max_hp := 24
var speed := 70.0
var damage := 8
var drop_table: Dictionary = {}
var rare_drop_table: Dictionary = {}
var target: Node2D
var attack_cooldown := 0.0
var ranged_cooldown := 0.0
var dash_cooldown := 0.0
var dash_time := 0.0
var contact_range := 42.0
var preferred_distance := 0.0
var ranged_range := 0.0
var ranged_attack_cooldown := 1.4
var can_fire_projectiles := false
var is_dead := false
var _phase := 0.0
var _sprite: Sprite2D
var _health_bar: Node2D
var _base_sprite_pos := Vector2.ZERO
var _base_scale := Vector2.ONE
var knockback_velocity := Vector2.ZERO
var stagger_timer := 0.0
var facing_direction := Vector2.RIGHT
var facing_index := 0
var pending_attack := ""
var windup_timer := 0.0
var windup_duration := 0.0
var recovery_timer := 0.0
var _attack_direction := Vector2.RIGHT
var _hit_flash_timer := 0.0
var _directional_frames: Array = []
var _directional_offsets: Array = []
var _directional_scale := 1.0
var _directional_source := ""
var _spawn_anchor_position := Vector2.ZERO
var _is_alerted := false
var _hit_stop := 0.0
var _separation := Vector2.ZERO
var _separation_tick := 0
var _slam_cooldown := 2.4
var _enraged := false
var _motion: RefCounted
var _motion_facing := -1
var _move_phase := 0.0
var _motion_previous_position := Vector2.ZERO
var _last_attack := ""
var elite_trait := ""
var stance := 46.0
var max_stance := 46.0
var broken_timer := 0.0
var _stance_delay := 0.0
var _view_blocked := false
var _view_check_frame := 0
var _flank_side := 1.0

func setup(id: String, data: Dictionary, player_ref: Node2D) -> void:
	enemy_id = id
	enemy_name = String(data.get("name", id))
	enemy_type = String(data.get("type", "melee"))
	hp = int(data.get("hp", 24))
	max_hp = hp
	speed = float(data.get("speed", 70.0))
	damage = int(data.get("damage", 8))
	drop_table = data.get("drop_table", {})
	rare_drop_table = data.get("rare_drop_table", {})
	target = player_ref
	max_stance = float(STANCE.get(enemy_type, 46.0))
	stance = max_stance
	_configure_behavior()

## The road decides how strong its creatures are. Call between setup() and entering the tree.
func strengthen(threat: Dictionary) -> void:
	max_hp = roundi(max_hp * float(threat.get("hp", 1.0)))
	hp = max_hp
	damage = roundi(damage * float(threat.get("damage", 1.0)))


## Call between setup() and entering the tree.
func make_elite(trait_id: String) -> void:
	if not ELITE_TRAITS.has(trait_id) or enemy_type == "boss":
		return
	var traits: Dictionary = ELITE_TRAITS[trait_id]
	elite_trait = trait_id
	enemy_name = "%s%s" % [traits["prefix"], enemy_name]
	max_hp = int(max_hp * float(traits["hp"]))
	max_stance *= 1.9 if trait_id == "plated" else 1.3
	stance = max_stance
	hp = max_hp
	speed *= float(traits["speed"])
	damage = int(ceil(damage * float(traits["damage"])))


func _ready() -> void:
	_spawn_anchor_position = global_position
	_motion_previous_position = global_position
	_separation_tick = randi() % 6
	_is_alerted = enemy_type == "boss"
	add_to_group("enemy")
	add_to_group("map_enemy")
	set_meta("map_label", enemy_name)
	set_meta("map_marker", "enemy")
	if enemy_type == "boss":
		add_to_group("boss")
		add_to_group("map_boss")
		set_meta("map_marker", "boss")
	var collision := CollisionShape2D.new()
	var shape := CircleShape2D.new()
	shape.radius = 32 if enemy_type == "boss" else 18
	collision.shape = shape
	add_child(collision)
	var shadow := Polygon2D.new()
	shadow.name = "GroundShadow"
	shadow.z_index = -1
	var rx := 42.0 if enemy_type == "boss" else 22.0
	var ry := 14.0 if enemy_type == "boss" else 7.5
	var sy := 24.0 if enemy_type == "boss" else 18.0
	var s_pts := PackedVector2Array()
	for i in range(18):
		var a := float(i) / 18.0 * TAU
		s_pts.append(Vector2(cos(a) * rx, sin(a) * ry + sy))
	shadow.polygon = s_pts
	shadow.color = Color(0.03, 0.02, 0.04, 0.44)
	add_child(shadow)
	_sprite = Sprite2D.new()
	_sprite.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_sprite.texture = _enemy_texture(enemy_type)
	_motion = MotionAtlas.load_motion(MOTION_PATH, enemy_id)
	_load_directional_art()
	_sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	if enemy_type == "boss":
		_sprite.scale = Vector2(1.9, 1.9)
		_sprite.position.y = -14
	_base_sprite_pos = _sprite.position
	_base_scale = _sprite.scale
	add_child(_sprite)
	_update_facing(Vector2.RIGHT)
	_update_presentation()
	_health_bar = HEALTH_BAR_SCRIPT.new()
	_health_bar.setup(116.0 if enemy_type == "boss" else 54.0)
	_health_bar.position = Vector2(0, -90 if enemy_type == "boss" else -54)
	_health_bar.visible = false
	add_child(_health_bar)
	if not elite_trait.is_empty():
		_present_elite(shadow)

func _hold_broken_stance(delta: float) -> void:
	broken_timer -= delta
	_hit_flash_timer = maxf(0.0, _hit_flash_timer - delta)
	knockback_velocity = knockback_velocity.move_toward(Vector2.ZERO, 880.0 * delta)
	velocity = knockback_velocity
	move_and_slide()
	if broken_timer <= 0.0:
		stance = max_stance
		recovery_timer = 0.25
	_update_presentation()
	queue_redraw()


# Returns the damage after posture: a strike into an open stance is critical and closes it.
func _apply_stance(amount: int, melee: bool) -> int:
	if broken_timer > 0.0:
		if not melee:
			return amount
		broken_timer = 0.0
		stance = max_stance
		_stance_delay = STANCE_DELAY
		_hit_stop = 0.15
		AudioManager.play_sfx("crit_hit")
		GameState.request_feedback("critical", 0.30)
		return int(round(amount * CRITICAL_MULTIPLIER))
	_stance_delay = STANCE_DELAY
	stance -= amount * (1.0 if melee else RANGED_STANCE)
	if stance <= 0.0:
		stance = 0.0
		broken_timer = BROKEN_SECONDS
		pending_attack = ""
		windup_timer = 0.0
		dash_time = 0.0
		AudioManager.play_sfx("stance_break")
		GameState.request_feedback("stance_break", 0.16)
	return amount


func _present_elite(shadow: Polygon2D) -> void:
	var tint := Color(String(ELITE_TRAITS[elite_trait]["color"]))
	_sprite.scale *= ELITE_SCALE
	_base_scale = _sprite.scale
	shadow.color = Color(tint, 0.40)
	shadow.scale = Vector2(1.35, 1.35)
	var title := UiKit.over_world(UiKit.label(enemy_name, UiKit.SIZE_CAPTION, tint))
	title.position = Vector2(-60, -84)
	title.size = Vector2(120, 18)
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	add_child(title)
	set_meta("map_marker", "boss")


func _physics_process(delta: float) -> void:
	if is_dead:
		return
	if _hit_stop > 0.0:
		# A struck body holds for a few frames, then takes the knockback.
		_hit_stop -= delta
		_hit_flash_timer = maxf(0.0, _hit_flash_timer - delta)
		_update_presentation()
		_sprite.position.x += 1.5 if int(_hit_stop * 60.0) % 2 == 0 else -1.5
		return
	if broken_timer > 0.0:
		_hold_broken_stance(delta)
		return
	_stance_delay = maxf(0.0, _stance_delay - delta)
	if _stance_delay <= 0.0 and stance < max_stance:
		stance = minf(max_stance, stance + STANCE_RECOVERY * delta)
	_phase += delta * _animation_speed()
	attack_cooldown = maxf(0.0, attack_cooldown - delta)
	ranged_cooldown = maxf(0.0, ranged_cooldown - delta)
	dash_cooldown = maxf(0.0, dash_cooldown - delta)
	dash_time = maxf(0.0, dash_time - delta)
	recovery_timer = maxf(0.0, recovery_timer - delta)
	_slam_cooldown = maxf(0.0, _slam_cooldown - delta)
	_hit_flash_timer = maxf(0.0, _hit_flash_timer - delta)
	if target == null or not is_instance_valid(target):
		pending_attack = ""
		_update_presentation()
		queue_redraw()
		return
	var offset := target.global_position - global_position
	var distance := offset.length()
	stagger_timer = max(0.0, stagger_timer - delta)
	knockback_velocity = knockback_velocity.move_toward(Vector2.ZERO, 880.0 * delta)
	if not _should_chase_target(distance):
		pending_attack = ""
		windup_timer = 0.0
		var home_offset := _spawn_anchor_position - global_position
		if home_offset.length() > HOME_ARRIVAL_RADIUS:
			_update_facing(home_offset)
			velocity = home_offset.normalized() * _current_speed() * 0.65 + knockback_velocity
		else:
			velocity = knockback_velocity
		move_and_slide()
		_update_presentation()
		queue_redraw()
		return
	var desired := _desired_direction(offset, distance)
	if pending_attack.is_empty() and dash_time <= 0.0:
		_update_facing(offset)
	if not pending_attack.is_empty():
		windup_timer = maxf(0.0, windup_timer - delta)
		if windup_timer <= 0.0:
			_resolve_attack()
	var move_mult := 0.25 if stagger_timer > 0.0 else 1.0
	if not pending_attack.is_empty():
		move_mult *= 0.18
	if dash_time > 0.0:
		desired = _attack_direction
	elif pending_attack.is_empty():
		desired += _separation_push()
	velocity = desired * _current_speed() * move_mult + knockback_velocity
	move_and_slide()
	if pending_attack.is_empty() and recovery_timer <= 0.0 and stagger_timer <= 0.0:
		if enemy_type == "boss" and distance < SLAM_RANGE and _slam_cooldown <= 0.0:
			_begin_attack("slam", offset)
		elif distance < contact_range and attack_cooldown <= 0.0 and _claim_melee_turn():
			_begin_attack("contact", offset)
		elif can_fire_projectiles and distance <= ranged_range and ranged_cooldown <= 0.0 and not (enemy_type == "ranged" and _view_blocked):
			_begin_attack("ranged", offset)
	_update_presentation()
	queue_redraw()

func _begin_attack(kind: String, direction: Vector2) -> void:
	pending_attack = kind
	_attack_direction = direction.normalized() if direction.length() > 0.1 else facing_direction
	_update_facing(_attack_direction)
	# Long enough to be seen and answered: a person needs about a quarter of a second to react.
	windup_duration = 0.52 if enemy_type == "boss" else (0.62 if enemy_type == "heavy" else 0.34)
	_last_attack = kind
	if kind == "ranged":
		windup_duration = 0.40
	elif kind == "slam":
		windup_duration = 0.72
		_slam_cooldown = SLAM_COOLDOWN * (0.7 if _enraged else 1.0)
	windup_timer = windup_duration
	if kind == "contact":
		attack_cooldown = _contact_cooldown()
	elif kind == "dash":
		dash_cooldown = 1.2
	queue_redraw()

func _resolve_attack() -> void:
	var kind := pending_attack
	pending_attack = ""
	recovery_timer = 0.24 if enemy_type not in ["heavy", "boss"] else 0.55
	if kind == "dash":
		dash_time = 0.18
	elif kind == "ranged":
		_fire_pollution_shot(_attack_direction)
		if _enraged:
			for step in range(1, VOLLEY_SHOTS / 2 + 1):
				_fire_pollution_shot(_attack_direction.rotated(0.26 * step))
				_fire_pollution_shot(_attack_direction.rotated(-0.26 * step))
	elif kind == "slam":
		recovery_timer = 0.55
		GameState.request_feedback("boss_slam", 0.34)
		AudioManager.play_sfx("hit")
		if is_instance_valid(target) and _ground_distance(target.global_position) < SLAM_RADIUS:
			GameState.take_damage(damage, global_position, true)
	elif kind == "contact" and is_instance_valid(target):
		# Leaving the marked reach during anticipation cleanly avoids the hit.
		if global_position.distance_to(target.global_position) < contact_range:
			GameState.take_damage(damage, global_position, enemy_type == "heavy")

# The arena is drawn obliquely, so ground circles are squashed the same way they are painted.
func _ground_distance(point: Vector2) -> float:
	var offset := point - global_position
	return Vector2(offset.x, offset.y / 0.62).length()


# Only a few bodies may wind up at once; the rest keep pressing for position.
func _claim_melee_turn() -> bool:
	_melee_attackers = _melee_attackers.filter(func(entry: Variant) -> bool:
		return is_instance_valid(entry) and not entry.is_dead and entry.pending_attack == "contact")
	if enemy_type != "boss":
		if _melee_attackers.size() >= MAX_MELEE_ATTACKERS or Engine.get_physics_frames() - _last_turn_frame < TURN_GAP_FRAMES:
			return false
		_last_turn_frame = Engine.get_physics_frames()
	_melee_attackers.append(self)
	return true


func _separation_push() -> Vector2:
	_separation_tick += 1
	if _separation_tick % 6 == 0:
		_separation = Vector2.ZERO
		for other: Node in get_tree().get_nodes_in_group("enemy"):
			if other == self or not other is Node2D:
				continue
			var away: Vector2 = global_position - (other as Node2D).global_position
			var gap := away.length()
			if gap > 0.1 and gap < SEPARATION_RADIUS:
				_separation += away / gap * (1.0 - gap / SEPARATION_RADIUS)
		_separation = (_separation * 1.5).limit_length(0.95)
	return _separation


func _motion_clip() -> String:
	if broken_timer > 0.0:
		return "stagger" if _motion.has_clip("stagger") else "hit"
	var recovering := recovery_timer > 0.0
	if pending_attack == "slam" and _motion.has_clip("slam"):
		return "slam"
	if not pending_attack.is_empty():
		return "shoot" if pending_attack == "ranged" and _motion.has_clip("shoot") else "windup"
	if dash_time > 0.0 and _motion.has_clip("dash"):
		return "dash"
	if stagger_timer > 0.0 or _hit_stop > 0.0:
		return "hit"
	if recovering:
		if _last_attack == "slam" and _motion.has_clip("slam"):
			return "slam"
		return "shoot" if _last_attack == "ranged" and _motion.has_clip("shoot") else "attack"
	return "move" if velocity.length() > 12.0 else "idle"


func _present_motion() -> void:
	var travel := global_position.distance_to(_motion_previous_position)
	_motion_previous_position = global_position
	var clip := _motion_clip()
	if not _motion.has_clip(clip):
		clip = "idle"
	var count: int = _motion.frame_count(clip)
	var stride := maxf(1.0, float(_motion.clips["move"].get("stride", 60.0))) if _motion.has_clip("move") else 60.0
	_move_phase = fposmod(_move_phase + minf(travel, 12.0) / stride, 1.0)
	var charge := 1.0 - windup_timer / maxf(0.01, windup_duration)
	var full_recovery := 0.55 if _last_attack == "slam" or enemy_type in ["heavy", "boss"] else 0.24
	var recovered := 1.0 - recovery_timer / full_recovery
	var progress := fposmod(_phase * 0.12, 1.0)
	match clip:
		"move":
			progress = fposmod(_phase * 0.16, 1.0) if enemy_type == "flying" else _move_phase
		"windup":
			progress = charge
		"attack":
			progress = recovered
		"shoot": # The projectile leaves on the third frame, exactly when the wind-up ends.
			progress = charge * 2.0 / count if not pending_attack.is_empty() else lerpf(2.0 / count, 1.0, recovered)
		"slam":
			progress = charge * 0.5 if not pending_attack.is_empty() else lerpf(0.5, 1.0, recovered)
		"hit":
			progress = 1.0 - clampf(maxf(stagger_timer, _hit_stop) / 0.12, 0.0, 1.0)
			if broken_timer > 0.0: # Sink on the widest flinch and sway there.
				progress = 0.0 if fmod(broken_timer, 0.7) > 0.35 else 0.34
		"stagger":
			progress = fposmod(broken_timer * 0.9, 1.0)
	_motion_facing = _motion.facing_for_angle(facing_direction.angle(), _motion_facing)
	_motion.apply(_sprite, clip, _motion_facing, int(clampf(progress, 0.0, 0.9999) * count))
	_sprite.position = Vector2(0, 24.0 if enemy_type == "boss" else 18.0)
	_sprite.scale = Vector2.ONE * (BOSS_SCALE if enemy_type == "boss" else (ELITE_SCALE if not elite_trait.is_empty() else 1.0))
	_sprite.rotation = 0.0


func _load_directional_art() -> void:
	var asset := DataRegistry.get_visual_asset("enemy_" + enemy_id)
	var path := String(asset.get("directional_path", "res://assets/sprites/enemies/%s_8dir.png" % enemy_id))
	if not _directional_art_cache.has(path):
		var atlas := _load_atlas_texture(path)
		var art := {"frames": [], "offsets": [], "scale": 1.0}
		var rects: Array = asset.get("directional_rects", [])
		var feet: Array = asset.get("directional_feet", [])
		if atlas != null and (rects.size() == 8 or (atlas.get_width() % 4 == 0 and atlas.get_height() % 2 == 0)):
			var cell := Vector2i(atlas.get_width() / 4, atlas.get_height() / 2)
			var source_image := atlas.get_image()
			var largest := Vector2.ONE
			if source_image != null:
				for index in range(8):
					var origin := Vector2i(index % 4, index / 4) * cell
					var source_rect := Rect2i(origin, cell)
					if rects.size() == 8:
						var coordinates: Array = rects[index]
						if coordinates.size() != 4:
							art["frames"].clear()
							break
						source_rect = Rect2i(int(coordinates[0]), int(coordinates[1]), int(coordinates[2]), int(coordinates[3]))
					if not Rect2i(Vector2i.ZERO, source_image.get_size()).encloses(source_rect) or not source_rect.has_area():
						art["frames"].clear()
						break
					var used := source_image.get_region(source_rect).get_used_rect()
					if not used.has_area():
						art["frames"].clear()
						break
					var texture := AtlasTexture.new()
					texture.atlas = atlas
					texture.region = Rect2(source_rect.position + used.position, used.size)
					art["frames"].append(texture)
					var anchor := Vector2(texture.region.get_center().x, texture.region.end.y)
					if feet.size() == 8 and (feet[index] as Array).size() == 2:
						anchor = Vector2(float(feet[index][0]), float(feet[index][1]))
					art["offsets"].append(texture.region.get_center() - anchor)
					largest = largest.max(Vector2(used.size))
				art["scale"] = minf(88.0 / largest.x, 68.0 / largest.y)
		_directional_art_cache[path] = art
	var cached: Dictionary = _directional_art_cache[path]
	_directional_frames = cached["frames"]
	_directional_offsets = cached["offsets"]
	_directional_scale = float(cached["scale"])
	_directional_source = path if _directional_frames.size() == 8 else ENEMY_ATLAS_PATH
	set_meta("directional_art_source", _directional_source)
	set_meta("directional_art_views", 8 if _directional_frames.size() == 8 else 1)
	set_meta("directional_art_mode", "authored_8view" if _directional_frames.size() == 8 else "single_view_mirrored_fallback")

func _update_facing(direction: Vector2) -> void:
	if direction.length() < 0.1:
		return
	facing_direction = direction.normalized()
	facing_index = int(round(facing_direction.angle() / (PI / 4.0))) & 7
	if _sprite == null:
		return
	if _motion != null:
		_sprite.flip_h = false
	elif _directional_frames.size() == 8:
		_sprite.texture = _directional_frames[facing_index]
		_sprite.flip_h = false
	else:
		_sprite.flip_h = facing_direction.x < -0.1
	set_meta("facing_index", facing_index)

func _update_presentation() -> void:
	if _sprite == null:
		return
	if _motion != null:
		_sprite.centered = false
		_sprite.region_enabled = true
		_present_motion()
		_sprite.modulate = Color.WHITE.lerp(Color(2.4, 2.1, 1.8), clampf(_hit_flash_timer / 0.12, 0.0, 1.0))
		return
	var bob := sin(_phase) * (3.5 if enemy_type == "flying" else 1.2)
	if broken_timer > 0.0:
		bob = 5.0
	var lean := Vector2.ZERO
	var squash := Vector2.ONE
	if not pending_attack.is_empty():
		var charge := 1.0 - windup_timer / maxf(0.01, windup_duration)
		lean = -_attack_direction * charge * 4.0
		squash = Vector2(1.0 + charge * 0.04, 1.0 - charge * 0.04)
	elif recovery_timer > 0.0:
		lean = _attack_direction * sin(recovery_timer * 9.0) * 4.0
	var art_scale := _directional_scale if _directional_frames.size() == 8 else 1.0
	var feet_offset := Vector2.ZERO
	if _directional_frames.size() == 8:
		var ground_y := 24.0 if enemy_type == "boss" else 18.0
		feet_offset = (_directional_offsets[facing_index] as Vector2) * art_scale * _base_scale + Vector2(0, ground_y - _base_sprite_pos.y)
	_sprite.position = _base_sprite_pos + feet_offset + Vector2(0, bob) + lean
	_sprite.scale = _base_scale * art_scale * squash
	_sprite.rotation = -facing_direction.x * 0.025 if dash_time > 0.0 else 0.0
	_sprite.modulate = Color.WHITE.lerp(Color(1.0, 0.5, 0.35), clampf(_hit_flash_timer / 0.12, 0.0, 1.0))

func _draw() -> void:
	if not is_dead and broken_timer > 0.0:
		var pulse := 0.65 + 0.35 * sin(broken_timer * 14.0)
		var top := Vector2(0, -72 if enemy_type != "boss" else -120)
		draw_colored_polygon(PackedVector2Array([top + Vector2(0, -9), top + Vector2(7, 0), top + Vector2(0, 9), top + Vector2(-7, 0)]), Color(1.0, 0.80, 0.38, pulse))
		draw_arc(Vector2(0, 14), 27.0 if enemy_type != "boss" else 52.0, 0.0, TAU * broken_timer / BROKEN_SECONDS, 28, Color(1.0, 0.80, 0.38, 0.75), 2.0)
		return
	if is_dead or pending_attack.is_empty():
		return
	var charge := 1.0 - windup_timer / maxf(0.01, windup_duration)
	if pending_attack == "slam":
		_draw_slam_warning(charge)
		return
	var radius := contact_range if pending_attack == "contact" else (64.0 if pending_attack == "dash" else 46.0)
	var origin := Vector2.ZERO
	var points := PackedVector2Array([origin])
	for index in range(11):
		var angle := _attack_direction.angle() + lerpf(-0.5, 0.5, float(index) / 10.0)
		points.append((origin + Vector2(cos(angle), sin(angle)) * radius).round())
	draw_colored_polygon(points, Color(0.56, 0.14, 0.08, 0.08 + charge * 0.16))
	draw_polyline(points.slice(1), Color(0.96, 0.48, 0.2, 0.35 + charge * 0.55), 2.0)
	var tip := origin + _attack_direction * (radius * charge)
	draw_rect(Rect2(tip.round() - Vector2(2, 2), Vector2(4, 4)), Color(1.0, 0.74, 0.4, 0.85))

func _draw_slam_warning(charge: float) -> void:
	draw_set_transform(Vector2(0, 14), 0.0, Vector2(1.0, 0.62))
	draw_circle(Vector2.ZERO, SLAM_RADIUS, Color(0.60, 0.12, 0.06, 0.14))
	draw_circle(Vector2.ZERO, SLAM_RADIUS * charge, Color(0.86, 0.26, 0.10, 0.24))
	draw_arc(Vector2.ZERO, SLAM_RADIUS, 0.0, TAU, 56, Color(1.0, 0.56, 0.24, 0.45 + charge * 0.5), 3.0)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)


func apply_knockback(impulse: Vector2) -> void:
	if is_dead:
		return
	var resist := 0.30 if enemy_type == "boss" else (0.58 if enemy_type == "heavy" else 1.0)
	if elite_trait == "plated":
		resist *= 0.45
	knockback_velocity = impulse * resist
	stagger_timer = max(stagger_timer, 0.12 * resist)

func take_damage(amount: int, melee := false) -> void:
	if is_dead:
		return
	_is_alerted = true
	var was_open := broken_timer > 0.0 and melee
	if melee:
		_hit_stop = HIT_STOP
	amount = _apply_stance(amount, melee)
	hp -= amount
	if enemy_type == "boss" and not _enraged and hp > 0 and hp <= max_hp / 2:
		_enraged = true
		ranged_attack_cooldown *= 0.85
		_slam_cooldown = minf(_slam_cooldown, 0.6)
		GameState.notify("吞噬核心裂開了。牠砸地之前，地上會先亮。")
	AudioManager.play_sfx("hit_armor" if enemy_type in ["hybrid", "boss"] else "hit")
	GameState.request_feedback("enemy_hit", 0.08 if melee else 0.04)
	_show_damage_feedback(amount, was_open)
	if _health_bar != null:
		_health_bar.show_value(hp, max_hp)
		_health_bar.stance = stance / max_stance
	if hp <= 0:
		_die(melee)

func _show_damage_feedback(amount: int, melee: bool) -> void:
	var popup: Label = DAMAGE_POPUP_SCRIPT.new()
	popup.setup(amount, melee)
	popup.global_position = global_position + Vector2(randf_range(-12, 12), -44)
	get_tree().current_scene.add_child(popup)
	var effect: Node2D = HIT_EFFECT_SCRIPT.new()
	var effect_kind := "spark" if enemy_type in ["hybrid", "boss"] else "pollution"
	effect.setup(effect_kind, global_position - target.global_position if is_instance_valid(target) else Vector2.ZERO)
	effect.global_position = global_position + Vector2(0, -16)
	get_tree().current_scene.add_child(effect)
	if _sprite != null:
		_hit_flash_timer = 0.12
		_update_presentation()

func _die(_melee: bool) -> void:
	if is_dead:
		return
	is_dead = true
	pending_attack = ""
	queue_redraw()
	AudioManager.play_sfx("enemy_death")
	GameState.record_enemy_defeated(enemy_type == "boss", String(get_meta("expedition_source_key", "")))
	if enemy_type == "boss":
		GameState.request_feedback("boss_felled", 0.45)
		GameState.notify("吞噬核心碎了。")
	for child in get_children():
		if child is CollisionShape2D:
			child.set_deferred("disabled", true)
	set_physics_process(false)
	call_deferred("_spawn_drops", global_position)
	if _motion != null and _motion.has_clip("death"):
		_play_death()
		return
	var tween := create_tween()
	tween.set_parallel(true)
	tween.tween_property(self, "scale", scale * 1.12, 0.22)
	tween.tween_property(self, "modulate:a", 0.0, 0.22)
	tween.finished.connect(queue_free)

func _play_death() -> void:
	remove_from_group("enemy")
	remove_from_group("map_enemy")
	z_index = -1
	_health_bar.visible = false
	_sprite.modulate = Color.WHITE
	var count: int = _motion.frame_count("death")
	var facing := maxi(0, _motion_facing)
	var tween := create_tween()
	tween.tween_method(func(frame: float) -> void: _motion.apply(_sprite, "death", facing, int(frame)), 0.0, count - 0.01, 0.55)
	tween.tween_interval(CORPSE_SECONDS)
	tween.tween_property(self, "modulate:a", 0.0, 0.7)
	tween.finished.connect(queue_free)


func _spawn_drops(drop_position: Vector2) -> void:
	if not elite_trait.is_empty():
		_spawn_pickup("scrap", 6, drop_position)
		_spawn_pickup("ammo", 5, drop_position)
		_try_spawn_drop("bio_crystal", 1, 45, drop_position)
		_try_spawn_drop("mutant_core", 1, 25, drop_position)
		if elite_trait == "volatile":
			var blast: Node2D = BLAST_SCRIPT.new()
			blast.setup(104.0, 0.75, int(damage * 1.4))
			blast.global_position = drop_position + Vector2(0, 14)
			get_tree().current_scene.add_child(blast)
	for item_id in drop_table.keys():
		var chance := 100 if enemy_type == "boss" else 55
		_try_spawn_drop(String(item_id), drop_table[item_id], chance, drop_position)
	for item_id in rare_drop_table.keys():
		var spec = rare_drop_table[item_id]
		var amount := 1
		var chance := 100 if enemy_type == "boss" else 8
		if typeof(spec) == TYPE_DICTIONARY:
			amount = int(spec.get("amount", 1))
			chance = int(spec.get("chance", chance))
		else:
			amount = int(spec)
		_try_spawn_drop(String(item_id), amount, chance, drop_position)

func _try_spawn_drop(item_id: String, amount_value, chance: int, drop_position: Vector2) -> void:
	var amount := int(amount_value)
	if amount <= 0:
		return
	var bounded_chance := clampi(chance, 0, 100)
	if randi() % 100 >= bounded_chance:
		return
	_spawn_pickup(item_id, amount, drop_position)

func _spawn_pickup(item_id: String, amount: int, drop_position: Vector2) -> void:
	var pickup: Area2D = PICKUP_SCRIPT.new()
	pickup.setup(item_id, amount)
	pickup.global_position = drop_position + Vector2(randf_range(-28, 28), randf_range(-22, 22))
	get_tree().current_scene.add_child(pickup)

func _enemy_texture(type_id: String) -> Texture2D:
	var atlas := _load_atlas_texture(ENEMY_ATLAS_PATH)
	if atlas == null:
		return PIXEL.new().enemy_texture(type_id)
	var index := PixelArtFactory.ENEMY_TYPES.find(type_id)
	if index < 0:
		index = 0
	var frame_size := PixelArtFactory.ENEMY_FRAME_SIZE
	var texture := AtlasTexture.new()
	texture.atlas = atlas
	texture.region = Rect2(index * frame_size.x, 0, frame_size.x, frame_size.y)
	return texture

func _load_atlas_texture(path: String) -> Texture2D:
	if ResourceLoader.exists(path):
		var loaded: Texture2D = load(path) as Texture2D
		if loaded != null:
			return loaded
	if FileAccess.file_exists(path):
		var image := Image.load_from_file(path)
		if image != null:
			return ImageTexture.create_from_image(image)
	return null

func _configure_behavior() -> void:
	contact_range = 42.0
	preferred_distance = 0.0
	ranged_range = 0.0
	ranged_attack_cooldown = 1.4
	can_fire_projectiles = false
	match enemy_type:
		"fast":
			contact_range = 36.0
			dash_cooldown = 0.35
		"ranged":
			contact_range = 34.0
			preferred_distance = 230.0
			ranged_range = 360.0
			ranged_attack_cooldown = 1.35
			can_fire_projectiles = true
		"heavy":
			contact_range = 58.0
		"flying":
			contact_range = 38.0
		"hybrid":
			contact_range = 46.0
			preferred_distance = 155.0
			ranged_range = 285.0
			ranged_attack_cooldown = 1.05
			can_fire_projectiles = true
		"boss":
			contact_range = 74.0
			preferred_distance = 150.0
			ranged_range = 360.0
			ranged_attack_cooldown = 1.15
			can_fire_projectiles = true

func _desired_direction(offset: Vector2, distance: float) -> Vector2:
	var desired := offset.normalized() if distance > 1.0 else Vector2.ZERO
	if enemy_type in ["melee", "heavy"] and distance < contact_range * 0.68:
		return Vector2.ZERO # Close enough to strike; bodies never merge.
	if enemy_type == "ranged":
		if distance < ranged_range and _view_is_blocked():
			return desired.rotated(1.15 * _flank_side) # Walk around the wall instead of shooting it.
		if distance < preferred_distance:
			desired = -desired * 0.7
		elif distance < ranged_range:
			desired = desired * 0.25
	elif enemy_type == "hybrid":
		if distance < preferred_distance:
			desired = -desired * 0.35
	elif enemy_type == "fast":
		if distance < 190.0 and dash_cooldown <= 0.0 and pending_attack.is_empty() and recovery_timer <= 0.0 and stagger_timer <= 0.0:
			_begin_attack("dash", offset)
	elif enemy_type == "flying":
		var orbit := desired.rotated(PI * 0.5) * 0.45
		desired = (desired + orbit).normalized()
	elif enemy_type == "heavy" and distance > contact_range:
		desired *= 0.8
	elif enemy_type == "boss":
		if distance < preferred_distance:
			desired = -desired * 0.22
		else:
			desired *= 0.58
	return desired

## Whether scenery stands between this body and the knight; asked a few times a second.
func _view_is_blocked() -> bool:
	if Engine.get_physics_frames() >= _view_check_frame:
		_view_check_frame = Engine.get_physics_frames() + 18
		var query := PhysicsRayQueryParameters2D.create(global_position, target.global_position)
		query.exclude = [get_rid()]
		var seen := get_world_2d().direct_space_state.intersect_ray(query)
		var blocked: bool = not seen.is_empty() and seen["collider"] is StaticBody2D
		if blocked and not _view_blocked:
			_flank_side = -1.0 if randf() < 0.5 else 1.0
		elif blocked and velocity.length() > 1.0 and get_real_velocity().length() < 8.0:
			_flank_side = -_flank_side
		_view_blocked = blocked
	return _view_blocked


func _should_chase_target(distance: float) -> bool:
	if enemy_type == "boss":
		return true
	if _is_alerted:
		_is_alerted = distance <= TARGET_RELEASE_RANGE
	else:
		_is_alerted = distance <= TARGET_ACQUIRE_RANGE
	return _is_alerted

func _current_speed() -> float:
	if enemy_type == "fast" and dash_time > 0.0:
		return speed * 1.85
	if enemy_type == "flying":
		return speed * 1.08
	if enemy_type == "boss":
		return speed * 0.72
	return speed

func _animation_speed() -> float:
	match enemy_type:
		"fast":
			return 8.0
		"flying":
			return 9.0
		"boss":
			return 3.4
		_:
			return 4.8

func _contact_cooldown() -> float:
	match enemy_type:
		"fast":
			return 0.48
		"heavy":
			return 1.15
		"hybrid":
			return 0.85
		"boss":
			return 1.25
		_:
			return 0.75

func _fire_pollution_shot(direction: Vector2) -> void:
	if direction.length() < 0.1:
		return
	var pools := get_tree().get_nodes_in_group("projectile_pool")
	if pools.is_empty() or not pools[0].has_method("fire_projectile"):
		return
	var projectile_start := global_position + direction * 24.0
	if pools[0].fire_projectile(projectile_start, direction, max(1, int(damage * 0.75)), "player", "ember" if enemy_type in ["boss", "hybrid"] else "spore"):
		ranged_cooldown = ranged_attack_cooldown

func behavior_summary() -> Dictionary:
	return {
		"type": enemy_type,
		"contact_range": contact_range,
		"preferred_distance": preferred_distance,
		"ranged_range": ranged_range,
		"can_fire_projectiles": can_fire_projectiles,
		"ranged_cooldown": ranged_attack_cooldown,
		"dash_speed": _current_speed() if enemy_type == "fast" and dash_time > 0.0 else speed
	}
