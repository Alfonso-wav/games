@tool
class_name UserPrefs
extends RefCounted
## @tool: sin él, el editor no inicializa los static var (path quedaba "" en los tests, T-049i.5).
## T-049i: preferencias del jugador que sobreviven entre sesiones (no es guardado de partida:
## house.persist sigue false). ConfigFile en user://prefs.cfg. Hoy solo cine/seen (apertura vista).
## Si aparece un segundo uso fuera de este juego, se extrae a studio_lib (L-089).

const DEFAULT_PATH: String = "user://prefs.cfg"
const SECTION_CINE: String = "cine"
const KEY_SEEN: String = "seen"
const SECTION_PROGRESS: String = "progress"
const KEY_CHIP_SHOWN: String = "chip_received_shown"

const SECTION_ACCESSIBILITY: String = "accessibility"
const KEY_EYE_PULSE: String = "eye_pulse"

## Ruta inyectable para los tests.
static var path: String = DEFAULT_PATH


static func get_bool(section: String, key: String, default_value: bool = false) -> bool:
	var cfg := ConfigFile.new()
	if cfg.load(path) != OK:
		return default_value
	return bool(cfg.get_value(section, key, default_value))


static func set_bool(section: String, key: String, value: bool) -> bool:
	var cfg := ConfigFile.new()
	cfg.load(path)  # Si no existe se crea al guardar.
	cfg.set_value(section, key, value)
	var err: Error = cfg.save(path)
	if err != OK:
		push_warning("UserPrefs: no se pudo guardar %s (error %d)" % [path, err])
		return false
	return true


## T-341 (D-034 a): pulso de los ojos de Orox. Por defecto encendido.
static func eye_pulse_enabled() -> bool:
	return get_bool(SECTION_ACCESSIBILITY, KEY_EYE_PULSE, true)


static func set_eye_pulse_enabled(value: bool) -> bool:
	return set_bool(SECTION_ACCESSIBILITY, KEY_EYE_PULSE, value)


## La apertura de cine ya se vio entera (o se saltó) alguna vez.
static func cine_seen() -> bool:
	return get_bool(SECTION_CINE, KEY_SEEN, false)


static func set_cine_seen(value: bool = true) -> void:
	set_bool(SECTION_CINE, KEY_SEEN, value)
