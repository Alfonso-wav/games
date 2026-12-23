@tool
extends McpTestSuite
## T-615 #13: ocultar la bandera mata el tween infinito del faro.


func suite_name() -> String:
	return "tile_beacon_hide"


func _tile() -> Tile:
	var tile := (load("res://scenes/board/tile.tscn") as PackedScene).instantiate() as Tile
	(Engine.get_main_loop() as SceneTree).root.add_child(tile)
	return tile


func test_hide_flag_kills_beacon_tween() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	var tile := _tile()
	tile._beacon_pilot = MeshInstance3D.new()  # el faro solo late con piloto; basta el nodo
	tile.add_child(tile._beacon_pilot)
	tile._set_beacon_pulse(true)
	assert_true(tile._beacon_tween != null and tile._beacon_tween.is_valid(), "faro late antes de ocultar")
	tile._hide_flag()
	assert_true(tile._beacon_tween == null or not tile._beacon_tween.is_valid(), "_hide_flag mata el tween del faro")
	tile.free()
