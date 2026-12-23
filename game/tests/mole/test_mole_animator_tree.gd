@tool
extends McpTestSuite
## MoleAnimatorTree (T-021.E7b) sin modelo: Skeleton3D sintético y clips generados por código con
## los nombres de la spec §14 y sus duraciones de board.json (frames a 30 fps). Cada clip pone la
## posición X del hueso «hips» en un número fijo (CLIP_ID), así la pose dice qué clips pesan y cuánto.
## El árbol se avanza a mano (advance) dentro del árbol de escena del editor.

const STEP_S := 1.0 / 60.0
const FRAME_S := 1.0 / 30.0
## Valor de hips.x de cada clip.
const CLIP_ID: Dictionary = {
	&"idle": 0.0, &"walk": 1.0, &"run": 2.0, &"probe": 3.0, &"flag": 4.0,
	&"victory": 5.0, &"victory_loop": 6.0, &"defeat": 7.0, &"defeat_loop": 8.0,
}
const LOOPED: Array[StringName] = [&"idle", &"walk", &"run", &"victory_loop", &"defeat_loop"]

## Respaldo que solo apunta lo que le piden (T-021.E6, clips provisionales).
class RecordingAnimator:
	extends MoleAnimator
	var played: Array[StringName] = []
	var snaps: int = 0
	var probe_length_s: float = 0.0

	func play(anim: StringName) -> void:
		played.append(anim)

	func snap_to_rest() -> void:
		snaps += 1


var _config: GameConfig
var _holder: Node3D
var _skeleton: Skeleton3D
var _animator: MoleAnimatorTree
var _hips: int = -1
var _events: Array = []  # [{name, time}] (Array para que la lambda lo comparta, L-012)
var _clock: Array = [0.0]


func suite_name() -> String:
	return "mole_animator_tree"


func setup() -> void:
	if Engine.is_editor_hint():
		return
	_config = GameConfig.load_from_file(GameConfig.DEFAULT_PATH)
	_holder = Node3D.new()
	_skeleton = Skeleton3D.new()
	_skeleton.name = "Skeleton3D"
	_skeleton.add_bone("root")
	_hips = _skeleton.add_bone("hips")
	_skeleton.set_bone_parent(_hips, 0)
	_holder.add_child(_skeleton)
	var player := AnimationPlayer.new()
	player.name = "AnimationPlayer"
	player.add_animation_library("", _make_library())
	_holder.add_child(player)
	_animator = MoleAnimatorTree.new()
	_animator.name = "Animator"
	_holder.add_child(_animator)
	(Engine.get_main_loop() as SceneTree).root.add_child(_holder)
	_animator.setup(_config, player)
	_events = []
	_clock = [0.0]
	var events: Array = _events
	var clock: Array = _clock
	# drag (T-037.A6i) no es paso: estas pruebas miden pasos e impactos; la tabla de drag se prueba aparte.
	_animator.marker_reached.connect(func(marker: StringName) -> void:
		if marker != MoleAnimator.MARKER_DRAG and marker != MoleAnimator.MARKER_STICK_PLANT:
			events.append({"name": marker, "time": clock[0]}))


func teardown() -> void:
	if Engine.is_editor_hint():
		return
	if is_instance_valid(_holder):
		_holder.free()


# --- Ayudas ---------------------------------------------------------------------------------

func _frames(key: String) -> float:
	return float(_config.get_int("animation", key, 30)) / float(_config.get_int("animation", "fps", 30))


func _make_library() -> AnimationLibrary:
	var lengths: Dictionary = {
		&"idle": _frames("idle_frames"), &"walk": _frames("walk_cycle_frames"),
		&"run": _frames("run_cycle_frames"), &"probe": _frames("probe_frames"),
		&"flag": _frames("flag_frames"), &"victory": _frames("victory_frames"),
		&"victory_loop": _frames("victory_loop_frames"), &"defeat": _frames("defeat_frames"),
		&"defeat_loop": _frames("defeat_loop_frames"),
	}
	var library := AnimationLibrary.new()
	for clip: StringName in lengths:
		var animation := Animation.new()
		animation.length = lengths[clip]
		animation.loop_mode = Animation.LOOP_LINEAR if clip in LOOPED else Animation.LOOP_NONE
		var track: int = animation.add_track(Animation.TYPE_POSITION_3D)
		animation.track_set_path(track, "Skeleton3D:hips")
		var pose := Vector3(float(CLIP_ID[clip]), 0.0, 0.0)
		animation.position_track_insert_key(track, 0.0, pose)
		animation.position_track_insert_key(track, animation.length, pose)
		library.add_animation(clip, animation)
	return library


func _run(seconds: float, step: float = STEP_S) -> void:
	for i: int in int(round(seconds / step)):
		_clock[0] = float(_clock[0]) + step
		_animator.advance(step)


func _hips_x() -> float:
	return _skeleton.get_bone_pose_position(_hips).x


func _walk_length() -> float:
	return _frames("walk_cycle_frames")


func _run_length() -> float:
	return _frames("run_cycle_frames")


func _scale_at(speed: float) -> float:
	return _animator.get_gait().time_scale(speed)


## Animador nuevo sobre el mismo esqueleto, con otro config u otras propiedades (se monta a mano).
func _make_animator(config: GameConfig, walk_override: float = 0.0, run_override: float = 0.0) -> MoleAnimatorTree:
	var animator := MoleAnimatorTree.new()
	animator.name = "Animator2"
	animator.walk_author_speed_override_mps = walk_override
	animator.run_author_speed_override_mps = run_override
	_holder.add_child(animator)
	animator.setup(config, _holder.get_node(^"AnimationPlayer") as AnimationPlayer)
	return animator


