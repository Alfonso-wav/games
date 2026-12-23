@tool
extends McpTestSuite
## T-459 (spec T-003 §T.8.6, E-1..E-12): suelta por marcador `release`, relojes por delta,
## respaldo, flag_draw/flag_release en orden, origen en la mano, carcaj oculto en release. Headless.

const MAIN_SCENE: String = "res://scenes/main/main.tscn"
const CELL: Vector2i = Vector2i(2, 2)
const FPS: float = 30.0
const DT: float = 1.0 / 30.0


class FakeAnimator extends MoleAnimator:
	var clip_on: bool = true

	func has_clip(anim: StringName) -> bool:
		return clip_on if anim == MoleAnimator.ANIM_FLAG_THROW else super.has_clip(anim)

	func get_length(anim: StringName) -> float:
		return 16.0 / 30.0 if (clip_on and anim == MoleAnimator.ANIM_FLAG_THROW) else 0.0

	func play(_anim: StringName) -> void:
		pass


var _main: Main
var _mole: Mole
var _board: Board
var _fake: FakeAnimator
var _log: Array[StringName] = []


func suite_name() -> String:
	return "t459_flag_throw_clip"


func _skip_in_editor() -> bool:
	if Engine.is_editor_hint():
		skip("Necesita GameState/Events reales: se prueba con run_tests_headless.ps1.")
		return true
	return false


func _on_marker(m: StringName) -> void:
	_log.append(m)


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
	_board = _main.get_node("%Board") as Board
	_fake = FakeAnimator.new()
	_mole.animator = _fake
	GameState.new_round(false)
	_mole._target_cell = CELL
	_mole._has_target = true
	_log.clear()
	Events.mole_marker.connect(_on_marker)


func teardown() -> void:
	if Events.mole_marker.is_connected(_on_marker):
		Events.mole_marker.disconnect(_on_marker)
	if is_instance_valid(_fake):
		_fake.free()
	if is_instance_valid(_main):
		_main.free()
	GameState.phase = GameState.Phase.READY


func _step_frames(n: int) -> void:
	for i: int in n:
		_mole._step_throw(DT)


func _count(m: StringName) -> int:
	return _log.count(m)


func test_e1_release_only_on_marker_not_before() -> void:
	if _skip_in_editor():
		return
	_mole._try_flag_throw(CELL)
	_step_frames(5)  # f5 < watchdog (f7 + 0,10 s)
	assert_false(_mole.has_projectile(), "sin marcador no hay proyectil a f5")
	_mole._on_animator_marker_reached(&"release")
	assert_true(_mole.has_projectile(), "con marcador sale")
	assert_eq(_mole.throws_release_fallback, 0, "sin respaldo")
	assert_eq(_count(&"flag_release"), 1, "un flag_release")


func test_e2_watchdog_fallback_once() -> void:
	if _skip_in_editor():
		return
	_mole._try_flag_throw(CELL)
	_step_frames(8)
	assert_false(_mole.has_projectile(), "a f8 aun no vence el respaldo")
	_step_frames(6)  # > 7/30 + 0,10 = 0,333 s
	assert_true(_mole.has_projectile(), "el respaldo suelta")
	assert_eq(_mole.throws_release_fallback, 1, "contador de respaldo = 1")
	_mole._on_animator_marker_reached(&"release")  # marcador tardio: ignorado
	assert_eq(_count(&"flag_release"), 1, "no hay segunda suelta")
	assert_eq(_mole.throws_release_fallback, 1, "respaldo no se repite")


