@tool
extends McpTestSuite
## T-341 (D-034 a): ajuste «Pulso de los ojos»: encendido por defecto, se guarda, emite señal, textos presentes.

const TEST_PATH: String = "user://test_prefs_t341.cfg"


func suite_name() -> String:
	return "eye_pulse_option"


func _with_temp_prefs(body: Callable) -> void:
	var saved: String = UserPrefs.path
	UserPrefs.path = TEST_PATH
	if FileAccess.file_exists(TEST_PATH):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(TEST_PATH))
	body.call()
	if FileAccess.file_exists(TEST_PATH):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(TEST_PATH))
	UserPrefs.path = saved


func test_default_on_and_persists() -> void:
	_with_temp_prefs(func() -> void:
		assert_true(UserPrefs.eye_pulse_enabled(), "encendido por defecto")
		assert_true(UserPrefs.set_eye_pulse_enabled(false), "se guarda")
		assert_false(UserPrefs.eye_pulse_enabled(), "se lee apagado")
		UserPrefs.set_eye_pulse_enabled(true)
		assert_true(UserPrefs.eye_pulse_enabled(), "se lee encendido"))


func test_game_state_setter_saves_and_emits() -> void:
	if Engine.is_editor_hint():
		skip("Necesita GameState real: se prueba con run_tests_headless.ps1.")
		return
	var gs: Node = (Engine.get_main_loop() as SceneTree).root.get_node_or_null("GameState")
	var ev: Node = (Engine.get_main_loop() as SceneTree).root.get_node_or_null("Events")
	if gs == null or ev == null:
		return
	var before: bool = gs.eye_pulse_enabled
	_with_temp_prefs(func() -> void:
		gs.eye_pulse_enabled = true
		var seen: Array = []
		var cb: Callable = func(on: bool) -> void: seen.append(on)
		ev.eye_pulse_toggled.connect(cb)
		gs.set_eye_pulse(false)
		gs.set_eye_pulse(false)  # Idempotente: no emite dos veces.
		assert_eq(seen, [false], "una sola señal")
		assert_false(UserPrefs.eye_pulse_enabled(), "guardado apagado")
		gs.set_eye_pulse(true)
		assert_eq(seen, [false, true], "señal al volver a encender")
		assert_true(UserPrefs.eye_pulse_enabled(), "guardado encendido")
		ev.eye_pulse_toggled.disconnect(cb))
	gs.eye_pulse_enabled = before


func test_ui_text_has_keys_within_limit() -> void:
	var text: UiText = UiText.load_from_file(UiText.DEFAULT_PATH)
	assert_true(text != null, "ui_text carga")
	if text == null:
		return
	for k: String in ["pause_pulse_on", "pause_pulse_off"]:
		assert_true(text.has_key(k), k + " existe")
		assert_true(text.get_text(k).length() <= 25, k + " cabe en 25")
