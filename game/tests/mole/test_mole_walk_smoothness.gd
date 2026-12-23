@tool
extends McpTestSuite
## T-624.3 (diagnostico T-624.2): arranque, parada y cambio de marcha sin saltos de pose (S1, S4) y pie apoyado sin
## patinar a velocidades bajas (S2). mole.tscn real (tento_v31), AnimationTree avanzado a mano a 60 Hz con la
## aceleracion real de Mole. Reentrante: cada test monta su topo y el bucle se repite con snap_to_rest().
## Las velocidades salen de GameState.config (board.json); solo los criterios de aceptacion son constantes.

const MOLE_SCENE := "res://scenes/mole/mole.tscn"
const STEP_S := 1.0 / 60.0
## Criterios de T-624.2: salto maximo por hueso y frame, y deslizamiento maximo del pie apoyado.
const MAX_JUMP_DEG := 15.0
const MAX_SLIP_MPS := 0.05
## Rango de velocidades donde se exige no patinar (criterio T-624.2: 0,2 hasta la maxima).
const SLIP_MIN_MPS := 0.2
const SLIP_SAMPLES := 6
## Ventana de medida (cubre varios ciclos) y fraccion baja del recorrido vertical que cuenta como apoyado.
const SLIP_WINDOW_S := 4.0
const PLANTED_BAND := 0.15

var _holder: Node3D
var _animator: MoleAnimatorTree
var _skeleton: Skeleton3D
var _config: GameConfig
var _speed: float = 0.0


func suite_name() -> String:
	return "mole_walk_smoothness"


func setup() -> void:
	if Engine.is_editor_hint():
		return
	_config = GameState.config
	var mole: Node = (load(MOLE_SCENE) as PackedScene).instantiate()
	((mole.get_node_or_null("OroxEyeController")) as OroxEyeController).warn_no_eyes = false
	mole.set("use_orox", false)
	_holder = Node3D.new()
	(Engine.get_main_loop() as SceneTree).root.add_child(_holder)
	_holder.add_child(mole)
	_animator = mole.get_node("Visual/Animator") as MoleAnimatorTree
	_skeleton = _find_skeleton(mole)
	_speed = 0.0


func teardown() -> void:
	if Engine.is_editor_hint():
		return
	if is_instance_valid(_holder):
		_holder.free()
	Events.mole_anim_state.emit(&"")


static func _find_skeleton(node: Node) -> Skeleton3D:
	if node is Skeleton3D:
		return node as Skeleton3D
	for child: Node in node.get_children():
		var found: Skeleton3D = _find_skeleton(child)
		if found != null:
			return found
	return null


func _accel() -> float:
	return _config.get_float("character", "acceleration_mps2", 20.0)


func _decel() -> float:
	return _config.get_float("character", "deceleration_mps2", 30.0)


func _poses() -> Array[Quaternion]:
	var out: Array[Quaternion] = []
	for i: int in _skeleton.get_bone_count():
		out.append(_skeleton.get_bone_pose_rotation(i))
	return out


## Un paso de 60 Hz con la velocidad acercandose a `target` a la aceleracion/deceleracion de Mole.
func _step(target: float) -> void:
	var rate: float = _accel() if target > _speed else _decel()
	_speed = move_toward(_speed, target, rate * STEP_S)
	_animator.set_locomotion_speed(_speed)
	_animator.advance(STEP_S)


## Mantiene `target` durante `seconds` sin medir.
func _hold(target: float, seconds: float) -> void:
	for i: int in int(round(seconds / STEP_S)):
		_step(target)


## Avanza hacia `target` durante `seconds` y devuelve el salto maximo por frame: {deg, bone, frame}.
func _max_jump(target: float, seconds: float) -> Dictionary:
	var prev: Array[Quaternion] = _poses()
	var best := {"deg": 0.0, "bone": "", "frame": -1}
	for f: int in int(round(seconds / STEP_S)):
		_step(target)
		var cur: Array[Quaternion] = _poses()
		for i: int in cur.size():
			var deg: float = rad_to_deg(prev[i].angle_to(cur[i]))
			if deg > float(best["deg"]):
				best = {"deg": deg, "bone": _skeleton.get_bone_name(i), "frame": f}
		prev = cur
	return best


