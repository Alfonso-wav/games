class_name OroxDefeatSequence
extends Node
## T-274 (orden del CEO, spec T-003 §O.4): la derrota nueva de Orox. Orox NO cae.
##
## Línea de tiempo guiada por datos (data/minesweeper3d/orox.json > defeat_eyes), t = 0 en el frame de la derrota:
##   0 .. crackle_s     Orox congelado de pie; los ojos crepitan (apagones en crackle_off_windows_u, pico
##                      crackle_peak_power). El audio de crepitar suena una sola vez, en t = 0.
##   flash_at_s         fogonazo de board.json > defeat.flash_s, ojos apagados.
##   black_at_s         negro de board.json > defeat.black_cut_s.
##   image_return_s     vuelve la imagen (si after_black = "image"; con "black_until_r" el negro dura hasta R).
##                      El fundido de vuelta (image_fade_in_s, image_fade_curve) lo dibuja el Hud sobre DefeatBlackout;
##                      los ojos y su zumbido siguen apagados (eyes_after, eyes_hum_after_db) hasta R.
## mines_reveal_at_s (Board) y message_at_s (Hud) leen el mismo fichero con las funciones estáticas de aquí.
## R en cualquier fase: board_reset llama a cancel() y deja todo en reposo. Mismo reloj, mismas fases: repetible.

signal crackle_started
signal flash_changed(active: bool)
## T-383 (T.4): a los 0,5 s, dentro del negro, Tento pasa de defeat a defeat_loop.
signal defeat_loop_due

const DATA_PATH: String = "res://data/minesweeper3d/orox.json"
const AFTER_BLACK_IMAGE: String = "image"
const AFTER_BLACK_UNTIL_R: String = "black_until_r"
## T-383: claves de tiempo de defeat_eyes que lee Tento (el resto es de Orox: crepitar, ojos, zumbido).
const TIME_KEYS: Array[String] = ["flash_at_s", "black_at_s", "black_fade_in_s", "mines_reveal_at_s", "image_return_s",
		"image_fade_in_s", "image_fade_curve", "message_at_s", "message_fade_in_s", "after_black", "defeat_loop_at_s"]
const DEFEAT_LOOP_AT_S: float = 0.5

## Controlador de ojos (recibe la potencia y la orden de crepitar). Vacío: solo corre la línea de tiempo.
var eyes: OroxEyeController
var flash_s: float = 0.1
var black_s: float = 0.4

var _cfg: Dictionary = {}
var _t: float = 0.0
var _running: bool = false
var _flash_on: bool = false
var _flash_done: bool = false
var _black_on_done: bool = false
var _image_done: bool = false
var _loop_done: bool = false
var _power: float = 1.0


## defeat_eyes del fichero; {} si falta o Orox cae (falls = true): entonces rige la ruta antigua.
static func load_config() -> Dictionary:
	if not FileAccess.file_exists(DATA_PATH):
		return {}
	var d: Variant = JsonFile.load_dictionary(DATA_PATH, "OroxDefeatSequence")
	if d is Dictionary:
		var de: Variant = (d as Dictionary).get("defeat_eyes", {})
		if de is Dictionary:
			return de
	return {}


## T-375: defeat_eyes solo para quien lo aplica: con Tento (orox_on = false) devuelve {} y queda la derrota de siempre.
static func load_active_config(orox_on: bool) -> Dictionary:
	return load_config() if orox_on else {}


## T-383: configuración de tiempos de la derrota. Orox: defeat_eyes completo si está activo. Tento: solo las claves
## de tiempo (sin crepitar, ojos ni zumbido), para que no se cuele ningún orox/* ni uniform de ojos (T-371 punto 6).
static func load_timing_config(orox_on: bool) -> Dictionary:
	var cfg: Dictionary = load_config()
	if orox_on:
		return cfg if is_active_config(cfg) else {}
	var out: Dictionary = {}
	for k: String in TIME_KEYS:
		if cfg.has(k):
			out[k] = cfg[k]
	return out


