@tool
extends McpTestSuite
## T-078f (L-110): las claves opcionales se leen con get_section(s).get(k, def); get_value solo
## para claves obligatorias. GDScript no puede capturar push_error, así que se vigila el código.

const OPTIONAL: Array = [
	["hud", "hint_rows"], ["hud", "hint_separator"], ["hud", "negative_sign"],
	["hud", "negative_sign_fallback"], ["camera", "dof_mode"], ["camera", "look_position_m"],
	["camera", "look_target_m"], ["animation", "walk_footstep_frames"],
	["animation", "run_footstep_frames"], ["house", "odds_start"],
	["glyph_3d", "dim_numbers"], ["audio", "clips"],
]
## Ficheros ajenos a esta tarea (lookdev/cine) que aún pueden usar get_value.
const SKIP: Array = ["game_config.gd", "user_prefs.gd", "lookdev_tento.gd", "cine_shot_light.gd",
		"explosion_pof.gd"]  # explosion_pof: claves vfx obligatorias (REQUIRED_V3_KEYS)


func suite_name() -> String:
	return "config_optional_keys"


func test_config_applies_without_optional_keys() -> void:
	var parsed: Variant = JsonFile.load_dictionary(GameConfig.DEFAULT_PATH, "test")
	assert_true(parsed is Dictionary, "board.json carga")
	if not parsed is Dictionary:
		return
	var data: Dictionary = (parsed as Dictionary).duplicate(true)
	for pair: Array in OPTIONAL:
		var section: Variant = data.get(pair[0], null)
		if section is Dictionary:
			(section as Dictionary).erase(pair[1])
	var cfg := GameConfig.new()
	assert_true(cfg.apply(data), "apply() acepta el config sin claves opcionales")
	for pair: Array in OPTIONAL:
		assert_false(cfg.get_section(pair[0]).has(pair[1]), "%s.%s ausente" % pair)
		assert_true(cfg.get_section(pair[0]).get(pair[1], "def") is String, "get_section().get da el defecto")


func test_no_get_value_in_scripts() -> void:
	var offenders: Array[String] = []
	_scan("res://scripts", offenders)
	assert_true(offenders.is_empty(), "get_value( en: %s" % ", ".join(offenders))


func _scan(dir_path: String, offenders: Array[String]) -> void:
	for sub: String in DirAccess.get_directories_at(dir_path):
		_scan(dir_path.path_join(sub), offenders)
	for file: String in DirAccess.get_files_at(dir_path):
		if not file.ends_with(".gd") or file in SKIP:
			continue
		var text: String = FileAccess.get_file_as_string(dir_path.path_join(file))
		if text.contains(".get_value("):
			offenders.append(file)
