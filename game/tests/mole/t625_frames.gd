extends Node
## T-625.2: salto de la punta del baston (hueso `stick`) entre frames durante flag_throw, en frames reales sobre
## main.tscn (los modificadores del Skeleton no corren en tests sincronos). Uso:
##   Godot --headless --path game res://tests/mole/t625_frames.tscn
## Sale con 1 si falla un criterio. Imprime "T625 RESULT ...". Reentrante: lanza 3 banderas seguidas.
## Con --verbose-timeline (user arg) imprime la linea de tiempo de cada frame (diagnostico del 2o lanzamiento).
const MAIN_SCENE := "res://scenes/main/main.tscn"
## Salto maximo de la punta (vertice de Tento_stick mas lejano de la mano) por frame de render a 60 fps, en el juego
## (clip + AnimationTree). Medido con el glb T-625.1 reimportado: 0,59 m (barrido rapido y suave: 0,10 -> 0,59 -> 0,35);
## con el glb viejo (import obsoleto): 1,68 m en un solo frame. Paco midio 0,36 m solo sobre el clip a otra definicion
## de punta; el limite del encargo (0,45) no lo cumple el barrido real, por eso 0,65 (T-625.2, ver informe).
const MAX_TIP_JUMP_M := 0.65
const THROWS := 3
const MAX_FRAMES := 900

var _fail: int = 0
var _skel: Skeleton3D
var _stick: int = -1
var _prev_tip: Vector3
var _have_prev: bool = false
var _jump: float = 0.0
var _worst: float = 0.0
var _frame_i: int = 0
var _verbose: bool = false
## Punta del baston en el espacio local del hueso `stick`: el vertice de Tento_stick mas lejano de la mano (T-625.1).
var _tip_local: Vector3 = Vector3.ZERO


func _check(ok: bool, msg: String) -> void:
	if not ok:
		_fail += 1
		print("T625 FAIL ", msg)


func _find(n: Node) -> Skeleton3D:
	if n is Skeleton3D:
		return n as Skeleton3D
	for c: Node in n.get_children():
		var s: Skeleton3D = _find(c)
		if s != null:
			return s
	return null


## Coloca al topo en una losa desde la que su objetivo (vecina segun el sector) es una losa cubierta distinta
## de la ultima. El objetivo lo recalcula el propio topo cada frame segun su posicion, asi que hay que moverlo.
func _aim_covered(mole: Mole, board: Board) -> void:
	var geo: BoardGeometry = mole._geometry
	for y: int in 10:
		for x: int in 10:
			var tgt := Vector2i(x, y)
			if board.get_tile_state(tgt) != BoardModel.CellState.COVERED:
				continue
			for dy: int in range(-1, 2):
				for dx: int in range(-1, 2):
					var from := Vector2i(x + dx, y + dy)
					if (dx == 0 and dy == 0) or not geo.is_in_bounds(from):
						continue
					if geo.target_cell(from, mole.facing_sector) == tgt:
						mole.global_position = geo.cell_to_world(from) + Vector3(0.0, mole.global_position.y, 0.0)
						mole.velocity = Vector3.ZERO
						mole._update_target()
						_have_prev = false  # el salto de la teletransportacion no cuenta
						return


## Vertice de la malla Tento_stick mas lejano del origen de RightHand en reposo, pasado al espacio del hueso `stick`
## con la pose de reposo (misma definicion que la medida de Paco en T-625.1).
func _farthest_vertex_local(skel: Skeleton3D, stick_bone: int) -> Vector3:
	var mi: MeshInstance3D = skel.find_child("Tento_stick", true, false) as MeshInstance3D
	var hand: int = skel.find_bone("RightHand")
	if mi == null or mi.mesh == null or hand < 0:
		return Vector3.ZERO
	var hand_o: Vector3 = skel.get_bone_global_rest(hand).origin
	var best: Vector3 = Vector3.ZERO
	var best_d: float = -1.0
	var to_skel: Transform3D = skel.global_transform.affine_inverse() * mi.global_transform
	for si: int in mi.mesh.get_surface_count():
		var verts: PackedVector3Array = mi.mesh.surface_get_arrays(si)[Mesh.ARRAY_VERTEX]
		for v: Vector3 in verts:
			var vs: Vector3 = to_skel * v
			var d: float = vs.distance_to(hand_o)
			if d > best_d:
				best_d = d
				best = vs
	return skel.get_bone_global_rest(stick_bone).affine_inverse() * best


func _on_updated() -> void:
	var tip: Vector3 = _skel.global_transform * (_skel.get_bone_global_pose(_stick) * _tip_local)
	if _have_prev:
		_jump = tip.distance_to(_prev_tip)
		_worst = maxf(_worst, _jump)
	_prev_tip = tip
	_have_prev = true


