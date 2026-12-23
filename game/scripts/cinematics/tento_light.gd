extends Node3D
## Luz de contorno de Tento (T-628.5b). Dos luces pequeñas que siguen al actor respecto a la cámara:
## un contraluz frío (perfil del pelo y los hombros) y un relleno cálido y tenue por el lado de la cámara
## para que se lean cara y cuerpo sin aplanar el contraste. No cuelgan de ningún `Source_*`: el apagón del
## dormitorio no las toca, así Tento no pierde el contorno. Función pura de (Tento, cámara): mismo t, misma imagen.

const RIM_COLOR := Color(0.6, 0.72, 0.95)
const FILL_COLOR := Color(1.0, 0.82, 0.62)
const RIM_ENERGY := 0.2   # toque mínimo: la v1 es la referencia aprobada
const FILL_ENERGY := 0.1

var _rim: OmniLight3D
var _fill: OmniLight3D


func _ready() -> void:
	_rim = _make(RIM_COLOR, RIM_ENERGY, 5.0, 0.08)
	_fill = _make(FILL_COLOR, FILL_ENERGY, 4.0, 0.15)


func _make(color: Color, energy: float, light_range: float, size: float) -> OmniLight3D:
	var light := OmniLight3D.new()
	light.light_color = color
	light.light_energy = energy
	light.omni_range = light_range
	light.light_size = size
	light.shadow_enabled = true
	light.shadow_bias = 0.04
	add_child(light)
	return light


## fill_k: 0..1 del relleno cálido (sigue a la bombilla del dormitorio; 0 tras el apagón).
## rim_k: contorno frío; tras el apagón queda solo un hilo creíble como luna (excepción registrada en T-628.5b).
func update(tento: Node3D, camera: Camera3D, fill_k: float = 1.0, rim_k: float = 1.0) -> void:
	_fill.light_energy = FILL_ENERGY * fill_k
	_fill.visible = fill_k > 0.001
	_rim.light_energy = RIM_ENERGY * rim_k
	visible = tento.visible
	if not tento.visible:
		return
	var away := tento.global_position - camera.global_position
	away.y = 0.0
	if away.length() < 0.01:
		return
	away = away.normalized()
	var side := Vector3.UP.cross(away)
	var base := tento.global_position
	_rim.global_position = base + away * 1.0 + side * 0.5 + Vector3.UP * 1.9
	_fill.global_position = base - away * 1.6 - side * 0.4 + Vector3.UP * 1.3
