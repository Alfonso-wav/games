@tool
extends McpTestSuite
## T-629.5 fase A: datos por nivel (fusión sobre board.json, repartos, zona despejada y reentrada).

const HALL: String = "res://data/minesweeper3d/levels/house_hall.json"
const TMP: String = "user://test_level_data.json"


func suite_name() -> String:
	return "level_data"


func suite_setup(_ctx: Dictionary) -> void:
	if Engine.is_editor_hint():
		skip_suite("Usa GameState: tools/godot/run_tests_headless.ps1")


func teardown() -> void:
	GameState.load_level()
	if FileAccess.file_exists(TMP):
		DirAccess.remove_absolute(TMP)


func _write(board: Dictionary) -> void:
	var file := FileAccess.open(TMP, FileAccess.WRITE)
	file.store_string(JSON.stringify({"board": board}))
	file.close()


func _cell(row: int, col: int) -> Dictionary:
	return {"row": row, "col": col}


## Tres repartos de 7x3 con 4 minas; esquina SO libre y sin partida ganada de salida.
func _layouts() -> Array:
	return [
		[_cell(0, 3), _cell(1, 5), _cell(2, 2), _cell(2, 6)],
		[_cell(0, 4), _cell(1, 3), _cell(2, 5), _cell(0, 6)],
		[_cell(2, 0), _cell(0, 3), _cell(1, 6), _cell(2, 4)],
	]


func _house_board(extra: Dictionary = {}) -> Dictionary:
	var board: Dictionary = {"width": 7, "height": 3, "mines": 4, "tile_size_m": 1.0}
	board.merge(extra, true)
	return board


func _full_level() -> Dictionary:
	return _house_board({"layouts": _layouts(), "cleared_cells": [_cell(0, 0), _cell(0, 1)]})


## Sondea todas las losas seguras. Devuelve cuántos sondeos dijeron ser el primero.
func _play_to_win(model: BoardModel) -> int:
	var firsts: int = 0
	for row: int in model.height:
		for col: int in model.width:
			var cell := Vector2i(col, row)
			if model.is_finished() or model.is_mine(cell) or model.get_state(cell) != BoardModel.CellState.COVERED:
				continue
			if model.probe(cell).was_first_probe:
				firsts += 1
	return firsts


# --- Nivel por defecto ---------------------------------------------------------

func test_default_level_unchanged() -> void:
	var config: GameConfig = GameConfig.load_from_file()
	assert_eq(Vector3i(config.board_width, config.board_height, config.mine_count), Vector3i(10, 10, 15))
	assert_eq(config.piece_scale, 1.0)
	assert_true(config.layouts.is_empty() and config.cleared_cells.is_empty())
	var model: BoardModel = config.make_board_model()
	assert_false(model.has_mines_placed(), "minas en el primer sondeo, como siempre")
	assert_true(model.get_initial_open_cells().is_empty())
	assert_eq(model.get_layout_index(), -1)


## Referencia escrita aparte con el algoritmo original de la spec §5.1.
func test_default_random_sequence_unchanged() -> void:
	for rng_seed: int in [0, 7, 12345]:
		var rng := RandomNumberGenerator.new()
		rng.seed = rng_seed
		var model := BoardModel.new(10, 10, 15, rng_seed)
		for round_i: int in 2:
			var center := Vector2i(4, 0) if round_i == 0 else Vector2i(6, 5)
			var candidates: Array[int] = []
			for i: int in 100:
				if absi(i % 10 - center.x) > 1 or absi(floori(i / 10.0) - center.y) > 1:
					candidates.append(i)
			for i: int in range(candidates.size() - 1, 0, -1):
				var j: int = rng.randi_range(0, i)
				var tmp: int = candidates[i]
				candidates[i] = candidates[j]
				candidates[j] = tmp
			var expected: Array[int] = candidates.slice(0, 15)
			expected.sort()
			var got: Array[int] = []
			model.probe(center)
			for c: Vector2i in model.get_mine_cells():
				got.append(c.y * 10 + c.x)
			assert_eq(got, expected, "semilla %d, ronda %d" % [rng_seed, round_i])
			model.reset()


# --- Fusión y validación ---------------------------------------------------------

func test_merge_does_not_mutate_inputs() -> void:
	var base: Dictionary = {"a": {"x": 1, "deep": {"k": 1}, "list": [1, 2]}, "b": 2}
	var level: Dictionary = {"_c": "nota", "a": {"x": 9, "_n": "nota", "deep": {"j": 3}, "list": [7]}}
	var base_copy: Dictionary = base.duplicate(true)
	var level_copy: Dictionary = level.duplicate(true)
	var merged: Dictionary = GameConfig.merge_level(base, level)
	assert_eq(merged, {"a": {"x": 9, "deep": {"k": 1, "j": 3}, "list": [7]}, "b": 2})
	(merged["a"]["list"] as Array).append(8)
	merged["a"]["deep"]["k"] = 99
	assert_eq(base, base_copy, "la base no cambia")
	assert_eq(level, level_copy, "el nivel no cambia")


