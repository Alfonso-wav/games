@tool
extends McpTestSuite
## T-505: inclinacion procedural por aceleracion (spec T-003 § Capa procedural). Malla a -Z (T-499):
## acelerar hacia delante = rotation.x < 0, frenar = rotation.x > 0, |X| <= 8 grados, board_reset a 0.
## Se suma a la del lanzamiento (_step_lean es el unico punto que escribe rotation.x).

const MAIN_SCENE: String = "res://scenes/main/main.tscn"
const CELL: Vector2i = Vector2i(2, 2)
const DT: float = 1.0 / 60.0
const EPS: float = 0.0001

var _main: Main
var _mole: Mole


func suite_name() -> String:
	return "t505_accel_lean"


func _skip_in_editor() -> bool:
	if Engine.is_editor_hint():
		skip("Necesita GameState/Events reales: se prueba con run_tests_headless.ps1.")
		return true
	return false


func suite_setup(_ctx: Dictionary) -> void:
	if Engine.is_editor_hint():
		skip_suite("Necesita autoloads reales (GameState/Events): se prueba con run_tests_headless.ps1.")


func setup() -> void:
	if Engine.is_editor_hint():
		return
	var packed := load(MAIN_SCENE) as PackedScene
	_main = packed.instantiate() as Main
	(Engine.get_main_loop() as SceneTree).root.add_child(_main)
	_mole = _main.get_node("%Mole") as Mole
	_mole.animator = null
	GameState.new_round(false)
	_mole._target_cell = CELL
	_mole._has_target = true
	_mole._reset_accel_lean()


func teardown() -> void:
	if is_instance_valid(_main):
		_main.free()
	GameState.phase = GameState.Phase.READY


func _fwd() -> Vector3:
	var f: Vector3 = -_mole._visual.global_basis.z
	f.y = 0.0
	return f.normalized()


## Avanza n frames llevando la velocidad hacia delante con la rampa dada (m/s por frame).
## Devuelve el mayor |rotation.x| visto, en grados.
func _ramp(from_mps: float, step_mps: float, frames: int) -> float:
	var worst: float = 0.0
	var v: float = from_mps
	for i: int in frames:
		v += step_mps
		_mole.velocity = _fwd() * v
		_mole._step_lean(DT)
		worst = maxf(worst, absf(rad_to_deg(_mole._visual.rotation.x)))
	return worst


func test_accelerating_leans_forward_x_negative() -> void:
	if _skip_in_editor():
		return
	var worst: float = _ramp(0.0, 20.0 * DT, 8)
	assert_true(_mole._visual.rotation.x < 0.0, "acelerar: rotation.x < 0 (torso delante, %.2f)" %
			rad_to_deg(_mole._visual.rotation.x))
	assert_true(worst <= _mole.accel_lean_max_deg + EPS, "acelerar: |X| <= 8 (max %.2f)" % worst)


func test_braking_leans_back_x_positive() -> void:
	if _skip_in_editor():
		return
	_ramp(3.0, 0.0, 40)  # crucero: la aceleracion filtrada vuelve a ~0
	var worst: float = _ramp(3.0, -30.0 * DT, 6)
	assert_true(_mole._visual.rotation.x > 0.0, "frenar: rotation.x > 0 (torso atras, %.2f)" %
			rad_to_deg(_mole._visual.rotation.x))
	assert_true(worst <= _mole.accel_lean_max_deg + EPS, "frenar: |X| <= 8 (max %.2f)" % worst)


func test_saturation_caps_at_max_deg() -> void:
	if _skip_in_editor():
		return
	var worst: float = _ramp(0.0, 100.0, 10)
	assert_true(worst <= 8.0 + EPS, "salto brutal: |X| <= 8 (max %.4f)" % worst)
	assert_true(rad_to_deg(_mole._visual.rotation.x) < 0.0, "salto brutal: sigue inclinando delante")


## T-513 (R1): un choque (v -> 0 de golpe desde crucero) no da mas que un frenazo normal.
func test_wall_hit_no_spike() -> void:
	if _skip_in_editor():
		return
	_ramp(3.0, 0.0, 40)
	var cap: float = maxf(_mole._acceleration, _mole._deceleration) * _mole.accel_lean_cap_factor
	_mole.velocity = Vector3.ZERO  # muro: la velocidad real cae a 0 en un frame
	_mole._step_lean(DT)
	var one_frame: float = _mole.accel_lean_deg
	assert_true(one_frame > 0.0, "choque: capa atras (%.2f)" % one_frame)
	assert_true(one_frame <= cap * _mole.accel_lean_gain_deg_per_mps2 + EPS,
			"choque: un frame no pasa del tope recortado (%.3f)" % one_frame)
	var worst: float = one_frame
	for i: int in 30:
		_mole._step_lean(DT)
		worst = maxf(worst, _mole.accel_lean_deg)
	assert_true(worst < 3.0, "choque: sin latigazo (max %.2f)" % worst)


