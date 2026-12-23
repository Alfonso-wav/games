@tool
extends McpTestSuite
## Número 3D: parpadeo de encendido, histéresis del disuelto por Tento y mezcla de opacidades
## (spec T-003 V.7 2.0.2/2.0.3, GDD «Decisiones T-037.8» D2). Los valores salen de board.json.


func suite_name() -> String:
	return "glyph_fades"


func _glyph_cfg() -> Dictionary:
	return GameConfig.load_from_file().get_section("glyph_3d")


func test_tento_fade_hysteresis() -> void:
	var g: Dictionary = _glyph_cfg()
	var r: float = float(g["tento_fade_radius_m"])
	var e: float = float(g["tento_fade_exit_m"])
	assert_gt(e, r, "La salida va por encima del radio de entrada")
	var mid: float = (r + e) * 0.5
	assert_true(Tile.tento_fade_state(false, r - 0.1, r, e), "Dentro del radio se disuelve")
	assert_false(Tile.tento_fade_state(true, e + 0.1, r, e), "Por encima de la salida vuelve")
	assert_true(Tile.tento_fade_state(true, mid, r, e), "En la banda conserva el disuelto")
	assert_false(Tile.tento_fade_state(false, mid, r, e), "En la banda conserva el entero")


func test_opacity_is_min_not_product() -> void:
	var g: Dictionary = _glyph_cfg()
	var near_op: float = 1.0 - float(g["near_fade_transparency"])
	var tento_op: float = float(g["tento_fade_opacity"])
	assert_eq(Tile.glyph_opacity(near_op, tento_op), minf(near_op, tento_op))
	assert_eq(Tile.glyph_opacity(1.0, tento_op), tento_op)


func test_appear_flicker_two_blackouts() -> void:
	var f: float = float(_glyph_cfg()["appear_flicker_s"])
	assert_eq(Tile.appear_power(0.0, 0.1 * f, f), 1.0, "Encendido al empezar")
	assert_eq(Tile.appear_power(0.30 * f, 0.31 * f, f), 0.0, "Primer apagón")
	assert_eq(Tile.appear_power(0.45 * f, 0.50 * f, f), 1.0, "Entre apagones")
	assert_eq(Tile.appear_power(0.65 * f, 0.66 * f, f), 0.0, "Segundo apagón")
	assert_eq(Tile.appear_power(0.80 * f, 0.90 * f, f), 1.0)
	assert_eq(Tile.appear_power(f, f + 0.1, f), 1.0, "Desde u >= 1, encendido")
	assert_eq(Tile.appear_power(0.20 * f, 0.45 * f, f), 0.0, "Un frame largo no se salta el apagón")