## board.json con una clave cambiada (sin tocar el fichero).
func _config_with(section: String, key: String, value: Variant) -> GameConfig:
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(GameConfig.DEFAULT_PATH))
	(data[section] as Dictionary)[key] = value
	var config := GameConfig.new()
	config.apply(data)
	return config


func _transition(machine: AnimationNodeStateMachine, from: StringName, to: StringName) -> AnimationNodeStateMachineTransition:
	for i: int in machine.get_transition_count():
		if machine.get_transition_from(i) == from and machine.get_transition_to(i) == to:
			return machine.get_transition(i)
	return null


## Marcas esperadas de un clip en bucle hasta duration_s (tiempo real con el TimeScale), sin la f0 del arranque.
func _step_entries(entries: Array) -> Array:
	return entries.filter(func(e: Dictionary) -> bool:
		return e["name"] != MoleAnimator.MARKER_DRAG and e["name"] != MoleAnimator.MARKER_STICK_PLANT)


func _expected_marks(clip: StringName, length_s: float, scale: float, duration_s: float) -> Array:
	var table: Dictionary = MoleAnimatorTree.marker_table(_config)
	var marks: Array = []
	var cycle: int = 0
	while cycle * length_s / scale <= duration_s:
		for entry: Dictionary in _step_entries(table[clip]):
			var t: float = (cycle * length_s + float(entry["time"])) / scale
			if t > 0.0 and t <= duration_s:
				marks.append({"name": entry["name"], "time": t})
		cycle += 1
	marks.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a["time"] < b["time"])
	return marks


func _near(actual: float, expected: float, tolerance: float, msg: String) -> void:
	assert_true(absf(actual - expected) <= tolerance, "%s: %.4f, se esperaba %.4f ± %.4f" % [msg, actual, expected, tolerance])


# --- Tests ----------------------------------------------------------------------------------

func test_tree_is_built_from_data() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	var tree := _animator.get_animation_tree()
	assert_true(tree != null and tree.active, "AnimationTree creado y activo")
	var root: AnimationNodeStateMachine = tree.tree_root
	for state: StringName in [&"Locomotion", &"victory", &"victory_loop", &"defeat", &"defeat_loop"]:
		assert_true(root.has_node(state), "Estado %s" % state)
	var enter: AnimationNodeStateMachineTransition = _transition(root, &"Locomotion", &"victory")
	_near(enter.xfade_time, _config.get_float("animation", "end_state_xfade_s"), 0.0001, "xfade a victory")
	var chain: AnimationNodeStateMachineTransition = _transition(root, &"defeat", &"defeat_loop")
	assert_eq(chain.switch_mode, AnimationNodeStateMachineTransition.SWITCH_MODE_AT_END)
	assert_eq(chain.xfade_time, 0.0)
	var locomotion: AnimationNodeBlendTree = root.get_node(&"Locomotion")
	var gait: AnimationNodeBlendSpace1D = locomotion.get_node(&"Gait")
	assert_eq(gait.sync_mode, AnimationNodeBlendSpace1D.SYNC_MODE_CYCLIC_MUTABLE, "sync_mode, no sync (API 4.8)")
	assert_eq(gait.get_blend_point_name(0), &"walk")
	_near(gait.get_blend_point_position(0), _config.walk_anim_speed_mps, 0.0001, "punto walk")
	_near(gait.get_blend_point_position(1), _config.run_anim_speed_mps, 0.0001, "punto run")
	var action: AnimationNodeOneShot = locomotion.get_node(&"action")
	_near(action.fadein_time, 0.10, 0.0001, "fade-in")  # T-622: 0,05 -> 0,10 (BUG-001)
	_near(action.fadeout_time, 0.10, 0.0001, "fade-out")
	assert_eq(_animator.get_current_state(), &"Locomotion")
	assert_eq(_animator.get_length(&"probe"), _frames("probe_frames"))
	assert_eq(_animator.get_length(&"walk"), 0.0, "Bucle = 0")


func test_blend_follows_speed() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	# hips.x: idle 0, walk 1, run 2. Mezcla lineal idle→walk hasta el punto de walk y walk→run hasta el
	# de run (spec 2.0 V.3: walk_limp_slow y walk_limp; los puntos salen de board.json, L-011).
	var wp: float = _config.walk_anim_speed_mps
	var rp: float = _config.run_anim_speed_mps
	# T-624.3 (S2): la marcha pesa 1 desde move_full_speed, no a v / walk_point. Fijado al instante (sin rampas).
	var gait: MoleGait = MoleGait.from_config(_config)
	var cases: Array = [[0.0, 0.0], [0.05, 0.0], [gait.move_full_speed, 1.0], [wp * 0.5, 1.0], [wp, 1.0], [lerpf(wp, rp, 0.25), 1.25],
			[lerpf(wp, rp, 0.5), 1.5], [lerpf(wp, rp, 0.75), 1.75], [rp, 2.0]]
	for row: Array in cases:
		_animator.set_locomotion_speed(row[0], true)
		_run(STEP_S)
		_near(_hips_x(), row[1], 0.01, "hips.x a %.2f m/s" % row[0])