## true si la derrota nueva está activa (datos presentes y Orox no cae).
static func is_active_config(cfg: Dictionary) -> bool:
	return not cfg.is_empty() and not bool(cfg.get("falls", true))


## "image" (por defecto, D-036 a: vuelve la imagen) o "black_until_r" (reserva).
static func after_black_of(cfg: Dictionary) -> String:
	var v: String = str(cfg.get("after_black", AFTER_BLACK_IMAGE))
	return v if v == AFTER_BLACK_UNTIL_R else AFTER_BLACK_IMAGE


## Multiplicador de los ojos en t: 0 en un apagón del crepitar y después del fogonazo; si no, el pico.
static func power_at(cfg: Dictionary, t: float) -> float:
	var crackle_s: float = float(cfg.get("crackle_s", 0.35))
	if t >= float(cfg.get("flash_at_s", crackle_s)):
		return 0.0
	var u: float = t / maxf(crackle_s, 1e-6)
	for w: Variant in cfg.get("crackle_off_windows_u", []):
		var win: Array = w
		if win.size() >= 2 and u >= float(win[0]) and u < float(win[1]):
			return 0.0
	return float(cfg.get("crackle_peak_power", 1.0))


func configure(cfg: Dictionary, flash_duration_s: float, black_duration_s: float) -> void:
	_cfg = cfg
	flash_s = flash_duration_s
	black_s = black_duration_s


func is_running() -> bool:
	return _running


func elapsed_s() -> float:
	return _t


func current_power() -> float:
	return _power


func is_flash_active() -> bool:
	return _flash_on


## Arranca la secuencia en este frame (t = 0). Una derrota = una llamada.
func begin() -> void:
	_t = 0.0
	_running = true
	_flash_on = false
	_flash_done = false
	_black_on_done = false
	_image_done = false
	_loop_done = false
	_power = power_at(_cfg, 0.0)
	if eyes != null:
		eyes.begin_defeat_override(_power)
	crackle_started.emit()
	step(0.0)


## R (board_reset): corta cualquier fase y limpia fogonazo y ojos.
func cancel() -> void:
	_running = false
	_t = 0.0
	_power = 1.0
	_set_flash(false)
	if eyes != null:
		eyes.end_defeat_override()


func _process(delta: float) -> void:
	if _running:
		step(delta)


## Avanza dt segundos. _process la llama; los tests, a mano.
func step(dt: float) -> void:
	if not _running:
		return
	_t += dt
	_power = power_at(_cfg, _t)
	if eyes != null:
		eyes.set_defeat_power(_power)
	var flash_at: float = float(_cfg.get("flash_at_s", 0.35))
	var black_at: float = float(_cfg.get("black_at_s", flash_at + flash_s))
	var image_at: float = float(_cfg.get("image_return_s", black_at + black_s))
	if not _flash_done and _t >= flash_at:
		_flash_done = true
		_set_flash(true)
	if _flash_on and _t >= flash_at + flash_s:
		_set_flash(false)
	if not _loop_done and _t >= float(_cfg.get("defeat_loop_at_s", DEFEAT_LOOP_AT_S)):
		_loop_done = true
		defeat_loop_due.emit()
	if not _black_on_done and _t >= black_at:
		_black_on_done = true
		GameState.set_blackout(true)
	if not _image_done and _t >= image_at:
		_image_done = true
		if after_black_of(_cfg) == AFTER_BLACK_IMAGE:
			GameState.set_blackout(false)
	if _image_done and _flash_done and _loop_done and not _flash_on:
		_running = false  # Fin de la línea de tiempo; los ojos siguen apagados hasta R.


func _set_flash(active: bool) -> void:
	if _flash_on == active:
		return
	_flash_on = active
	flash_changed.emit(active)
	GameState.set_defeat_flash(active)
