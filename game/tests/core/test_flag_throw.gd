@tool
extends McpTestSuite
## T-392.1 (spec T-003 v2.7 §T.8): lanzamiento de bandera. Trayectoria, vibración, tablas del clip y datos.


func suite_name() -> String:
	return "flag_throw"


func test_flight_time_by_distance() -> void:
	assert_true(absf(FlagThrowMath.flight_time(1.0, 1.5, 3.0, 0.45, 0.60) - 0.45) < 1e-4, "cerca: 0,45 s")
	assert_true(absf(FlagThrowMath.flight_time(2.25, 1.5, 3.0, 0.45, 0.60) - 0.525) < 1e-4, "medio: 0,525 s")
	assert_true(absf(FlagThrowMath.flight_time(9.0, 1.5, 3.0, 0.45, 0.60) - 0.60) < 1e-4, "lejos: 0,60 s")


func test_arc_hits_target_with_apex() -> void:
	var a := Vector3(0.0, 0.9, 0.0)
	var b := Vector3(2.0, 0.0, -1.0)
	var t: float = 0.5
	var g: float = FlagThrowMath.gravity_for_apex(b.y - a.y, 0.9, t)
	var v0: Vector3 = FlagThrowMath.launch_velocity(a, b, g, t)
	assert_true(FlagThrowMath.point(a, v0, g, t).distance_to(b) < 1e-3, "el arco cae en la losa")
	var top: float = -INF
	for i: int in 101:
		top = maxf(top, FlagThrowMath.point(a, v0, g, t * float(i) / 100.0).y)
	assert_true(absf(top - (a.y + 0.9)) < 0.02, "vértice 0,9 m sobre la mano (%.3f)" % top)
	assert_true(g > 0.0, "gravedad positiva")


func test_point_leads_in_flight() -> void:
	var vel := Vector3(3.0, -2.0, 0.0)
	var basis: Basis = FlagThrowMath.flight_basis(vel, 0.0)
	assert_true((-basis.y).normalized().dot(vel.normalized()) > 0.999, "la punta (-Y) va por delante")


func test_wobble_decays_and_stops() -> void:
	var amp: float = 12.0
	assert_true(absf(FlagThrowMath.wobble_deg(0.0, amp, 8.0, 0.20, 0.40) - amp) < 1e-3, "arranca en la amplitud")
	assert_true(absf(FlagThrowMath.wobble_deg(0.25, amp, 8.0, 0.20, 0.40)) < amp * 0.15, "amortiguada a 0,25 s")
	assert_eq(FlagThrowMath.wobble_deg(0.40, amp, 8.0, 0.20, 0.40), 0.0, "0 al acabar")
	assert_eq(FlagThrowMath.wobble_deg(-0.1, amp, 8.0, 0.20, 0.40), 0.0, "0 antes del impacto")


func test_sink_and_rest_tilt() -> void:
	assert_eq(FlagThrowMath.sink(0.0, 0.06, 0.08), 0.0, "sin hundir al tocar")
	assert_true(absf(FlagThrowMath.sink(0.2, 0.06, 0.08) - 0.06) < 1e-5, "hundida 6 cm")
	var basis: Basis = FlagThrowMath.planted_basis(Vector3(0.0, 0.0, -1.0), 2.0)
	var ang: float = rad_to_deg(basis.y.angle_to(Vector3.UP))
	assert_true(absf(ang - 2.0) < 0.01, "reposo inclinada 2°")


## T-514/T-520: la punta cae hacia Tento (lado de procedencia), no hacia el tiro.
func test_planted_tip_leans_toward_tento() -> void:
	for d: Vector3 in [Vector3(0.0, 0.0, -1.0), Vector3(1.0, 0.0, 0.0), Vector3(1.0, 0.3, 1.0)]:
		var basis: Basis = FlagThrowMath.planted_basis(d, 2.0)
		var flat: Vector3 = Vector3(d.x, 0.0, d.z).normalized()
		assert_true(basis.y.dot(flat) < 0.0, "punta hacia Tento (y·dir<0) dir=%s" % d)
		assert_true(absf(rad_to_deg(basis.y.angle_to(Vector3.UP)) - 2.0) < 0.01, "módulo 2°")
	# La vibración oscila alrededor del reposo: +θ y -θ quedan a ambos lados de la vertical.
	var up_b: Basis = FlagThrowMath.planted_basis(Vector3(0.0, 0.0, -1.0), 14.0)
	var dn_b: Basis = FlagThrowMath.planted_basis(Vector3(0.0, 0.0, -1.0), -10.0)
	assert_true(up_b.y.dot(Vector3(0.0, 0.0, -1.0)) < 0.0, "reposo+vibración: hacia Tento")
	assert_true(dn_b.y.dot(Vector3(0.0, 0.0, -1.0)) > 0.0, "vibración opuesta: hacia el tiro")


func test_landing_jitter_is_deterministic_and_bounded() -> void:
	var c := Vector3(4.0, 0.0, 4.0)
	var p1: Vector3 = FlagThrowMath.landing(c, Vector2i(3, 5), 0.08)
	assert_eq(p1, FlagThrowMath.landing(c, Vector2i(3, 5), 0.08), "misma casilla, mismo punto")
	assert_true(p1.distance_to(c) <= 0.0801, "desvío ≤ 8 cm")


func test_clip_hook_tables() -> void:
	var clip: StringName = MoleAnimator.ANIM_FLAG_THROW
	assert_eq(clip, &"flag_throw", "nombre del clip")
	assert_true(MoleAnimatorTree.GATED_CLIPS.has(clip), "gated")
	assert_true(MoleAnimatorTree.EVENT_CLIPS.has(clip), "emite Events")
	assert_false(MoleAnimator.REQUIRED_CLIPS.has(clip), "no obligatorio")
	assert_eq(int(MoleAnimatorTree.V5_MARK_FRAMES[clip][&"release"]), 7, "release f7 por defecto")
	assert_eq(MoleAnimatorTree.V5_MARK_KEYS[clip], "flag_throw_marks", "clave de datos")


func test_data_keys_in_board_json() -> void:
	var mole: Dictionary = GameConfig.load_from_file(GameConfig.DEFAULT_PATH).get_section("mole")
	assert_true(bool(mole.get("flag_throw_enabled", false)), "lanzamiento activo")
	assert_eq(float(mole.get("flag_throw_release_s", 0.0)), 0.23, "suelta de respaldo 0,23 s")
	assert_eq(float(mole.get("flag_throw_hitstop_s", 0.0)), 0.05, "hitstop 0,05 s")
	assert_eq(float(mole.get("flag_throw_wobble_zeta", 0.0)), 0.20, "ζ 0,20")
	assert_true(float(mole.get("flag_throw_wobble_hz", 99.0)) < 15.0, "vibración visible (< 15 Hz)")
	assert_eq(int((mole.get("flag_throw_marks", {}) as Dictionary).get("release", 0)), 7, "marca release f7")
	# Impacto de la spec: 0,23 s + vuelo 0,45–0,60 s = 0,68–0,83 s.
	var lo: float = float(mole["flag_throw_release_s"]) + float(mole["flag_throw_flight_min_s"])
	var hi: float = float(mole["flag_throw_release_s"]) + float(mole["flag_throw_flight_max_s"])
	assert_true(lo >= 0.68 and hi <= 0.85, "impacto en 0,68–0,85 s (%.2f–%.2f)" % [lo, hi])
	for k: String in Mole.THROW_DEFAULTS:
		assert_true(mole.has(k), "board.json tiene mole.%s" % k)
