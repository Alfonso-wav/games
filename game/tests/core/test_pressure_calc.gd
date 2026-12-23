@tool
extends McpTestSuite
## T-056 (spec T-003 V.13): presión del sonido adaptativo sobre PressureCalc (lógica pura, sin escena).
## Ocho grupos del plan game/plans/T-056-plan.md §5. Las cifras salen de board.json > audio_pressure.

const LAYERS: Array[String] = ["l0_room", "l1_drone", "l2_pulse", "l3_strain"]
const FORBIDDEN_READS: Array[String] = ["is_mine", "get_mine_cells", "get_unflagged_mine_cells", "get_wrong_flags"]

var _config: GameConfig
var _ap: Dictionary
## Llamadas a number_of con una losa que no está abierta (debe quedarse en 0).
var _bad_number_calls: int = 0


func suite_name() -> String:
	return "pressure_calc"


func setup() -> void:
	_config = GameConfig.load_from_file(GameConfig.DEFAULT_PATH)
	_ap = _config.get_section("audio_pressure")


func _near(actual: float, expected: float, tolerance: float, msg: String) -> void:
	assert_true(absf(actual - expected) <= tolerance, "%s: %.4f, se esperaba %.4f ± %.4f" % [msg, actual, expected, tolerance])


func _sub(key: String) -> Dictionary:
	return _ap.get(key, {}) as Dictionary


func _f(dict: Dictionary, key: String) -> float:
	return float(dict.get(key, 0.0))


## Vista 10×10 hecha a mano: states y numbers son lo único visible. No hay minas en ella.
func _view(states: Dictionary, numbers: Dictionary, mine_count: int = 15) -> PressureCalc.View:
	var view := PressureCalc.View.new()
	view.state_of = func(cell: Vector2i) -> int:
		return int(states.get(cell, PressureCalc.COVERED))
	view.number_of = func(cell: Vector2i) -> int:
		if int(states.get(cell, PressureCalc.COVERED)) != PressureCalc.OPEN:
			_bad_number_calls += 1
		return int(numbers.get(cell, 0))
	view.neighbors_of = func(cell: Vector2i) -> Array[Vector2i]:
		var out: Array[Vector2i] = []
		for dy: int in range(-1, 2):
			for dx: int in range(-1, 2):
				var c := cell + Vector2i(dx, dy)
				if (dx != 0 or dy != 0) and c.x >= 0 and c.y >= 0 and c.x < 10 and c.y < 10:
					out.append(c)
		return out
	for y: int in 10:
		for x: int in 10:
			view.all_cells.append(Vector2i(x, y))
	view.mine_count = mine_count
	return view


## Vista de un BoardModel real a través de lo visible (lo mismo que hace PressureMeter).
func _model_view(model: BoardModel) -> PressureCalc.View:
	var view := PressureCalc.View.new()
	view.state_of = func(cell: Vector2i) -> int:
		match model.get_state(cell):
			BoardModel.CellState.OPEN:
				return PressureCalc.OPEN
			BoardModel.CellState.FLAGGED:
				return PressureCalc.FLAGGED
		return PressureCalc.COVERED
	view.number_of = func(cell: Vector2i) -> int:
		if model.get_state(cell) != BoardModel.CellState.OPEN:
			_bad_number_calls += 1
		return model.get_number(cell)
	view.neighbors_of = func(cell: Vector2i) -> Array[Vector2i]:
		return model.get_neighbors(cell)
	for y: int in model.height:
		for x: int in model.width:
			view.all_cells.append(Vector2i(x, y))
	view.mine_count = model.mine_count
	return view


# --- 1. Solo lo visible -----------------------------------------------------------

func test_sources_never_read_hidden_mines() -> void:
	for path: String in ["res://scripts/core/pressure_calc.gd", "res://scripts/autoload/pressure_meter.gd"]:
		var src: String = FileAccess.get_file_as_string(path)
		assert_true(src.length() > 0, "%s se lee" % path)
		for word: String in FORBIDDEN_READS:
			assert_false(src.contains(word), "%s no usa %s" % [path, word])


