extends SceneTree
## T-540.2: deriva en reposo y respuesta al frenazo de los bigotes de Tento sobre el RIG REAL
## (tento_v31.glb + clip idle + MoleSecondaryMotion), sin mole.gd ni autoloads.
## Uso (desde una copia del proyecto, p. ej. la de run_tests_headless.ps1):
##   godot --headless --path <game> --fixed-fps F --script <ruta abs>/tools/godot/spring_fps_test.gd -- PHYSICS|IDLE
## Imprime "SPRING RESULT mode=.. fps=.. rest_max=.. peak=.. settle=.. samples=..".
## Medida (L-380): desviacion del bigote respecto a la pose del CLIP, tomada en skeleton_updated.
##   La pose del clip la apunta un modificador sonda colocado antes de los de Tento; la final se lee
##   en skeleton_updated como pose local = global(padre)^-1 * global(hueso). Asi el clip no cuenta.
## Perfil: 0-1 s calentamiento, 1-2 s reposo (rest_max), 2 s arranca a 20 m/s2 hasta 1,25 m/s,
##   frenazo a 30 m/s2 en t=2,8 s; peak y settle (ultimo t > 1 grado) se miden desde el frenazo.

const RIG := "res://assets/models/characters/tento_v31.glb"
const BOARD := "res://data/minesweeper3d/board.json"
const BONES: Array[StringName] = [&"whisker_L", &"whisker_R"]
const T_REST_FROM := 1.0
const T_GO := 2.0
const T_BRAKE := 2.8
const T_END := 4.3
const V_MAX := 1.25
const ACC := 20.0
const DEC := 30.0
const SETTLE_DEG := 1.0


## Sonda: corre antes que los modificadores de Tento y guarda la rotacion local del clip.
class AnimProbe extends SkeletonModifier3D:
	var bones: PackedInt32Array = []
	var anim: Array[Quaternion] = []

	func _process_modification_with_delta(_delta: float) -> void:
		var sk: Skeleton3D = get_skeleton()
		anim.resize(bones.size())
		for i: int in bones.size():
			anim[i] = sk.get_bone_pose_rotation(bones[i])


var sk: Skeleton3D
var holder: Node3D
var probe: AnimProbe
var sm: MoleSecondaryMotion
var mode: String = "PHYSICS"
var t: float = 0.0
var frames: int = 0
var rest_max: float = 0.0
var peak: float = 0.0
var settle: float = 0.0
var samples: int = 0
var bad: bool = false


func _initialize() -> void:
	Engine.physics_ticks_per_second = 60
	Engine.physics_jitter_fix = 0.0
	var args: PackedStringArray = OS.get_cmdline_user_args()
	if args.size() > 0:
		mode = args[0]
	holder = Node3D.new()
	root.add_child(holder)
	var rig: Node = (load(RIG) as PackedScene).instantiate()
	holder.add_child(rig)
	sk = _find(rig)
	var ap: AnimationPlayer = _find_player(rig)
	if ap != null:
		for n: StringName in ap.get_animation_list():
			if String(n).begins_with("idle"):
				ap.get_animation(n).loop_mode = Animation.LOOP_LINEAR
				ap.play(n)
				break
	probe = AnimProbe.new()
	for b: StringName in BONES:
		probe.bones.append(sk.find_bone(String(b)))
	sk.add_child(probe)
	var cfg: Dictionary = (JSON.parse_string(FileAccess.get_file_as_string(BOARD)) as Dictionary).get("mole", {})
	sm = MoleSecondaryMotion.new()
	if not sm.setup(sk, cfg):
		print("SPRING FAIL setup")
		quit(3)
		return
	sk.modifier_callback_mode_process = (Skeleton3D.MODIFIER_CALLBACK_MODE_PROCESS_PHYSICS
		if mode == "PHYSICS" else Skeleton3D.MODIFIER_CALLBACK_MODE_PROCESS_IDLE)
	sk.skeleton_updated.connect(_on_updated)


func _find(n: Node) -> Skeleton3D:
	if n is Skeleton3D:
		return n as Skeleton3D
	for c: Node in n.get_children():
		var s: Skeleton3D = _find(c)
		if s != null:
			return s
	return null


func _find_player(n: Node) -> AnimationPlayer:
	if n is AnimationPlayer:
		return n as AnimationPlayer
	for c: Node in n.get_children():
		var p: AnimationPlayer = _find_player(c)
		if p != null:
			return p
	return null


## Posicion en -Z (avance) en funcion del tiempo: analitica, igual a cualquier fps.
func _pos(time: float) -> float:
	if time <= T_GO:
		return 0.0
	var ta: float = V_MAX / ACC
	var td: float = V_MAX / DEC
	var s: float = 0.0
	var u: float = time - T_GO
	s += 0.5 * ACC * pow(minf(u, ta), 2.0)
	if time > T_GO + ta:
		s += V_MAX * (minf(time, T_BRAKE) - T_GO - ta)
	if time > T_BRAKE:
		var w: float = minf(time - T_BRAKE, td)
		s += V_MAX * w - 0.5 * DEC * w * w
	return s


func _physics_process(d: float) -> bool:
	if mode == "PHYSICS":
		holder.position.z = -_pos(t + d)
	return false


func _process(d: float) -> bool:
	t += d
	frames += 1
	if mode != "PHYSICS":
		holder.position.z = -_pos(t)
	if t >= T_END:
		print("SPRING RESULT mode=%s fps=%d rest_max=%.3f peak=%.3f settle=%.3f samples=%d nan=%s" % [
			mode, roundi(1.0 / d), rest_max, peak, settle, samples, str(bad)])
		quit(1 if bad else 0)
		return true
	return false


func _on_updated() -> void:
	if probe.anim.size() != BONES.size():
		return
	var dev: float = 0.0
	for i: int in BONES.size():
		var b: int = probe.bones[i]
		var g: Transform3D = sk.get_bone_global_pose(b)
		if not (g.basis.x.is_finite() and g.basis.y.is_finite()):
			bad = true
			return
		var loc: Basis = sk.get_bone_global_pose(sk.get_bone_parent(b)).basis.inverse() * g.basis
		dev = maxf(dev, rad_to_deg(probe.anim[i].angle_to(loc.get_rotation_quaternion())))
	samples += 1
	if t >= T_REST_FROM and t < T_GO:
		rest_max = maxf(rest_max, dev)
	elif t >= T_BRAKE:
		peak = maxf(peak, dev)
		if dev > SETTLE_DEG:
			settle = t - T_BRAKE
