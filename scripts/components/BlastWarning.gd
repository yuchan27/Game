extends Node2D
## A marked ground circle that bursts after a readable delay.

var radius := 96.0
var delay := 0.7
var damage := 10
var _age := 0.0
var _burst := false


func setup(blast_radius: float, blast_delay: float, blast_damage: int) -> void:
	radius = blast_radius
	delay = blast_delay
	damage = blast_damage
	z_index = -1


func _physics_process(delta: float) -> void:
	_age += delta
	if not _burst and _age >= delay:
		_burst = true
		GameState.request_feedback("blast", 0.18)
		AudioManager.play_sfx("hit")
		var player := get_tree().get_first_node_in_group("player") as Node2D
		if player != null:
			var offset := player.global_position - global_position
			if Vector2(offset.x, offset.y / 0.62).length() < radius:
				GameState.take_damage(damage, global_position, true)
	elif _burst and _age >= delay + 0.28:
		queue_free()
	queue_redraw()


func _draw() -> void:
	draw_set_transform(Vector2.ZERO, 0.0, Vector2(1.0, 0.62))
	if _burst:
		var fade := 1.0 - (_age - delay) / 0.28
		draw_circle(Vector2.ZERO, radius, Color(1.0, 0.62, 0.26, fade * 0.45))
		draw_arc(Vector2.ZERO, radius * (1.25 - fade * 0.25), 0.0, TAU, 48, Color(1.0, 0.86, 0.6, fade), 5.0)
	else:
		var charge := _age / delay
		draw_circle(Vector2.ZERO, radius, Color(0.62, 0.14, 0.06, 0.15))
		draw_circle(Vector2.ZERO, radius * charge, Color(0.92, 0.34, 0.12, 0.26))
		draw_arc(Vector2.ZERO, radius, 0.0, TAU, 48, Color(1.0, 0.56, 0.24, 0.5 + charge * 0.5), 3.0)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
