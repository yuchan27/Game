extends Control
## Pressure-glass vessel: the level is the value, the pale band is what was just lost.

const UiKit := preload("res://scripts/ui/UiKit.gd")
const SHADER := """
shader_type canvas_item;
uniform float level = 1.0;
uniform float trail = 1.0;
uniform float slosh = 0.0;
uniform float alarm = 0.0;
uniform vec4 deep : source_color;
uniform vec4 bright : source_color;
void fragment() {
	vec2 cell = floor(UV * 46.0) / 46.0 + 0.5 / 46.0;
	vec2 p = (cell - 0.5) * 2.0;
	float r = length(p);
	if (r > 1.0) { discard; }
	vec3 color = vec3(0.028, 0.034, 0.038) + 0.03 * (1.0 - r);
	float inner = 0.80;
	if (r < inner) {
		float height = (1.0 - (p.y / inner * 0.5 + 0.5));
		float wave = (sin(p.x * 5.0 + TIME * 2.1) * 0.012 + sin(p.x * 9.0 - TIME * 3.3) * 0.008) * (1.0 + slosh * 5.0);
		if (height < trail + wave) { color = mix(deep.rgb, vec3(0.93, 0.86, 0.72), 0.62); }
		if (height < level + wave) {
			float depth = clamp((level - height) * 1.6, 0.0, 1.0);
			color = mix(bright.rgb, deep.rgb, floor(depth * 5.0) / 5.0);
			if (level + wave - height < 0.035) { color = mix(bright.rgb, vec3(1.0), 0.45); }
			float bubble = step(0.985, fract(sin(dot(floor(vec2(p.x * 11.0, p.y * 11.0 + TIME * 1.4)), vec2(12.98, 78.23))) * 43758.5));
			color += bubble * 0.10;
		}
		color *= 1.0 - smoothstep(0.55, inner, r) * 0.45;
		float glint = step(length((p - vec2(-0.32, -0.40)) * vec2(1.0, 1.7)), 0.17);
		color = mix(color, vec3(1.0), glint * 0.20);
	} else {
		float lit = clamp(dot(normalize(p), normalize(vec2(-0.6, -0.8))) * 0.5 + 0.5, 0.0, 1.0);
		color = mix(vec3(0.085, 0.095, 0.10), vec3(0.42, 0.45, 0.46), floor(lit * 5.0) / 5.0);
		if (r < 0.845 || r > 0.965) { color = vec3(0.035, 0.040, 0.045); }
		float bolt = abs(fract(atan(p.y, p.x) / 6.28318 * 8.0) - 0.5);
		if (bolt > 0.46 && r > 0.87 && r < 0.94) { color = vec3(0.62, 0.49, 0.29) * (0.6 + lit * 0.7); }
		color = mix(color, vec3(0.86, 0.22, 0.17), alarm * 0.65);
	}
	COLOR = vec4(color, 1.0);
}
"""

var caption := ""
var deep := Color("5e1512")
var bright := Color("d8493a")
var value := 1.0
var maximum := 1.0
var _shown := 1.0
var _trail := 1.0
var _slosh := 0.0
var _material: ShaderMaterial
var _number: Label
static var _shader: Shader


func _init(text := "", deep_color := Color("5e1512"), bright_color := Color("d8493a")) -> void:
	caption = text
	deep = deep_color
	bright = bright_color


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	if _shader == null:
		_shader = Shader.new()
		_shader.code = SHADER
	_material = ShaderMaterial.new()
	_material.shader = _shader
	_material.set_shader_parameter("deep", deep)
	_material.set_shader_parameter("bright", bright)
	var glass := ColorRect.new()
	glass.set_anchors_preset(Control.PRESET_FULL_RECT)
	glass.mouse_filter = Control.MOUSE_FILTER_IGNORE
	glass.material = _material
	add_child(glass)
	var stack := VBoxContainer.new()
	stack.set_anchors_preset(Control.PRESET_FULL_RECT)
	stack.alignment = BoxContainer.ALIGNMENT_CENTER
	stack.mouse_filter = Control.MOUSE_FILTER_IGNORE
	stack.add_theme_constant_override("separation", -5)
	add_child(stack)
	_number = UiKit.over_world(UiKit.label("", 20, UiKit.BONE, true))
	var name_label := UiKit.over_world(UiKit.label(caption, 12, Color(UiKit.BONE, 0.85)))
	for item: Label in [_number, name_label]:
		item.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		stack.add_child(item)


func set_value(current: float, limit: float) -> void:
	var next := clampf(current / maxf(1.0, limit), 0.0, 1.0)
	_slosh = clampf(_slosh + absf(next - value) * 5.0, 0.0, 1.0)
	value = next
	maximum = limit
	if _number != null:
		_number.text = str(int(current))
	tooltip_text = "%s %d / %d" % [caption, int(current), int(limit)]


func _process(delta: float) -> void:
	if not is_visible_in_tree():
		return
	_shown = lerpf(_shown, value, 1.0 - exp(-delta * 16.0))
	_trail = maxf(_shown, move_toward(_trail, _shown, delta * 0.55))
	_slosh = move_toward(_slosh, 0.0, delta * 0.9)
	_material.set_shader_parameter("level", _shown)
	_material.set_shader_parameter("trail", _trail)
	_material.set_shader_parameter("slosh", _slosh)
	_material.set_shader_parameter("alarm", (0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.008)) if value < 0.3 and caption == "生命" else 0.0)