func test_e3_draw_order_and_strap_at_zero() -> void:
	if _skip_in_editor():
		return
	_mole._try_flag_throw(CELL)
	assert_eq(_count(&"flag_strap"), 1, "strap en t=0")
	assert_eq(_count(&"flag_draw"), 0, "con clip, draw espera a grab")
	_mole._on_animator_marker_reached(&"grab")
	_mole._on_animator_marker_reached(&"grab")
	assert_eq(_count(&"flag_draw"), 1, "draw una vez en grab")
	_mole._on_animator_marker_reached(&"release")
	assert_eq(_count(&"flag_draw"), 1, "no duplica draw")
	# Sin grab: draw justo antes de release.
	GameState.new_round(false)
	_mole._target_cell = CELL
	_mole._has_target = true
	_log.clear()
	_mole._try_flag_throw(CELL)
	_mole._on_animator_marker_reached(&"release")
	var i_draw: int = _log.find(&"flag_draw")
	var i_rel: int = _log.find(&"flag_release")
	assert_true(i_draw >= 0 and i_rel == i_draw + 1, "draw inmediatamente antes de release")
	var i_eff: int = _log.find(&"flag_effort")
	assert_eq(i_eff, i_rel + 1, "effort pegado a release")


func test_e4_cancel_idempotent_and_reentry_at_frames() -> void:
	if _skip_in_editor():
		return
	for with_clip: bool in [true, false]:
		_fake.clip_on = with_clip
		for f: int in [0, 3, 5, 7, 8, 15]:
			_mole._try_flag_throw(CELL)
			_step_frames(f)
			if f >= 7 and with_clip:
				_mole._on_animator_marker_reached(&"release")
			_mole._cancel_throw()
			_mole._cancel_throw()
			assert_false(_mole.is_throwing(), "clip=%s f%d: sin lanzamiento" % [with_clip, f])
			assert_false(_mole.has_projectile(), "clip=%s f%d: sin proyectil" % [with_clip, f])
			assert_false(_mole._release_armed, "clip=%s f%d: sin armado" % [with_clip, f])
			_mole._on_animator_marker_reached(&"release")  # marcador huerfano: nada
			_step_frames(30)
			assert_false(_mole.has_projectile(), "clip=%s f%d: nada tras cancelar" % [with_clip, f])
			assert_eq(_mole._visual.rotation.x, 0.0, "clip=%s f%d: cuerpo recto" % [with_clip, f])
			# repetir
			_mole._try_flag_throw(CELL)
			_mole._throw_release(CELL)
			assert_true(_mole.has_projectile(), "clip=%s f%d: repite" % [with_clip, f])
			GameState.new_round(false)
			_mole._target_cell = CELL
			_mole._has_target = true


func test_e5_no_procedural_lean_with_clip() -> void:
	if _skip_in_editor():
		return
	_mole._try_flag_throw(CELL)
	for i: int in 20:
		_mole._step_throw(DT)
		assert_eq(_mole._visual.rotation.x, 0.0, "f%d: sin inclinacion" % i)
		if i == 7:
			_mole._on_animator_marker_reached(&"release")


func test_e6_procedural_without_clip() -> void:
	if _skip_in_editor():
		return
	_fake.clip_on = false
	_mole._try_flag_throw(CELL)
	assert_eq(_count(&"flag_draw"), 1, "sin clip draw en t=0")
	_step_frames(3)
	assert_true(_mole._visual.rotation.x != 0.0, "inclina")
	_mole._on_animator_marker_reached(&"release")  # sin clip el marcador no suelta
	assert_false(_mole.has_projectile(), "marcador ignorado sin clip")
	_step_frames(6)  # > 0,23 s
	assert_true(_mole.has_projectile(), "suelta por reloj procedural")
	assert_eq(_mole.throws_release_fallback, 0, "no es respaldo")


func test_e7_walk_blocked_until_release() -> void:
	if _skip_in_editor():
		return
	_mole._try_flag_throw(CELL)
	assert_true(_mole._release_armed, "armado")
	_mole._lock_left_s = 0.0
	assert_eq(_mole._read_movement(DT, true), Vector3.ZERO, "sin andar antes de soltar")
	_mole._on_animator_marker_reached(&"release")
	assert_false(_mole._release_armed, "desarmado tras soltar")


