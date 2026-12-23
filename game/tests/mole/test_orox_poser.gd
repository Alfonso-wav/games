@tool
extends McpTestSuite
## T-164b/T-164d: OroxPoser con AnimationTree (spec T-171 §2b): StateMachine Idle/Move, BlendSpace1D walk/run con
## Cyclic Mutable y un TimeScale único. Histéresis idle/Move sin parpadeo, 2 pasos por ciclo (señal footstep) a
## 0,97 y 2,25 m/s, sin duplicados en la mezcla 1,30-1,70, y sockets de OroxSockets en el esqueleto.

const MODEL_PATH: String = "res://assets/models/characters/orox_block_rig.glb"
const DT: float = 1.0 / 60.0

var _holder: Node3D
var _poser: OroxPoser
var _bob: Node3D
var _steps: Array = []
var _clock: float = 0.0


func suite_name() -> String:
	return "orox_poser"


## T-380: sin autoloads ni scripts no @tool reales el editor no puede montar la suite.
func suite_setup(_ctx: Dictionary) -> void:
	if Engine.is_editor_hint():
		skip_suite("Necesita Orox y autoloads reales: se prueba con run_tests_headless.ps1.")


func _build() -> bool:
	if Engine.is_editor_hint():
		return false
	var scene: PackedScene = load(MODEL_PATH)
	_holder = Node3D.new()
	var pivot: Node3D = Node3D.new()
	_bob = Node3D.new()
	_bob.add_child(scene.instantiate())
	pivot.add_child(_bob)
	_poser = OroxPoser.new()
	_poser.target = pivot
	_poser.bob_target = _bob
	_holder.add_child(pivot)
	_holder.add_child(_poser)
	(Engine.get_main_loop() as SceneTree).root.add_child(_holder)
	_steps = []
	_clock = 0.0
	_poser.footstep.connect(func(foot: StringName, gait: StringName) -> void: _steps.append([foot, gait, _clock]))
	return true


func _free() -> void:
	if _holder != null:
		_holder.queue_free()
	_holder = null


## Un frame de juego: Mole pasa la velocidad (física) y el árbol avanza (proceso).
func _frame(speed: float) -> void:
	_poser.set_locomotion_speed(speed)
	_clock += DT
	_poser.advance(DT)


func _drive(speed: float, frames: int) -> void:
	for i: int in frames:
		_frame(speed)


## Comprueba alternancia L/R e intervalo mínimo en los pasos registrados.
func _assert_clean_steps(label: String) -> void:
	for i: int in range(1, _steps.size()):
		assert_ne(_steps[i][0], _steps[i - 1][0], "%s: pies alternos (paso %d)" % [label, i])
		assert_true(_steps[i][2] - _steps[i - 1][2] >= _poser.footstep_min_interval_s - 0.001,
				"%s: >= 0,12 s entre pasos (paso %d)" % [label, i])


func test_tree_structure_from_data() -> void:
	if not _build():
		return
	assert_true(_poser.has_real_clips(), "el glb trae idle, walk y run")
	var tree: AnimationTree = _poser.get_tree_node()
	assert_true(tree != null and tree.active, "AnimationTree construido y activo")
	var sm: AnimationNodeStateMachine = tree.tree_root as AnimationNodeStateMachine
	assert_true(sm.has_node(&"Idle") and sm.has_node(&"Move"), "StateMachine Idle/Move")
	var move: AnimationNodeBlendTree = sm.get_node(&"Move") as AnimationNodeBlendTree
	var gait: AnimationNodeBlendSpace1D = move.get_node(&"Gait") as AnimationNodeBlendSpace1D
	assert_eq(gait.sync_mode, AnimationNodeBlendSpace1D.SYNC_MODE_CYCLIC_MUTABLE, "sync Cyclic Mutable")
	assert_true(absf(gait.get_blend_point_position(0) - 0.97) < 0.001, "walk en 0,97")
	assert_true(absf(gait.get_blend_point_position(1) - 2.25) < 0.001, "run en 2,25")
	assert_true(move.get_node(&"Scale") is AnimationNodeTimeScale, "TimeScale a la salida")
	assert_true(tree.get(OroxPoser.PARAM_SCALE) != null, "parámetro parameters/Move/Scale/scale existe")
	assert_true(absf(_poser.idle_exit_mps - 0.15) < 0.001 and absf(_poser.min_target_speed_mps - 0.34) < 0.001,
			"umbrales leídos de locomotion.json")
	# El árbol mueve de verdad el esqueleto (root_node resuelto): la pose cambia al andar.
	var sk: Skeleton3D = _poser.target.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
	_drive(0.97, 20)
	var before: Array = []
	for b: int in sk.get_bone_count():
		before.append(sk.get_bone_pose(b))
	_drive(0.97, 5)
	var changed: int = 0
	for b: int in sk.get_bone_count():
		if not sk.get_bone_pose(b).is_equal_approx(before[b]):
			changed += 1
	assert_gt(changed, 0, "el walk anima huesos del esqueleto")
	_free()


