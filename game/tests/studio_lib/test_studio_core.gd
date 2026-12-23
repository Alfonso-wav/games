@tool
extends McpTestSuite
## studio_lib/core (T-014b, L1 y L2): JsonFile y StudioTween.

const TMP_DIR: String = "user://test_studio_core"


func suite_name() -> String:
	return "studio_core"


func suite_teardown() -> void:
	for file: String in ["ok.json", "bad.json", "array.json"]:
		DirAccess.remove_absolute("%s/%s" % [TMP_DIR, file])
	DirAccess.remove_absolute(TMP_DIR)


func _write(file: String, content: String) -> String:
	DirAccess.make_dir_recursive_absolute(TMP_DIR)
	var path: String = "%s/%s" % [TMP_DIR, file]
	var handle := FileAccess.open(path, FileAccess.WRITE)
	handle.store_string(content)
	handle.close()
	return path


func test_json_file_reads_object() -> void:
	var data: Variant = JsonFile.load_dictionary(_write("ok.json", "{\"a\": 1, \"b\": [2, 3]}"), "test")
	assert_true(data is Dictionary, "objeto JSON → Dictionary")
	assert_eq(int((data as Dictionary)["a"]), 1)


func test_json_file_reads_game_data() -> void:
	# Los cuatro usuarios leen JSON de datos reales; board.json debe pasar por aquí.
	var data: Variant = JsonFile.load_dictionary(GameConfig.DEFAULT_PATH, "test")
	assert_true(data is Dictionary and (data as Dictionary).has("board"), "board.json se lee")


func test_json_file_rejects_missing_invalid_and_non_object() -> void:
	assert_eq(JsonFile.load_dictionary("%s/no_existe.json" % TMP_DIR, "test", true), null, "sin fichero → null")
	assert_true(JsonFile.last_error.contains("no existe"), "error: no existe")
	assert_eq(JsonFile.load_dictionary(_write("bad.json", "{ roto"), "test", true), null, "JSON roto → null")
	assert_true(JsonFile.last_error.contains("no es JSON válido"), "error: JSON inválido")
	assert_eq(JsonFile.load_dictionary(_write("array.json", "[1, 2]"), "test", true), null, "raíz array → null")
	assert_true(JsonFile.last_error.contains("no es un objeto JSON"), "error: raíz no objeto")


func test_studio_tween_kill_accepts_null_and_stops_live_tweens() -> void:
	StudioTween.kill(null)
	var node := Node.new()
	(Engine.get_main_loop() as SceneTree).root.add_child(node)
	var tween: Tween = node.create_tween()
	tween.tween_interval(10.0)
	assert_true(tween.is_valid(), "tween vivo")
	StudioTween.kill(tween)
	assert_false(tween.is_valid(), "tween parado")
	StudioTween.kill(tween)  # dos veces no falla
	node.free()


func test_studio_tween_hidden_instance_and_safe_scale() -> void:
	var multimesh := MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.instance_count = 2
	StudioTween.hide_instance(multimesh, 1)
	# Se comprueba la constante: sin editor, el RenderingServer de prueba no guarda las instancias.
	var hidden: Transform3D = StudioTween.HIDDEN_TRANSFORM
	assert_true(hidden.origin.y < -10.0, "fuera de cámara: %s" % hidden.origin)
	assert_true(is_equal_approx(hidden.basis.get_scale().x, StudioTween.MIN_SCALE), "escala mínima")
	assert_eq(StudioTween.safe_scale(0.0), StudioTween.MIN_SCALE, "nunca 0")
	assert_eq(StudioTween.safe_scale(0.5), 0.5)
