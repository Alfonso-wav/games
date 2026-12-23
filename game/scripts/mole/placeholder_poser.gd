class_name MolePlaceholderPoser
extends MoleAnimator
## PLACEHOLDER (T-013): implementación de MoleAnimator con tweens sobre el modelo sin rig del topo
## (mole_v2_block.glb, T-023) mientras no existe mole.glb con sus animaciones (spec T-003 §14). Se
## sustituye en T-021.E8 por MoleAnimatorTree en el mismo nodo (Visual/Animator). Los valores son
## ajustes visuales del placeholder, no de diseño. No emite marcadores: Mole usa el respaldo de pasos
## por distancia. Acepta los nombres de clip de la spec §14; victory_loop y defeat_loop mantienen la
## pose final de victory/defeat (aquí no hay bucle propio). walk, run e idle vuelven a la pose de reposo.

# target (MoleAnimator): nodo que se mueve. Vacío = este mismo nodo. En mole.tscn es Visual/Pivot.
@export var probe_length_s: float = 0.3
@export var flag_length_s: float = 0.4
@export var defeat_length_s: float = 0.8
@export var victory_length_s: float = 1.2
@export var probe_tilt_deg: float = 25.0
@export var flag_dip_m: float = 0.15
@export var defeat_tilt_deg: float = 75.0
@export var victory_hop_m: float = 0.4

var _rest_transform: Transform3D = Transform3D.IDENTITY
var _tween: Tween


func _ready() -> void:
	if target == null:
		target = self
	_rest_transform = target.transform


## Duración de la animación con ese nombre (0 si es de bucle).
func get_length(anim: StringName) -> float:
	match anim:
		ANIM_PROBE:
			return probe_length_s
		ANIM_FLAG:
			return flag_length_s
		ANIM_DEFEAT:
			return defeat_length_s
		ANIM_VICTORY:
			return victory_length_s
	return 0.0


func play(anim: StringName) -> void:
	if anim == ANIM_VICTORY_LOOP or anim == ANIM_DEFEAT_LOOP:
		return
	StudioTween.kill(_tween)
	# En el paso de física, como el movimiento del topo: con la interpolación física activa (T-014 F6)
	# el pivote se interpola entre pasos y no tiembla a más de 60 Hz.
	_tween = create_tween().set_process_mode(Tween.TWEEN_PROCESS_PHYSICS)
	var rest_y: float = _rest_transform.origin.y
	match anim:
		ANIM_PROBE:
			_tween.tween_property(target, "rotation:x", deg_to_rad(-probe_tilt_deg), probe_length_s / 3.0)
			_tween.tween_property(target, "rotation:x", 0.0, probe_length_s * 2.0 / 3.0)
		ANIM_FLAG:
			_tween.tween_property(target, "position:y", rest_y - flag_dip_m, flag_length_s * 0.3)
			_tween.tween_property(target, "position:y", rest_y, flag_length_s * 0.7)
		ANIM_DEFEAT:
			_tween.set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BOUNCE)
			_tween.tween_property(target, "rotation:x", deg_to_rad(defeat_tilt_deg), defeat_length_s)
		ANIM_VICTORY:
			var hop_s: float = victory_length_s / 8.0
			for i: int in 2:
				_tween.tween_property(target, "position:y", rest_y + victory_hop_m, hop_s) \
						.set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
				_tween.tween_property(target, "position:y", rest_y, hop_s) \
						.set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
			_tween.tween_property(target, "rotation:y", target.rotation.y + TAU, victory_length_s / 2.0)
			_tween.tween_callback(_return_to_rest)
		_:
			_tween.tween_property(target, "transform", _rest_transform, 0.1)


## T-274: deja el pivote como está y para el tween en curso.
func freeze_pose() -> void:
	StudioTween.kill(_tween)


## Pose de reposo al instante (board_reset, sin animación).
func snap_to_rest() -> void:
	StudioTween.kill(_tween)
	_return_to_rest()


func _return_to_rest() -> void:
	if target != null:
		target.transform = _rest_transform
