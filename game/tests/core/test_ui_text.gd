@tool
extends McpTestSuite
## Cargador de textos (ui_text.json, T-004) y elección de variantes sin repetir (spec T-003 §11).

## Claves que usa el HUD (spec §11 y §12). Si narrativa renombra alguna, este test lo avisa.
const HUD_KEYS: Array[String] = [
	"hint_move", "hint_camera", "hint_zoom", "hint_probe", "hint_flag", "hint_restart_hold",
	"hint_pause", "restart_hold", "restart_press", "pause_title", "pause_resume", "pause_quit",
	"victory_time",
]


func suite_name() -> String:
	return "ui_text"


func _load() -> UiText:
	var text: UiText = UiText.load_from_file(UiText.DEFAULT_PATH)
	assert_true(text != null, "No se pudo cargar %s" % UiText.DEFAULT_PATH)
	return text


func test_loads_spanish_texts() -> void:
	var text: UiText = _load()
	if text == null:
		return
	assert_eq(text.locale, "es", "El idioma por defecto es el de meta.default_locale")
	assert_eq(text.get_text("pause_title"), "Pausa")
	assert_eq(text.get_text("restart_press"), "Pulsa R: otra ronda", "Criterio 30 (ui_text v2.0)")


func test_fills_parameters() -> void:
	var text: UiText = _load()
	if text == null:
		return
	assert_eq(text.get_text("victory_time", {"time": "01:15"}), "Tiempo: 01:15")
	assert_eq(text.get_text("hud_timer_value", {"mm": "02", "ss": "05"}), "02:05")


func test_hud_keys_exist() -> void:
	var text: UiText = _load()
	if text == null:
		return
	for key: String in HUD_KEYS:
		assert_true(text.has_key(key), "Falta la clave «%s» que usa el HUD" % key)


func test_variant_keys_skip_non_numbered() -> void:
	var text: UiText = _load()
	if text == null:
		return
	var victory: Array[String] = ["victory_01", "victory_02", "victory_03"]
	var defeat: Array[String] = ["defeat_01", "defeat_02", "defeat_03"]
	assert_eq(text.get_variant_keys("victory_"), victory, "victory_time no es una variante")
	assert_eq(text.get_variant_keys("defeat_"), defeat)


func test_pick_variant_never_repeats_and_covers_all() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 42
	var last: int = -1
	var seen: Dictionary[int, bool] = {}
	for i: int in 300:
		var next: int = UiText.pick_variant(3, last, rng)
		assert_true(next >= 0 and next < 3, "Índice fuera de rango: %d" % next)
		assert_true(next != last, "Se repitió la variante %d" % next)
		seen[next] = true
		last = next
	assert_eq(seen.size(), 3, "Deben salir las tres variantes")
	assert_eq(UiText.pick_variant(1, 0, rng), 0, "Con una sola variante siempre sale esa")