func test_time_scale_matches_spec_cadence() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	# Spec §6.5 (v1.5.2): los pies no patinan si cadencia × paso dibujado = v. Paso dibujado de cada
	# clip = velocidad de autor × ciclo / 2 (board.json, L-017); en la mezcla, la media ponderada.
	# Todo sale de los datos (L-011): nada de cifras de la tabla escritas aquí.
	var walk_point: float = _config.walk_anim_speed_mps
	var run_point: float = _config.run_anim_speed_mps
	var walk_author: float = _config.walk_clip_author_speed_mps
	var run_author: float = _config.run_clip_author_speed_mps
	for w: float in [0.0, 0.25, 0.5, 0.75, 1.0]:
		var speed: float = lerpf(walk_point, run_point, w)
		var drawn_step: float = lerpf(walk_author * _walk_length(), run_author * _run_length(), w) / 2.0
		var cycle: float = lerpf(_walk_length(), _run_length(), w)
		var cadence: float = 2.0 * _scale_at(speed) / cycle
		_near(cadence * drawn_step, speed, 0.001, "pies sin patinar a %.2f m/s" % speed)
		# §6.4: ≤ 6 pasos/s, con la excepción aceptada de run en su punto (§6.5 a): ese es el techo.
		assert_true(cadence <= maxf(6.0, 2.0 * _scale_at(run_point) / _run_length()) + 0.001,
				"cadencia %.2f a %.2f m/s por encima del techo" % [cadence, speed])
	_near(_scale_at(0.05), 1.0, 0.0001, "reposo: escala 1")
	_near(_scale_at(walk_point * 0.5), walk_point * 0.5 / walk_author, 0.0001, "idle→walk: v / autor de walk")
	_near(_scale_at(walk_point), walk_point / walk_author, 0.0001, "walk puro: punto / autor")
	_near(_scale_at(run_point), run_point / run_author, 0.0001, "run puro: punto / autor")


func test_time_scale_drives_engine_cadence() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	# Medido en el motor: ciclos de walk recorridos en 1 s a 2,1 m/s (w = 0,5).
	var speed: float = lerpf(_config.walk_anim_speed_mps, _config.run_anim_speed_mps, 0.5)
	_animator.set_locomotion_speed(speed)
	var tree := _animator.get_animation_tree()
	var path: String = MoleAnimatorTree.P_CLIP_POSITION[&"walk"]
	_run(STEP_S)
	var cycles: float = 0.0
	var previous: float = tree.get(path)
	for i: int in 60:
		_run(STEP_S)
		var current: float = tree.get(path)
		cycles += fposmod(current - previous, _walk_length()) / _walk_length()
		previous = current
	# Lo que pide el TimeScale (con la velocidad de autor de board.json) es lo que hace el motor.
	var expected_steps: float = 2.0 * _scale_at(speed) / lerpf(_walk_length(), _run_length(), 0.5)
	_near(cycles * 2.0, expected_steps, expected_steps * 0.02, "pasos/s medidos")


func test_markers_walk_and_run_on_their_frames() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	# walk en su punto: step_r a mitad de ciclo, step_l al cerrar (= f0 del siguiente), al ritmo del
	# TimeScale (punto / autor de board.json)...
	_animator.set_locomotion_speed(_config.walk_anim_speed_mps)
	var walk_scale: float = _scale_at(_config.walk_anim_speed_mps)
	var run_scale: float = _scale_at(_config.run_anim_speed_mps)
	_run(1.5)
	var walk_steps: Array = _events.duplicate()
	# Spec 2.0 V.3: la cojera es asimétrica (step_bad f0, step_good f8 de 24): las horas esperadas
	# salen de la tabla de marcas de board.json, ciclo a ciclo (sin cifras a mano, L-011).
	var expected_walk: Array = _expected_marks(&"walk", _walk_length(), walk_scale, 1.5)
	assert_eq(walk_steps.size(), expected_walk.size(), "pasos en 1,5 s de walk: %s" % [walk_steps])
	for i: int in mini(walk_steps.size(), expected_walk.size()):
		assert_eq(walk_steps[i]["name"], expected_walk[i]["name"])
		_near(walk_steps[i]["time"], expected_walk[i]["time"], FRAME_S, "walk paso %d" % i)
	# run en su punto: los huecos entre pasos son los de la tabla (corto tras el malo, largo tras el bueno).
	_events.clear()
	_animator.set_locomotion_speed(_config.run_anim_speed_mps)
	var t0: float = _clock[0]
	_run(1.0)
	var per_second: float = 2.0 * run_scale / _run_length()
	assert_true(absf(_events.size() - per_second) <= 1.5, "%.1f pasos/s en run: %d" % [per_second, _events.size()])
	var run_frames: Array = _config.get_value("animation", "run_footstep_frames", [])
	var short_gap: float = (float(run_frames[1]) - float(run_frames[0])) * FRAME_S / run_scale
	var long_gap: float = _run_length() / run_scale - short_gap
	var gaps_ok: bool = true
	for i: int in range(1, _events.size()):
		var gap: float = float(_events[i]["time"]) - float(_events[i - 1]["time"])
		gaps_ok = gaps_ok and (absf(gap - short_gap) <= FRAME_S or absf(gap - long_gap) <= FRAME_S)
	assert_true(gaps_ok, "Pasos de run en sus frames ±1 frame (desde %.3f): %s" % [t0, _events])


