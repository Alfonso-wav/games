class_name StudioTween
extends RefCounted
## Utilidades de Tween y de escalas «ocultas» (T-014 L2). Sin estado.

## Escala mínima para pops y partículas: una escala 0 deja la base degenerada y Godot avisa.
const MIN_SCALE: float = 0.001
## Transformación de una instancia de MultiMesh «apagada»: escala mínima y fuera de cámara.
const HIDDEN_TRANSFORM: Transform3D = Transform3D(Basis(Vector3(MIN_SCALE, 0.0, 0.0),
		Vector3(0.0, MIN_SCALE, 0.0), Vector3(0.0, 0.0, MIN_SCALE)), Vector3(0.0, -50.0, 0.0))


## Para el tween si sigue vivo. Acepta null y tweens ya acabados.
static func kill(tween: Tween) -> void:
	if tween != null and tween.is_valid():
		tween.kill()


## Apaga la instancia index del MultiMesh (HIDDEN_TRANSFORM).
static func hide_instance(multimesh: MultiMesh, index: int) -> void:
	multimesh.set_instance_transform(index, HIDDEN_TRANSFORM)


## Escala uniforme limitada por abajo a MIN_SCALE.
static func safe_scale(value: float) -> float:
	return maxf(value, MIN_SCALE)
