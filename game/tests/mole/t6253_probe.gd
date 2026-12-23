extends Node
## T-625.3 (diagnostico): baston (hueso `stick`) frame a frame ANTES y DESPUES de la 1a bandera, en frames reales.
##   Godot --headless --fixed-fps 60 --path game res://tests/mole/t6253_probe.tscn
## Fases: idle -> 1er lanzamiento -> impacto -> idle -> andar -> parar -> 2o lanzamiento -> idle.
## Imprime "P f=..." por frame y un resumen por fase. Regresion T-625.3 (sale con 1 si falla):
##  - fuera de una accion (flag_throw), el baston va apoyado: elevacion de la punta < MAX_ELEV_DEG (idle ~ -81 grados);
##    antes, tras la 1a parada (asentamiento T-606) quedaba a +40 grados, apuntando al cielo, para siempre;
##  - salto de la punta por frame <= MAX_CALM_JUMP_M en idle, andar y parar (antes 1,45 m al parar);
##  - sin asentamiento en curso, el peso de la capa aditiva vuelve a 0.
## Reentrante: dos paradas y dos lanzamientos.
const MAIN_SCENE := "res://scenes/main/main.tscn"
const MAX_ELEV_DEG := -60.0
const MAX_CALM_JUMP_M := 0.15
const CALM_PHASES := ["idle0", "walk0", "stop0", "walk1", "stop1"]
var _fail: int = 0
const WATCH := ["stick", "RightHand", "RightLowerArm", "RightUpperArm", "quiver", "flag_1", "flag_2", "flag_3"]

var _skel: Skeleton3D
var _idx: Dictionary = {}
var _prev: Dictionary = {}
var _tip_local: Vector3
var _prev_tip: Vector3
var _have: bool = false
var _phase: String = "boot"
var _f: int = 0
var _mole: Mole
var _row: Dictionary = {}
var _worst: Dictionary = {}  # fase -> [tip, frame]


func _find(n: Node) -> Skeleton3D:
	if n is Skeleton3D:
		return n as Skeleton3D
	for c: Node in n.get_children():
		var s: Skeleton3D = _find(c)
		if s != null:
			return s
	return null


func _ready() -> void:
	_run.call_deferred()


func _static_report() -> void:
	# Cadena de padres de stick y de las banderas.
	for b: String in ["stick", "flag_1", "quiver"]:
		var i: int = _skel.find_bone(b)
		var chain: Array[String] = []
		while i >= 0:
			chain.append(_skel.get_bone_name(i))
			i = _skel.get_bone_parent(i)
		print("CHAIN ", b, ": ", " <- ".join(chain))
	# Hijos del esqueleto (modificadores, attachments, mallas) y pesos de skin por malla.
	for c: Node in _skel.get_children():
		var line: String = "CHILD %s (%s)" % [c.name, c.get_class()]
		if c is MeshInstance3D:
			var mi := c as MeshInstance3D
			var names: Dictionary = {}
			if mi.mesh != null and mi.skin != null:
				for si: int in mi.mesh.get_surface_count():
					var arr: Array = mi.mesh.surface_get_arrays(si)
					var bones: Variant = arr[Mesh.ARRAY_BONES]
					var w: Variant = arr[Mesh.ARRAY_WEIGHTS]
					if bones == null or w == null:
						continue
					var bb: PackedInt32Array = bones
					var ww: PackedFloat32Array = w
					for k: int in bb.size():
						if ww[k] > 0.001:
							var bind: int = bb[k]
							var bn: String = String(mi.skin.get_bind_name(bind)) if bind < mi.skin.get_bind_count() else "?"
							if bn == "" and bind < mi.skin.get_bind_count():
								bn = _skel.get_bone_name(mi.skin.get_bind_bone(bind))
							names[bn] = int(names.get(bn, 0)) + 1
			line += " skin_bones=" + str(names)
		elif c is BoneAttachment3D:
			line += " bone=" + (c as BoneAttachment3D).bone_name
		print(line)
	var tm: Node = _skel.find_child("Tento_mast", true, false)
	print("TENTO_MAST ", tm, " parent=", tm.get_parent().name if tm != null else "-")
	print("MODS mode=", _skel.modifier_callback_mode_process)
	var t: AnimationTree = _mole.animator.get_animation_tree() if _mole.animator is MoleAnimatorTree else null
	if t != null:
		print("TREE deterministic=", t.deterministic, " reset_on_save=", t.reset_on_save, " root_node=", t.root_node)
		var ap: AnimationPlayer = t.get_node_or_null(t.anim_player) as AnimationPlayer
		var mixer: AnimationMixer = t
		for lib: StringName in mixer.get_animation_library_list():
			for an: StringName in mixer.get_animation_library(lib).get_animation_list():
				var a: Animation = mixer.get_animation_library(lib).get_animation(an)
				var hit: Array[String] = []
				for ti: int in a.get_track_count():
					var pth: String = str(a.track_get_path(ti))
					for b: String in ["RightUpperArm", "RightLowerArm", "RightHand", "stick"]:
						if pth.ends_with(":" + b):
							hit.append("%s/%d/%dk" % [b, a.track_get_type(ti), a.track_get_key_count(ti)])
				print("CLIP ", lib, "/", an, " len=%.2f tracks=%d right=" % [a.length, a.get_track_count()], hit)
		print("AP ", ap)