func test_mapping_blend_and_scale() -> void:
	if not _build():
		return
	assert_true(absf(_poser.blend_position_for_speed(1.0) - 0.97) < 0.001, "walk puro bajo 1,30")
	assert_true(absf(_poser.blend_position_for_speed(1.5) - 1.61) < 0.001, "1,5 = mitad de la mezcla")
	assert_true(absf(_poser.blend_position_for_speed(2.0) - 2.25) < 0.001, "run puro desde 1,70")
	assert_true(absf(_poser.time_scale_for_speed(0.97) - 1.0) < 0.001, "walk a 0,97 = escala 1")
	assert_true(absf(_poser.time_scale_for_speed(2.25) - 1.0) < 0.001, "run a 2,25 = escala 1")
	assert_true(absf(_poser.time_scale_for_speed(0.2) - 0.35) < 0.001, "walk mínimo 0,35")
	assert_true(absf(_poser.time_scale_for_speed(1.30) - 1.30) < 0.001, "walk tope 1,30")
	assert_true(absf(_poser.time_scale_for_speed(1.70) - 1.70 / 2.25) < 0.001, "run 1,70 exacto (>= 0,75)")
	assert_eq(_poser.quantize_target_speed(0.0), 0.0, "objetivo 0 = 0")
	assert_true(absf(_poser.quantize_target_speed(0.1) - 0.34) < 0.001, "objetivo nunca entre 0 y 0,34")
	_free()


func test_two_steps_per_cycle_walk_and_run() -> void:
	if not _build():
		return
	for case: Array in [[0.97, 0.5333333, &"walk"], [2.25, 0.4, &"run"]]:
		var speed: float = case[0]
		_poser.snap_to_rest()
		_drive(speed, 40)
		_steps.clear()
		var cycles: int = 6
		_drive(speed, roundi(cycles * float(case[1]) / DT))
		assert_eq(_steps.size(), 2 * cycles, "v=%.2f: 2 pasos por ciclo" % speed)
		_assert_clean_steps("v=%.2f" % speed)
		for s: Array in _steps:
			assert_eq(s[1], case[2], "v=%.2f: marcha %s" % [speed, case[2]])
		# Ciclo real = longitud de autor: el TimeScale no duplica el ajuste de Cyclic Mutable.
		if _steps.size() >= 3:
			var period: float = _steps[_steps.size() - 1][2] - _steps[_steps.size() - 3][2]
			assert_true(absf(period - float(case[1])) <= DT + 0.001, "v=%.2f: ciclo %.3f s" % [speed, period])
	_free()


func test_blend_range_no_duplicate_steps() -> void:
	if not _build():
		return
	for speed: float in [1.30, 1.40, 1.50, 1.60, 1.70]:
		_poser.snap_to_rest()
		_drive(speed, 40)
		_steps.clear()
		var w: float = _poser.run_weight_for_speed(speed)
		var cycle_s: float = lerpf(0.5333333, 0.4, w) / _poser.time_scale_for_speed(speed)
		var seconds: float = 3.0
		_drive(speed, roundi(seconds / DT))
		var expected: float = 2.0 * seconds / cycle_s
		assert_true(absf(_steps.size() - expected) <= 1.0, "v=%.2f: %d pasos, esperados %.1f" % [speed, _steps.size(), expected])
		_assert_clean_steps("v=%.2f" % speed)
		var gait: StringName = &"run" if w >= 0.5 else &"walk"
		for s: Array in _steps:
			assert_eq(s[1], gait, "v=%.2f: suena solo el clip dominante" % speed)
	# Rampa continua por la mezcla, ida y vuelta.
	_poser.snap_to_rest()
	_drive(1.2, 40)
	_steps.clear()
	for i: int in 240:
		_frame(lerpf(1.2, 1.8, pingpong(float(i) / 120.0, 1.0)))
	assert_gt(_steps.size(), 10, "la rampa da pasos")
	_assert_clean_steps("rampa 1,2-1,8")
	_free()