## T-513: zona muerta, la velocidad casi constante no tiembla.
func test_deadzone_kills_tiny_accel() -> void:
	if _skip_in_editor():
		return
	_ramp(3.0, 0.0, 40)
	_ramp(3.0, 0.05 * DT, 30)  # 0,05 m/s2
	assert_eq(_mole.accel_lean_deg, 0.0, "aceleracion minima: capa a 0")


## T-513 (R5): reset con velocidad != 0 no da pico y el ciclo arrancar -> frenar -> reset se repite.
func test_reset_with_velocity_no_spike_and_cycle_reenters() -> void:
	if _skip_in_editor():
		return
	for cycle: int in 3:
		_ramp(0.0, 20.0 * DT, 8)
		var v: float = 20.0 * DT * 8.0
		_ramp(v, -v / 6.0, 6)  # frenar
		_ramp(0.0, 20.0 * DT, 6)  # volver a arrancar, velocidad != 0 al resetear
		_mole.velocity = _fwd() * 3.0
		Events.board_reset.emit()
		assert_eq(_mole._visual.rotation.x, 0.0, "ciclo %d: reset a 0 con velocidad != 0" % cycle)
		var worst: float = 0.0
		for i: int in 5:  # sigue moviendose a velocidad constante tras el reset
			_mole.velocity = _fwd() * 3.0
			_mole._step_lean(DT)
			worst = maxf(worst, absf(_mole.accel_lean_deg))
		assert_true(worst < 0.01, "ciclo %d: sin pico tras reset con v=3 (max %.3f)" % [cycle, worst])
		_mole.velocity = Vector3.ZERO
		_mole._step_lean(DT)
		_mole._reset_accel_lean()


## T-513: valores desde board.json.
func test_params_loaded_from_board_json() -> void:
	if _skip_in_editor():
		return
	var txt: String = FileAccess.get_file_as_string("res://data/minesweeper3d/board.json")
	assert_true(txt.contains("\"accel_lean_max_deg\"") and txt.contains("\"lean_total_max_deg\""), "claves en board.json")
	assert_eq(_mole.accel_lean_max_deg, 8.0, "max 8")
	assert_eq(_mole.accel_lean_gain_deg_per_mps2, 0.35, "ganancia 0,35")
	assert_eq(_mole.accel_lean_spring_omega, 20.0, "omega 20")
	assert_eq(_mole.accel_lean_spring_zeta, 1.0, "zeta 1")
	assert_eq(_mole.lean_total_max_deg, 14.0, "total 14")


func test_cruise_returns_toward_zero() -> void:
	if _skip_in_editor():
		return
	_ramp(0.0, 20.0 * DT, 8)
	_ramp(20.0 * DT * 8.0, 0.0, 60)
	assert_true(absf(rad_to_deg(_mole._visual.rotation.x)) < 0.1, "a velocidad constante vuelve a ~0")


func test_board_reset_zeroes_layer_same_frame_and_reenters() -> void:
	if _skip_in_editor():
		return
	for cycle: int in 3:
		_ramp(0.0, 20.0 * DT, 6)
		assert_true(_mole._visual.rotation.x < 0.0, "ciclo %d: inclinado antes del reset" % cycle)
		Events.board_reset.emit()
		assert_eq(_mole._visual.rotation.x, 0.0, "ciclo %d: rotation.x = 0 en el mismo frame" % cycle)
		assert_eq(_mole.accel_lean_deg, 0.0, "ciclo %d: angulo de la capa a 0" % cycle)
		assert_eq(_mole._accel_spring.value, 0.0, "ciclo %d: muelle a 0" % cycle)
		assert_eq(_mole._accel_spring.velocity, 0.0, "ciclo %d: velocidad del muelle a 0" % cycle)
		assert_eq(_mole._accel_prev_fwd_mps, 0.0, "ciclo %d: velocidad previa a 0" % cycle)
		_mole.velocity = Vector3.ZERO
		_mole._step_lean(DT)
		assert_eq(_mole._visual.rotation.x, 0.0, "ciclo %d: parado tras reset sigue a 0" % cycle)


func test_sums_with_throw_lean_and_clamps_total() -> void:
	if _skip_in_editor():
		return
	_mole._try_flag_throw(CELL)
	assert_true(_mole.is_throwing(), "lanzamiento en marcha")
	_ramp(3.0, 0.0, 40)  # anticipacion saturada (+lean_back) y crucero
	var throw_only: float = rad_to_deg(_mole._visual.rotation.x)
	assert_true(throw_only > 0.0, "solo lanzamiento: atras (%.2f)" % throw_only)
	_ramp(3.0, -3.0, 1)  # frenazo en seco: capa de aceleracion hacia atras
	var total: float = rad_to_deg(_mole._visual.rotation.x)
	assert_true(_mole.accel_lean_deg > 0.0, "frenazo: capa positiva (%.2f)" % _mole.accel_lean_deg)
	assert_true(total > throw_only, "se suma al lanzamiento (%.2f > %.2f)" % [total, throw_only])
	assert_true(total <= _mole.lean_total_max_deg + EPS, "total con tope %.1f (%.2f)" %
			[_mole.lean_total_max_deg, total])