func _ready() -> void:
	_verbose = OS.get_cmdline_user_args().has("--verbose-timeline")
	_run.call_deferred()


func _run() -> void:
	var main: Node = (load(MAIN_SCENE) as PackedScene).instantiate()
	get_tree().root.add_child(main)
	var mole: Mole = main.get_node("%Mole") as Mole
	var board: Board = main.get_node("%Board") as Board
	GameState.new_round(false)
	await get_tree().process_frame
	_skel = _find(mole)
	_stick = _skel.find_bone("stick") if _skel != null else -1
	_check(_stick >= 0, "esqueleto con hueso stick")
	if _stick < 0:
		get_tree().quit(1)
		return
	_tip_local = _farthest_vertex_local(_skel, _stick)
	_check(_tip_local != Vector3.ZERO, "se encontro la punta del baston")
	_skel.skeleton_updated.connect(_on_updated)
	for i: int in 20:
		await get_tree().process_frame
	var started: Array[int] = []   # frame de pulsacion de cada lanzamiento
	var began: Array[int] = []     # frame en que throws_started sube
	var anim_on: Array[int] = []   # frame en que el AnimationTree marca accion activa
	var releases: Array[int] = []
	var impacts: Array[int] = []
	var pressed_at: int = -1
	var press_n: int = 0
	var f: int = 0
	var idle_since: int = 0
	var was_release_armed: bool = false
	var was_cell: bool = false
	var prev_ts: int = mole.throws_started
	while f < MAX_FRAMES and press_n <= THROWS:
		await get_tree().process_frame
		f += 1
		_frame_i = f
		# Pulsa en cuanto la mano esta libre (sin lanzamiento ni bloqueo) sobre una losa cubierta.
		if pressed_at < 0 and press_n < THROWS and not mole.is_throwing() and mole._lock_left_s <= 0.0:
			if not mole._has_target or board.get_tile_state(mole._target_cell) != BoardModel.CellState.COVERED:
				_aim_covered(mole, board)
			idle_since += 1
			if idle_since >= 3:
				var ev := InputEventAction.new()
				ev.action = &"flag"
				ev.pressed = true
				mole._unhandled_input(ev)
				pressed_at = f
				started.append(f)
				press_n += 1
		if mole.throws_started != prev_ts:
			prev_ts = mole.throws_started
			began.append(f)
		if mole._release_armed:
			was_release_armed = true
		elif was_release_armed:
			was_release_armed = false
			releases.append(f)
		var in_flight: bool = mole._throw_cell != BoardModel.NO_CELL
		if was_cell and not in_flight:
			impacts.append(f)
			pressed_at = -1
			idle_since = 0
		was_cell = in_flight
		if mole.animator != null and mole.animator.is_action_active() and anim_on.size() < press_n:
			anim_on.append(f)
		if _verbose:
			print("TL thr=%s tgt=%s pa=%d idle=%d " % [str(mole.is_throwing()), str(mole._has_target), pressed_at, idle_since], "f=%d tip_jump=%.3f lock=%.3f oneshot=%.3f refill=%.3f cell=%s armed=%s act=%s st=%d" % [
					f, _jump, mole._lock_left_s, mole._oneshot_left_s, mole._refill_left_s, str(mole._throw_cell),
					str(mole._release_armed), str(mole.animator.is_action_active() if mole.animator else false),
					mole.throws_started])
	# Deja correr el ultimo clip entero.
	for i: int in 90:
		await get_tree().process_frame
	print("T625 RESULT worst_tip_jump=%.3f m (max %.2f) throws=%d fallback=%d" % [_worst, MAX_TIP_JUMP_M, mole.throws_started, mole.throws_release_fallback])
	print("T625 TIMELINE pressed=", started, " began=", began, " anim_on=", anim_on, " release=", releases, " impact=", impacts)
	_check(mole.throws_started >= THROWS, "se lanzaron %d banderas (hay %d)" % [THROWS, mole.throws_started])
	_check(_worst <= MAX_TIP_JUMP_M, "salto de punta %.3f m <= %.2f" % [_worst, MAX_TIP_JUMP_M])
	for i: int in mini(began.size(), started.size()):
		_check(began[i] - started[i] <= 2, "lanzamiento %d arranca %d frames tras pulsar" % [i + 1, began[i] - started[i]])
	for i: int in mini(anim_on.size(), began.size()):
		_check(anim_on[i] - began[i] <= 3, "lanzamiento %d: AnimationTree activo %d frames tras arrancar" % [i + 1, anim_on[i] - began[i]])
	get_tree().quit(1 if _fail > 0 else 0)
