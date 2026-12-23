@tool
extends McpTestSuite
## Movimiento del topo (spec T-003 §6.1, §6.3 y §6.4) sobre MoleMotion (lógica pura).


func suite_name() -> String:
	return "mole_motion"


func _assert_near(actual: float, expected: float, tolerance: float, message: String = "") -> void:
	assert_true(absf(actual - expected) <= tolerance, "%s: %f, se esperaba %f" % [message, actual, expected])


func _assert_vec(actual: Vector3, expected: Vector3, message: String) -> void:
	assert_true(actual.is_equal_approx(expected), "%s: %s, se esperaba %s" % [message, actual, expected])


func test_move_direction_is_camera_relative() -> void:
	_assert_vec(MoleMotion.move_direction(Vector2(0.0, 1.0), 0.0), Vector3(0.0, 0.0, -1.0), "Adelante con cámara al norte = −Z")
	_assert_vec(MoleMotion.move_direction(Vector2(1.0, 0.0), 0.0), Vector3(1.0, 0.0, 0.0), "Derecha con cámara al norte = +X")
	_assert_vec(MoleMotion.move_direction(Vector2(0.0, 1.0), 90.0), Vector3(1.0, 0.0, 0.0), "Adelante con cámara al este = +X")
	_assert_vec(MoleMotion.move_direction(Vector2(0.0, -1.0), 180.0), Vector3(0.0, 0.0, -1.0), "Atrás con cámara al sur = norte")


func test_move_direction_gives_expected_sector() -> void:
	var dir: Vector3 = MoleMotion.move_direction(Vector2(0.0, 1.0), 90.0)
	assert_eq(BoardGeometry.sector_from_direction(dir), 2, "Adelante con la cámara al este apunta al sector E")
	dir = MoleMotion.move_direction(Vector2(1.0, 1.0), 0.0)
	assert_eq(BoardGeometry.sector_from_direction(dir), 1, "W+D con la cámara al norte apunta al NE")


func test_speed_ratio_keyboard_and_gamepad() -> void:
	assert_eq(MoleMotion.speed_ratio(1.0, 0.2, 0.45, 0.4), 1.0, "Teclado: velocidad máxima")
	assert_eq(MoleMotion.speed_ratio(0.1, 0.2, 0.45, 0.4), 0.0, "Dentro de la zona muerta: quieto")
	assert_eq(MoleMotion.speed_ratio(0.3, 0.2, 0.45, 0.4), 0.0, "0,2 < m ≤ 0,45: solo gira")
	assert_eq(MoleMotion.speed_ratio(0.45, 0.2, 0.45, 0.4), 0.0, "m = 0,45: solo gira")
	_assert_near(MoleMotion.speed_ratio(0.725, 0.2, 0.45, 0.4), 0.7, 0.0001, "Mitad del tramo: lerp(0,4, 1, 0,5)")
	_assert_near(MoleMotion.speed_ratio(0.4501, 0.2, 0.45, 0.4), 0.4, 0.001, "Justo encima de 0,45 arranca al 40 %")


func test_approach_velocity_uses_acceleration_and_deceleration() -> void:
	var v: Vector2 = MoleMotion.approach_velocity(Vector2.ZERO, Vector2(4.0, 0.0), 30.0, 40.0, 0.1)
	assert_true(v.is_equal_approx(Vector2(3.0, 0.0)), "Acelera 30 m/s² (0,1 s -> 3 m/s), no %s" % v)
	v = MoleMotion.approach_velocity(Vector2(4.0, 0.0), Vector2.ZERO, 30.0, 40.0, 0.05)
	assert_true(v.is_equal_approx(Vector2(2.0, 0.0)), "Frena 40 m/s² (0,05 s -> 2 m/s), no %s" % v)
	v = MoleMotion.approach_velocity(Vector2(3.9, 0.0), Vector2(4.0, 0.0), 30.0, 40.0, 0.1)
	assert_true(v.is_equal_approx(Vector2(4.0, 0.0)), "No se pasa de la velocidad objetivo")


