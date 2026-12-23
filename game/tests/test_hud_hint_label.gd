@tool
extends McpTestSuite
## T-079b3: etiqueta CRT de controles (VT323, #62C79B al 88 %, oculta a los 10 s).


func suite_name() -> String:
	return "hud_hint_label"


func _make_hud() -> Hud:
	var root: Window = (Engine.get_main_loop() as SceneTree).root
	var hud := (load("res://scenes/ui/hud.tscn") as PackedScene).instantiate() as Hud
	root.add_child(hud)
	return hud


func test_label_uses_font_and_color() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads reales: se prueba con run_tests_headless.ps1.")
		return
	var hud := _make_hud()
	var row := hud.get_node("%HintRow1") as Label
	var font := row.get_theme_font(&"font") as FontFile
	assert_true(font != null and font.resource_path.ends_with("VT323-Regular.ttf"), "fuente VT323")
	assert_eq(font.antialiasing, TextServer.FONT_ANTIALIASING_NONE, "sin antialiasing")
	assert_eq(row.get_theme_color(&"font_color"), Color("#62C79B", 0.88), "color 62C79B al 88 %")
	assert_true(row.uppercase, "mayúsculas")
	assert_true(row.text.contains("  ·  "), "separador de 2 espacios")
	var panel := hud.get_node("%Hint").get_parent() as PanelContainer
	var box := panel.get_theme_stylebox(&"panel") as StyleBoxTexture
	assert_true(box != null and box.texture != null, "StyleBoxTexture con textura")
	assert_eq(box.get_texture_margin(SIDE_LEFT), 12.0, "margen 9-slice 12")
	assert_eq(box.axis_stretch_horizontal, StyleBoxTexture.AXIS_STRETCH_MODE_TILE, "modo tile")
	assert_eq(panel.texture_filter, CanvasItem.TEXTURE_FILTER_NEAREST, "filtro Nearest")
	hud.free()


func test_label_hidden_after_10_s() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads reales: se prueba con run_tests_headless.ps1.")
		return
	GameState.hint_seen_probe = false
	var hud := _make_hud()
	var panel := hud.get_node("%Hint").get_parent() as Control
	assert_true(panel.visible, "visible al empezar")
	hud._hint_tween.custom_step(9.9)
	assert_true(panel.visible, "sigue visible a los 9,9 s")
	hud._hint_tween.custom_step(0.8)
	assert_false(panel.visible, "invisible tras 10 s + fundido")
	hud.free()