func test_only_dominant_clip_steps_in_blend() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	# En la mezcla walk y run suenan a la vez: solo emite el dominante (umbral walk_run_threshold_mps),
	# sin pasos dobles. Velocidad a 3/4 de la mezcla (spec 2.0 V.3: por encima del umbral de 1,32).
	var wp: float = _config.walk_anim_speed_mps
	var rp: float = _config.run_anim_speed_mps
	var speed: float = lerpf(wp, rp, 0.75)
	_animator.set_locomotion_speed(speed)
	_run(2.0)
	var expected: float = 2.0 * speed / lerpf(_config.walk_stride_m, _config.run_stride_m, 0.75)
	_near(float(_events.size()), expected, 1.5, "pasos en 2 s a %.2f m/s" % speed)
	_events.clear()
	_animator.set_locomotion_speed(0.05)
	_run(1.0)
	assert_eq(_events.size(), 0, "Sin pasos en reposo")


func test_probe_and_flag_oneshot_with_markers() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	_animator.play(&"probe")
	# El motor aplica el peso del inicio de cada avance: la pose va un avance por detrás del fundido.
	_run(0.03, 0.01)
	_near(_hips_x(), 0.6, 0.05, "fade-in de 0,10 s al 20 % (idle 0 → probe 3)")
	_run(0.08, 0.01)
	_near(_hips_x(), 3.0, 0.01, "probe al 100 % tras el fade-in")
	_run(0.24)  # t ≈ 0,35: dentro del fade-out (empieza en 0,40 − 0,10)
	assert_true(_hips_x() < 3.0 and _hips_x() > 0.0, "fade-out en curso: %.3f" % _hips_x())
	_run(0.1)
	assert_false(_animator.is_action_active(), "probe terminado")
	_near(_hips_x(), 0.0, 0.01, "vuelta a idle")
	assert_eq(_events.size(), 1, "una marca por probe: %s" % [_events])
	assert_eq(_events[0]["name"], &"impact")
	_near(_events[0]["time"], 3.0 * FRAME_S, FRAME_S, "impact en f3 (0,10 s)")
	_events.clear()
	var t0: float = _clock[0]
	_animator.play(&"flag")
	_run(0.12)
	_near(_hips_x(), 4.0, 0.01, "flag al 100 %")
	_run(0.34)
	assert_eq(_events.size(), 1, "una marca por flag: %s" % [_events])
	assert_eq(_events[0]["name"], &"plant")
	_near(float(_events[0]["time"]) - t0, 4.0 * FRAME_S, FRAME_S, "plant en f4 (round(0,12 × 30))")


func test_action_refire_and_cut_by_movement() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	_animator.play(&"probe")
	_run(0.2)
	_animator.play(&"probe")  # repetir reinicia el clip y vuelve a dar impact
	_run(0.2)
	assert_eq(_events.size(), 2, "impact de cada probe: %s" % [_events])
	assert_true(_animator.is_action_active(), "el segundo probe sigue")
	_animator.play(&"walk")  # moverse corta la escucha con el fade-out (0,10 s)
	_run(0.05)
	assert_true(_animator.is_action_active(), "a mitad del fade-out")
	_run(0.07)
	assert_false(_animator.is_action_active(), "cortado en 0,10 s")


func test_victory_and_defeat_chain_to_loops() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	_animator.play(&"victory")
	_run(0.075)  # mitad del xfade de 0,15 s (idle 0 → victory 5)
	_near(_hips_x(), 2.5, 0.4, "xfade a victory a medias")
	_run(0.1)
	assert_eq(_animator.get_current_state(), &"victory")
	_near(_hips_x(), 5.0, 0.01, "victory al 100 %")
	_run(_frames("victory_frames") + 0.05)
	assert_eq(_animator.get_current_state(), &"victory_loop", "victory → victory_loop al acabar")
	_near(_hips_x(), 6.0, 0.01, "victory_loop sin fundido")
	_run(3.0)
	assert_eq(_animator.get_current_state(), &"victory_loop", "el bucle se queda")
	_animator.snap_to_rest()
	_animator.play(&"defeat")
	_run(0.2)
	assert_eq(_animator.get_current_state(), &"defeat")
	_run(_frames("defeat_frames"))
	assert_eq(_animator.get_current_state(), &"defeat_loop", "defeat → defeat_loop al acabar")
	_near(_hips_x(), 8.0, 0.01, "defeat_loop")


## T-049p2: un clip de cine fuera de la spec (cine_lying) que trae el glb se reproduce en el estado
## Cine y snap_to_rest devuelve a Locomotion (L-113: al soltar el cine Tento vuelve a andar).
func test_cine_clip_outside_spec_plays_and_returns() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	assert_false(_animator.has_clip(&"cine_lying"), "sin el clip en el glb no lo ofrece")
	var animation := Animation.new()
	animation.length = 2.0
	animation.loop_mode = Animation.LOOP_LINEAR
	var track: int = animation.add_track(Animation.TYPE_POSITION_3D)
	animation.track_set_path(track, "Skeleton3D:hips")
	animation.position_track_insert_key(track, 0.0, Vector3(42.0, 0.0, 0.0))
	animation.position_track_insert_key(track, 2.0, Vector3(42.0, 0.0, 0.0))
	_animator.animation_player.get_animation_library(&"").add_animation(&"cine_lying", animation)
	assert_true(_animator.has_clip(&"cine_lying"), "con el clip en el glb lo ofrece")
	assert_true(_animator.has_clip(&"probe"), "los de la spec siempre")
	_animator.play(&"cine_lying")
	_run(0.1)
	assert_eq(_animator.get_current_state(), MoleAnimatorTree.STATE_CINE)
	_near(_hips_x(), 42.0, 0.01, "pose de cine_lying")
	_run(3.0)
	assert_eq(_animator.get_current_state(), MoleAnimatorTree.STATE_CINE, "el bucle se queda")
	_animator.snap_to_rest()
	assert_eq(_animator.get_current_state(), MoleAnimatorTree.STATE_LOCOMOTION, "vuelve a Locomotion")
	_animator.set_locomotion_speed(0.6)
	_run(0.2)
	assert_true(absf(_hips_x() - 42.0) > 1.0, "anda tras el cine, no se queda tumbado")