func test_turn_toward_takes_shortest_path() -> void:
	_assert_near(MoleMotion.turn_toward_deg(350.0, 10.0, 5.0), 355.0, 0.0001, "De 350 a 10 gira por el norte")
	_assert_near(MoleMotion.turn_toward_deg(10.0, 350.0, 5.0), 5.0, 0.0001, "De 10 a 350 gira por el norte")
	_assert_near(MoleMotion.turn_toward_deg(0.0, 3.0, 5.0), 3.0, 0.0001, "Si cabe en el paso, llega")
	# 1080 °/s: 180° en 0,17 s (spec §6.3).
	var heading: float = 0.0
	for i: int in 10:
		heading = MoleMotion.turn_toward_deg(heading, 180.0, 1080.0 / 60.0)
	_assert_near(heading, 180.0, 0.0001, "180° en 10 frames de física a 60 Hz")
	_assert_near(MoleMotion.angle_difference_deg(350.0, 10.0), 20.0, 0.0001)


func test_magnitude_for_ratio_round_trips_with_board_data() -> void:
	# Revisión T-021.E15 B4: la inversa que usa la prueba A5. Valores de board.json, no escritos a mano.
	var config := GameConfig.load_from_file(GameConfig.DEFAULT_PATH)
	var deadzone: float = config.get_float("input", "gamepad_move_deadzone", 0.2)
	var turn_only: float = config.get_float("input", "gamepad_turn_only_max", 0.45)
	var min_ratio: float = config.get_float("character", "gamepad_min_walk_speed_ratio", 0.4)
	var ratios: Array[float] = [min_ratio, lerpf(min_ratio, 1.0, 0.5), 1.0,
			config.walk_anim_speed_mps / config.max_speed_mps, config.run_anim_speed_mps / config.max_speed_mps]
	for ratio: float in ratios:
		var magnitude: float = MoleMotion.magnitude_for_ratio(ratio, deadzone, turn_only, min_ratio)
		assert_true(magnitude > turn_only and magnitude > deadzone and magnitude <= 1.0,
				"ratio %.3f: magnitud %.4f fuera de (umbral, 1]" % [ratio, magnitude])
		_assert_near(MoleMotion.speed_ratio(magnitude, deadzone, turn_only, min_ratio), clampf(ratio, min_ratio, 1.0),
				MoleMotion.MAGNITUDE_EPSILON * 2.0, "ida y vuelta de %.3f" % ratio)
	assert_eq(MoleMotion.magnitude_for_ratio(0.0, deadzone, turn_only, min_ratio), 0.0, "ratio 0: stick suelto")


# --- Empujón de raíz (T-037.A14i) ---------------------------------------------------

const _TILE: float = 2.0
## Alcance de clip v31 (probe 0,80; flag 0,83): el peor caso es el de probe (T-037.A14q).
const _REACH_M: float = 0.80
const _SLAB_NEAR_M: float = 1.05
const _SLAB_FAR_M: float = 3.05


## Simula el empujón en pasos de física de 1/60 s desde `start` (XZ) hacia `dir`; devuelve dónde acaba.
func _simulate_push(start: Vector2, dir: Vector2, total: float, dur: float, wall_at_m: float = INF) -> Vector2:
	var pos: Vector2 = start
	var done: float = 0.0
	var t: float = 0.0
	var origin: Vector2 = start
	while t < dur:
		t += 1.0 / 60.0
		var step: float = total * MoleMotion.push_progress(t, dur) - done
		step = minf(step, MoleMotion.cell_room(pos, dir, Vector2(1.0, -1.0), _TILE))
		step = minf(step, maxf(wall_at_m - origin.distance_to(pos), 0.0))
		pos += dir * step
		done += step
	return pos


func test_push_progress_is_ease_out() -> void:
	assert_true(is_equal_approx(MoleMotion.push_progress(0.0, 0.1), 0.0), "empieza en 0")
	assert_true(is_equal_approx(MoleMotion.push_progress(0.1, 0.1), 1.0), "acaba en 1")
	assert_true(MoleMotion.push_progress(0.05, 0.1) > 0.5, "ease-out: la mitad del tiempo ya pasa de la mitad")


