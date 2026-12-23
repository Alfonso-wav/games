@tool
extends McpTestSuite
## T-049i (plan §6.3): cine/seen vive en la config de usuario (UserPrefs), nunca en la partida.

const TEST_PATH: String = "user://test_prefs_t049i.cfg"


func suite_name() -> String:
	return "user_prefs"


func _with_temp_path(body: Callable) -> void:
	var saved: String = UserPrefs.path
	UserPrefs.path = TEST_PATH
	if FileAccess.file_exists(TEST_PATH):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(TEST_PATH))
	body.call()
	if FileAccess.file_exists(TEST_PATH):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(TEST_PATH))
	UserPrefs.path = saved


func test_missing_file_returns_default() -> void:
	_with_temp_path(func() -> void:
		assert_false(UserPrefs.cine_seen(), "Sin fichero, la apertura no se ha visto")
		assert_true(UserPrefs.get_bool("x", "y", true), "Sin fichero devuelve el defecto"))


func test_write_then_read_cine_seen() -> void:
	_with_temp_path(func() -> void:
		UserPrefs.set_cine_seen(true)
		assert_true(FileAccess.file_exists(TEST_PATH), "Se escribe el fichero de preferencias")
		assert_true(UserPrefs.cine_seen(), "cine/seen se lee tras escribirlo")
		UserPrefs.set_cine_seen(false)
		assert_false(UserPrefs.cine_seen()))


func test_cine_seen_not_in_game_state() -> void:
	var names: Array[String] = []
	for p: Dictionary in (load("res://scripts/autoload/game_state.gd") as GDScript).get_script_property_list():
		names.append(String(p["name"]))
	assert_false(names.has("cine_seen"), "cine_seen no es estado de partida (house.persist = false)")
	assert_true(names.has("is_cine"), "GameState expone is_cine")
	assert_true(names.has("round_index"), "GameState expone round_index")