func test_snap_to_rest_is_instant() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	_animator.play(&"defeat")
	_run(1.5)
	assert_eq(_animator.get_current_state(), &"defeat_loop")
	_animator.snap_to_rest()  # sin advance: tiene que estar ya en reposo
	assert_eq(_animator.get_current_state(), &"Locomotion")
	_near(_hips_x(), 0.0, 0.0001, "pose de idle en el mismo frame")
	_animator.play(&"probe")
	_run(0.05)
	_animator.snap_to_rest()
	assert_false(_animator.is_action_active(), "snap aborta la acción")
	_near(_hips_x(), 0.0, 0.0001, "sin restos de probe")
	_animator.set_locomotion_speed(3.0)
	_run(0.2)
	_animator.snap_to_rest()
	_near(_hips_x(), 0.0, 0.0001, "sin restos de run")


func test_marker_table_reads_board_json() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	var table: Dictionary = MoleAnimatorTree.marker_table(_config)
	var walk_frames: Array = _config.get_value("animation", "walk_footstep_frames", [])
	var run_frames: Array = _config.get_value("animation", "run_footstep_frames", [])
	var walk_steps: Array = _step_entries(table[&"walk"])
	var run_steps: Array = _step_entries(table[&"run"])
	assert_eq(walk_steps.size(), walk_frames.size())
	_near(walk_steps[1]["time"], float(walk_frames[1]) * FRAME_S, 0.0001, "walk f%d" % int(walk_frames[1]))
	_near(run_steps[1]["time"], float(run_frames[1]) * FRAME_S, 0.0001, "run f%d" % int(run_frames[1]))
	# T-037.A6i: drag_start en su frame (claves opcionales de board.json, L-082).
	for clip: StringName in [&"walk", &"run"]:
		var drag_frame: Variant = _config.get_section("animation").get("%s_drag_start_frame" % clip)
		if drag_frame == null:
			continue
		var drags: Array = (table[clip] as Array).filter(func(e: Dictionary) -> bool: return e["name"] == MoleAnimator.MARKER_DRAG)
		assert_eq(drags.size(), 1, "%s: una marca drag" % clip)
		_near(drags[0]["time"], float(drag_frame) * FRAME_S, 0.0001, "%s drag f%d" % [clip, int(drag_frame)])
	_near(table[&"probe"][0]["time"], 3.0 * FRAME_S, 0.0001, "impact f3")
	_near(table[&"flag"][0]["time"], 4.0 * FRAME_S, 0.0001, "plant f4")


# --- T-021.E7c ------------------------------------------------------------------------------

func test_tree_declares_step_markers() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	# T-014 F2: el árbol emite step_l/step_r, así que Mole no usa el respaldo por distancia.
	assert_true(_animator.emits_step_markers(), "MoleAnimatorTree emite marcas de paso")
	var base := MoleAnimator.new()
	var poser := MolePlaceholderPoser.new()
	assert_false(base.emits_step_markers(), "la base no")
	assert_false(poser.emits_step_markers(), "el placeholder no")
	base.free()
	poser.free()


func test_clip_names_live_in_base_class() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	# T-014 F1: una sola lista de nombres (spec §14), heredada.
	var spec: Array[StringName] = [&"idle", &"walk", &"run", &"probe", &"flag", &"victory",
			&"victory_loop", &"defeat", &"defeat_loop"]
	assert_eq(MoleAnimator.REQUIRED_CLIPS, spec)
	assert_eq(MoleAnimatorTree.REQUIRED_CLIPS, MoleAnimator.REQUIRED_CLIPS, "el árbol la hereda")
	for clip: StringName in MoleAnimator.REQUIRED_CLIPS:
		assert_true(_animator.animation_player.has_animation(clip), "clip de prueba %s" % clip)


func test_author_override_changes_pace_not_blend_points() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	# L-017: con una biblioteca provisional (walk de autor 0,33 m/s) la escala cambia; los puntos no.
	var animator := _make_animator(_config, 0.33, 1.95)
	var gait: MoleGait = animator.get_gait()
	var wp: float = _config.walk_anim_speed_mps
	_near(gait.time_scale(wp), wp / 0.33, 0.001, "TimeScale con autor 0,33 en el punto de walk")
	var locomotion: AnimationNodeBlendTree = (animator.get_animation_tree().tree_root as AnimationNodeStateMachine).get_node(&"Locomotion")
	var blend: AnimationNodeBlendSpace1D = locomotion.get_node(&"Gait")
	_near(blend.get_blend_point_position(0), _config.walk_anim_speed_mps, 0.0001, "punto walk sin cambiar")
	_near(blend.get_blend_point_position(1), _config.run_anim_speed_mps, 0.0001, "punto run sin cambiar")
	animator.set_locomotion_speed(wp)
	animator.advance(STEP_S)
	_near(float(animator.get_animation_tree().get(MoleAnimatorTree.P_GAIT_SCALE)), wp / 0.33, 0.001, "escala aplicada al árbol")


