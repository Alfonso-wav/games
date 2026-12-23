@tool
extends McpTestSuite
## T-083b: toda clave de board.json > target_spot (las que empiezan por «_» son notas) tiene un lector
## en game/scripts (el nombre aparece entre comillas). Evita datos de diseño sin efecto.

const BOARD_PATH := "res://data/minesweeper3d/board.json"
const SCRIPTS_DIR := "res://scripts"


func suite_name() -> String:
	return "target_spot_keys"


func _collect_sources(dir_path: String, out: Array[String]) -> void:
	for f: String in DirAccess.get_files_at(dir_path):
		if f.ends_with(".gd"):
			out.append(FileAccess.get_file_as_string(dir_path.path_join(f)))
	for d: String in DirAccess.get_directories_at(dir_path):
		_collect_sources(dir_path.path_join(d), out)


func test_every_target_spot_key_has_reader() -> void:
	var data: Variant = JSON.parse_string(FileAccess.get_file_as_string(BOARD_PATH))
	assert_true(data is Dictionary, "board.json parsea")
	var ts: Dictionary = (data as Dictionary).get("target_spot", {})
	assert_true(ts.size() > 0, "target_spot existe")
	var sources: Array[String] = []
	_collect_sources(SCRIPTS_DIR, sources)
	var all_src: String = "\n".join(sources)
	for key: String in ts.keys():
		if key.begins_with("_"):
			continue
		assert_true(all_src.contains('"%s"' % key), "target_spot.%s sin lector en game/scripts" % key)