func _farthest(stick_bone: int) -> Vector3:
	var mi: MeshInstance3D = _skel.find_child("Tento_stick", true, false) as MeshInstance3D
	var hand: int = _skel.find_bone("RightHand")
	var hand_o: Vector3 = _skel.get_bone_global_rest(hand).origin
	var best: Vector3 = Vector3.ZERO
	var bd: float = -1.0
	var to_skel: Transform3D = _skel.global_transform.affine_inverse() * mi.global_transform
	for si: int in mi.mesh.get_surface_count():
		for v: Vector3 in mi.mesh.surface_get_arrays(si)[Mesh.ARRAY_VERTEX]:
			var vs: Vector3 = to_skel * v
			if vs.distance_to(hand_o) > bd:
				bd = vs.distance_to(hand_o)
				best = vs
	return _skel.get_bone_global_rest(stick_bone).affine_inverse() * best


func _on_updated() -> void:
	# Tras todos los modificadores: pose final que se dibuja.
	var st: int = _idx["stick"]
	var tip: Vector3 = _skel.global_transform * (_skel.get_bone_global_pose(st) * _tip_local)
	var jump: float = tip.distance_to(_prev_tip) if _have else 0.0
	_prev_tip = tip
	_have = true
	_row["tip"] = jump
	var angs: Array[String] = []
	for b: String in WATCH:
		var i: int = _idx[b]
		var q: Quaternion = _skel.get_bone_global_pose(i).basis.get_rotation_quaternion()
		var sc: float = _skel.get_bone_pose_scale(i).x
		var d: float = 0.0
		if _prev.has(b):
			d = rad_to_deg((_prev[b] as Quaternion).angle_to(q))
		_prev[b] = q
		angs.append("%s=%.1f%s" % [b, d, ("(s%.2f)" % sc) if absf(sc - 1.0) > 0.01 else ""])
	_row["angs"] = " ".join(angs)
	var rel: Transform3D = _skel.get_bone_global_pose(_idx["RightHand"]).affine_inverse() * _skel.get_bone_global_pose(st)
	var sg: Transform3D = _skel.global_transform * _skel.get_bone_global_pose(st)
	var tipw: Vector3 = _skel.global_transform * (_skel.get_bone_global_pose(st) * _tip_local)
	var dirw: Vector3 = (tipw - sg.origin).normalized()
	_row["elev"] = rad_to_deg(asin(clampf(dirw.y, -1.0, 1.0)))
	var ua: Quaternion = _skel.get_bone_pose_rotation(_idx["RightUpperArm"])
	var la: Quaternion = _skel.get_bone_pose_rotation(_idx["RightLowerArm"])
	_row["arm"] = "ua=%s la=%s" % [str(ua), str(la)]
	_row["rel"] = "%.4f,%.4f,%.4f q=%s" % [rel.origin.x, rel.origin.y, rel.origin.z, str(rel.basis.get_rotation_quaternion())]
	if _mole != null and not _mole.animator.is_action_active() and _phase != "boot" and float(_row["elev"]) > MAX_ELEV_DEG:
		_fail += 1
		if _fail < 6:
			print("T6253 FAIL f=%d ph=%s baston levantado elev=%.1f" % [_f, _phase, float(_row["elev"])])
	if _phase in CALM_PHASES and jump > MAX_CALM_JUMP_M:
		_fail += 1
		print("T6253 FAIL f=%d ph=%s salto punta %.3f m" % [_f, _phase, jump])
	var w: Array = _worst.get(_phase, [0.0, 0])
	if jump > float(w[0]):
		_worst[_phase] = [jump, _f]
	_row["n"] = int(_row.get("n", 0)) + 1


