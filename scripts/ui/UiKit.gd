extends RefCounted
## Shared look for every screen: waterworks iron, contract paper, teal water, amber focus.
## Red is reserved for danger. Frames are baked once into small nine-patch textures.

const INK := Color("0c0e10")
const SOOT := Color("14171a")
const IRON := Color("23282b")
const IRON_LIGHT := Color("475056")
const BRASS := Color("8a6a3c")
const AMBER := Color("e6b45c")
const PAPER := Color("cdbd96")
const PAPER_INK := Color("2a2018")
const PAPER_FADED := Color("6b5a41")
const SEAL := Color("8e2a22")
const BONE := Color("ece4d2")
const ASH := Color("a29c90")
const DISABLED := Color("6d6a64")
const WATER := Color("4fbfb2")
const WATER_LIGHT := Color("9be8dc")
const GOOD := Color("9ccf87")
const DANGER := Color("e2564a")

const SIZE_CAPTION := 13
const SIZE_BODY := 15
const SIZE_LEAD := 17
const SIZE_TITLE := 22
const SIZE_DISPLAY := 30

static var _textures: Dictionary = {}
static var _fonts: Dictionary = {}


static func body_font() -> Font:
	return _font("body", "res://assets/fonts/NotoSansTC-Medium-subset.ttf")


static func display_font() -> Font:
	return _font("display", "res://assets/fonts/NotoSerifTC-Bold-subset.ttf")


static func _font(key: String, path: String) -> Font:
	if not _fonts.has(key):
		var font: Font = null
		if ResourceLoader.exists(path):
			font = load(path) as Font
		elif FileAccess.file_exists(path): # A fresh checkout may run before its first import.
			var raw := FontFile.new()
			raw.data = FileAccess.get_file_as_bytes(path)
			font = raw
		if font is FontFile:
			# Player-entered or future text outside the subset still renders.
			(font as FontFile).allow_system_fallback = true
		_fonts[key] = font if font != null else ThemeDB.fallback_font
	return _fonts[key]


static func make_theme() -> Theme:
	var theme := Theme.new()
	theme.default_font = body_font()
	theme.default_font_size = SIZE_BODY
	theme.set_color("font_color", "Label", BONE)
	theme.set_constant("line_spacing", "Label", 4)
	theme.set_color("font_color", "Button", BONE)
	theme.set_color("font_hover_color", "Button", Color.WHITE)
	theme.set_color("font_focus_color", "Button", Color.WHITE)
	theme.set_color("font_pressed_color", "Button", AMBER)
	theme.set_color("font_disabled_color", "Button", DISABLED)
	theme.set_stylebox("normal", "Button", button("normal"))
	theme.set_stylebox("hover", "Button", button("hover"))
	theme.set_stylebox("pressed", "Button", button("pressed"))
	theme.set_stylebox("disabled", "Button", button("disabled"))
	theme.set_stylebox("focus", "Button", focus_ring())
	theme.set_stylebox("panel", "PanelContainer", panel())
	theme.set_stylebox("panel", "TooltipPanel", tooltip())
	theme.set_color("font_color", "TooltipLabel", BONE)
	theme.set_font_size("font_size", "TooltipLabel", SIZE_CAPTION)
	var line := StyleBoxLine.new()
	line.color = Color(IRON_LIGHT, 0.55)
	theme.set_stylebox("separator", "HSeparator", line)
	for part: String in ["scroll", "scroll_focus"]:
		theme.set_stylebox(part, "VScrollBar", flat(Color(0, 0, 0, 0.35), 4))
	theme.set_stylebox("grabber", "VScrollBar", flat(IRON_LIGHT, 4))
	theme.set_stylebox("grabber_highlight", "VScrollBar", flat(BRASS, 4))
	theme.set_stylebox("grabber_pressed", "VScrollBar", flat(AMBER, 4))
	return theme


static func flat(color: Color, margin := 0) -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.bg_color = color
	style.set_content_margin_all(margin)
	return style


