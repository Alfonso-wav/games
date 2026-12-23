@tool
extends McpTestSuite
## Flag v5 (T-037.A14mm, plan A14kk opcion B): geometria pura de MoleMotion y datos en board.json.


func suite_name() -> String:
	return "flag_v5_geometry"


func _near(a: float, b: float, tol: float, msg: String) -> void:
	assert_true(absf(a - b) <= tol, "%s: %f, se esperaba %f" % [msg, a, b])


func test_stand_distance_cardinal_and_diagonal() -> void:
	var center := Vector2(4.0, 6.0)
	var d := Vector2(1.0, 0.0)
	var stand: Vector2 = MoleMotion.flag_stand_point(center, d, 1.0)
	_near(stand.distance_to(center), 1.0, 0.001, "cardinal 1,00 m")
	var dd := Vector2(1.0, 1.0).normalized()
	_near(MoleMotion.flag_stand_point(center, dd, 1.5).distance_to(center), 1.5, 0.001, "diagonal 1,50 m")


func test_push_from_cell_center() -> void:
	var center := Vector2.ZERO
	var tile: float = 2.0
	var east_center := Vector2(tile, 0.0)
	var d := Vector2(1.0, 0.0)
	var stand: Vector2 = MoleMotion.flag_stand_point(east_center, d, 1.0)
	_near(MoleMotion.flag_push_m(center, stand, d, 1.0), 1.0, 0.001, "empuje cardinal 1,00")
	var dd := Vector2(1.0, 1.0).normalized()
	var diag_center: Vector2 = dd * tile * sqrt(2.0)
	var stand_d: Vector2 = MoleMotion.flag_stand_point(diag_center, dd, 1.5)
	_near(MoleMotion.flag_push_m(center, stand_d, dd, 1.33), 1.33, 0.01, "empuje diagonal 1,33")
	_near(MoleMotion.flag_push_m(stand, stand, d, 1.0), 0.0, 0.0001, "ya en stand: 0")
	_near(MoleMotion.flag_push_m(stand - d * 0.05, stand, d, 1.0), 0.0, 0.0001, "falta <0,10: 0")


func test_mast_inside_marked_tile() -> void:
	var center := Vector2(2.0, 0.0)
	var d := Vector2(1.0, 0.0)
	var root: Vector2 = MoleMotion.flag_stand_point(center, d, 1.0)
	var mast: Vector2 = MoleMotion.flag_mast_pos(root, d, 0.56, 0.05)
	assert_true(absf(mast.x - center.x) <= 0.95 and absf(mast.y - center.y) <= 0.95, "mastil dentro de la losa visual")
	_near(mast.x - center.x, -0.44, 0.001, "cardinal a 0,44 m del centro")
	var dd := Vector2(1.0, 1.0).normalized()
	var cd: Vector2 = Vector2(2.0, 2.0)
	var rd: Vector2 = MoleMotion.flag_stand_point(cd, dd, 1.5)
	var md: Vector2 = MoleMotion.flag_mast_pos(rd, dd, 0.56, 0.05)
	assert_true(absf(md.x - cd.x) <= 0.95 and absf(md.y - cd.y) <= 0.95, "mastil diagonal dentro de la losa")
	_near(md.distance_to(cd), 0.94, 0.06, "diagonal ~0,94 m del centro")


func test_tile_on_the_right_after_turn() -> void:
	for d: Vector2 in [Vector2(1, 0), Vector2(0, 1), Vector2(-1, 0), Vector2(0, -1), Vector2(1, 1).normalized(), Vector2(-1, 1).normalized()]:
		var f: Vector2 = MoleMotion.flag_front(d)
		# Derecha de Tento en Godot con frente f (XZ): (-f.y, f.x). Debe ser d.
		var right := Vector2(-f.y, f.x)
		assert_true(right.is_equal_approx(d), "la losa %s queda a la derecha" % d)
	# Rumbo final: este (90) gira a 0 (frente -Z); frente de Vector2(1,0) = (0,-1).
	var fe: Vector2 = MoleMotion.flag_front(Vector2(1.0, 0.0))
	assert_true(fe.is_equal_approx(Vector2(0.0, -1.0)), "este -> frente -Z")


func test_unflag_stand_from_mast_roundtrip() -> void:
	var d := Vector2(0.0, 1.0)
	var root := Vector2(3.0, 1.0)
	var mast: Vector2 = MoleMotion.flag_mast_pos(root, d, 0.56, 0.05)
	assert_true(MoleMotion.flag_stand_from_mast(mast, d, 0.56, 0.05).is_equal_approx(root), "unflag vuelve a la raiz")


func test_board_json_flag_v5_enabled() -> void:
	var raw: String = FileAccess.get_file_as_string("res://data/minesweeper3d/board.json")
	var data: Dictionary = JSON.parse_string(raw)
	var mole: Dictionary = data.get("mole", {})
	assert_true(mole.has("flag_v5_enabled") and mole["flag_v5_enabled"] == true, "mole.flag_v5_enabled true (D-007, encendido)")
	var design: String = FileAccess.get_file_as_string("res://data/minesweeper3d/board.json")
	assert_true(design == raw, "lectura estable")