func _check_jump(best: Dictionary, label: String) -> void:
	assert_true(float(best["deg"]) <= MAX_JUMP_DEG,
		"%s: salto %.1f deg en %s, frame %d (max %.0f)" % [label, best["deg"], best["bone"], best["frame"], MAX_JUMP_DEG])


func _rest_to_walk() -> void:
	_animator.snap_to_rest()
	_speed = 0.0
	_hold(0.0, 0.2)


func test_start_from_rest_no_pose_jump() -> void:
	if Engine.is_editor_hint():
		return
	assert_true(_skeleton != null, "hay esqueleto")
	var top: float = _config.max_speed_mps
	# Dos veces: la reentrada (snap_to_rest) no deja estado roto.
	for round_i: int in 2:
		_rest_to_walk()
		_check_jump(_max_jump(top, 1.5), "arranque (vuelta %d)" % round_i)


func test_stop_no_pose_jump() -> void:
	if Engine.is_editor_hint():
		return
	var top: float = _config.max_speed_mps
	for round_i: int in 2:
		_rest_to_walk()
		_hold(top, 1.0)
		_check_jump(_max_jump(0.0, 1.0), "parada (vuelta %d)" % round_i)


func test_gait_change_no_pose_jump() -> void:
	if Engine.is_editor_hint():
		return
	var top: float = _config.max_speed_mps
	var low: float = _config.walk_anim_speed_mps
	for round_i: int in 2:
		_rest_to_walk()
		_hold(top, 1.0)
		# Varias fases del ciclo: el salto dependia de donde cogia la marcha.
		for hold_s: float in [0.0, 0.11, 0.23, 0.37]:
			_hold(top, hold_s)
			_check_jump(_max_jump(low, 0.6), "run a walk (vuelta %d, +%.2f s)" % [round_i, hold_s])
			_hold(low, 0.4 + hold_s)
			_check_jump(_max_jump(top, 0.6), "walk a run (vuelta %d, +%.2f s)" % [round_i, hold_s])


## Pie apoyado = el que esta en el suelo: su altura queda en el PLANTED_BAND inferior del recorrido vertical de ese
## pie. Su velocidad horizontal (el topo no se mueve: es lo que el suelo "recorre" bajo el) contra la velocidad
## pedida. Devuelve |media(v_pie) - v| en los frames con pie apoyado (la media cancela el balanceo del tobillo).
func _foot_slip(speed: float) -> float:
	var feet: Array[int] = []
	for bone: String in ["LeftFoot", "RightFoot"]:
		var idx: int = _skeleton.find_bone(bone)
		assert_true(idx >= 0, "hueso %s" % bone)
		feet.append(idx)
	_rest_to_walk()
	_hold(speed, 1.5)
	var track: Array = []
	for i: int in int(round(SLIP_WINDOW_S / STEP_S)):
		_step(speed)
		track.append(_feet_world(feet))
	var total: float = 0.0
	var count: int = 0
	for foot: int in feet.size():
		var lo: float = INF
		var hi: float = -INF
		for pos: Array in track:
			lo = minf(lo, (pos[foot] as Vector3).y)
			hi = maxf(hi, (pos[foot] as Vector3).y)
		for i: int in range(1, track.size()):
			var cur: Vector3 = track[i][foot]
			if cur.y > lo + PLANTED_BAND * (hi - lo):
				continue
			var step_v: Vector3 = cur - (track[i - 1][foot] as Vector3)
			step_v.y = 0.0
			total += step_v.length() / STEP_S
			count += 1
	return absf(total / float(maxi(count, 1)) - speed)


func _feet_world(feet: Array[int]) -> Array[Vector3]:
	var out: Array[Vector3] = []
	for idx: int in feet:
		out.append(_skeleton.global_transform * _skeleton.get_bone_global_pose(idx).origin)
	return out


func test_planted_foot_does_not_slide() -> void:
	if Engine.is_editor_hint():
		return
	var top: float = _config.max_speed_mps
	for i: int in SLIP_SAMPLES:
		var speed: float = lerpf(SLIP_MIN_MPS, top, float(i) / float(SLIP_SAMPLES - 1))
		var slip: float = _foot_slip(speed)
		print("[T-624.3] slip a %.2f m/s = %.3f" % [speed, slip])
		assert_true(slip <= MAX_SLIP_MPS, "pie apoyado a %.2f m/s desliza %.3f m/s (max %.2f)" % [speed, slip, MAX_SLIP_MPS])