static func panel() -> StyleBoxTexture:
	return _patch("panel", 12, Vector2(18, 14))


static func inset() -> StyleBoxTexture:
	return _patch("inset", 6, Vector2(12, 9))


static func paper() -> StyleBoxTexture:
	return _patch("paper", 12, Vector2(24, 18))


static func tooltip() -> StyleBoxTexture:
	return _patch("inset", 6, Vector2(10, 7))


static func button(state: String) -> StyleBoxTexture:
	return _patch("button_" + state, 8, Vector2(14, 7))


static func slot(state: String) -> StyleBoxTexture:
	return _patch("slot_" + state, 6, Vector2(5, 5))


## Transparent tab with a water line under the current page.
static func tab(active: bool, hovered := false) -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.bg_color = Color(WATER, 0.10) if active else Color(1, 1, 1, 0.05 if hovered else 0.0)
	style.border_color = WATER if active else Color(IRON_LIGHT, 0.7 if hovered else 0.35)
	style.border_width_bottom = 3 if active else 1
	style.set_content_margin_all(6)
	return style


static func focus_ring() -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.draw_center = false
	style.border_color = AMBER
	style.set_border_width_all(2)
	style.set_expand_margin_all(2)
	return style


static func style_button(target: Button, kind := "normal") -> void:
	for state: String in ["normal", "hover", "pressed", "disabled"]:
		var id := state
		if kind == "primary" and state != "disabled":
			id = "primary" if state != "hover" else "primary_hover"
		target.add_theme_stylebox_override(state, button(id))
	target.add_theme_stylebox_override("focus", focus_ring())
	if kind == "primary":
		for key: String in ["font_color", "font_hover_color", "font_focus_color", "font_pressed_color", "font_hover_pressed_color"]:
			target.add_theme_color_override(key, Color("1d150b"))
		target.add_theme_color_override("font_disabled_color", DISABLED)


static func label(text: String, font_size := SIZE_BODY, color := BONE, display := false) -> Label:
	var result := Label.new()
	result.text = text
	result.add_theme_font_size_override("font_size", font_size)
	result.add_theme_color_override("font_color", color)
	if display:
		result.add_theme_font_override("font", display_font())
	return result


static func wrap(target: Label) -> Label:
	target.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	target.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return target


## Outlined text for anything drawn straight over the world.
static func over_world(target: Label) -> Label:
	target.add_theme_color_override("font_outline_color", Color(INK, 0.92))
	target.add_theme_constant_override("outline_size", 5)
	return target


static func _patch(id: String, border: int, margin: Vector2) -> StyleBoxTexture:
	var style := StyleBoxTexture.new()
	style.texture = _texture(id)
	style.set_texture_margin_all(border)
	style.axis_stretch_horizontal = StyleBoxTexture.AXIS_STRETCH_MODE_TILE
	style.axis_stretch_vertical = StyleBoxTexture.AXIS_STRETCH_MODE_TILE
	style.content_margin_left = margin.x
	style.content_margin_right = margin.x
	style.content_margin_top = margin.y
	style.content_margin_bottom = margin.y
	return style


static func _texture(id: String) -> Texture2D:
	if _textures.has(id):
		return _textures[id]
	var image: Image
	match id:
		"panel": image = _bake_panel()
		"paper": image = _bake_paper()
		"inset": image = _bake_plate(24, Color("0f1214"), Color("060708"), Color("2c3235"), 0.012)
		"button_normal": image = _bake_plate(32, Color("1d2124"), INK, Color("3a4246"), 0.014)
		"button_hover": image = _bake_plate(32, Color("2a3033"), INK, Color(BRASS), 0.014)
		"button_pressed": image = _bake_plate(32, Color("121517"), INK, Color(AMBER), 0.010)
		"button_disabled": image = _bake_plate(32, Color("141618"), INK, Color("23272a"), 0.008)
		"button_primary": image = _bake_plate(32, Color("c9943f"), Color("3a2710"), Color("f3cf86"), 0.030)
		"button_primary_hover": image = _bake_plate(32, Color("e6b45c"), Color("3a2710"), Color("ffe6ae"), 0.030)
		"slot_normal": image = _bake_plate(24, Color("20272a"), INK, Color("434c51"), 0.012)
		"slot_hover": image = _bake_plate(24, Color("2c3437"), INK, Color(BRASS), 0.012)
		"slot_active": image = _bake_plate(24, Color("3a3019"), INK, Color(AMBER), 0.018)
		"slot_good": image = _bake_plate(24, Color("1b302e"), INK, Color(WATER), 0.012)
		_: image = _bake_plate(24, SOOT, INK, IRON_LIGHT, 0.012)
	_textures[id] = ImageTexture.create_from_image(image)
	return _textures[id]


