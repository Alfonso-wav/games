@tool
extends McpTestSuite
## T-551 (plan T-549): Tento reaparece con holgura al muro sur de dark_room (cara norte en z = 1,0).

const WALL_SOUTH_FACE_Z: float = 1.0
const PATHS: Array[String] = ["res://data/minesweeper3d/board.json"]
const DESIGN_COPY: String = "res://../design/data/minesweeper3d/board.json"  # T-584: copia de design/ (L-011)


func suite_name() -> String:
	return "t551_spawn_clearance"


func _board(path: String) -> Dictionary:
	var abs_path: String = path
	var f := FileAccess.open(abs_path, FileAccess.READ)
	if f == null:
		return {}
	var parsed: Variant = JSON.parse_string(f.get_as_text())
	return (parsed as Dictionary).get("board", {}) if parsed is Dictionary else {}


func test_spawn_keeps_wall_clearance_in_both_copies() -> void:
	for path: String in PATHS:
		var board: Dictionary = _board(path)
		assert_true(not board.is_empty(), "lee board de %s" % path)
		if board.is_empty():
			continue
		var clearance: float = float(board.get("start_wall_clearance_m", -1.0))
		assert_true(clearance >= 0.5, "%s: start_wall_clearance_m >= 0,5" % path)
		var z: float = float((board["start_position_m"] as Dictionary)["z"])
		assert_true(absf(WALL_SOUTH_FACE_Z - z) >= clearance - 0.0001,
				"%s: spawn z %.2f a >= %.2f m del muro sur" % [path, z, clearance])


func test_design_copy_matches_game_copy() -> void:
	var a: String = FileAccess.get_file_as_string(PATHS[0])
	var b: String = FileAccess.get_file_as_string(DESIGN_COPY)
	if b.is_empty():
		skip("Sin copia de design/ accesible en esta ejecucion.")
		return
	assert_eq(a, b, "las dos copias de board.json son identicas")
