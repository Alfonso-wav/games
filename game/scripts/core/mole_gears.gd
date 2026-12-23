class_name MoleGears
extends RefCounted
## Dos marchas de la cojera (T-037.A6g, decisión del Productor sobre T-037.A6f opción c). Sin nodos
## ni Input: Mole le pasa lo leído y aplica el resultado. Velocidades en m/s.
##
## Por qué: con los clips v3c (autor 0,65 lento y 1,33 rápido) la ventana de TimeScale 0,9-1,15 deja
## un hueco de 0,75 a 1,2 m/s donde cualquier velocidad patina. Tento cojea despacio (slow_speed) o
## «se apura» (fast_speed): la velocidad objetivo nunca cae en el hueco; solo lo cruza al cambiar de
## marcha, en gear_blend_s, y la mezcla del BlendSpace1D la sigue en ese tiempo.
##
## Solo existe si character.gait_mode == "two_gears" (ACTIVO en `character` y en `character_v31` de board.json): sin esa
## clave from_config devuelve null y Mole sigue con la velocidad analógica de v2.

const MODE_TWO_GEARS: String = "two_gears"
const MIN_SPAN: float = 0.0001

var slow_speed: float = 0.65
var fast_speed: float = 1.25
## Segundos para cruzar de una marcha a la otra (el hueco).
var blend_s: float = 0.25
## Histéresis del stick (magnitud 0-1): entra en la rápida a partir de enter y sale por debajo de exit.
var stick_fast_enter: float = 0.9
var stick_fast_exit: float = 0.75
## Acción de teclado para apurarse y tecla que se le asigna si el InputMap no la trae.
var fast_action: StringName = &"move_fast"
var fast_key: String = "Shift"


## null si la sección no pide dos marchas (comportamiento v2 intacto).
static func from_config(config: GameConfig, section: String = "character") -> MoleGears:
	# Clave opcional: get_section, no get_value (que avisa si falta).
	if String(config.get_section(section).get("gait_mode", "")) != MODE_TWO_GEARS:
		return null
	var gears := MoleGears.new()
	gears.slow_speed = config.get_float(section, "slow_speed_mps", gears.slow_speed)
	gears.fast_speed = config.get_float(section, "fast_speed_mps", gears.fast_speed)
	gears.blend_s = config.get_float(section, "gear_blend_s", gears.blend_s)
	gears.stick_fast_enter = config.get_float(section, "gear_stick_fast_enter", gears.stick_fast_enter)
	gears.stick_fast_exit = config.get_float(section, "gear_stick_fast_exit", gears.stick_fast_exit)
	# T-078: claves opcionales (L-110): get_value avisaría con push_error si faltan.
	var values: Dictionary = config.get_section(section)
	gears.fast_action = StringName(String(values.get("fast_gear_action", String(gears.fast_action))))
	gears.fast_key = String(values.get("fast_gear_key", gears.fast_key))
	if gears.fast_speed <= gears.slow_speed:
		push_error("MoleGears: fast_speed_mps (%.2f) debe ser mayor que slow_speed_mps (%.2f); se usan los valores por defecto" % [gears.fast_speed, gears.slow_speed])
		gears.slow_speed = MoleGears.new().slow_speed
		gears.fast_speed = MoleGears.new().fast_speed
	if gears.stick_fast_exit > gears.stick_fast_enter:
		push_error("MoleGears: gear_stick_fast_exit debe ser <= gear_stick_fast_enter (histéresis); se usan los valores por defecto")
		gears.stick_fast_enter = MoleGears.new().stick_fast_enter
		gears.stick_fast_exit = MoleGears.new().stick_fast_exit
	return gears


## ¿Marcha rápida? Teclado: solo con la tecla de apurarse. Stick: cuantizado con histéresis
## (sube en >= enter, baja en < exit). La tecla también vale con mando.
func select_fast(was_fast: bool, magnitude: float, fast_held: bool, from_stick: bool) -> bool:
	if fast_held:
		return true
	if not from_stick:
		return false
	if was_fast:
		return magnitude >= stick_fast_exit
	return magnitude >= stick_fast_enter


## Velocidad objetivo de la marcha: solo dos valores, nunca uno del hueco.
func target_speed(fast: bool) -> float:
	return fast_speed if fast else slow_speed


## Ritmo (m/s²) que cruza de una marcha a otra en blend_s.
func shift_rate() -> float:
	return (fast_speed - slow_speed) / maxf(blend_s, MIN_SPAN)


## ¿Está la velocidad en marcha (>= la lenta)? Por debajo manda la aceleración normal de Mole.
func in_gear_zone(speed: float) -> bool:
	return speed >= slow_speed - MIN_SPAN


## Velocidad tras un paso de delta entre marchas: va hacia la objetivo a shift_rate, sin pararse
## en el hueco (la objetivo es siempre slow o fast).
func shift_speed(current: float, target: float, delta: float) -> float:
	return move_toward(current, target, shift_rate() * delta)


## Asegura la acción de apurarse en el InputMap (sin tocar project.godot): si no existe, la crea con
## fast_key. Devuelve false si la tecla no se reconoce.
func ensure_input_action() -> bool:
	if InputMap.has_action(fast_action):
		return true
	var keycode: Key = OS.find_keycode_from_string(fast_key)
	if keycode == KEY_NONE:
		push_warning("MoleGears: tecla desconocida «%s» para %s" % [fast_key, fast_action])
		return false
	InputMap.add_action(fast_action)
	var event := InputEventKey.new()
	event.physical_keycode = keycode
	InputMap.action_add_event(fast_action, event)
	return true