static func _grain(x: int, y: int, amount: float) -> float:
	var hashed := (x * 374761393 + y * 668265263) & 0x7fffffff
	hashed = ((hashed ^ (hashed >> 13)) * 1274126177) & 0x7fffffff
	return (float(hashed % 1000) / 999.0 - 0.5) * 2.0 * amount


static func _shade(color: Color, value: float) -> Color:
	return Color(clampf(color.r + value, 0, 1), clampf(color.g + value, 0, 1), clampf(color.b + value, 0, 1), color.a)


## Plate: dark rim, one lit inner line that fades toward the bottom, clipped corners.
static func _bake_plate(size: int, fill: Color, rim: Color, lit: Color, grain: float) -> Image:
	var image := Image.create(size, size, false, Image.FORMAT_RGBA8)
	for y in size:
		for x in size:
			var edge := mini(mini(x, y), mini(size - 1 - x, size - 1 - y))
			var color := _shade(fill, _grain(x, y, grain))
			if edge == 0:
				color = rim
			elif edge == 1:
				color = lit if y <= 1 else lit.lerp(rim, 0.45 if y < size - 2 else 0.62)
			var corner := mini(x, size - 1 - x) + mini(y, size - 1 - y)
			if corner < 2:
				color = Color(0, 0, 0, 0)
			elif corner == 2:
				color = rim
			image.set_pixel(x, y, color)
	return image


## Modal frame: soot-stained iron, a brass hairline and a rivet in every corner.
static func _bake_panel() -> Image:
	var size := 72
	var image := Image.create(size, size, false, Image.FORMAT_RGBA8)
	for y in size:
		for x in size:
			var edge := mini(mini(x, y), mini(size - 1 - x, size - 1 - y))
			var color := _shade(SOOT, _grain(x, y, 0.010) + _grain(x / 3, y / 3, 0.006))
			color.a = 0.985
			match edge:
				0: color = INK
				1: color = IRON_LIGHT if y < size / 2 else IRON
				2: color = IRON
				3: color = INK
				5: color = Color(BRASS, 1.0).lerp(SOOT, 0.45)
			var corner := Vector2(minf(x, size - 1 - x), minf(y, size - 1 - y))
			var rivet := corner.distance_to(Vector2(7, 7))
			if rivet < 2.6:
				color = AMBER.lerp(BRASS, 0.55) if corner.y < 7 else BRASS.darkened(0.35)
			elif rivet < 3.8:
				color = INK
			image.set_pixel(x, y, color)
	return image


## Contract paper: fibre grain, foxing, darkened and slightly uneven edges.
static func _bake_paper() -> Image:
	var size := 96
	var image := Image.create(size, size, false, Image.FORMAT_RGBA8)
	for y in size:
		for x in size:
			var edge := mini(mini(x, y), mini(size - 1 - x, size - 1 - y))
			var tone := _grain(x, y, 0.014) + _grain(x / 3, y, 0.010)
			var color := _shade(PAPER, tone)
			if edge < 10:
				color = color.lerp(Color("8d7447"), (1.0 - edge / 10.0) * 0.55)
			if edge == 0:
				color = Color("5d4829")
			elif edge == 1:
				color = Color("e2d5b2")
			image.set_pixel(x, y, color)
	return image