func test_reset_xfade_zero_is_instant_and_positive_fades() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	# T-014 F3: board.json trae 0 (spec §14) → instantáneo (test_snap_to_rest_is_instant). Con > 0,
	# el reinicio funde desde defeat_loop en ese tiempo.
	assert_eq(_config.get_float("animation", "reset_xfade_s"), 0.0, "spec: reinicio instantáneo")
	var animator := _make_animator(_config_with("animation", "reset_xfade_s", 0.2))
	var root: AnimationNodeStateMachine = animator.get_animation_tree().tree_root
	var back: AnimationNodeStateMachineTransition = _transition(root, &"defeat_loop", &"Locomotion")
	assert_true(back != null, "transición de vuelta defeat_loop → Locomotion")
	_near(back.xfade_time, 0.2, 0.0001, "fundido del reinicio desde los datos")
	assert_eq(back.advance_mode, AnimationNodeStateMachineTransition.ADVANCE_MODE_ENABLED, "solo por travel")
	animator.play(&"defeat")
	for i: int in 90:
		animator.advance(STEP_S)
	assert_eq(animator.get_current_state(), &"defeat_loop")
	_near(_hips_x(), 8.0, 0.01, "en defeat_loop")
	animator.snap_to_rest()
	# Como Mole._on_board_reset: idle justo después del reinicio. No debe cortar el fundido (T-014b).
	animator.play(&"idle")
	for i: int in 6:  # 0,1 s: a mitad del fundido de 0,2 s
		animator.advance(STEP_S)
	assert_true(_hips_x() > 0.5 and _hips_x() < 7.5, "fundido a medias: %.3f" % _hips_x())
	for i: int in 12:
		animator.advance(STEP_S)
	assert_eq(animator.get_current_state(), &"Locomotion")
	_near(_hips_x(), 0.0, 0.01, "idle tras el fundido")


func test_provisional_rig_uses_aliases_and_fallback() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	# T-021.E6: mole_v2_rig solo trae walk, run e idle_grip. idle → idle_grip por alias; el resto de
	# clips de la spec son suplentes (pose de idle_grip con la longitud de board.json) y su gesto lo
	# hace el respaldo en el pivote.
	var library := AnimationLibrary.new()
	var full: AnimationLibrary = _make_library()
	library.add_animation(&"walk", full.get_animation(&"walk"))
	library.add_animation(&"run", full.get_animation(&"run"))
	library.add_animation(&"idle_grip", full.get_animation(&"idle"))
	var player := AnimationPlayer.new()
	player.name = "RigPlayer"
	player.root_node = ^".."
	player.add_animation_library("", library)
	_holder.add_child(player)
	var animator := MoleAnimatorTree.new()
	animator.name = "RigAnimator"
	animator.clip_aliases = {&"idle": &"idle_grip"}
	var fallback := RecordingAnimator.new()
	animator.add_child(fallback)
	animator.fallback_animator = fallback
	_holder.add_child(animator)
	animator.setup(_config, player)
	for clip: StringName in MoleAnimator.REQUIRED_CLIPS:
		assert_true(player.has_animation(clip), "el player tiene %s" % clip)
	assert_eq(animator.get_stubbed_clips(), [&"probe", &"flag", &"victory", &"victory_loop", &"defeat",
			&"defeat_loop"] as Array[StringName], "suplentes = los que faltan")
	assert_false(library.has_animation(&"idle"), "la librería importada no se toca")
	_near(animator.get_length(&"probe"), _frames("probe_frames"), 0.0001, "probe dura lo de board.json")
	_near(fallback.probe_length_s, _frames("probe_frames"), 0.0001, "el respaldo, igual")
	assert_eq(animator.get_length(&"victory_loop"), 0.0, "victory_loop en bucle")
	# Las marcas de los suplentes siguen saliendo (impact en round(delay × fps)).
	var events: Array = []
	animator.marker_reached.connect(func(marker: StringName) -> void: events.append(marker))
	animator.play(&"probe")
	for i: int in 30:
		animator.advance(STEP_S)
	assert_true(events.has(&"impact"), "impact desde el suplente de probe: %s" % [events])
	animator.play(&"walk")
	animator.play(&"victory")
	for i: int in int(round((_frames("victory_frames") + 0.3) / STEP_S)):
		animator.advance(STEP_S)
	assert_eq(animator.get_current_state(), &"victory_loop", "victory → victory_loop con suplentes")
	assert_eq(fallback.played, [&"probe", &"walk", &"victory"] as Array[StringName],
			"el respaldo recibe las acciones suplentes y la locomoción")
	animator.snap_to_rest()
	assert_eq(fallback.snaps, 1, "board_reset también resetea el respaldo")
	# Sin respaldo y con todos los clips (setup normal) no hay suplentes.
	assert_true(_animator.get_stubbed_clips().is_empty(), "biblioteca completa: sin suplentes")


## Player + animador con alias de mole.tscn y respaldo sobre una librería dada (llegadas parciales, L-039).
func _make_provisional(library: AnimationLibrary, suffix: String) -> Array:
	var player := AnimationPlayer.new()
	player.name = "Player" + suffix
	player.root_node = ^".."
	player.add_animation_library("", library)
	_holder.add_child(player)
	var animator := MoleAnimatorTree.new()
	animator.name = "Animator" + suffix
	animator.clip_aliases = {&"idle": &"idle_grip"}
	var fallback := RecordingAnimator.new()
	animator.add_child(fallback)
	animator.fallback_animator = fallback
	_holder.add_child(animator)
	animator.setup(_config, player)
	return [player, animator, fallback]