func test_e8_origin_is_hand_bone_with_clip() -> void:
	if _skip_in_editor():
		return
	var skel: Skeleton3D = _mole._find_skeleton(_mole._visual)
	if skel == null or skel.find_bone("RightHand") < 0:
		skip("Sin esqueleto Tento en este entorno.")
		return
	_mole._try_flag_throw(CELL)
	_mole._on_animator_marker_reached(&"release")
	var hand: Vector3 = (skel.global_transform * skel.get_bone_global_pose(skel.find_bone("RightHand"))).origin
	assert_true(_mole._throw_a.distance_to(hand) < 0.001, "origen = hueso RightHand")


func test_e9_quiver_hides_on_release_same_frame_and_refills() -> void:
	if _skip_in_editor():
		return
	if _mole.quiver_visible_count() == 0:
		skip("Sin carcaj en este entorno.")
		return
	assert_eq(String(_mole._ft.get("flag_quiver_hide_on")), "release", "board.json: hide_on = release")
	var before: int = _mole.quiver_visible_count()
	_mole._try_flag_throw(CELL)
	_step_frames(4)
	assert_eq(_mole.quiver_visible_count(), before, "a f4 el carcaj sigue igual")
	assert_false(_mole.has_projectile(), "sin proyectil aun")
	_mole._on_animator_marker_reached(&"release")
	assert_true(_mole.has_projectile(), "proyectil en f7")
	assert_eq(_mole.quiver_visible_count(), before - 1, "mismo frame: flag_1 oculta (ni dos banderas ni ninguna)")
	_step_frames(25)  # > 0,60 s desde la pulsacion
	assert_eq(_mole.quiver_visible_count(), before, "carcaj repuesto")


func test_e10_quiver_press_mode_hides_at_press() -> void:
	if _skip_in_editor():
		return
	if _mole.quiver_visible_count() == 0:
		skip("Sin carcaj en este entorno.")
		return
	_mole._ft["flag_quiver_hide_on"] = "press"
	var before: int = _mole.quiver_visible_count()
	_mole._try_flag_throw(CELL)
	assert_eq(_mole.quiver_visible_count(), before - 1, "modo press: oculta al pulsar")


func test_e11_data_keys_present() -> void:
	var m: Dictionary = GameState.config.get_section("mole") if GameState != null and GameState.config != null else {}
	if m.is_empty():
		skip("Sin config.")
		return
	assert_eq(m.get("flag_throw_use_clip"), true, "use_clip")
	assert_true(absf(float(m.get("flag_throw_release_grace_s", 0.0)) - 0.10) < 0.0001, "grace 0,10")
	assert_eq(m.get("flag_throw_hand_bone"), "RightHand", "hand_bone")
	assert_eq(m.get("flag_quiver_hide_on"), "release", "hide_on")


func test_e13_flag1_plus_projectiles_is_one_from_f3_to_release() -> void:
	if _skip_in_editor():
		return
	if _mole.quiver_visible_count() == 0:
		skip("Sin carcaj en este entorno.")
		return
	var full: int = _mole.quiver_visible_count()
	_mole._try_flag_throw(CELL)
	for tick: int in 12:
		if tick == 7:
			_mole._on_animator_marker_reached(&"release")  # el cabezal da la suelta en f7
		else:
			_mole._step_throw(DT)
		if tick < 3:
			continue
		var flag1: int = 1 if _mole.quiver_visible_count() == full else 0
		var proj: int = 1 if (_mole.has_projectile() and _mole._throw_proj.is_inside_tree()) else 0
		assert_eq(flag1 + proj, 1, "tick %d: flag_1 visible + proyectiles vivos = 1" % tick)
		if tick < 7:
			assert_eq(flag1, 1, "tick %d: flag_1 visible hasta la suelta" % tick)
		else:
			assert_eq(proj, 1, "tick %d: proyectil vivo desde la suelta" % tick)