func test_same_visible_state_same_risk_with_different_mines() -> void:
	# Mismo estado visible (una sola losa abierta con su número) y minas en sitios distintos.
	var a := BoardModel.new(10, 10, 3, 1)
	var b := BoardModel.new(10, 10, 3, 2)
	var mines_a: Array[Vector2i] = [Vector2i(3, 4), Vector2i(9, 9), Vector2i(0, 9)]
	var mines_b: Array[Vector2i] = [Vector2i(5, 6), Vector2i(9, 0), Vector2i(0, 0)]
	a.place_mines_at(mines_a)
	b.place_mines_at(mines_b)
	a.probe(Vector2i(4, 5))
	b.probe(Vector2i(4, 5))
	assert_eq(a.get_number(Vector2i(4, 5)), b.get_number(Vector2i(4, 5)), "mismo número visible")
	assert_eq(a.get_open_safe_count(), 1, "solo se abre la sondeada (a)")
	assert_eq(b.get_open_safe_count(), 1, "solo se abre la sondeada (b)")
	_bad_number_calls = 0
	var va := _model_view(a)
	var vb := _model_view(b)
	for cell: Vector2i in [Vector2i(3, 4), Vector2i(5, 6), Vector2i(4, 4), Vector2i(8, 8)]:
		assert_eq(PressureCalc.risk_for_cell(va, cell), PressureCalc.risk_for_cell(vb, cell), "riesgo igual en %s" % cell)
	assert_eq(_bad_number_calls, 0, "nunca pide el número de una losa tapada")


# --- 2. Riesgo ----------------------------------------------------------------------

func test_risk_start_of_board() -> void:
	var p: float = PressureCalc.risk_for_cell(_view({}, {}), Vector2i(4, 4))
	_near(p, 0.15, 0.0001, "inicio: 15/100")
	_near(PressureCalc.risk_norm(p, _f(_ap, "risk_ref_p")), 0.3, 0.0001, "inicio normalizado")


func test_risk_next_to_two_with_flag() -> void:
	# Un 2 en (5,5) con 1 baliza y 3 tapadas sin baliza alrededor; el resto de sus vecinas abiertas.
	var states: Dictionary = {}
	var numbers: Dictionary = {Vector2i(5, 5): 2}
	states[Vector2i(5, 5)] = PressureCalc.OPEN
	var covered: Array[Vector2i] = [Vector2i(4, 4), Vector2i(5, 4), Vector2i(6, 4)]
	for dy: int in range(-1, 2):
		for dx: int in range(-1, 2):
			var c := Vector2i(5 + dx, 5 + dy)
			if c != Vector2i(5, 5) and not covered.has(c):
				states[c] = PressureCalc.OPEN
	states[Vector2i(4, 6)] = PressureCalc.FLAGGED
	_bad_number_calls = 0
	var p: float = PressureCalc.risk_for_cell(_view(states, numbers), Vector2i(5, 4))
	_near(p, 1.0 / 3.0, 0.0001, "p = (2 − 1) / 3")
	_near(PressureCalc.risk_norm(p, _f(_ap, "risk_ref_p")), 0.667, 0.001, "riesgo normalizado")
	assert_eq(_bad_number_calls, 0, "solo números de abiertas")


func test_risk_zero_cases() -> void:
	var states: Dictionary = {}
	for y: int in 10:
		for x: int in 10:
			states[Vector2i(x, y)] = PressureCalc.FLAGGED
	states[Vector2i(4, 4)] = PressureCalc.OPEN
	# Sin tapadas sin baliza en todo el tablero.
	assert_eq(PressureCalc.risk_for_cell(_view(states, {}), Vector2i(5, 5)), 0.0, "objetivo con baliza = 0")
	assert_eq(PressureCalc.risk_for_cell(_view({Vector2i(1, 1): PressureCalc.OPEN}, {}), Vector2i(1, 1)), 0.0, "objetivo abierto = 0")
	# Vecina abierta cuyo único hueco es la propia objetivo: 1 tapada, número 0 → p 0, sin dividir por 0.
	var all_open: Dictionary = {}
	for y: int in 10:
		for x: int in 10:
			all_open[Vector2i(x, y)] = PressureCalc.OPEN
	all_open[Vector2i(0, 0)] = PressureCalc.COVERED
	assert_eq(PressureCalc.risk_for_cell(_view(all_open, {}), Vector2i(0, 0)), 0.0, "sin riesgo en vecinas a 0")
	# Sin tapadas en todo el tablero: denominador 0 → 0.
	var view := _view({}, {})
	view.state_of = func(_c: Vector2i) -> int: return PressureCalc.FLAGGED
	assert_eq(PressureCalc.risk_for_cell(view, Vector2i(2, 2)), 0.0, "todas con baliza")


