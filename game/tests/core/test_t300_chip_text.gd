@tool
extends McpTestSuite
## T-300: chip_received_01 solo en la primera victoria; regex de sockets acepta *_chip_slot.

const TEST_PATH: String = "user://test_prefs_t300.cfg"


func suite_name() -> String:
	return "t300_chip_text"


func _with_temp_prefs(body: Callable) -> void:
	var saved: String = UserPrefs.path
	UserPrefs.path = TEST_PATH
	if FileAccess.file_exists(TEST_PATH):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(TEST_PATH))
	body.call()
	if FileAccess.file_exists(TEST_PATH):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(TEST_PATH))
	UserPrefs.path = saved


func test_chip_text_only_first_win() -> void:
	var text: UiText = UiText.load_from_file(UiText.DEFAULT_PATH)
	assert_true(text != null and text.has_key("chip_received_01"), "ui_text trae chip_received_01")
	if text == null:
		return
	_with_temp_prefs(func() -> void:
		var first: String = Hud.consume_chip_received_line(text)
		assert_true(first != "" and first != "chip_received_01", "primera victoria: texto real")
		assert_eq(Hud.consume_chip_received_line(text), "", "segunda victoria: nada")
		assert_eq(Hud.consume_chip_received_line(text), "", "tercera victoria: nada"))


func test_chip_text_missing_key_shows_nothing() -> void:
	var empty := UiText.new()
	empty.apply({"strings": {}})
	_with_temp_prefs(func() -> void:
		assert_eq(Hud.consume_chip_received_line(empty), "", "sin clave: nada")
		assert_false(UserPrefs.get_bool(UserPrefs.SECTION_PROGRESS, UserPrefs.KEY_CHIP_SHOWN), "sin clave no gasta el flag")
		assert_eq(Hud.consume_chip_received_line(null), "", "sin textos: nada"))


func test_socket_names_accept_chip_slot() -> void:
	assert_true(AttachModule.is_valid_socket_name("socket_back"), "socket_back")
	assert_true(AttachModule.is_valid_socket_name("socket_forearm_L"), "socket_forearm_L")
	assert_true(AttachModule.is_valid_socket_name("hook_chip_slot"), "hook_chip_slot")
	assert_false(AttachModule.is_valid_socket_name("Hook_Chip"), "nombre libre sigue avisando")
	assert_false(AttachModule.is_valid_socket_name("socket_"), "socket_ vacio no vale")
