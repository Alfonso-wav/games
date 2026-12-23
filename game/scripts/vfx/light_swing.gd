extends Node3D
## Balanceo de una luz colgada (T-037.4, GDD v2 §3.3 L1): oscila sobre X y Z con amplitud y periodo
## exportados. El nodo debe tener el punto de anclaje (el techo) en su origen; la bombilla cuelga debajo.

@export var amplitude_deg: float = 0.5
@export var period_s: float = 4.0
## Desfase del eje Z respecto al X (elipse en vez de péndulo plano).
@export var z_phase_rad: float = 1.3

var _t: float = 0.0


func _process(delta: float) -> void:
	_t += delta
	var w: float = TAU / maxf(period_s, 0.01)
	rotation.x = deg_to_rad(amplitude_deg) * sin(w * _t)
	rotation.z = deg_to_rad(amplitude_deg) * 0.6 * sin(w * _t + z_phase_rad)