func test_house_hall_file() -> void:
	var config: GameConfig = GameConfig.load_level(HALL)
	assert_true(config != null, "carga")
	assert_eq(Vector3i(config.board_width, config.board_height, config.mine_count), Vector3i(7, 3, 4))
	assert_eq(config.tile_size_m, 1.0)
	assert_eq(config.piece_scale, 0.5)
	assert_eq(config.source_path, HALL)
	assert_eq(config.make_geometry().world_to_cell(config.start_position), config.start_cell)
	assert_eq(config.get_float("character", "capsule_radius_m"), 0.45)
	var base: GameConfig = GameConfig.load_from_file()
	assert_eq(config.max_speed_mps, base.max_speed_mps, "lo no citado viene de board.json")
	assert_eq(config.number_colors, base.number_colors)
	assert_eq(base.board_width, 10, "la base sigue igual")


## Una clave mal escrita en el nivel no daría error y se ignoraría: aquí salta. Las opcionales de nivel (el
## código tiene su valor por defecto y board.json no las lleva) se nombran una a una, con su sección.
func test_house_hall_keys_exist_in_base() -> void:
	var base: Dictionary = JsonFile.load_dictionary(GameConfig.DEFAULT_PATH)
	var level: Dictionary = JsonFile.load_dictionary(HALL)
	var optional: Array[String] = ["glyph_3d.fixed_tilt_deg", "board.layouts", "board.cleared_cells",
			"camera.mode", "camera.fixed_views", "camera.look_hide_groups"]
	for section: String in level:
		if section.begins_with("_"):
			continue
		for key: String in level[section]:
			if key.begins_with("_") or "%s.%s" % [section, key] in optional:
				continue
			assert_true((base[section] as Dictionary).has(key), "%s.%s existe en board.json" % [section, key])


func test_validation_errors() -> void:
	var good: Array = _layouts()[0]
	var cases: Dictionary[String, Dictionary] = {
		"debe ser un entero": {"width": 7.5},
		"> 0": {"tile_size_m": 0},
		">= 1": {"height": 0},
		"caben de 0 a 12": {"mines": 13},
		"fuera del tablero": {"cleared_cells": [_cell(3, 0)]},
		"repetida": {"cleared_cells": [_cell(0, 0), _cell(0, 0)]},
		"con enteros": {"cleared_cells": [{"row": 0}]},
		"lista de {row, col}": {"cleared_cells": 3},
		"debe ser una lista": {"layouts": "no"},
		"tiene 3 minas": {"layouts": [good.slice(0, 3)]},
		"mina en la zona despejada": {"layouts": [good], "cleared_cells": [_cell(0, 3)]},
	}
	for expected: String in cases:
		var text: String = "; ".join(GameConfig.find_level_errors(_house_board(cases[expected])))
		assert_true(text.contains(expected), "«%s» en «%s»" % [expected, text])
	assert_true(GameConfig.find_level_errors({}).size() > 0, "faltan claves")
	assert_true(GameConfig.find_level_errors(_house_board()).is_empty(), "sin claves opcionales")
	assert_true(GameConfig.find_level_errors(_full_level()).is_empty(), "nivel completo")


func test_layout_already_won_is_rejected() -> void:
	# Las 4 minas en la columna este y su vecina: la cascada desde el oeste abre todo lo demás.
	var layout: Array = [_cell(0, 6), _cell(1, 6), _cell(2, 6), _cell(1, 5)]
	var board: Dictionary = _house_board({"layouts": [layout],
			"cleared_cells": [_cell(0, 0), _cell(0, 5), _cell(2, 5)]})
	assert_true("; ".join(GameConfig.find_level_errors(board)).contains("queda ganada"))


func test_bad_file_names_path_and_returns_null() -> void:
	assert_true(GameConfig.load_level("res://no_existe.json", true) == null)
	assert_true(JsonFile.last_error.contains("no_existe.json"))
	_write({"width": 7, "height": 3, "mines": 99})
	assert_true(GameConfig.load_level(TMP, true) == null)
	assert_true(JsonFile.last_error.contains(TMP), JsonFile.last_error)


# --- Repartos y zona despejada -----------------------------------------------------

func _model_from(board: Dictionary) -> BoardModel:
	_write(board)
	return GameConfig.load_level(TMP).make_board_model()


func test_layouts_rotate_without_immediate_repeat() -> void:
	var model: BoardModel = _model_from(_full_level())
	var seen: Dictionary[int, bool] = {}
	var last: int = -1
	for i: int in 60:
		var index: int = model.get_layout_index()
		assert_true(index != last, "no repite el anterior")
		last = index
		seen[index] = true
		var expected: Array[Vector2i] = []
		for c: Dictionary in _layouts()[index]:
			expected.append(Vector2i(c["col"], c["row"]))
		for c: Vector2i in expected:
			assert_true(model.is_mine(c))
		assert_eq(model.get_mine_cells().size(), 4)
		model.reset()
	assert_eq(seen.size(), 3, "salen los tres")


