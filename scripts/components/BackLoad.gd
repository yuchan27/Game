extends Node2D
## The roped bundle a knight sets on the ground to fight unburdened.

const LEATHER := [Color("2a190e"), Color("4a2d18"), Color("6d4526"), Color("8d6038")]
const ROPE := Color("b79a63")


func _draw() -> void:
	draw_set_transform(Vector2(1, 1), 0.0, Vector2(1.0, 0.42))
	draw_circle(Vector2.ZERO, 21.0, Color(0.03, 0.02, 0.03, 0.45))
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	var body := Rect2(-15, -20, 30, 20)
	draw_rect(body.grow(1.0), LEATHER[0])
	draw_rect(body, LEATHER[1])
	draw_rect(Rect2(-14, -19, 26, 12), LEATHER[2])
	draw_rect(Rect2(-13, -18, 13, 4), LEATHER[3])
	draw_rect(Rect2(-19, -15, 4, 8), Color("7f8c93")) # The fitting's bare ends.
	draw_rect(Rect2(15, -15, 4, 8), Color("566068"))
	for x: float in [-8.0, 6.0]:
		draw_rect(Rect2(x, -20, 2, 20), ROPE)
	draw_rect(Rect2(-15, -11, 30, 2), ROPE.darkened(0.2))
