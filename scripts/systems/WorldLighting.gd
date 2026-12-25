extends Node2D
## One light plan per place: a dim ambient, R-17's lantern, a glow for every object that
## should give light, and slow cloud shadow that ties ground, props and bodies together.

const LIGHT_LIMIT := 40
const AMBIENT := {
	"village": Color(0.78, 0.72, 0.66),
	"guild": Color(0.70, 0.64, 0.60),
	"scrap_highway": Color(0.74, 0.68, 0.64),
	"toxic_marsh": Color(0.58, 0.70, 0.64),
	"crystal_scar": Color(0.58, 0.56, 0.78),
	"old_factory": Color(0.70, 0.58, 0.54),
	"ruined_metropolis": Color(0.64, 0.68, 0.78),
	"underground_facility": Color(0.52, 0.62, 0.68),
}
## Matched against prop id, interaction id and marker. First hit wins.
const EMITTERS := [
	["crystal", Color(0.72, 0.46, 1.0), 230.0, 0.85, false],
	["ore_node", Color(0.72, 0.46, 1.0), 170.0, 0.6, false],
	["toxic", Color(0.50, 0.95, 0.40), 210.0, 0.65, false],
	["forge", Color(1.0, 0.55, 0.22), 330.0, 1.15, true],
	["furnace", Color(1.0, 0.50, 0.20), 340.0, 1.15, true],
	["turbine", Color(1.0, 0.58, 0.28), 300.0, 0.8, true],
	["pylon", Color(0.42, 0.90, 0.84), 210.0, 0.7, false],
	["archive", Color(0.46, 0.88, 0.95), 260.0, 0.8, false],
	["vault", Color(0.40, 0.92, 0.92), 300.0, 0.95, false],
	["pump", Color(0.46, 0.90, 0.78), 250.0, 0.7, false],
	["station", Color(1.0, 0.72, 0.40), 270.0, 0.9, true],
	["gate", Color(1.0, 0.76, 0.46), 290.0, 0.95, true],
	["event", Color(1.0, 0.80, 0.50), 220.0, 0.75, true],
	["npc", Color(1.0, 0.78, 0.52), 190.0, 0.55, true],
]
const CLOUDS := """
shader_type canvas_item;
render_mode blend_mul, unshaded;
uniform vec2 origin;
uniform vec2 extent;
uniform float depth = 0.26;
float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
void fragment() {
	vec2 world = floor((origin + UV * extent) / 4.0) * 4.0 / 620.0 + vec2(TIME * 0.016, TIME * 0.007);
	float cover = noise(world) * 0.65 + noise(world * 2.3 + 7.0) * 0.35;
	float shade = floor(smoothstep(0.42, 0.68, cover) * 6.0) / 6.0;
	COLOR = vec4(vec3(1.0 - shade * depth) + vec3(-0.01, 0.0, 0.015) * shade, 1.0);
}
"""
static var _glow: GradientTexture2D

var place := "village"
var _player: Node2D
var _lantern: PointLight2D
var _flickering: Array[PointLight2D] = []
var _clouds: ColorRect
var _cloud_material: ShaderMaterial
var _clock := 0.0


static func glow_texture() -> Texture2D:
	if _glow == null:
		_glow = GradientTexture2D.new()
		_glow.width = 256
		_glow.height = 256
		_glow.fill = GradientTexture2D.FILL_RADIAL
		_glow.fill_from = Vector2(0.5, 0.5)
		_glow.fill_to = Vector2(0.5, 0.0)
		_glow.gradient = Gradient.new()
		_glow.gradient.offsets = PackedFloat32Array([0.0, 0.32, 0.68, 1.0])
		_glow.gradient.colors = PackedColorArray([Color(1, 1, 1, 1), Color(1, 1, 1, 0.62), Color(1, 1, 1, 0.17), Color(1, 1, 1, 0)])
	return _glow


static func make_light(color: Color, radius: float, energy: float) -> PointLight2D:
	var light := PointLight2D.new()
	light.texture = glow_texture()
	light.color = color
	light.energy = energy
	light.texture_scale = radius / 128.0
	light.set_meta("base_energy", energy)
	return light


func setup(place_id: String, player: Node2D, existing_ambient: CanvasModulate = null) -> void:
	place = place_id
	_player = player
	var ambient := existing_ambient
	if ambient == null:
		ambient = CanvasModulate.new()
		add_child(ambient)
	ambient.color = AMBIENT.get(place, Color(0.62, 0.60, 0.60))


func _ready() -> void:
	_lantern = make_light(Color(1.0, 0.86, 0.66), 430.0, 0.50)
	add_child(_lantern)
	_light_objects()
	if place not in ["guild", "underground_facility"]:
		_add_clouds()


func _light_objects() -> void:
	var scene := get_parent()
	var used: Array[Vector2] = []
	var candidates: Array[Node] = []
	for group: String in ["interactable", "map_event", "dialogue_npc", "harvestable_node", "world_prop"]:
		candidates.append_array(get_tree().get_nodes_in_group(group))
	for node: Node in candidates:
		if used.size() >= LIGHT_LIMIT:
			break
		if not node is Node2D or not scene.is_ancestor_of(node):
			continue
		var emitter := _emitter_for(node)
		var at := (node as Node2D).global_position + Vector2(0, -34)
		if emitter.is_empty() or used.any(func(other: Vector2) -> bool: return other.distance_to(at) < 150.0):
			continue
		used.append(at)
		var light := make_light(emitter[1], emitter[2], emitter[3])
		light.position = at
		light.visibility_layer = 1
		add_child(light)
		if emitter[4]:
			light.set_meta("phase", at.x * 0.13 + at.y * 0.07)
			_flickering.append(light)


func _emitter_for(node: Node) -> Array:
	var clue := ("%s %s %s" % [node.get("prop_id"), node.get("interaction_id"), node.get_meta("map_marker", "")]).to_lower()
	for emitter: Array in EMITTERS:
		if clue.contains(String(emitter[0])):
			return emitter
	return []


func _add_clouds() -> void:
	_cloud_material = ShaderMaterial.new()
	_cloud_material.shader = Shader.new()
	_cloud_material.shader.code = CLOUDS
	_clouds = ColorRect.new()
	_clouds.size = Vector2(2600, 1700)
	_clouds.material = _cloud_material
	_clouds.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_clouds.z_index = 7
	_cloud_material.set_shader_parameter("extent", _clouds.size)
	add_child(_clouds)


func _physics_process(delta: float) -> void:
	_clock += delta
	if not is_instance_valid(_player):
		return
	_lantern.global_position = _player.global_position + Vector2(0, -44)
	_lantern.energy = 0.50 + sin(_clock * 7.0) * 0.012 + sin(_clock * 11.3) * 0.010
	for light: PointLight2D in _flickering:
		var phase := float(light.get_meta("phase"))
		light.energy = float(light.get_meta("base_energy")) * (0.92 + 0.05 * sin(_clock * 6.1 + phase) + 0.04 * sin(_clock * 13.7 + phase * 2.0))
	if _clouds != null:
		_clouds.global_position = _player.global_position - _clouds.size * 0.5
		_cloud_material.set_shader_parameter("origin", _clouds.global_position)
