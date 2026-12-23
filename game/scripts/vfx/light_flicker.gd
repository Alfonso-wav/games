extends Light3D
## Parpadeo de barrido de un monitor CRT (T-037.4, GDD v2 §3.3 L3): la energía oscila alrededor de la
## base con un zumbido rápido y caídas al azar. Valores exportados para look-dev.

@export var base_energy: float = 0.6
@export var hum_amount: float = 0.08
@export var hum_hz: float = 9.0
@export var dropout_chance_per_s: float = 0.4
@export var dropout_energy_ratio: float = 0.35

var _t: float = 0.0
var _dropout_left_s: float = 0.0


func _process(delta: float) -> void:
	_t += delta
	if _dropout_left_s > 0.0:
		_dropout_left_s -= delta
	elif randf() < dropout_chance_per_s * delta:
		_dropout_left_s = randf_range(0.03, 0.09)
	var ratio: float = dropout_energy_ratio if _dropout_left_s > 0.0 else 1.0
	light_energy = base_energy * ratio * (1.0 + hum_amount * sin(TAU * hum_hz * _t))
