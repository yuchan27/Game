extends Node2D
class_name HitEffect
## Contact burst: a white core for two frames, then square sparks thrown along the blow.

const LIFETIME := 0.30

var effect_color := Color(0.55, 0.86, 0.30)
var direction := Vector2.ZERO
var _age := 0.0
var _sparks: Array[Dictionary] = []


func setup(kind := "pollution", blow := Vector2.ZERO) -> void:
	direction = blow.normalized()
	match kind:
		"spark":
			effect_color = Color(1.0, 0.72, 0.28)
		"core":
			effect_color = Color(0.95, 0.24, 0.20)
	for index in range(13):
		var spread := randf_range(-0.85, 0.85) if direction != Vector2.ZERO else randf_range(-PI, PI)
		_sparks.append({
			"velocity": Vector2.from_angle(direction.angle() + spread) * randf_range(70.0, 270.0) * Vector2(1.0, 0.72),
			"size": float(randi_range(2, 4)), "life": randf_range(0.55, 1.0)})


func _ready() -> void:
	z_index = 9


func _process(delta: float) -> void:
	_age += delta
	if _age >= LIFETIME:
		queue_free()
		return
	queue_redraw()


func _draw() -> void:
	var t := _age / LIFETIME
	if _age < 0.045:
		draw_rect(Rect2(-11, -2, 22, 4), Color(1, 1, 0.94))
		draw_rect(Rect2(-2, -11, 4, 22), Color(1, 1, 0.94))
		draw_rect(Rect2(-5, -5, 10, 10), Color(1, 1, 0.94))
	for spark: Dictionary in _sparks:
		var fade := 1.0 - t / float(spark["life"])
		if fade <= 0.0:
			continue
		# Quick launch, heavy drag, slight drop.
		var at: Vector2 = spark["velocity"] * (1.0 - pow(1.0 - t, 3.0)) * 0.22 + Vector2(0, t * t * 22.0)
		var width := maxf(1.0, roundf(float(spark["size"]) * fade))
		draw_rect(Rect2(at.round(), Vector2(width, width)), effect_color.lightened(0.45 * fade))
