extends Node2D
## A fading copy of whatever body sprites were on screen, left behind by a dodge.

const LIFETIME := 0.20
var _age := 0.0


static func leave(owner_node: Node2D, sources: Array) -> void:
	var ghost: Node2D = (load("res://scripts/components/AfterImage.gd") as GDScript).new()
	ghost.z_index = -1
	owner_node.get_parent().add_child(ghost)
	ghost.global_position = owner_node.global_position
	for source: Node2D in sources:
		if not source.is_visible_in_tree():
			continue
		var copy := Sprite2D.new()
		if source is AnimatedSprite2D:
			var body := source as AnimatedSprite2D
			copy.texture = body.sprite_frames.get_frame_texture(body.animation, body.frame)
			copy.offset = body.offset
		else:
			var layer := source as Sprite2D
			copy.texture = layer.texture
			copy.region_enabled = layer.region_enabled
			copy.region_rect = layer.region_rect
			copy.centered = layer.centered
			copy.offset = layer.offset
		copy.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		copy.material = source.material
		copy.z_index = 0
		ghost.add_child(copy)
		copy.global_transform = source.global_transform
	ghost.modulate = Color(0.45, 0.80, 0.86, 0.42)


func _process(delta: float) -> void:
	_age += delta
	modulate.a = 0.42 * (1.0 - _age / LIFETIME)
	if _age >= LIFETIME:
		queue_free()
