extends Area2D
class_name RecyclerProjectile

const PIXEL := preload("res://scripts/utils/PixelArtFactory.gd")

const BURST_SCRIPT := preload("res://scripts/components/HitEffect.gd")
const BURST_RADIUS := 92.0

var kind := "bolt"
var direction := Vector2.RIGHT
var speed := 560.0
var damage := 8
var life := 1.2
var max_life := 1.2
var is_active := true
var pool_owner: Node
var target_group := "enemy"
var pierce_remaining := 0
var hit_enemies: Array[Node] = []

func setup(start: Vector2, dir: Vector2, projectile_damage: int, new_target_group := "enemy") -> void:
	global_position = start
	direction = dir.normalized()
	damage = projectile_damage
	target_group = new_target_group
	life = max_life
	is_active = true
	visible = true
	monitoring = true
	set_physics_process(true)
	rotation = direction.angle()
	hit_enemies.clear()
	if target_group == "enemy":
		pierce_remaining = GameState.get_effective_perk_level("armor_piercer")
	else:
		pierce_remaining = 0
	queue_redraw()

func setup_pooled(start: Vector2, dir: Vector2, projectile_damage: int, owner: Node, new_target_group := "enemy") -> void:
	pool_owner = owner
	setup(start, dir, projectile_damage, new_target_group)

func _ready() -> void:
	add_to_group("projectile")
	monitoring = true
	body_entered.connect(_on_body_entered)
	var collision := CollisionShape2D.new()
	var shape := CircleShape2D.new()
	shape.radius = 7.0
	collision.shape = shape
	add_child(collision)

func _draw() -> void:
	if not is_active:
		return
	match kind:
		"bolt": _draw_bolt()
		"shot": # Lead ball with the last of its powder still burning behind it.
			draw_line(Vector2(-22, 0), Vector2(-4, 0), Color(1.0, 0.70, 0.32, 0.40), 2.4)
			draw_circle(Vector2.ZERO, 3.6, Color(0.10, 0.09, 0.09))
			draw_circle(Vector2(-0.8, -0.8), 2.0, Color(0.62, 0.60, 0.58))
		"arc":
			var path := PackedVector2Array([Vector2(-34, 0), Vector2(-24, -4), Vector2(-15, 3), Vector2(-6, -3), Vector2(4, 1), Vector2(13, 0)])
			draw_polyline(path, Color(0.20, 0.66, 0.70, 0.45), 6.0)
			draw_polyline(path, Color(0.62, 0.98, 0.96), 2.0)
			draw_circle(Vector2(12, 0), 3.4, Color(0.92, 1.0, 1.0))
		"acid": _draw_glob(Color(0.50, 0.62, 0.12), Color(0.86, 0.92, 0.38))
		"shell":
			draw_line(Vector2(-26, 0), Vector2(-6, 0), Color(0.55, 0.50, 0.46, 0.35), 5.0)
			draw_circle(Vector2.ZERO, 7.0, Color(0.08, 0.07, 0.07))
			draw_circle(Vector2(-1.5, -1.5), 4.6, Color(0.34, 0.31, 0.29))
			draw_circle(Vector2(-7, 0), 2.4, Color(1.0, 0.76, 0.30))
		"ember": _draw_glob(Color(0.86, 0.30, 0.08), Color(1.0, 0.86, 0.46))
		_: _draw_glob(Color(0.30, 0.66, 0.18), Color(0.82, 1.0, 0.45))


func _draw_glob(body: Color, core: Color) -> void:
	draw_circle(Vector2(-13, 0), 1.8, Color(body.darkened(0.3), 0.50))
	draw_circle(Vector2(-7, 0), 2.8, Color(body.darkened(0.15), 0.75))
	draw_circle(Vector2.ZERO, 5.5, Color(body, 0.95))
	draw_circle(Vector2(1, 0), 3.2, Color(core, 0.95))


func _draw_bolt() -> void:
	draw_line(Vector2(-26, 0), Vector2(-10, 0), Color(0.93, 0.89, 0.78, 0.28), 2.0)
	draw_line(Vector2(-16, 0), Vector2(7, 0), Color(0.14, 0.10, 0.07), 3.0)
	draw_line(Vector2(-15, 0), Vector2(6, 0), Color(0.58, 0.42, 0.26), 1.6)
	draw_colored_polygon(PackedVector2Array([Vector2(14, 0), Vector2(5, -4), Vector2(7, 0), Vector2(5, 4)]), Color(0.84, 0.86, 0.88))
	for side: float in [-1.0, 1.0]:
		draw_colored_polygon(PackedVector2Array([Vector2(-16, 0), Vector2(-13, 3.8 * side), Vector2(-8, 0)]), Color(0.62, 0.16, 0.14))


## A mortar shell bursts where it lands and hurts everyone standing there.
func _burst(spared: Node) -> void:
	for enemy: Node in get_tree().get_nodes_in_group(target_group):
		if enemy != spared and enemy is Node2D and (enemy as Node2D).global_position.distance_to(global_position) < BURST_RADIUS:
			enemy.call("take_damage", maxi(1, int(damage * 0.6)), false)
	var flash: Node2D = BURST_SCRIPT.new()
	flash.setup("spark", direction)
	flash.scale = Vector2.ONE * 2.6
	flash.global_position = global_position
	get_tree().current_scene.add_child(flash)
	GameState.request_feedback("attack", 0.16)


func _physics_process(delta: float) -> void:
	if not is_active:
		return
	global_position += direction * speed * delta
	rotation = direction.angle()
	life -= delta
	if life <= 0.0:
		_release()

func _on_body_entered(body: Node) -> void:
	if not is_active:
		return
	if body.is_in_group(target_group):
		if hit_enemies.has(body):
			return
		hit_enemies.append(body)
		if body.has_method("take_damage"):
			body.take_damage(damage, false)
			if target_group == "enemy" and GameState.has_effective_perk("arc_overload"):
				_trigger_arc_discharge(body.global_position, body)
		elif target_group == "player":
			GameState.take_damage(damage, global_position - direction * 24.0)

		if kind == "shell":
			_burst(body)
		if target_group == "enemy" and pierce_remaining > 0:
			pierce_remaining -= 1
			return
		_release()
	elif body is StaticBody2D or body.is_in_group("obstacle"):
		if kind == "shell":
			_burst(null)
		_release()

func _trigger_arc_discharge(origin: Vector2, hit_enemy: Node) -> void:
	var arc_dmg := 8 + GameState.get_effective_perk_level("arc_overload") * 8
	var struck := 0
	for other in get_tree().get_nodes_in_group("enemy"):
		if other == hit_enemy or not (other is Node2D):
			continue
		var other_node := other as Node2D
		if origin.distance_to(other_node.global_position) <= 140.0:
			if other.has_method("take_damage"):
				other.call("take_damage", arc_dmg, false)
				struck += 1
				if struck >= 2:
					break

func deactivate() -> void:
	is_active = false
	visible = false
	set_deferred("monitoring", false)
	set_physics_process(false)
	global_position = Vector2(-100000, -100000)

func _release() -> void:
	if pool_owner != null and pool_owner.has_method("release"):
		pool_owner.release(self)
	else:
		call_deferred("queue_free")