func test_layout_reproducible_with_seed() -> void:
	var model: BoardModel = _model_from(_full_level())
	for rng_seed: int in 8:
		model.reset(rng_seed)
		var first: Array[Vector2i] = model.get_mine_cells()
		model.reset(rng_seed)
		assert_eq(model.get_mine_cells(), first, "semilla %d" % rng_seed)


func test_cleared_zone_open_and_first_probe() -> void:
	var model: BoardModel = _model_from(_full_level())
	for i: int in 12:
		var opened: Array[Vector2i] = model.get_initial_open_cells()
		assert_true(opened.has(Vector2i(0, 0)) and opened.has(Vector2i(1, 0)))
		assert_eq(model.get_open_safe_count(), opened.size())
		for c: Vector2i in opened:
			assert_eq(model.get_state(c), BoardModel.CellState.OPEN)
		assert_false(model.is_finished())
		var mines: Array[Vector2i] = model.get_mine_cells()
		assert_eq(model.probe(Vector2i(0, 0)).outcome, ProbeResult.Outcome.BLOCKED)
		assert_eq(_play_to_win(model), 1, "un único primer sondeo")
		assert_true(model.is_won())
		assert_eq(model.get_mine_cells(), mines, "el primer sondeo no recoloca")
		model.reset()


## El recuento de vecinas de cada losa de la zona sale bien y nunca hay mina en ella.
func test_cleared_zone_without_layouts() -> void:
	var model: BoardModel = _model_from(_house_board({"cleared_cells": [_cell(0, 0), _cell(0, 1), _cell(0, 2)]}))
	for i: int in 100:
		assert_true(model.has_mines_placed())
		assert_eq(model.get_mine_cells().size(), 4)
		assert_false(model.is_won(), "nunca empieza ganada")
		for col: int in 3:
			assert_false(model.is_mine(Vector2i(col, 0)))
			assert_eq(model.get_state(Vector2i(col, 0)), BoardModel.CellState.OPEN)
		model.reset()


func test_flags_before_first_probe_do_not_start_round() -> void:
	var model: BoardModel = _model_from(_full_level())
	var mine: Vector2i = model.get_mine_cells()[0]
	model.toggle_flag(mine)
	assert_eq(model.get_mines_remaining(), 3)
	assert_eq(model.probe(mine).was_first_probe, false, "sondeo bloqueado por la bandera")
	model.toggle_flag(mine)
	var result: ProbeResult = model.probe(mine)
	assert_eq(result.outcome, ProbeResult.Outcome.MINE, "con reparto no hay red en el primer sondeo")
	assert_true(result.was_first_probe)


# --- Reentrada -----------------------------------------------------------------------

func test_model_reentry() -> void:
	for board: Dictionary in [_house_board(), _full_level()]:
		var model: BoardModel = _model_from(board)
		for i: int in 10:
			assert_false(model.is_finished())
			assert_eq(model.get_flag_count(), 0)
			assert_eq(model.mine_count, 4)
			if i % 2 == 0:
				assert_true(model.probe(Vector2i(6, 2)).was_first_probe)
				if model.is_exploded():
					model.reset()
					continue
				_play_to_win(model)
				assert_true(model.is_won())
			else:
				model.probe(Vector2i(3, 1))
				if not model.is_finished():
					model.probe(model.get_mine_cells()[0])
				assert_true(model.is_finished())
			model.reset()


func test_reset_restores_configured_mines() -> void:
	var model := BoardModel.new(7, 3, 4, 1)
	var one: Array[Vector2i] = [Vector2i(3, 1)]
	model.place_mines_at(one)
	assert_eq(model.mine_count, 1)
	model.reset()
	assert_eq(model.mine_count, 4)


func test_state_round_trip_between_levels() -> void:
	for i: int in 3:
		assert_true(GameState.load_level(HALL))
		assert_eq(GameState.config.board_width, 7)
		assert_eq(GameState.mines_remaining, 4)
		GameState.new_round()
		GameState.start_round()
		GameState.set_mines_remaining(1)
		if i % 2 == 0:
			GameState.win()
		else:
			GameState.lose(Vector2i.ZERO)
		GameState.set_blackout(true)
		GameState.set_cine(true)
		GameState.set_looking(true)
		var generation: int = GameState.generation
		assert_true(GameState.load_level(), "vuelta al nivel por defecto")
		assert_eq(GameState.config.board_width, 10)
		assert_eq(GameState.mines_remaining, 15)
		assert_eq(GameState.phase, GameState.Phase.READY)
		assert_eq(GameState.elapsed_s, 0.0)
		assert_true(GameState.generation > generation, "descarta lo retrasado")
		assert_false(GameState.is_blackout or GameState.is_cine or GameState.is_looking or GameState.is_paused)
		assert_true(GameState.accepts_mole_input())


func test_state_keeps_level_on_failure() -> void:
	assert_true(GameState.load_level(HALL))
	var before: GameConfig = GameState.config
	assert_false(GameState.load_level("res://no_existe.json", true))
	assert_eq(GameState.config, before)
	assert_eq(GameState.mines_remaining, 4)
