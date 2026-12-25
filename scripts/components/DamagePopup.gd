extends Label
class_name DamagePopup

const UiKit := preload("res://scripts/ui/UiKit.gd")
var _strong := false


func setup(amount: int, critical := false) -> void:
	_strong = critical
	text = str(amount)
	add_theme_font_override("font", UiKit.display_font())
	add_theme_font_size_override("font_size", 24 if critical else 17)
	add_theme_color_override("font_color", Color("ffd98a") if critical else Color("ece4d2"))
	UiKit.over_world(self)
	horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER


func _ready() -> void:
	z_index = 80
	pivot_offset = get_minimum_size() * 0.5
	scale = Vector2.ONE * (1.7 if _strong else 1.35)
	var drift := Vector2(randf_range(-16, 16), -38)
	var tween := create_tween()
	tween.tween_property(self, "scale", Vector2.ONE, 0.11).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tween.parallel().tween_property(self, "position", position + drift, 0.55).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tween.parallel().tween_property(self, "modulate:a", 0.0, 0.22).set_delay(0.33)
	tween.finished.connect(queue_free)