func test_risk_takes_max_neighbor() -> void:
	# Objetivo (5,5). Vecina (4,5) es un 1 con 4 tapadas; vecina (6,5) es un 3 con 4 tapadas → manda 3/4.
	var states: Dictionary = {Vector2i(4, 5): PressureCalc.OPEN, Vector2i(6, 5): PressureCalc.OPEN}
	for c: Vector2i in [Vector2i(3, 4), Vector2i(3, 5), Vector2i(3, 6), Vector2i(4, 4), Vector2i(4, 6),
			Vector2i(7, 4), Vector2i(7, 5), Vector2i(7, 6), Vector2i(6, 4), Vector2i(6, 6)]:
		states[c] = PressureCalc.OPEN
	# Tapadas: (4,5)→ (5,4),(5,5),(5,6) = 3; (6,5) → (5,4),(5,5),(5,6) = 3.
	var numbers: Dictionary = {Vector2i(4, 5): 1, Vector2i(6, 5): 3}
	var p: float = PressureCalc.risk_for_cell(_view(states, numbers), Vector2i(5, 5))
	_near(p, 1.0, 0.0001, "manda el máximo (3/3)")
	numbers[Vector2i(6, 5)] = 2
	_near(PressureCalc.risk_for_cell(_view(states, numbers), Vector2i(5, 5)), 2.0 / 3.0, 0.0001, "máximo 2/3")


# --- 3. Pesos -----------------------------------------------------------------------

func test_weights_sum_to_one() -> void:
	var weights: Dictionary = _sub("weights")
	assert_true(weights.has("_note"), "la nota sigue en los datos")
	_near(PressureCalc.weights_sum(weights), 1.0, 0.0001, "pesos")


# --- 4. Objetivo --------------------------------------------------------------------

func _inputs(risk: float, here_n: int, idle_s: float, open_safe: int, streak_n: int) -> Dictionary:
	return {
		"risk": risk,
		"number_here": PressureCalc.number_here(here_n, int(_f(_ap, "number_here_cap"))),
		"hesitate": PressureCalc.hesitate(idle_s, _f(_ap, "hesitate_full_s")),
		"progress": PressureCalc.progress(open_safe, 85, _f(_ap, "progress_exponent")),
		"streak": PressureCalc.streak(streak_n, int(_f(_ap, "streak_cap"))),
	}


func test_target_floor() -> void:
	var weights: Dictionary = _sub("weights")
	var floor_factor: float = _f(_ap, "risk_floor_factor")
	var t: float = PressureCalc.target(_inputs(1.0, 0, 0.0, 0, 0), weights, floor_factor)
	_near(t, maxf(_f(weights, "risk"), floor_factor), 0.0001, "suelo risk × 0,8")


func test_target_spec_situations() -> void:
	var weights: Dictionary = _sub("weights")
	var floor_factor: float = _f(_ap, "risk_floor_factor")
	# Inicio: la suma ponderada da ≈ 0,11 (en READY el objetivo real es ready_target; ver informe T-056i).
	_near(PressureCalc.weighted_sum(_inputs(0.3, 0, 0.0, 0, 0), weights), 0.11, 0.02, "inicio (suma)")
	# Inicio en PLAYING sin sondear: el suelo de riesgo (0,8 × 0,3) manda, objetivo ≈ 0,24.
	_near(PressureCalc.target(_inputs(0.3, 0, 0.0, 0, 0), weights, floor_factor), 0.24, 0.02, "inicio (objetivo)")
	_near(PressureCalc.target(_inputs(0.67, 1, 4.0, 40, 5), weights, floor_factor), 0.53, 0.02, "medio tablero")
	_near(PressureCalc.target(_inputs(1.0, 3, 10.0, 80, 8), weights, floor_factor), 0.83, 0.02, "últimas losas")