func test_partial_arrival_own_idle_without_idle_grip() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	# Revisión T-021.E15 B1 (a), arreglo R1: llega el idle propio y el glb deja de traer idle_grip.
	# Los clips que faltan siguen teniendo suplente, ahora con la pose de idle, y su duración de datos.
	var full: AnimationLibrary = _make_library()
	var library := AnimationLibrary.new()
	for clip: StringName in [&"idle", &"walk", &"run"]:
		library.add_animation(clip, full.get_animation(clip))
	var made: Array = _make_provisional(library, "R1")
	var player: AnimationPlayer = made[0]
	var animator: MoleAnimatorTree = made[1]
	var missing: Array[StringName] = []
	for clip: StringName in MoleAnimator.REQUIRED_CLIPS:
		assert_true(player.has_animation(clip), "el player tiene %s" % clip)
		if not library.has_animation(clip):
			missing.append(clip)
	assert_eq(animator.get_stubbed_clips(), missing, "un suplente por cada clip que falta (ninguno perdido)")
	for clip: StringName in missing:
		var stub: Animation = player.get_animation(clip)
		assert_eq(stub.track_get_key_value(0, 0), Vector3(float(CLIP_ID[&"idle"]), 0.0, 0.0),
				"%s sale de la pose de idle" % clip)
	_near(animator.get_length(&"probe"), _frames("probe_frames"), 0.0001, "probe dura lo de board.json")
	assert_false(player.has_animation(&"idle_grip"), "no aparece un idle_grip inventado")


func test_aliased_looped_clip_is_linear_loop() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	# T-084: walk_limp/idle_limp llegan del glb en LOOP_NONE; el alias de un clip de bucle los fuerza a
	# LOOP_LINEAR sin tocar el recurso importado, y el cabezal de walk pasa de su longitud y vuelve.
	var full: AnimationLibrary = _make_library()
	var library := AnimationLibrary.new()
	for clip: StringName in [&"idle", &"run", &"probe", &"flag", &"victory", &"victory_loop", &"defeat", &"defeat_loop"]:
		library.add_animation(clip, full.get_animation(clip))
	var limp: Animation = full.get_animation(&"walk").duplicate()
	limp.loop_mode = Animation.LOOP_NONE
	library.add_animation(&"walk_limp", limp)
	var player := AnimationPlayer.new()
	player.name = "PlayerT084"
	player.root_node = ^".."
	player.add_animation_library("", library)
	_holder.add_child(player)
	var animator := MoleAnimatorTree.new()
	animator.name = "AnimatorT084"
	animator.clip_aliases = {&"walk": &"walk_limp"}
	_holder.add_child(animator)
	animator.setup(_config, player)
	assert_eq(player.get_animation(&"walk").loop_mode, Animation.LOOP_LINEAR, "walk por alias en bucle")
	assert_eq(limp.loop_mode, Animation.LOOP_NONE, "el recurso importado no se toca")
	assert_eq(animator.get_length(&"walk"), 0.0, "get_length trata walk como bucle")


func test_partial_arrival_full_library_leaves_player_untouched() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	# Revisión T-021.E15 B1 (b), arreglo R3: llegan los 9 clips y mole.tscn aún tiene alias y respaldo.
	# El patrón queda inerte: sin suplentes, la misma librería del glb y el respaldo no recibe nada.
	var library: AnimationLibrary = _make_library()
	var made: Array = _make_provisional(library, "R3")
	var player: AnimationPlayer = made[0]
	var animator: MoleAnimatorTree = made[1]
	var fallback: RecordingAnimator = made[2]
	assert_true(animator.get_stubbed_clips().is_empty(), "biblioteca completa: sin suplentes")
	assert_true(is_same(player.get_animation_library(&""), library), "el player sigue con la librería del glb")
	animator.play(&"walk")
	animator.play(&"probe")
	animator.snap_to_rest()
	assert_true(fallback.played.is_empty(), "el respaldo no recibe acciones: %s" % [fallback.played])
	assert_eq(fallback.snaps, 0, "ni el reinicio")


func test_fallback_ignores_actions_the_tree_rejects() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	# Revisión T-021.E15 B2: en victoria el árbol ignora probe y flag; el respaldo tampoco hace el gesto.
	var full: AnimationLibrary = _make_library()
	var library := AnimationLibrary.new()
	library.add_animation(&"walk", full.get_animation(&"walk"))
	library.add_animation(&"run", full.get_animation(&"run"))
	library.add_animation(&"idle_grip", full.get_animation(&"idle"))
	var made: Array = _make_provisional(library, "B2")
	var animator: MoleAnimatorTree = made[1]
	var fallback: RecordingAnimator = made[2]
	animator.play(&"victory")
	for i: int in 3:
		animator.advance(STEP_S)
	assert_true(animator.get_current_state() != MoleAnimatorTree.STATE_LOCOMOTION, "fuera de Locomotion")
	animator.play(&"probe")
	animator.play(&"flag")
	assert_eq(fallback.played, [&"victory"] as Array[StringName], "solo la victoria llega al respaldo")


# --- T-037.A6g: stick_plant ---------------------------------------------------------------------

