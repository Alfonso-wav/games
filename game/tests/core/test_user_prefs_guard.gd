@tool
extends McpTestSuite
## T-049n (hallazgo 8 de T-049i-plan §9.3): UserPrefs.path es estático; ningún test debe dejarlo cambiado.
## El nombre del fichero ordena este suite después de test_user_prefs.gd.

const TMP_PATH: String = "user://test_prefs_guard_t049n.cfg"


func suite_name() -> String:
	return "user_prefs_guard"


func test_path_is_default_after_other_suites() -> void:
	assert_eq(UserPrefs.path, UserPrefs.DEFAULT_PATH, "UserPrefs.path vuelve a DEFAULT_PATH tras los tests que lo cambian")


func test_path_restored_after_override() -> void:
	var before: String = UserPrefs.path
	UserPrefs.path = TMP_PATH
	assert_eq(UserPrefs.path, TMP_PATH, "El override se aplica")
	UserPrefs.path = before
	assert_eq(UserPrefs.path, before, "Restaurar devuelve la ruta original")


func test_every_test_that_sets_path_restores_it() -> void:
	# Guarda estática: en cada test de core, #asignaciones de UserPrefs.path = X debe ser par
	# (una para fijar, otra para restaurar), y debe existir `= saved`/`= before`/`= prev`.
	var dir: DirAccess = DirAccess.open("res://tests/core")
	assert_true(dir != null, "res://tests/core se abre")
	if dir == null:
		return
	for f: String in dir.get_files():
		if not f.ends_with(".gd") or f == "test_user_prefs_guard.gd":
			continue
		var text: String = FileAccess.get_file_as_string("res://tests/core/" + f)
		var sets: int = text.count("UserPrefs.path =")
		if sets == 0:
			continue
		assert_true(sets % 2 == 0, "%s: cada UserPrefs.path = X tiene su restauración (%d asignaciones)" % [f, sets])
		assert_true(text.contains("UserPrefs.path = saved") or text.contains("UserPrefs.path = before") or text.contains("UserPrefs.path = prev"), "%s: restaura a un valor guardado" % f)