func _log() -> void:
	var t: AnimationTree = _mole.animator.get_animation_tree() if _mole.animator is MoleAnimatorTree else null
	var ts: String = ""
	if t != null:
		ts = "st=%s act=%s sel=%s move=%.2f gait=%.2f settle=%s add=%.2f" % [
			str(t.get("parameters/playback").get_current_node()), str(t.get(MoleAnimatorTree.P_ACTION_ACTIVE)),
			str(t.get("parameters/Locomotion/ActionSelect/current_state")), float(t.get(MoleAnimatorTree.P_MOVE_AMOUNT)),
			float(t.get(MoleAnimatorTree.P_GAIT_BLEND)), str(t.get(MoleAnimatorTree.P_SETTLE_ACTIVE)), float(t.get(MoleAnimatorTree.P_SETTLE_AMOUNT))]
	print("E f=%d ph=%s elev=%.1f %s" % [_f, _phase, float(_row.get("elev", 0.0)), str(_row.get("arm", ""))])
	print("P f=%d ph=%s upd=%d tip=%.3f %s | %s | rel=%s | v=%.2f cell=%s stickcell=%s" % [_f, _phase, int(_row.get("n", 0)),
		float(_row.get("tip", 0.0)), str(_row.get("angs", "")), ts, str(_row.get("rel", "")), _mole.velocity.length(),
		str(_mole._throw_cell), str(_mole._stick_cell)])
	_row["n"] = 0


func _aim_covered(board: Board) -> void:
	var geo: BoardGeometry = _mole._geometry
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
					if geo.target_cell(from, _mole.facing_sector) == tgt:
						_mole.global_position = geo.cell_to_world(from) + Vector3(0.0, _mole.global_position.y, 0.0)
						_mole.velocity = Vector3.ZERO
						_mole._update_target()
						_have = false
						return


func _frames(n: int) -> void:
	for i: int in n:
		await get_tree().process_frame
		_f += 1
		_log()


func _throw(board: Board) -> void:
	_aim_covered(board)
	await _frames(3)
	var ev := InputEventAction.new()
	ev.action = &"flag"
	ev.pressed = true
	_mole._unhandled_input(ev)
	var g: int = 0
	while (_mole.is_throwing() or _mole._throw_cell != BoardModel.NO_CELL or _mole.animator.is_action_active()) and g < 300:
		await _frames(1)
		g += 1


func _run() -> void:
	var main: Node = (load(MAIN_SCENE) as PackedScene).instantiate()
	get_tree().root.add_child(main)
	_mole = main.get_node("%Mole") as Mole
	var board: Board = main.get_node("%Board") as Board
	GameState.new_round(false)
	await get_tree().process_frame
	_skel = _find(_mole)
	for b: String in WATCH:
		_idx[b] = _skel.find_bone(b)
	print("BONES ", _idx)
	_tip_local = _farthest(_idx["stick"])
	_static_report()
	_skel.skeleton_updated.connect(_on_updated)
	_phase = "idle0"
	await _frames(40)
	_phase = "walk0"
	Input.action_press("move_left")
	await _frames(60)
	Input.action_release("move_left")
	_phase = "stop0"
	await _frames(60)
	_phase = "throw1"
	await _throw(board)
	_phase = "idle1"
	await _frames(90)
	_phase = "walk1"
	Input.action_press("move_right")
	await _frames(90)
	Input.action_release("move_right")
	Input.action_press("move_back")
	await _frames(60)
	Input.action_release("move_back")
	_phase = "stop1"
	await _frames(60)
	_phase = "throw2"
	await _throw(board)
	_phase = "idle2"
	await _frames(90)
	var tr: AnimationTree = _mole.animator.get_animation_tree()
	if not bool(tr.get(MoleAnimatorTree.P_SETTLE_ACTIVE)) and float(tr.get(MoleAnimatorTree.P_SETTLE_AMOUNT)) != 0.0:
		_fail += 1
		print("T6253 FAIL peso de settle colgado ", tr.get(MoleAnimatorTree.P_SETTLE_AMOUNT))
	print("WORST ", _worst)
	print("T6253 RESULT ", "PASS" if _fail == 0 else "FAIL %d" % _fail)
	get_tree().quit(0 if _fail == 0 else 1)
