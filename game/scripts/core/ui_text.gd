class_name UiText
extends RefCounted
## Textos del juego leídos de res://data/minesweeper3d/ui_text.json, copia exacta de
## design/narrative/minesweeper3d/ui_text.json (ARCHITECTURE.md §7). Mismo patrón que GameConfig.
## Se piden por clave; los parámetros {n}, {mm}, {time}... se rellenan con get_text(key, params).

const DEFAULT_PATH: String = "res://data/minesweeper3d/ui_text.json"
const FALLBACK_LOCALE: String = "es"

var locale: String = FALLBACK_LOCALE
var source_path: String = ""

var _default_locale: String = FALLBACK_LOCALE
var _strings: Dictionary = {}


## Carga el fichero. Devuelve null (con push_error) si no se puede usar.
static func load_from_file(path: String = DEFAULT_PATH) -> UiText:
	var parsed: Variant = JsonFile.load_dictionary(path, "UiText")
	if parsed == null:
		return null
	var text := UiText.new()
	text.source_path = path
	if not text.apply(parsed as Dictionary):
		return null
	return text


## Rellena desde un diccionario ya parseado. false si falta la sección "strings".
func apply(data: Dictionary) -> bool:
	var strings: Variant = data.get("strings")
	if not strings is Dictionary:
		push_error("UiText: falta la sección «strings» en %s" % source_path)
		return false
	_strings = strings
	var meta: Variant = data.get("meta", {})
	if meta is Dictionary:
		_default_locale = String((meta as Dictionary).get("default_locale", FALLBACK_LOCALE))
	locale = _default_locale
	return true


func has_key(key: String) -> bool:
	return _strings.has(key)


## Texto de la clave en el idioma actual (o el de por defecto) con los parámetros rellenos.
## Si falta, push_error y devuelve la clave para que se vea en pantalla.
func get_text(key: String, params: Dictionary = {}) -> String:
	var entry: Variant = _strings.get(key)
	if not entry is Dictionary:
		push_error("UiText: falta la clave «%s» en %s" % [key, source_path])
		return key
	var values: Dictionary = entry
	var text: String = String(values.get(locale, values.get(_default_locale, key)))
	return text.format(params) if not params.is_empty() else text


## Claves de las variantes <prefix>01, <prefix>02... (p. ej. "victory_"), en orden.
func get_variant_keys(prefix: String) -> Array[String]:
	var keys: Array[String] = []
	for key: String in _strings:
		if key.begins_with(prefix) and key.trim_prefix(prefix).is_valid_int():
			keys.append(key)
	keys.sort()
	return keys


## Índice al azar en [0, count) distinto de last (spec §11: sin repetir la última).
static func pick_variant(count: int, last: int, rng: RandomNumberGenerator) -> int:
	if count <= 1:
		return 0
	if last < 0 or last >= count:
		return rng.randi_range(0, count - 1)
	var index: int = rng.randi_range(0, count - 2)
	return index + 1 if index >= last else index