func test_idle_does_not_flicker_at_threshold() -> void:
	if not _build():
		return
	_poser.snap_to_rest()
	for i: int in 60:
		_frame(0.10 + 0.04 * float(i % 2))
	assert_false(_poser.is_moving(), "parado con ruido 0,10-0,14: sigue idle")
	_drive(0.97, 30)
	assert_true(_poser.is_moving(), "andando = Move")
	for i: int in 60:
		_frame(0.09 + 0.05 * float(i % 2))
	assert_true(_poser.is_moving(), "andando con ruido 0,09-0,14: sigue Move")
	# Ruido que cruza los dos umbrales cada frame: nunca dos cambios a menos de idle_min_dwell_s.
	var last_change: float = -1.0
	var was: bool = _poser.is_moving()
	var changes: int = 0
	for i: int in 120:
		_frame(0.02 if i % 2 == 0 else 0.3)
		if _poser.is_moving() != was:
			was = _poser.is_moving()
			if last_change >= 0.0:
				assert_true(_clock - last_change >= _poser.idle_min_dwell_s - 0.001, "cambio tras >= 0,1 s")
			last_change = _clock
			changes += 1
	assert_true(changes <= 21, "como mucho un cambio cada 0,1 s (%d)" % changes)
	_free()


func test_no_steps_in_idle_or_actions() -> void:
	if not _build():
		return
	_poser.snap_to_rest()
	_drive(0.0, 120)
	assert_eq(_steps.size(), 0, "sin pasos en idle")
	_drive(0.97, 60)
	assert_gt(_steps.size(), 0, "andando hay pasos")
	_drive(0.0, 30)
	_steps.clear()
	_drive(0.0, 60)
	assert_eq(_steps.size(), 0, "al parar, sin pasos fantasma")
	_poser.play(MoleAnimator.ANIM_PROBE)
	_drive(0.97, roundi(_poser.probe_length_s / DT) - 2)
	assert_eq(_steps.size(), 0, "sin pasos durante una acción")
	_free()


## T-183: alternancia L/R al reentrar en Move (idle->move->idle->move...). El árbol reentra con la transición
## Idle->Move (reset=true) y el sondeo reinicia _prev_phase; aquí se mide si el pie sigue alternando.
func test_foot_alternation_across_idle_move_cycles() -> void:
	if not _build():
		return
	_poser.snap_to_rest()
	var seq: Array = []
	var starts: Array[int] = []
	var speeds: Array[float] = [0.97, 2.25, 0.97, 1.5, 0.6, 0.97, 0.97]
	var lengths: Array[int] = [120, 120, 90, 120, 120, 55, 75]
	for k: int in speeds.size():
		_drive(0.0, 40)
		starts.append(_steps.size())
		_drive(speeds[k], lengths[k])
	_drive(0.0, 40)
	for st: Array in _steps:
		seq.append("%s@%.2f" % [st[0], st[2]])
	print("T-183 pasos (pie@t): ", seq, " inicios de tramo: ", starts)
	assert_gt(_steps.size(), 5, "hay pasos en los tramos de movimiento")
	_assert_clean_steps("reentrada")
	_free()


func test_loops_and_no_bob() -> void:
	if not _build():
		return
	var p: AnimationPlayer = _poser._player
	for c: String in ["idle", "walk", "run"]:
		assert_eq(p.get_animation(c).loop_mode, Animation.LOOP_LINEAR, "%s en bucle" % c)
	_poser.set_locomotion_speed(2.0)
	_poser._process(0.1)
	assert_true(_bob.position.is_zero_approx(), "sin bob procedimental con clips")
	_free()


func test_sockets_resolve() -> void:
	if not _build():
		return
	var sk: Skeleton3D = _poser.target.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
	for id: String in OroxSockets.SOCKET_BY_CHIP:
		assert_true(sk.find_bone(OroxSockets.SOCKET_BY_CHIP[id]) >= 0, "socket de %s" % id)
	_free()


