@tool
extends McpTestSuite
## T-037.A14v: mole.tscn real (tento_v31.glb), clips REALES: duracion de cada gesto = board.json (*_frames a 30 fps)
## y marcas (impact, plant, victory_hit) en su frame al avanzar el AnimationTree.
## Si algo no cuadra NO se toca board.json ni el clip: el mensaje de fallo da real frente a esperado.

const MOLE_SCENE := "res://scenes/mole/mole.tscn"
const STEP_S := 1.0 / 60.0
## Tolerancia general (frames de 30 fps) para duraciones y marcas.
const TOL_FRAMES := 1.0
## Tolerancia de la marca de flag (T-037.A14u: Yumiko rehace flag; si cambia la marca, se ajusta solo aqui).
const FLAG_PLANT_TOL_FRAMES := 1.0

var _config: GameConfig
var _holder: Node3D
var _mole: Node
var _animator: MoleAnimatorTree
var _player: AnimationPlayer
var _events: Array = []
var _clock: Array = [0.0]
## Reloj al entrar en el estado de fin (travel tarda un paso en entrar; las marcas se miden desde ahi).
var _entry: Array = [0.0]


func suite_name() -> String:
	return "mole_v31_gesture_timing"


func setup() -> void:
	if Engine.is_editor_hint():
		return
	_config = GameConfig.load_from_file(GameConfig.DEFAULT_PATH)
	_mole = (load(MOLE_SCENE) as PackedScene).instantiate()
	((_mole.get_node_or_null("OroxEyeController")) as OroxEyeController).warn_no_eyes = false  # v2 real en mole.tscn (T-354)
	_mole.set("use_orox", false)  # T-164: este test es del topo
	_holder = Node3D.new()
	(Engine.get_main_loop() as SceneTree).root.add_child(_holder)
	_holder.add_child(_mole)
	_animator = _mole.get_node("Visual/Animator") as MoleAnimatorTree
	_player = _animator.find_animation_player(_mole)
	_events = []
	_clock = [0.0]
	_entry = [0.0]
	var events: Array = _events
	var clock: Array = _clock
	var entry: Array = _entry
	_animator.state_changed.connect(func(_state: StringName) -> void: entry[0] = clock[0])
	_animator.marker_reached.connect(func(marker: StringName) -> void:
		events.append({"name": marker, "time": clock[0]}))


func teardown() -> void:
	if Engine.is_editor_hint():
		return
	if is_instance_valid(_holder):
		_holder.free()
	# Las marcas llegan al autoload Audio por Events: devolverlo a reposo para no contaminar otras suites.
	Events.mole_anim_state.emit(&"")


func _fps() -> float:
	return float(_config.get_int("animation", "fps", 30))


func _run(seconds: float) -> void:
	for i: int in int(round(seconds / STEP_S)):
		_clock[0] = float(_clock[0]) + STEP_S
		_animator.advance(STEP_S)


func _times(marker: StringName) -> Array[float]:
	var out: Array[float] = []
	for e: Dictionary in _events:
		if e["name"] == marker:
			out.append(float(e["time"]) - (float(_entry[0]) if marker == MoleAnimator.MARKER_VICTORY_HIT else 0.0))
	return out


## Compara tiempos de marca (s) con frames esperados; el mensaje da real y esperado en frames.
func _check_marks(marker: StringName, expected_frames: Array, tol_frames: float, clip: String) -> void:
	var got: Array[float] = _times(marker)
	assert_true(got.size() >= expected_frames.size(),
		"%s: marca %s emitida %d veces, se esperaban %d" % [clip, marker, got.size(), expected_frames.size()])
	for i: int in mini(got.size(), expected_frames.size()):
		var real_f: float = got[i] * _fps()
		var want_f: float = float(expected_frames[i])
		assert_true(absf(real_f - want_f) <= tol_frames,
			"%s: %s #%d real f%.1f, esperado f%.0f ±%.1f" % [clip, marker, i, real_f, want_f, tol_frames])


func test_clip_durations_match_board_json() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	var fps: float = _fps()
	for pair: Array in [["probe", "probe_frames"], ["flag", "flag_frames"], ["victory", "victory_frames"],
			["victory_loop", "victory_loop_frames"], ["defeat", "defeat_frames"], ["defeat_loop", "defeat_loop_frames"]]:
		var clip := StringName(pair[0])
		assert_true(_player.has_animation(clip), "v31 trae %s" % clip)
		if not _player.has_animation(clip):
			continue
		var real_f: float = _player.get_animation(clip).length * fps
		var want_f: float = float(_config.get_int("animation", pair[1], 0))
		assert_true(absf(real_f - want_f) <= TOL_FRAMES,
			"%s: clip real %.1f f, board.json %s = %.0f f (±%.0f)" % [clip, real_f, pair[1], want_f, TOL_FRAMES])


func test_probe_impact_mark_frame() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	_animator.play(MoleAnimator.ANIM_PROBE)
	_run(0.6)
	var frame: float = roundf(_config.get_float("character", "probe_impact_delay_s", 0.1) * _fps())
	_check_marks(MoleAnimator.MARKER_IMPACT, [frame], TOL_FRAMES, "probe")
	assert_eq(frame, 3.0, "board.json: impact de probe en f3")


func test_flag_plant_mark_frame() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	_animator.play(MoleAnimator.ANIM_FLAG)
	_run(0.6)
	var frame: float = float(_config.get_int("animation", "flag_plant_frame", 4))
	_check_marks(MoleAnimator.MARKER_PLANT, [frame], FLAG_PLANT_TOL_FRAMES, "flag")


func test_victory_hit_mark_frames() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	_animator.play(MoleAnimator.ANIM_VICTORY)
	_run(0.9)
	var frames: Array = _config.get_section("animation").get("victory_hit_frames", [])
	assert_eq(Array(frames.map(func(v: Variant) -> int: return int(v))), [9, 18], "board.json: victory_hit en f9 y f18")
	_check_marks(MoleAnimator.MARKER_VICTORY_HIT, frames, TOL_FRAMES, "victory")
