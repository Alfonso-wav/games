@tool
extends McpTestSuite
## Reglas del GDD §6 y la spec T-003 §4-§5 sobre BoardModel (lógica pura, sin escena).


func suite_name() -> String:
	return "board_model"


## Tablero 5x5 con minas fijas en la columna 4 (este). Celdas: Vector2i(col, row).
func _make_fixed_board() -> BoardModel:
	var model := BoardModel.new(5, 5, 3, 1)
	var mines: Array[Vector2i] = [Vector2i(4, 0), Vector2i(4, 2), Vector2i(4, 4)]
	model.place_mines_at(mines)
	return model


func test_mines_never_in_safe_zone_of_first_probe() -> void:
	for rng_seed: int in 50:
		var model := BoardModel.new(10, 10, 15, rng_seed)
		var target := Vector2i(rng_seed % 10, (rng_seed * 7) % 10)
		var result: ProbeResult = model.probe(target)
		assert_true(result.was_first_probe)
		assert_eq(model.get_number(target), 0, "El primer sondeo siempre es un 0")
		for mine: Vector2i in model.get_mine_cells():
			var near: bool = absi(mine.x - target.x) <= 1 and absi(mine.y - target.y) <= 1
			assert_false(near, "Mina %s en la zona segura de %s (seed %d)" % [mine, target, rng_seed])
		assert_eq(model.get_mine_cells().size(), 15)


func test_same_seed_same_board_and_reset_reseeds() -> void:
	var a := BoardModel.new(10, 10, 15, 1234)
	var b := BoardModel.new(10, 10, 15, 1234)
	a.probe(Vector2i(5, 5))
	b.probe(Vector2i(5, 5))
	var first: Array[Vector2i] = a.get_mine_cells()
	assert_eq(first, b.get_mine_cells())
	a.reset(1234)
	assert_false(a.has_mines_placed())
	a.probe(Vector2i(5, 5))
	assert_eq(a.get_mine_cells(), first, "Con debug.seed, cada board_reset repite el tablero (spec §16)")


func test_reset_clears_everything() -> void:
	var model := _make_fixed_board()
	model.toggle_flag(Vector2i(0, 4))
	model.probe(Vector2i(4, 2))
	model.reset()
	assert_false(model.is_exploded())
	assert_eq(model.get_flag_count(), 0)
	assert_eq(model.get_open_safe_count(), 0)
	assert_eq(model.get_state(Vector2i(0, 4)), BoardModel.CellState.COVERED)


func test_numbers_count_neighbors() -> void:
	var model := _make_fixed_board()
	assert_eq(model.get_number(Vector2i(3, 1)), 2)
	assert_eq(model.get_number(Vector2i(3, 0)), 1)
	assert_eq(model.get_number(Vector2i(0, 0)), 0)


func test_cascade_opens_unflags_and_rings_are_bfs() -> void:
	var model := _make_fixed_board()
	model.toggle_flag(Vector2i(1, 1))
	assert_eq(model.get_mines_remaining(), 2)
	var result: ProbeResult = model.probe(Vector2i(0, 0))
	assert_eq(result.outcome, ProbeResult.Outcome.OPENED)
	assert_contains(result.unflagged, Vector2i(1, 1), "La cascada quita la bandera")
	assert_eq(model.get_state(Vector2i(1, 1)), BoardModel.CellState.OPEN)
	assert_eq(model.get_flag_count(), 0)
	assert_eq(result.rings[0], 0)
	for i: int in range(1, result.rings.size()):
		assert_true(result.rings[i] >= result.rings[i - 1], "Anillos en orden BFS")
	assert_eq(result.get_rings()[0], [Vector2i(0, 0)] as Array[Vector2i])
	# 22 seguras; (4,1) y (4,3) solo tocan números, así que la cascada no llega.
	assert_eq(result.opened.size(), 20)
	assert_false(result.won)


func test_win_autoflags_in_same_call() -> void:
	var model := _make_fixed_board()
	model.toggle_flag(Vector2i(4, 0))
	model.probe(Vector2i(0, 0))
	model.probe(Vector2i(4, 1))
	var last: ProbeResult = model.probe(Vector2i(4, 3))
	assert_true(last.won)
	assert_true(model.is_won())
	assert_eq(last.auto_flagged, [Vector2i(4, 2), Vector2i(4, 4)] as Array[Vector2i], "Autobanderas en orden row/col")
	assert_eq(model.get_mines_remaining(), 0)
	assert_eq(model.probe(Vector2i(0, 4)).outcome, ProbeResult.Outcome.IGNORED, "Tras ganar no se sondea")


func test_probe_blocked_on_flag_and_open() -> void:
	var model := _make_fixed_board()
	model.toggle_flag(Vector2i(3, 0))
	assert_eq(model.probe(Vector2i(3, 0)).outcome, ProbeResult.Outcome.BLOCKED)
	model.probe(Vector2i(3, 1))
	assert_eq(model.probe(Vector2i(3, 1)).outcome, ProbeResult.Outcome.BLOCKED)


func test_first_probe_on_flag_does_not_place_mines() -> void:
	var model := BoardModel.new(10, 10, 15, 7)
	model.toggle_flag(Vector2i(4, 0))
	assert_eq(model.probe(Vector2i(4, 0)).outcome, ProbeResult.Outcome.BLOCKED)
	assert_false(model.has_mines_placed(), "Spec §15.2")


func test_probe_out_of_bounds_is_ignored() -> void:
	var model := _make_fixed_board()
	assert_eq(model.probe(Vector2i(4, -1)).outcome, ProbeResult.Outcome.IGNORED)
	assert_eq(model.toggle_flag(Vector2i(5, 5)), BoardModel.FlagChange.NONE)


func test_mine_loses_and_reports_loss_cells() -> void:
	var model := _make_fixed_board()
	model.toggle_flag(Vector2i(0, 0))  # errónea
	model.toggle_flag(Vector2i(4, 0))  # correcta
	assert_eq(model.probe(Vector2i(4, 2)).outcome, ProbeResult.Outcome.MINE)
	assert_eq(model.get_exploded_cell(), Vector2i(4, 2))
	assert_eq(model.get_wrong_flags(), [Vector2i(0, 0)] as Array[Vector2i])
	assert_eq(model.get_unflagged_mine_cells(), [Vector2i(4, 4)] as Array[Vector2i], "Sin la que explotó")
	assert_eq(model.probe(Vector2i(1, 1)).outcome, ProbeResult.Outcome.IGNORED, "Tras perder no se sondea")


func test_mines_remaining_can_go_negative() -> void:
	var model := BoardModel.new(5, 5, 1, 3)
	model.toggle_flag(Vector2i(0, 0))
	model.toggle_flag(Vector2i(1, 0))
	model.toggle_flag(Vector2i(2, 0))
	assert_eq(model.get_mines_remaining(), -2)
