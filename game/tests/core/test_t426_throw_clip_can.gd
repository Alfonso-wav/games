@tool
extends McpTestSuite
## T-426: lanzamiento con clip flag_throw (suelta en `release`) o procedural, y lata 0417 real o placeholder.
## Todo headless: el clip se simula con un animador falso, el asset de la lata con el parametro real_exists.

const MAIN_SCENE: String = "res://scenes/main/main.tscn"
const CELL: Vector2i = Vector2i(2, 2)


## Animador falso: dice tener (o no) el clip flag_throw y cuenta las reproducciones.
class FakeAnimator extends MoleAnimator:
	var clip_on: bool = false
	var played: Array[StringName] = []

	func has_clip(anim: StringName) -> bool:
		return clip_on if anim == MoleAnimator.ANIM_FLAG_THROW else super.has_clip(anim)

	func get_length(anim: StringName) -> float:
		return 16.0 / 30.0 if (clip_on and anim == MoleAnimator.ANIM_FLAG_THROW) else 0.0

	func play(anim: StringName) -> void:
		played.append(anim)


var _main: Main
var _mole: Mole
var _board: Board
var _fake: FakeAnimator


func suite_name() -> String:
	return "t426_throw_clip_can"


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
	_board = _main.get_node("%Board") as Board
	_fake = FakeAnimator.new()
	_mole.animator = _fake
	GameState.new_round(false)
	_mole._target_cell = CELL
	_mole._has_target = true


func teardown() -> void:
	if is_instance_valid(_fake):
		_fake.free()
	if is_instance_valid(_main):
		_main.free()
	GameState.phase = GameState.Phase.READY


func _fly_to_impact() -> void:
	var guard: int = 0
	while _mole.is_throwing() and guard < 200:
		_mole._step_throw(0.05)
		guard += 1


# --- Camino con clip ------------------------------------------------------------------------

func test_clip_path_uses_clip_and_release_marker_time() -> void:
	if _skip_in_editor():
		return
	_fake.clip_on = true
	var expected: float = 7.0 / float(GameState.config.get_int("animation", "fps", 30))
	assert_true(absf(_mole.throw_release_s() - expected) < 0.001, "suelta en release f7 a su fps (%.3f)" % expected)
	_mole._try_flag_throw(CELL)
	assert_true(_fake.played.has(MoleAnimator.ANIM_FLAG_THROW), "se reproduce flag_throw")
	assert_true(_mole._anticip_t < 0.0, "sin inclinacion procedural con clip")
	assert_true(absf(_mole._oneshot_left_s - 16.0 / 30.0) < 0.001, "oneshot = longitud del clip")
	assert_false(_mole.has_projectile(), "antes de release no hay proyectil")
	_mole._throw_release(CELL)
	assert_true(_mole.has_projectile(), "en release sale la bandera")
	_mole._throw_release(CELL)  # doble suelta: idempotente
	_fly_to_impact()
	assert_eq(_board.get_tile_state(CELL), BoardModel.CellState.FLAGGED, "impacta y planta")
	assert_eq(_mole.throws_landed, 1, "un solo aterrizaje")


func test_no_clip_path_is_procedural_and_unchanged() -> void:
	if _skip_in_editor():
		return
	_fake.clip_on = false
	var expected: float = GameState.config.get_float("mole", "flag_throw_release_s", 0.23)
	assert_true(absf(_mole.throw_release_s() - expected) < 0.001, "sin clip: tiempo de board.json")
	_mole._try_flag_throw(CELL)
	assert_false(_fake.played.has(MoleAnimator.ANIM_FLAG_THROW), "no se pide flag_throw")
	assert_true(_fake.played.has(MoleAnimator.ANIM_IDLE) or _mole._current_anim == MoleAnimator.ANIM_IDLE, "idle")
	assert_true(_mole._anticip_t >= 0.0, "inclinacion procedural activa")
	_mole._throw_release(CELL)
	_fly_to_impact()
	assert_eq(_board.get_tile_state(CELL), BoardModel.CellState.FLAGGED, "impacta y planta")


