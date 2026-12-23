class_name HeadLeanModifier
extends SkeletonModifier3D
## T-525 (R4): cabeceo secundario de la cabeza de Tento. Corre despues del AnimationMixer, encima del
## clip, y hereda a los hijos (hocico, bigotes, skin de aletas). El hueso Head tiene roll: el giro se
## aplica en espacio de esqueleto (eje lateral X del modelo), no en los ejes locales del hueso.
## Muelle Spring1D (T-517): sin rebote de dibujo animado, llega y se asienta; reset() es reentrante.

## Hueso a girar.
@export var bone_name: StringName = &"Head"
## Eje lateral del modelo en espacio de esqueleto (cabeceo = giro alrededor de el).
@export var pitch_axis: Vector3 = Vector3.RIGHT
## Tope absoluto del cabeceo, en grados.
@export var max_deg: float = 6.0

## Cabeceo actual en grados (lectura; positivo = morro abajo con pitch_axis RIGHT y modelo mirando -Z).
var pitch_deg: float = 0.0

var _bone: int = -1
var _spring: Spring1D = Spring1D.new(0.0, 12.0, 0.8)


## Objetivo del cabeceo en grados (lo escribe el dueño cada frame).
func set_target_deg(deg: float) -> void:
	_spring.target = clampf(deg, -max_deg, max_deg)


func set_spring(omega: float, zeta: float) -> void:
	_spring.angular_frequency = omega
	_spring.damping_ratio = zeta


## Reentrada: vuelve a 0 sin velocidad, en el mismo frame que el teletransporte o el cambio de clip.
func reset_pitch() -> void:
	_spring.reset(0.0)
	_spring.target = 0.0
	pitch_deg = 0.0


func _process_modification_with_delta(delta: float) -> void:
	var skel: Skeleton3D = get_skeleton()
	if skel == null:
		return
	if _bone < 0 or _bone >= skel.get_bone_count() or skel.get_bone_name(_bone) != String(bone_name):
		_bone = skel.find_bone(String(bone_name))
		if _bone < 0:
			return
	var v: float = _spring.step(delta)
	if is_nan(v) or is_inf(v):
		reset_pitch()
		return
	pitch_deg = clampf(v, -max_deg, max_deg)
	if absf(pitch_deg) < 0.0001:
		return
	var pose: Transform3D = skel.get_bone_global_pose(_bone)
	pose.basis = Basis(pitch_axis.normalized(), deg_to_rad(pitch_deg)) * pose.basis
	skel.set_bone_global_pose(_bone, pose)
