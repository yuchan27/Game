extends Node2D
class_name EnemyHealthBar

var current := 1
var maximum := 1
var visible_timer := 0.0
var bar_width := 54.0
var bar_height := 6.0
var stance := 1.0
var _trail := 1.0

func setup(width := 54.0) -> void:
	bar_width = width
	queue_redraw()

func show_value(new_current: int, new_maximum: int) -> void:
	current = max(0, new_current)
	maximum = max(1, new_maximum)
	visible_timer = 1.8
	visible = true
	queue_redraw()

func _process(delta: float) -> void:
	if visible:
		_trail = maxf(float(current) / maximum, move_toward(_trail, float(current) / maximum, delta * 0.9))
		queue_redraw()
	if visible_timer > 0.0:
		visible_timer -= delta
		if visible_timer <= 0.0:
			visible = false

func _draw() -> void:
	var pct: float = clampf(float(current) / float(maximum), 0.0, 1.0)
	var rect: Rect2 = Rect2(Vector2(-bar_width * 0.5, 0), Vector2(bar_width, bar_height))
	draw_rect(rect.grow(1.0), Color(0.03, 0.035, 0.04, 0.88), true)
	draw_rect(Rect2(rect.position, Vector2(bar_width * _trail, bar_height)), Color(0.86, 0.72, 0.52), true)
	draw_rect(Rect2(rect.position, Vector2(bar_width * pct, bar_height)), Color(0.70, 0.17, 0.13), true)
	if stance < 1.0:
		draw_rect(Rect2(rect.position + Vector2(-1, bar_height + 1.0), Vector2(bar_width + 2.0, 4.0)), Color(0.03, 0.035, 0.04, 0.88), true)
		draw_rect(Rect2(rect.position + Vector2(0, bar_height + 2.0), Vector2(bar_width * (1.0 - stance), 2.0)), Color(0.95, 0.76, 0.36), true)
