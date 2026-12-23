extends Node
## T-525/T-527/T-540.2: bigotes de Tento en frames reales, sobre mole.tscn. Uso:
##   Godot --headless --path game [--fixed-fps N] res://tests/mole/t525_frames.tscn
## Sale con codigo 1 si falla un criterio. Imprime "T525 RESULT rest_max=.. peak=.. settle=.. fails=..".
## Medida (L-380): desviacion del bigote respecto a la pose del CLIP, tomada en skeleton_updated.
##   Un modificador sonda, primero de la pila, apunta la rotacion local del clip; la final se lee como
##   global(padre)^-1 * global(hueso). Sin sonda, la medida contra el reposo incluia el angulo del clip.
## El cuerpo del topo no procesa fisica (sin suelo caeria libre y falsearia la medida); se mueve el padre.
## Perfil por tiempo (igual a cualquier fps): 0-1 s calentamiento, 1-2 s reposo, 2 s arranca a 20 m/s2
##   hasta 1,25 m/s, frenazo a 30 m/s2 en t=2,8 s, fin 4,3 s. Luego 3 ciclos de reentrada.
const MOLE_SCENE := "res://scenes/mole/mole.tscn"
const BONES: Array[StringName] = [&"whisker_L", &"whisker_R"]
const T_REST_FROM := 1.0
const T_GO := 2.0
const T_BRAKE := 2.8
const T_END := 4.3
const V_MAX := 1.25
const ACC := 20.0
const DEC := 30.0
const SETTLE_DEG := 1.0
const REST_MAX_DEG := 2.0
const PEAK_MIN_DEG := 5.0
const PEAK_MAX_DEG := 60.0
const SETTLE_MAX_S := 0.8


## Sonda: corre antes que los modificadores de Tento y guarda la rotacion local del clip.
class AnimProbe extends SkeletonModifier3D:
	var bones: PackedInt32Array = []
	var anim: Array[Quaternion] = []

	func _process_modification_with_delta(_delta: float) -> void:
		var sk: Skeleton3D = get_skeleton()
		anim.resize(bones.size())
		for i: int in bones.size():
			anim[i] = sk.get_bone_pose_rotation(bones[i])


var _fail: int = 0
var _skel: Skeleton3D
var _probe: AnimProbe
var _t: float = 0.0
var _dev: float = 0.0
var _updates: int = 0
var _nan: bool = false


func _check(ok: bool, msg: String) -> void:
	if not ok:
		_fail += 1
		print("T525 FAIL ", msg)


func _find(n: Node) -> Skeleton3D:
	if n is Skeleton3D:
		return n as Skeleton3D
	for c: Node in n.get_children():
		var s: Skeleton3D = _find(c)
		if s != null:
			return s
	return null


## Avance en -Z en funcion del tiempo (analitico).
func _pos(time: float) -> float:
	if time <= T_GO:
		return 0.0
	var ta: float = V_MAX / ACC
	var td: float = V_MAX / DEC
	var s: float = 0.5 * ACC * pow(minf(time - T_GO, ta), 2.0)
	if time > T_GO + ta:
		s += V_MAX * (minf(time, T_BRAKE) - T_GO - ta)
	if time > T_BRAKE:
		var w: float = minf(time - T_BRAKE, td)
		s += V_MAX * w - 0.5 * DEC * w * w
	return s


func _on_updated() -> void:
	if _probe.anim.size() != BONES.size():
		return
	var dev: float = 0.0
	for i: int in BONES.size():
		var b: int = _probe.bones[i]
		var g: Transform3D = _skel.get_bone_global_pose(b)
		if not (g.origin.is_finite() and g.basis.x.is_finite() and g.basis.y.is_finite() and g.basis.z.is_finite()):
			_nan = true
			return
		var loc: Basis = _skel.get_bone_global_pose(_skel.get_bone_parent(b)).basis.inverse() * g.basis
		dev = maxf(dev, rad_to_deg(_probe.anim[i].angle_to(loc.get_rotation_quaternion())))
	_dev = dev
	_updates += 1


func _ready() -> void:
	_run.call_deferred()


func _run() -> void:
	var mole: Node = (load(MOLE_SCENE) as PackedScene).instantiate()
	(mole.get_node_or_null("OroxEyeController") as OroxEyeController).warn_no_eyes = false
	mole.set("use_orox", false)
	var holder := Node3D.new()
	get_tree().root.add_child(holder)
	holder.add_child(mole)
	mole.set_physics_process(false)
	_skel = _find(mole)
	# El de mole.gd (_ensure_secondary en _ready): crear otro apilaria un segundo simulador.
	var sm: MoleSecondaryMotion = mole.get("_secondary") as MoleSecondaryMotion
	_check(sm != null and sm.simulator != null, "mole.gd monta el movimiento secundario")
	if sm == null:
		get_tree().quit(1)
		return
	_check(_skel.get_children().filter(func(c: Node) -> bool: return c is SpringBoneSimulator3D).size() == 1, "un solo simulador")
	_check(_skel.modifier_callback_mode_process == Skeleton3D.MODIFIER_CALLBACK_MODE_PROCESS_IDLE, "modo idle")
	_probe = AnimProbe.new()
	for b: StringName in BONES:
		_probe.bones.append(_skel.find_bone(String(b)))
	_skel.add_child(_probe)
	_skel.move_child(_probe, 0)
	_skel.skeleton_updated.connect(_on_updated)

	var rest_max: float = 0.0
	var peak: float = 0.0
	var settle: float = 0.0
	while _t < T_END:
		_t += await _frame()
		holder.position.z = -_pos(_t)
		if _t >= T_REST_FROM and _t < T_GO:
			rest_max = maxf(rest_max, _dev)
		elif _t >= T_BRAKE:
			peak = maxf(peak, _dev)
			if _dev > SETTLE_DEG:
				settle = _t - T_BRAKE
	print("T525 RESULT rest_max=%.3f peak=%.3f settle=%.3f updates=%d" % [rest_max, peak, settle, _updates])
	_check(_updates > 0, "skeleton_updated llega")
	_check(rest_max <= REST_MAX_DEG, "reposo %.3f <= %.1f grados" % [rest_max, REST_MAX_DEG])
	_check(peak >= PEAK_MIN_DEG, "frenazo %.3f >= %.1f grados" % [peak, PEAK_MIN_DEG])
	_check(peak < PEAK_MAX_DEG, "el bigote no se desboca (%.3f)" % peak)
	_check(settle <= SETTLE_MAX_S, "asentado %.3f <= %.1f s" % [settle, SETTLE_MAX_S])

	# Reentrada: 3 ciclos de sacudida, teletransporte + reset en el mismo frame; < 1 grado en los 3 siguientes.
	for cycle: int in 3:
		for i: int in 40:
			await _frame()
			holder.position.x = 0.3 * sin(i * 0.7)
			sm.head.set_target_deg(6.0)
		holder.position = Vector3(10.0 * (cycle + 1), 0.0, holder.position.z)
		sm.reset()
		for f: int in 3:
			await _frame()
			_check(_dev < 1.0, "ciclo %d frame %d bigote %.3f grados" % [cycle, f, _dev])
			_check(absf(sm.head.pitch_deg) < 0.5, "ciclo %d frame %d cabeza %.3f" % [cycle, f, sm.head.pitch_deg])
	_check(not _nan, "sin NaN")
	print("T525 RESULT fails=", _fail)
	get_tree().quit(1 if _fail > 0 else 0)


## Espera un frame de proceso y devuelve su delta.
func _frame() -> float:
	await get_tree().process_frame
	return get_process_delta_time()
