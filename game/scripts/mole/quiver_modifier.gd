class_name QuiverModifier
extends SkeletonModifier3D
## T-392.1 (spec T-003 §T.8): oculta banderas del carcaj del rig (huesos flag_N, malla Tento_flags con skin)
## escalando su hueso a cero despues de la animacion. Sin huesos ocultos no toca nada.
## T-418: huesos de reposo (siempre ocultos: el rig tiene 4, el carcaj muestra 3) y reaparicion con fundido
## (escala 0 -> 1 en fade_s; el rig no admite alfa por hueso).

const HIDDEN_SCALE: float = 0.0001

var _hidden: Dictionary[int, bool] = {}
var _rest_hidden: Dictionary[int, bool] = {}
var _fading: Dictionary[int, float] = {}  # hueso -> progreso 0..1
var fade_s: float = 0.2


## Oculta (on = false) o devuelve (on = true) la bandera del hueso bone_name. Devuelve false si no existe.
func set_flag_visible(bone_name: String, on: bool, fade: bool = false) -> bool:
	var skel: Skeleton3D = get_skeleton()
	if skel == null:
		return false
	var idx: int = skel.find_bone(bone_name)
	if idx < 0:
		return false
	if on:
		if _hidden.has(idx) and fade and fade_s > 0.0:
			_fading[idx] = 0.0
		_hidden.erase(idx)
		if not fade:
			_fading.erase(idx)
	else:
		_hidden[idx] = true
		_fading.erase(idx)
	return true


## Hueso oculto de forma permanente (reposo). Devuelve false si no existe.
func set_rest_hidden(bone_name: String) -> bool:
	var skel: Skeleton3D = get_skeleton()
	if skel == null:
		return false
	var idx: int = skel.find_bone(bone_name)
	if idx < 0:
		return false
	_rest_hidden[idx] = true
	return true


func show_all() -> void:
	_hidden.clear()
	_fading.clear()


## Banderas sacadas (ocultas por el lanzamiento, sin contar las de reposo).
func hidden_count() -> int:
	return _hidden.size()


## Banderas que el carcaj muestra ahora (huesos flag_N del rig menos reposo y menos las sacadas).
func visible_count(bone_prefix: String = "flag_") -> int:
	var skel: Skeleton3D = get_skeleton()
	if skel == null:
		return 0
	var n: int = 0
	for i: int in skel.get_bone_count():
		if skel.get_bone_name(i).begins_with(bone_prefix) and not _hidden.has(i) and not _rest_hidden.has(i):
			n += 1
	return n


func _process_modification_with_delta(delta: float) -> void:
	var skel: Skeleton3D = get_skeleton()
	if skel == null:
		return
	for idx: int in _rest_hidden:
		skel.set_bone_pose_scale(idx, Vector3.ONE * HIDDEN_SCALE)
	for idx: int in _hidden:
		skel.set_bone_pose_scale(idx, Vector3.ONE * HIDDEN_SCALE)
	for idx: int in _fading.keys():
		var p: float = minf(1.0, _fading[idx] + delta / maxf(fade_s, 0.001))
		if p >= 1.0:
			_fading.erase(idx)
		else:
			_fading[idx] = p
			var base: Vector3 = skel.get_bone_pose_scale(idx)
			skel.set_bone_pose_scale(idx, base * maxf(p, HIDDEN_SCALE))
