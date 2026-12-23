class_name MoleSecondaryMotion
extends RefCounted
## T-525: movimiento secundario de Tento. R3 bigotes (opcion W0, rig intacto): 2 cadenas
## SpringBoneSimulator3D de 1 joint sobre whisker_L/whisker_R, con extend_end_bone para que haya
## punta que simular. R4 cabeceo: HeadLeanModifier sobre Head. Orden bajo el Skeleton3D: simulador
## primero, cabeza despues (la cabeza mueve el snout y los bigotes cuelgan de el).
## Valores desde la seccion "mole" de board.json (claves whisker_* y head_lean_*); sin clave, el valor por defecto.

const WHISKER_BONES: Array[StringName] = [&"whisker_L", &"whisker_R"]

var simulator: SpringBoneSimulator3D
var head: HeadLeanModifier
var _skel: Skeleton3D
var _reset_tick: int = 0  # tick de fisica del ultimo reset (T-540.2)


## Crea los nodos bajo skel (idempotente: si ya existen no duplica). Devuelve false si el rig no trae los huesos.
func setup(skel: Skeleton3D, cfg: Dictionary) -> bool:
	if skel == null:
		return false
	_skel = skel
	var ok: bool = skel.find_bone("Head") >= 0
	for b: StringName in WHISKER_BONES:
		ok = ok and skel.find_bone(String(b)) >= 0
	if not ok:
		return false
	# T-540.2: modo IDLE. El AnimationTree avanza en _process y ensucia el esqueleto: con PHYSICS los
	# modificadores corrian 2-3 veces por tick (mp=378 en 121 frames) y el frenazo daba 9-15 grados y
	# asentado de 0,1 a 1,3 s segun el fps. En IDLE, rig real: 13,8-14,2 grados y 0,12-0,13 s a 30/60/144
	# fps, reposo <= 0,74 grados (tools/godot/spring_fps_test.gd). HeadLean y Quiver ya escalan por delta.
	skel.modifier_callback_mode_process = Skeleton3D.MODIFIER_CALLBACK_MODE_PROCESS_IDLE
	if simulator == null:
		simulator = SpringBoneSimulator3D.new()
		simulator.name = "WhiskerSpring"
		skel.add_child(simulator)
	if head == null:
		head = HeadLeanModifier.new()
		head.name = "HeadLean"
		skel.add_child(head)  # despues del simulador
	apply_tuning(cfg)
	return true


func apply_tuning(cfg: Dictionary) -> void:
	if simulator != null:
		simulator.active = bool(cfg.get("whisker_enabled", true))
		simulator.mutable_bone_axes = true  # el clip anima los bigotes (lying 25-27 grados)
		if simulator.setting_count != WHISKER_BONES.size():  # T-584: re-aplicar en marcha no reinicia cadenas
			simulator.set_setting_count(WHISKER_BONES.size())
		for i: int in WHISKER_BONES.size():
			simulator.set_root_bone_name(i, WHISKER_BONES[i])
			simulator.set_end_bone_name(i, WHISKER_BONES[i])
			simulator.set_extend_end_bone(i, true)
			simulator.set_end_bone_direction(i, SkeletonModifier3D.BONE_DIRECTION_PLUS_Y)
			simulator.set_end_bone_length(i, float(cfg.get("whisker_end_length_m", 0.18)))
			simulator.set_stiffness(i, float(cfg.get("whisker_stiffness", 3.0)))
			simulator.set_drag(i, float(cfg.get("whisker_drag", 0.6)))
			simulator.set_gravity(i, float(cfg.get("whisker_gravity", 0.0)))
			simulator.set_radius(i, float(cfg.get("whisker_radius_m", 0.006)))
	if head != null:
		head.active = bool(cfg.get("head_lean_enabled", true))
		head.max_deg = float(cfg.get("head_lean_max_deg", 6.0))
		head.set_spring(float(cfg.get("head_lean_spring_omega", 12.0)), float(cfg.get("head_lean_spring_zeta", 0.8)))
		var axis := Vector3(float(cfg.get("head_lean_axis_x", 1.0)), 0.0, 0.0)
		if axis.length() < 0.001:
			push_warning("MoleSecondaryMotion: head_lean_axis_x = 0, se usa Vector3.RIGHT")
			axis = Vector3.RIGHT
		head.pitch_axis = axis


## Cabeceo objetivo a partir del lean de cuerpo (grados): la cabeza contrarresta una parte para mantener la mirada.
func follow_body_lean(body_lean_deg: float, cfg: Dictionary) -> void:
	if head != null:
		head.set_target_deg(-body_lean_deg * float(cfg.get("head_lean_counter_ratio", 0.5)))


## Cambio de clip, reinicio, derrota, victoria, teletransporte: simulador y cabeza vuelven a reposo.
func reset() -> void:
	if simulator != null:
		simulator.reset()
		# T-540.2: el simulador ve el teletransporte tarde, en el primer frame tras el siguiente tick de
		# fisica (medido: 0 grados en el frame del reset y 162 despues, con 0,5 s de vuelta; a 144 fps,
		# dos frames). Se repite el reset al empezar cada frame hasta que haya pasado un tick de fisica.
		_reset_tick = Engine.get_physics_frames()
		_hook_reset_again()
	if head != null:
		head.reset_pitch()


func _hook_reset_again() -> void:
	if simulator == null:
		return
	if not simulator.is_inside_tree():
		# T-584: sin arbol aun, el reset diferido espera a entrar (no se pierde en silencio).
		if not simulator.tree_entered.is_connected(_hook_reset_again):
			simulator.tree_entered.connect(_hook_reset_again, CONNECT_ONE_SHOT)
		return
	var tree: SceneTree = simulator.get_tree()
	if not tree.process_frame.is_connected(_reset_again):
		tree.process_frame.connect(_reset_again, CONNECT_ONE_SHOT)


func _reset_again() -> void:
	if simulator == null or not is_instance_valid(simulator):
		return
	simulator.reset()
	if Engine.get_physics_frames() <= _reset_tick:
		_hook_reset_again()