# --- 5. Suavizado -------------------------------------------------------------------

func _smooth_steps(start: float, goal: float, ticks: int, max_fall_override: float = -1.0) -> Array[float]:
	var s: Dictionary = _sub("smoothing")
	var dt: float = 1.0 / _f(_ap, "update_hz")
	var max_fall: float = _f(s, "max_fall_per_s") if max_fall_override < 0.0 else max_fall_override
	var out: Array[float] = [start]
	var p: float = start
	for i: int in ticks:
		p = PressureCalc.smooth(p, goal, dt, _f(s, "attack_s"), _f(s, "release_s"), _f(s, "max_rise_per_s"), max_fall)
		out.append(p)
	return out


func test_smooth_rise_takes_at_least_2_9_s() -> void:
	var steps := _smooth_steps(0.0, 1.0, 200)
	assert_true(steps[28] < 0.99, "a 2,8 s aún no ha llegado (%.3f)" % steps[28])
	var reach: int = -1
	for i: int in steps.size():
		if steps[i] >= 0.99:
			reach = i
			break
	assert_true(reach >= 29, "0 → 0,99 tarda ≥ 2,9 s (tick %d)" % reach)


func test_smooth_fall_takes_at_least_6_7_s() -> void:
	var steps := _smooth_steps(1.0, 0.0, 400)
	for i: int in 67:
		assert_true(steps[i] > 0.01, "a %.1f s sigue por encima de 0,01" % (i * 0.1))


func test_smooth_slope_never_exceeded() -> void:
	var s: Dictionary = _sub("smoothing")
	var dt: float = 1.0 / _f(_ap, "update_hz")
	var rise: float = _f(s, "max_rise_per_s") * dt + 0.000001
	var fall: float = _f(s, "max_fall_per_s") * dt + 0.000001
	for steps: Array[float] in [_smooth_steps(0.0, 1.0, 100), _smooth_steps(1.0, 0.0, 100)]:
		for i: int in range(1, steps.size()):
			var d: float = steps[i] - steps[i - 1]
			assert_true(d <= rise and -d <= fall, "paso %d: %.4f" % [i, d])
	# Objetivo alternando 0 y 1 cada tick (losas objetivo seguidas muy distintas).
	var p: float = 0.5
	for i: int in 100:
		var goal: float = float(i % 2)
		var next: float = PressureCalc.smooth(p, goal, dt, _f(s, "attack_s"), _f(s, "release_s"), _f(s, "max_rise_per_s"), _f(s, "max_fall_per_s"))
		assert_true(next - p <= rise and p - next <= fall, "alterno %d sin salto" % i)
		p = next


func test_smooth_converges_without_overshoot() -> void:
	var up := _smooth_steps(0.2, 0.6, 300)
	var down := _smooth_steps(0.9, 0.3, 300)
	for i: int in range(1, up.size()):
		assert_true(up[i] >= up[i - 1] and up[i] <= 0.6 + 0.000001, "sube sin pasarse (%d)" % i)
		assert_true(down[i] <= down[i - 1] and down[i] >= 0.3 - 0.000001, "baja sin pasarse (%d)" % i)
	_near(up.back(), 0.6, 0.01, "converge arriba")
	_near(down.back(), 0.3, 0.01, "converge abajo")


func test_smooth_win_ignores_max_fall() -> void:
	var win: Dictionary = _sub("win")
	assert_true(bool(win.get("ignore_max_fall", false)), "win.ignore_max_fall")
	var s: Dictionary = _sub("smoothing")
	var dt: float = 1.0 / _f(_ap, "update_hz")
	var p: float = 1.0
	for i: int in 10:
		p = PressureCalc.smooth(p, 0.0, dt, _f(s, "attack_s"), _f(win, "release_s"), _f(s, "max_rise_per_s"), 0.0)
	_near(p, exp(-1.0 / _f(win, "release_s")), 0.001, "1 s de caída solo exponencial")
	assert_true(p < 1.0 - _f(s, "max_fall_per_s"), "cae más rápido que el límite de pendiente")