func test_reentry_reset_five_times_both_paths() -> void:
	if _skip_in_editor():
		return
	for with_clip: bool in [true, false]:
		_fake.clip_on = with_clip
		for i: int in 5:
			_mole._try_flag_throw(CELL)
			_mole._throw_release(CELL)
			assert_true(_mole.has_projectile(), "clip=%s ciclo %d: en vuelo" % [with_clip, i])
			GameState.new_round(false)
			_mole._target_cell = CELL
			_mole._has_target = true
			assert_false(_mole.is_throwing(), "clip=%s reset %d: sin lanzamiento" % [with_clip, i])
			assert_false(_mole.has_projectile(), "clip=%s reset %d: sin proyectil" % [with_clip, i])
			assert_eq(_board.get_tile_state(CELL), BoardModel.CellState.COVERED, "clip=%s reset %d: tapada" % [with_clip, i])
		_mole._try_flag_throw(CELL)
		_mole._throw_release(CELL)
		_fly_to_impact()
		assert_eq(_board.get_tile_state(CELL), BoardModel.CellState.FLAGGED, "clip=%s: funciona tras 5 resets" % with_clip)
		GameState.new_round(false)
		_mole._target_cell = CELL
		_mole._has_target = true


# --- T-434: foley strap (inicio) y effort (suelta) ---------------------------------------------

func test_foley_strap_at_start_effort_at_release_both_paths() -> void:
	if _skip_in_editor():
		return
	for with_clip: bool in [true, false]:
		_fake.clip_on = with_clip
		for i: int in 5:
			var s0: int = Audio.tento_strap_plays
			var e0: int = Audio.tento_effort_plays
			_mole._try_flag_throw(CELL)
			assert_eq(Audio.tento_strap_plays, s0 + 1, "clip=%s ciclo %d: strap al iniciar" % [with_clip, i])
			assert_eq(Audio.tento_effort_plays, e0, "clip=%s ciclo %d: sin effort antes de soltar" % [with_clip, i])
			_mole._throw_release(CELL)
			_mole._throw_release(CELL)  # doble suelta: effort una sola vez
			assert_eq(Audio.tento_effort_plays, e0 + 1, "clip=%s ciclo %d: effort una vez" % [with_clip, i])
			assert_eq(Audio.tento_strap_plays, s0 + 1, "clip=%s ciclo %d: strap una vez" % [with_clip, i])
			GameState.new_round(false)
			_mole._target_cell = CELL
			_mole._has_target = true


# --- T-502: signo de la inclinacion (malla a -Z: X+ = atras) ---------------------------------

func test_lean_sign_back_then_forward() -> void:
	if _skip_in_editor():
		return
	_fake.clip_on = false
	_mole._try_flag_throw(CELL)
	assert_true(_mole._visual != null, "hay _visual")
	_mole._step_lean(_mole._anticip_s * 2.0)
	assert_true(_mole._visual.rotation.x > 0.0, "anticipacion: rotation.x > 0 (atras)")
	_mole._throw_release(CELL)
	_mole._step_lean(0.01)
	assert_true(_mole._visual.rotation.x < 0.0, "recoil: rotation.x < 0 (hacia delante)")


# --- Lata 0417 --------------------------------------------------------------------------------

func test_can_pick_with_and_without_real_asset() -> void:
	var scene := TentoCanScene.new()
	var real: Dictionary = scene.pick_can(true)
	assert_eq(real["path"], TentoCanScene.CAN_REAL_SCENE, "con asset: can_0417.glb")
	assert_eq(real["scale"], 1.0, "con asset: escala 1.0")
	var ph: Dictionary = scene.pick_can(false)
	assert_eq(ph["path"], TentoCanScene.CAN_SCENE, "sin asset: placeholder")
	assert_eq(ph["scale"], 0.6, "sin asset: escala 0.6")
	assert_eq(TentoCanScene.CAN_REAL_SCENE, "res://assets/models/props/can_0417.glb", "ruta exacta")
	scene.free()


func test_can_spawn_and_reset_five_times() -> void:
	if _skip_in_editor():
		return
	var scene := TentoCanScene.new()
	(Engine.get_main_loop() as SceneTree).root.add_child(scene)
	var exists: bool = ResourceLoader.exists(TentoCanScene.CAN_REAL_SCENE)
	for i: int in 5:
		scene._spawn_hook()
		assert_true(scene.hook != null, "ciclo %d: gancho" % i)
		var can: Node3D = scene.hook.get_node_or_null("Can0417") as Node3D
		assert_true(can != null, "ciclo %d: nodo Can0417" % i)
		var want: float = 1.0 if exists else 0.6
		assert_true(absf(can.scale.x - want) < 0.0001, "ciclo %d: escala %.1f" % [i, want])
		scene.reset()
		assert_true(scene.hook == null and scene.stage == TentoCanScene.Stage.IDLE, "ciclo %d: limpio" % i)
	scene.free()
