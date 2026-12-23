@tool
extends McpTestSuite
## Mezcla de locomoción (spec T-003 §6.5, L-015, L-017) sobre MoleGait (lógica pura). T-021.E7c:
## velocidad de autor del clip separada de los puntos del BlendSpace1D.

var _config: GameConfig


func suite_name() -> String:
	return "mole_gait"


func setup() -> void:
	_config = GameConfig.load_from_file(GameConfig.DEFAULT_PATH)


func _near(actual: float, expected: float, tolerance: float, msg: String) -> void:
	assert_true(absf(actual - expected) <= tolerance, "%s: %.4f, se esperaba %.4f ± %.4f" % [msg, actual, expected, tolerance])


## Gait de la spec v2 (V.3): puntos y autor de board.json (walk_limp_slow 24 f, walk_limp 14 f).
func _spec_gait() -> MoleGait:
	return MoleGait.from_config(_config)


## UAL provisional (A12a §7): autor 0,33 y 1,95 m/s, clips de 40 y 28 frames; puntos de la spec.
func _ual_gait() -> MoleGait:
	var gait := MoleGait.from_config(_config)
	gait.walk_author = 0.33
	gait.run_author = 1.95
	gait.walk_length = 40.0 / 30.0
	gait.run_length = 28.0 / 30.0
	return gait


func test_author_defaults_to_blend_points() -> void:
	# Sin las claves opcionales (clips propios de la spec): autor = puntos y escala 1 en ellos.
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(GameConfig.DEFAULT_PATH))
	(data["character"] as Dictionary).erase("walk_clip_author_speed_mps")
	(data["character"] as Dictionary).erase("run_clip_author_speed_mps")
	var config := GameConfig.new()
	config.apply(data)
	var walk_point: float = config.walk_anim_speed_mps
	assert_eq(config.walk_clip_author_speed_mps, walk_point, "walk: autor = punto")
	assert_eq(config.run_clip_author_speed_mps, config.run_anim_speed_mps, "run: autor = punto")
	var gait := MoleGait.from_config(config)
	_near(gait.time_scale(walk_point), 1.0, 0.0001, "walk puro a su velocidad: 1")
	_near(gait.time_scale(config.run_anim_speed_mps), 1.0, 0.0001, "run puro a su velocidad: 1")
	_near(gait.time_scale(walk_point * 0.5), 0.5, 0.0001, "idle→walk: v / punto")
	_near(gait.time_scale(config.get_float("character", "rest_speed_threshold_mps", 0.1) * 0.5), 1.0, 0.0001, "reposo: 1")


func test_board_author_speeds_drive_time_scale() -> void:
	# T-021.D9 (spec v1.5.2 §6.5): con las velocidades de autor de board.json, la escala en cada punto
	# es punto / autor (sin cifras escritas a mano, L-011).
	var gait := _spec_gait()
	assert_eq(gait.walk_author, _config.walk_clip_author_speed_mps, "walk: autor de board.json")
	assert_eq(gait.run_author, _config.run_clip_author_speed_mps, "run: autor de board.json")
	_near(gait.time_scale(gait.walk_point), gait.walk_point / gait.walk_author, 0.0001, "walk puro")
	_near(gait.time_scale(gait.run_point), gait.run_point / gait.run_author, 0.0001, "run puro")


func test_author_speed_is_separate_from_blend_points() -> void:
	# Spec 2.0 V.3: las ranuras walk/run son walk_limp_slow/walk_limp; los puntos salen de board.json.
	var gait := _ual_gait()
	var wp: float = gait.walk_point
	var rp: float = gait.run_point
	var mid: float = (wp + rp) * 0.5
	# El TimeScale usa la velocidad de autor (no el punto del BlendSpace)...
	_near(gait.time_scale(wp), wp / 0.33, 0.001, "walk UAL en su punto (%.3f m/s)" % wp)
	_near(gait.time_scale(rp), rp / 1.95, 0.001, "run UAL en su punto (%.3f m/s)" % rp)
	_near(gait.time_scale(wp * 0.5), wp * 0.5 / 0.33, 0.001, "por debajo de walk: v / autor")
	# ...y la mezcla sigue en los puntos de juego.
	_near(gait.blend_position(mid), mid, 0.0001, "posición en el BlendSpace = velocidad")
	_near(gait.run_weight(mid), 0.5, 0.0001, "mitad de la mezcla entre los dos puntos")
	# T-624.3 (S2): peso 1 desde move_full_speed (a medio camino entre reposo y ahi, 0,5).
	_near(gait.move_amount(gait.move_full_speed), 1.0, 0.0001, "marcha plena desde move_full_speed")
	_near(gait.move_amount(wp * 0.5), 1.0, 0.0001, "plena por debajo de walk_point")
	_near(gait.move_amount((gait.rest_speed + gait.move_full_speed) * 0.5), 0.5, 0.0001, "rampa lineal rest..full")
	# Continuidad en el punto de walk (sin salto de ritmo al entrar en la mezcla).
	_near(gait.time_scale(wp - 0.0001), gait.time_scale(wp), 0.001, "continuo en walk_point")


func test_pace_matches_author_in_blend() -> void:
	# Velocidad dibujada × escala = velocidad real en toda la mezcla (los pies no patinan).
	var gait := _ual_gait()
	for speed: float in [gait.walk_point, lerpf(gait.walk_point, gait.run_point, 0.25), lerpf(gait.walk_point, gait.run_point, 0.5), lerpf(gait.walk_point, gait.run_point, 0.75), gait.run_point]:
		var w: float = gait.run_weight(speed)
		var cycle: float = lerpf(gait.walk_length, gait.run_length, w)
		var distance: float = lerpf(gait.walk_author * gait.walk_length, gait.run_author * gait.run_length, w)
		_near(distance / cycle * gait.time_scale(speed), speed, 0.0001, "ritmo a %.2f m/s" % speed)


func test_equal_blend_points_do_not_divide_by_zero() -> void:
	# T-014 F4: si diseño iguala las dos velocidades, nada de NaN ni infinito.
	var gait := _spec_gait()
	gait.run_point = gait.walk_point
	for speed: float in [0.0, 0.6, 1.2, 2.0, 3.0]:
		var scale: float = gait.time_scale(speed)
		assert_true(is_finite(scale) and scale > 0.0, "escala finita a %.1f m/s: %f" % [speed, scale])
		assert_true(is_finite(gait.run_weight(speed)), "peso finito a %.1f m/s" % speed)


func test_locomotion_transition_within_spec() -> void:
	# T-014 F3: la mezcla sigue a la velocidad sin suavizado propio, así que la transición más larga
	# dentro de Locomotion (reposo ↔ run) la marca la aceleración de Mole. Spec §14: ≤ 0,15 s.
	var limit: float = _config.get_float("animation", "locomotion_max_transition_s")
	var transition: float = MoleGait.full_transition_s(_config)
	assert_true(transition <= limit + 0.0001, "reposo→run en %.3f s; límite %.3f s" % [transition, limit])