# --- 6. Tramos de capas -------------------------------------------------------------

func _layer(key: String, pressure: float) -> float:
	var layers: Dictionary = _sub("layers")
	var l: Dictionary = layers.get(key, {}) as Dictionary
	return PressureCalc.layer_db(pressure, _f(l, "fade_in_from"), _f(l, "fade_in_to"), _f(l, "level_db"), _f(layers, "mute_db"))


func test_layer_ranges() -> void:
	var layers: Dictionary = _sub("layers")
	var mute: float = _f(layers, "mute_db")
	var l1: Dictionary = layers["l1_drone"]
	_near(_layer("l1_drone", _f(l1, "fade_in_from")), mute, 0.0001, "L1 al empezar el tramo")
	_near(_layer("l1_drone", _f(l1, "fade_in_to")), _f(l1, "level_db"), 0.0001, "L1 al llenar")
	var mid: float = (_f(l1, "fade_in_from") + _f(l1, "fade_in_to")) * 0.5
	_near(_layer("l1_drone", mid), (mute + _f(l1, "level_db")) * 0.5, 0.0001, "L1 lineal en dB")
	for key: String in ["l2_pulse", "l3_strain"]:
		var l: Dictionary = layers[key]
		_near(_layer(key, _f(l, "fade_in_from") - 0.01), mute, 0.0001, "%s mudo antes" % key)
		_near(_layer(key, _f(l, "fade_in_to")), _f(l, "level_db"), 0.0001, "%s lleno" % key)
	_near(_layer("l0_room", 0.0), _f(layers["l0_room"], "level_db"), 0.0001, "L0 siempre a su nivel")
	_near(_layer("l3_strain", 0.5), mute, 0.0001, "L3 calla a 0,5")
	var step: float = PressureCalc.layer_db(0.5, 0.5, 0.5, -8.0, -60.0)
	assert_false(is_nan(step), "fade_from == fade_to sin NaN")
	_near(step, -8.0, 0.0001, "escalón en el punto")


# --- 7. Filtro ----------------------------------------------------------------------

func test_lowpass_curve() -> void:
	var lp: Dictionary = _sub("lowpass")
	var lo: float = _f(lp, "min_hz")
	var hi: float = _f(lp, "max_hz")
	_near(PressureCalc.lowpass_hz(0.0, lo, hi), lo, 0.001, "presión 0")
	_near(PressureCalc.lowpass_hz(1.0, lo, hi), hi, 0.01, "presión 1")
	_near(PressureCalc.lowpass_hz(0.5, lo, hi), sqrt(lo * hi), 1.0, "presión 0,5 (media geométrica)")
	_near(PressureCalc.lowpass_hz(0.5, 600.0, 12000.0), 2683.0, 1.0, "600 × 20^0,5")


# --- 8. Datos -----------------------------------------------------------------------

func test_data_section() -> void:
	assert_true(_config.has_section("audio_pressure"), "board.json tiene audio_pressure")
	assert_true(_ap.get("enabled") is bool, "enabled es bool")
	var files: Dictionary = _sub("files")
	for key: String in LAYERS:
		var path: Variant = files.get(key)
		assert_true(path is String and String(path).begins_with("res://"), "files.%s es ruta res://" % key)
	var tinnitus: Variant = _sub("defeat").get("tinnitus_clip")
	assert_true(tinnitus is String and String(tinnitus).begins_with("res://"), "defeat.tinnitus_clip es ruta res://")


func test_data_clips_exist() -> void:
	var files: Dictionary = _sub("files")
	var paths: Array[String] = [String(_sub("defeat").get("tinnitus_clip", ""))]
	for key: String in LAYERS:
		paths.append(String(files.get(key, "")))
	for path: String in paths:
		if not FileAccess.file_exists(path + ".import"):
			skip("clip sin importar todavía: %s" % path)
			return
	for path: String in paths:
		assert_true(ResourceLoader.exists(path), "existe %s" % path)