## T-184b: reentrada en Move sin tirón. 10 ciclos mover/parar en walk y en run, duraciones variadas (último pie L y R).
## Mide el salto del pie (espacio esqueleto) entre frames consecutivos desde la reentrada hasta 0,6 s después.
func _reentry_run(speed: float, tag: String) -> void:
	_poser.snap_to_rest()
	_steps.clear()
	var sk: Skeleton3D = _poser.target.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
	var fl: int = sk.find_bone("foot_L")
	var fr: int = sk.find_bone("foot_R")
	var move_frames: Array[int] = [30, 45, 62, 24, 70, 38, 55, 29, 66, 41]
	var worst_all: float = 0.0
	var worst_l: float = 0.0
	var worst_r: float = 0.0
	for k: int in move_frames.size():
		_drive(0.0, 40)
		var last_before: StringName = _poser._last_foot
		var first_idx: int = _steps.size()
		var prev_l: Vector3 = sk.get_bone_global_pose(fl).origin
		var prev_r: Vector3 = sk.get_bone_global_pose(fr).origin
		var worst: float = 0.0
		for f: int in move_frames[k]:
			_frame(speed)
			var cl: Vector3 = sk.get_bone_global_pose(fl).origin
			var cr: Vector3 = sk.get_bone_global_pose(fr).origin
			if f < 36:
				worst = maxf(worst, maxf(cl.distance_to(prev_l), cr.distance_to(prev_r)))
			prev_l = cl
			prev_r = cr
		if _steps.size() > first_idx and last_before != &"":
			assert_ne(_steps[first_idx][0], last_before, "%s ciclo %d: primer pie opuesto al ultimo (%s)" % [tag, k, last_before])
		worst_all = maxf(worst_all, worst)
		if last_before == &"L":
			worst_l = maxf(worst_l, worst)
		else:
			worst_r = maxf(worst_r, worst)
		print("T184B_ROW %s ciclo=%d ultimo=%s salto_max=%.4f" % [tag, k, last_before, worst])
	_drive(0.0, 40)
	print("T184B_MAX %s todos=%.4f ultimoL=%.4f ultimoR=%.4f" % [tag, worst_all, worst_l, worst_r])
	assert_true(worst_all <= 0.143, "%s: salto de pie por frame %.4f <= 0,143 m" % [tag, worst_all])
	_assert_clean_steps(tag)
	assert_false(_poser._pending_half_cycle, "%s: sin salto pendiente al final" % tag)
	assert_true(absf(float(_poser.get_tree_node().get(OroxPoser.PARAM_SCALE)) - _poser.time_scale_for_speed(0.0)) < 0.001, "%s: escala vuelve a la base" % tag)


func test_reentry_smooth_walk_and_run() -> void:
	if not _build():
		return
	_reentry_run(0.97, "walk")
	_reentry_run(2.25, "run")
	_free()


## T-184b: el empuje de escala solo dura el fundido (fase >= 0,45 en <= 0,25 s), respeta el tope y se limpia al salir y en snap_to_rest.
func test_half_cycle_push_lifecycle() -> void:
	if not _build():
		return
	_poser._run_weight = 0.0
	assert_true(absf(_poser.half_cycle_push_scale() - 0.45 * 0.5333333 / 0.18) < 0.01, "walk: empuje ~1,33")
	_poser._run_weight = 1.0
	assert_true(absf(_poser.half_cycle_push_scale() - 1.0) < 0.01, "run: empuje 1,0")
	_poser.half_cycle_push_max = 1.1
	_poser._run_weight = 0.0
	assert_true(absf(_poser.half_cycle_push_scale() - 1.1) < 0.001, "tope respetado")
	_poser.half_cycle_push_max = 2.5
	_poser._run_weight = 0.0
	_poser.snap_to_rest()
	_poser._last_foot = &"L"
	_drive(0.97, 1)
	assert_true(_poser._pending_half_cycle, "salto pendiente tras último pie L")
	var frames: int = 0
	while _poser._pending_half_cycle and frames < 40:
		_frame(0.97)
		frames += 1
	assert_true(frames * DT <= 0.25, "fase >= 0,45 en <= 0,25 s (%d frames)" % frames)
	assert_true(_poser.get_move_phase() >= 0.45, "fase >= 0,45")
	_poser.snap_to_rest()
	_poser._last_foot = &"L"
	_drive(0.97, 2)
	_poser.snap_to_rest()
	assert_false(_poser._pending_half_cycle, "snap_to_rest limpia el salto pendiente")
	_poser._last_foot = &"L"
	_drive(0.97, 2)
	_drive(0.0, 15)
	assert_false(_poser._pending_half_cycle, "salir de Move limpia el salto pendiente")
	_free()
