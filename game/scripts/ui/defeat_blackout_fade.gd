class_name DefeatBlackoutFade
extends RefCounted
## T-343 (D-036 a, spec T-003 O.4.2): opacidad del negro de la derrota con fundidos opcionales.
## Entrada (black_fade_in_s) y vuelta de la imagen (image_fade_in_s, image_fade_curve). 0 = corte seco.
## La opacidad del negro en la vuelta es (1 - x)^2 con "ease_out_quad" y 1 - x en cualquier otro valor.

const CURVE_EASE_OUT_QUAD: String = "ease_out_quad"

var in_s: float = 0.0
var out_s: float = 0.0
var curve: String = "linear"

var _mode: int = 0  # 0 reposo, 1 entrando, 2 saliendo
var _t: float = 0.0
var _alpha: float = 0.0


static func from_config(cfg: Dictionary) -> DefeatBlackoutFade:
	var f := DefeatBlackoutFade.new()
	f.in_s = maxf(float(cfg.get("black_fade_in_s", 0.0)), 0.0)
	f.out_s = maxf(float(cfg.get("image_fade_in_s", 0.0)), 0.0)
	f.curve = str(cfg.get("image_fade_curve", "linear"))
	return f


## Opacidad del negro al volver la imagen, con x en 0..1 (fuera de rango se recorta).
static func out_alpha(x: float, curve_name: String) -> float:
	var c: float = clampf(x, 0.0, 1.0)
	if curve_name == CURVE_EASE_OUT_QUAD:
		return (1.0 - c) * (1.0 - c)
	return 1.0 - c


## true si el negro se ve (opacidad > 0).
func is_visible() -> bool:
	return _alpha > 0.0


func alpha() -> float:
	return _alpha


func is_fading() -> bool:
	return _mode != 0


## Empieza el negro: seco (opacidad 1 ya) o con fundido de entrada.
func start_black() -> void:
	_t = 0.0
	if in_s > 0.0:
		_mode = 1
		_alpha = 0.0
	else:
		_mode = 0
		_alpha = 1.0


## Empieza la vuelta de la imagen: seca (opacidad 0 ya) o con fundido.
func start_image() -> void:
	_t = 0.0
	if out_s > 0.0 and _alpha > 0.0:
		_mode = 2
	else:
		_mode = 0
		_alpha = 0.0


## R: el negro pasa a 0 en este frame.
func cancel() -> void:
	_mode = 0
	_t = 0.0
	_alpha = 0.0


func step(dt: float) -> void:
	if _mode == 0:
		return
	_t += dt
	if _mode == 1:
		var xi: float = _t / in_s
		_alpha = clampf(xi, 0.0, 1.0)
		if xi >= 1.0:
			_mode = 0
	else:
		var xo: float = _t / out_s
		_alpha = out_alpha(xo, curve)
		if xo >= 1.0:
			_mode = 0
			_alpha = 0.0