func test_stick_plant_fires_on_its_frame() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	# T-049y-z: con v31 activo, animation ya trae walk/run_stick_plant_frame y el animador marca la vara.
	# (Sin la clave, datos v2, no habría marca y la vara seguiría con step_bad.)
	assert_eq(_animator.emits_cane_marker(), _config.get_section("animation").has("walk_stick_plant_frame"),
			"La vara se marca solo si animation trae <clip>_stick_plant_frame")
	# Con la clave, la marca sale en su frame, al ritmo del TimeScale. Frame N-2 como en animation_v31.
	var cycle: int = _config.get_int("animation", "walk_cycle_frames", 30)
	var frame: int = cycle - 2
	var config := _config_with("animation", "walk_stick_plant_frame", frame)
	var table: Dictionary = MoleAnimatorTree.marker_table(config)
	var plants: Array = (table[&"walk"] as Array).filter(func(e: Dictionary) -> bool:
		return e["name"] == MoleAnimator.MARKER_STICK_PLANT)
	assert_eq(plants.size(), 1, "walk: una marca stick_plant")
	_near(plants[0]["time"], float(frame) * FRAME_S, 0.0001, "stick_plant f%d" % frame)
	var animator := _make_animator(config)
	assert_true(animator.emits_cane_marker(), "Con la clave, el animador marca la vara")
	var seen: Array = []
	var clock: Array = [0.0]
	animator.marker_reached.connect(func(marker: StringName) -> void:
		if marker == MoleAnimator.MARKER_STICK_PLANT:
			seen.append(clock[0]))
	var speed: float = config.walk_anim_speed_mps
	animator.set_locomotion_speed(speed)
	var scale: float = animator.get_gait().time_scale(speed)
	var length: float = float(cycle) * FRAME_S
	var duration: float = 2.0 * length / scale
	for i: int in int(round(duration / STEP_S)):
		clock[0] = float(clock[0]) + STEP_S
		animator.advance(STEP_S)
	assert_eq(seen.size(), 2, "Una vara por ciclo en 2 ciclos: %s" % [seen])
	for i: int in seen.size():
		var expected: float = (float(i) * length + float(frame) * FRAME_S) / scale
		_near(float(seen[i]), expected, FRAME_S, "stick_plant ciclo %d" % i)
	animator.free()


# --- T-037.A14r: victory_hit ------------------------------------------------------

func _marker_times(clip: StringName, marker: StringName, seconds: float) -> Array:
	var animator := _make_animator(_config)
	var seen: Array = []
	var clock: Array = [0.0]
	animator.marker_reached.connect(func(m: StringName) -> void:
		if m == marker:
			seen.append(clock[0]))
	animator.play(clip)
	for i: int in int(round(seconds / STEP_S)):
		clock[0] = float(clock[0]) + STEP_S
		animator.advance(STEP_S)
	animator.free()
	return seen


func test_victory_hit_markers_fall_on_their_frames() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	var frames: Array = _config.get_section("animation").get("victory_hit_frames", [])
	if frames.is_empty():
		return
	var table: Dictionary = MoleAnimatorTree.marker_table(_config)
	assert_eq((table[&"victory"] as Array).size(), frames.size(), "victory: una marca por frame de victory_hit_frames")
	var seen: Array = _marker_times(&"victory", MoleAnimator.MARKER_VICTORY_HIT, float(frames[frames.size() - 1] + 3) * FRAME_S)
	assert_eq(seen.size(), frames.size(), "victory_hit suena una vez por frame: %s" % [seen])
	for i: int in mini(seen.size(), frames.size()):
		_near(float(seen[i]), float(frames[i]) * FRAME_S, FRAME_S * 1.5, "victory_hit f%d" % int(frames[i]))


# --- T-284: play_frozen (freeze_frame del cine) ---------------------------------------------

## Avanza por _process (el camino real del juego; advance() directo no mira el congelado).
func _run_process(seconds: float) -> void:
	for i: int in int(round(seconds / STEP_S)):
		_animator._process(STEP_S)


func test_play_frozen_stops_at_impact_marker() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	var impact: float = _animator.marker_time(&"probe", MoleAnimator.MARKER_IMPACT)
	assert_true(impact > 0.0, "probe tiene marca impact")
	_animator.snap_to_rest()
	_animator.play_frozen(&"probe", MoleAnimator.MARKER_IMPACT)
	_animator.advance(0.0)
	var frozen_x: float = _hips_x()
	assert_true(absf(frozen_x - float(CLIP_ID[&"probe"])) < 0.05, "congelado con la pose de probe: %s" % frozen_x)
	_run_process(1.0)
	assert_true(absf(_hips_x() - frozen_x) < 0.0001, "sigue congelado tras 1 s")
	var impacts: int = 0
	for e: Dictionary in _events:
		if e["name"] == MoleAnimator.MARKER_IMPACT:
			impacts += 1
	assert_eq(impacts, 0, "el salto directo no emite la marca impact")


func test_play_frozen_reentry_releases_and_repeats() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	for pass_i: int in 2:
		_animator.snap_to_rest()
		_animator.play_frozen(&"probe", MoleAnimator.MARKER_IMPACT)
		_run_process(0.5)
		assert_true(absf(_hips_x() - float(CLIP_ID[&"probe"])) < 0.05, "pasada %d: congelado en probe (hips.x=%s)" % [pass_i, _hips_x()])
		_animator.snap_to_rest()
		_run_process(0.2)
		assert_true(absf(_hips_x() - float(CLIP_ID[&"idle"])) < 0.05, "pasada %d: snap_to_rest suelta el congelado" % pass_i)


func test_play_frozen_without_marker_does_not_crash() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	_animator.play_frozen(&"probe", &"no_such_marker")
	_run(0.1)
	assert_true(true, "marca inexistente: sin fallo")
	var fallback := RecordingAnimator.new()
	fallback.play_frozen(&"probe", MoleAnimator.MARKER_IMPACT)
	assert_eq(fallback.played, [&"probe"] as Array[StringName], "el respaldo solo reproduce")
	fallback.free()