func test_dynamic_push_tip_inside_slab_all_directions() -> void:
	# Descentrado hasta ±0,4 m en el eje de la acción y ±0,4 m de lado, en los 8 sectores.
	# Tope 0,45 m: margen 0,10 hasta descentrado -0,25 m; a -0,4 m la punta llega a 1,00 m (cardinal) y solo se pide ≥ borde - 0,05.
	var center := Vector2(1.0, -1.0)
	for sector in 8:
		var dir3: Vector3 = BoardGeometry.heading_to_direction(BoardGeometry.sector_to_heading(sector))
		var dir := Vector2(dir3.x, dir3.z)
		var side := Vector2(-dir.y, dir.x)
		var near: float = MoleMotion.PUSH_TIP_TARGET_M
		for i in 20:
			var along: float = -0.4 + 0.8 * i / 19.0
			var start: Vector2 = center + dir * along + side * (0.4 * (1.0 if i % 2 == 0 else -1.0))
			var total: float = MoleMotion.dynamic_push(along, _REACH_M, near, 0.0, 0.15, 0.45)
			var dur: float = MoleMotion.push_duration(total, 0.15, 0.10, 0.25)
			assert_true(dur >= 0.10 and dur <= 0.25, "duración en rango: %f" % dur)
			var end: Vector2 = _simulate_push(start, dir, total, dur)
			var tip: float = (end - center).dot(dir) + _REACH_M
			# Sin tope de por medio, margen 0,10; si no, el tope de 0,45 m (diagonales: el borde cercano está a 1,485 m).
			var need: float = minf(near, _REACH_M + along + 0.45)
			assert_true(tip >= need - 0.001, "sector %d descentrado %.2f: punta %.3f, mínimo %.3f" % [sector, along, tip, need])
			assert_true(Vector2i(floori(end.x / _TILE), floori(-end.y / _TILE)) == Vector2i(0, 0),
					"sector %d descentrado %.2f cambia de casilla" % [sector, along])


func test_push_never_leaves_cell() -> void:
	var center := Vector2(1.0, -1.0)
	var dir := Vector2(0.0, -1.0)
	var end: Vector2 = _simulate_push(center + dir * 0.95, dir, 0.15, 0.10)
	assert_true(end.y > -2.0, "pegado al borde no cruza a la otra casilla: %f" % end.y)


func test_push_is_clipped_by_wall() -> void:
	var center := Vector2(1.0, -1.0)
	var dir := Vector2(0.0, -1.0)
	var end: Vector2 = _simulate_push(center, dir, 0.15, 0.10, 0.05)
	assert_true(is_equal_approx(center.distance_to(end), 0.05), "muro a 0,05 m recorta el empujón: %f" % center.distance_to(end))
	var none: Vector2 = _simulate_push(center, dir, 0.15, 0.10, 0.0)
	assert_true(none.is_equal_approx(center), "muro pegado: empujón 0")


func test_diagonal_push_tip_reaches_corner_slab() -> void:
	# T-037.A14n: sectores diagonales con tope propio (0,80 m, 0,40 s, punta 1,55 m).
	# T-037.A14q: con alcance 0,80 el tope 0,95 m / 0,475 s (2 m/s) recupera descentrado >= -0,20 m.
	var anim: Dictionary = GameConfig.load_from_file(GameConfig.DEFAULT_PATH).get_section("animation")
	var max_m: float = float(anim.get("root_push_max_diag_m", 0.0))
	var max_s: float = float(anim.get("root_push_max_diag_s", 0.0))
	var target: float = float(anim.get("push_tip_target_diag_m", 0.0))
	assert_true(max_m == 0.95 and max_s == 0.475 and target == 1.55, "claves diagonales en board.json")
	var center := Vector2(1.0, -1.0)
	for sector in [1, 3, 5, 7]:
		assert_true(MoleMotion.is_diagonal_sector(sector), "sector %d es diagonal" % sector)
		assert_true(not MoleMotion.is_diagonal_sector(sector - 1), "sector %d es cardinal" % (sector - 1))
		var dir3: Vector3 = BoardGeometry.heading_to_direction(BoardGeometry.sector_to_heading(sector))
		var dir := Vector2(dir3.x, dir3.z)
		var side := Vector2(-dir.y, dir.x)
		for i in 20:
			var along: float = -0.20 + 0.60 * i / 19.0
			var start: Vector2 = center + dir * along + side * (0.4 * (1.0 if i % 2 == 0 else -1.0))
			var total: float = MoleMotion.dynamic_push(along, _REACH_M, target, 0.0, 0.15, max_m)
			var dur: float = MoleMotion.push_duration(total, 0.15, 0.10, max_s)
			assert_true(dur <= 0.475 + 0.0001, "duración diagonal %f" % dur)
			var end: Vector2 = _simulate_push(start, dir, total, dur)
			var tip: float = (end - center).dot(dir) + _REACH_M
			assert_true(tip >= 1.485, "sector %d descentrado %.2f: punta %.3f < 1,485" % [sector, along, tip])
			assert_true(Vector2i(floori(end.x / _TILE), floori(-end.y / _TILE)) == Vector2i(0, 0),
					"sector %d descentrado %.2f cambia de casilla" % [sector, along])
