@tool
extends McpTestSuite
## T-273.4: ancla, socket, texto, altura del gancho y reentrada de la secuencia del chip.

const DT: float = 1.0 / 30.0


func suite_name() -> String:
	return "t273_chip_integration"


func _json(path: String) -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string(path))


func test_anchor_socket_and_height() -> void:
	var g: OroxChipGesture = OroxChipGesture.load_from_file()
	assert_eq(g.anchor, &"anchor_chip_01", "ancla provisional")
	assert_eq(g.port_bone, &"socket_belt_L", "socket mano izquierda")
	assert_eq(OroxSockets.socket_for_prop(&"pawn_hook"), "socket_belt_L", "socket del gancho")
	for p: String in ["res://data/minesweeper3d/orox.json", "res://../design/data/minesweeper3d/orox.json"]:
		if p.begins_with("res://../"):
			p = ProjectSettings.globalize_path("res://") + "../design/data/minesweeper3d/orox.json"
		if FileAccess.file_exists(p):
			var chip: Dictionary = _json(p).get("chip", {})
			assert_eq(float(chip.get("hook_hand_height_m", 0.0)), 0.75, "hook_hand_height_m 0.75 en " + p)


func test_text_key() -> void:
	var s: Dictionary = _json("res://data/minesweeper3d/ui_text.json").get("strings", {})
	assert_true(s.has("chip_received_01"), "clave chip_received_01")
	var e: Dictionary = s["chip_received_01"]
	assert_true(String(e["es"]).length() <= int(e["max_chars"]), "ES cabe")
	assert_true(String(e["en"]).length() <= int(e["max_chars"]), "EN cabe")


func _play(d: OroxChipDelivery, seconds: float) -> void:
	for i in int(round(seconds / DT)):
		d.step(DT)


func test_sequence_and_reentry() -> void:
	var d: OroxChipDelivery = OroxChipDelivery.new()
	var texts: Array = []
	d.text_requested.connect(func(k: StringName) -> void: texts.append(k))
	for round_i in 2:
		d.begin(null)
		assert_true(d.is_active(), "activa")
		_play(d, 2.0)
		assert_eq(d.phase, OroxChipDelivery.Phase.DONE, "termina")
		assert_true(d.chip_mounted and not d.chip_in_hand, "chip encajado, mano vacia")
		d.reset()
		assert_true(not d.is_active() and not d.chip_mounted and not d.text_sent, "R deja todo limpio")
	assert_eq(texts, [&"chip_received_01", &"chip_received_01"], "texto una vez por secuencia")


func test_interrupted_reentry() -> void:
	var d: OroxChipDelivery = OroxChipDelivery.new()
	d.begin(null)
	_play(d, 0.2)
	d.reset()
	assert_true(not d.is_active(), "cortada")
	d.begin(null)
	_play(d, 2.0)
	assert_eq(d.phase, OroxChipDelivery.Phase.DONE, "repite entera tras cortar")


# --- T-273.4b: OroxChipScene (gancho + gesto + texto + subida), reloj propio sin arbol ---

const PREFS_PATH: String = "user://test_prefs_t273b.cfg"


func _with_temp_prefs(body: Callable) -> void:
	var saved: String = UserPrefs.path
	UserPrefs.path = PREFS_PATH
	if FileAccess.file_exists(PREFS_PATH):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(PREFS_PATH))
	body.call()
	if FileAccess.file_exists(PREFS_PATH):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(PREFS_PATH))
	UserPrefs.path = saved


func _new_scene() -> OroxChipScene:
	var s: OroxChipScene = OroxChipScene.new()
	s.setup(null, null, UiText.load_from_file(UiText.DEFAULT_PATH))
	return s


func _run_scene(s: OroxChipScene, seconds: float) -> void:
	for i in int(round(seconds / DT)):
		s.step(DT)


func test_scene_order_and_single_line() -> void:
	_with_temp_prefs(func() -> void:
		var s: OroxChipScene = _new_scene()
		var lines: Array = []
		var phases: Array = []
		s.line_ready.connect(func(l: String) -> void: lines.append(l))
		assert_true(s.start(Vector3(1, 0, 2), Vector3(0, 0, -1)), "primera victoria arranca")
		assert_eq(s.stage, OroxChipScene.Stage.WAIT, "espera")
		var last: int = -1
		for i in int(round(8.0 / DT)):
			s.step(DT)
			var key: int = s.stage * 10 + s.delivery.phase
			if key != last:
				phases.append(key)
				last = key
		assert_eq(s.stage, OroxChipScene.Stage.DONE, "termina arriba")
		# WAIT -> DESCEND -> GESTURE/TAKE -> GESTURE/MOUNT -> ASCEND/DONE -> DONE/DONE
		assert_eq(phases, [10, 20, 31, 32, 43, 53], "orden: espera, baja, toma, encaje, subida, fin")
		assert_eq(lines.size(), 1, "la linea sale una sola vez")
		assert_true(lines[0] != "" and lines[0] != "chip_received_01", "texto real")
		assert_true(s.hook == null, "el gancho sube y se libera")
		# segunda victoria: el flag ya esta gastado, no hay secuencia ni texto
		s.reset()
		assert_false(s.start(Vector3.ZERO, Vector3(0, 0, -1)), "segunda victoria: nada")
		assert_eq(s.stage, OroxChipScene.Stage.IDLE, "sigue en reposo")
		s.free())


func test_scene_reset_midway_and_restart() -> void:
	_with_temp_prefs(func() -> void:
		var s: OroxChipScene = _new_scene()
		var lines: Array = []
		s.line_ready.connect(func(l: String) -> void: lines.append(l))
		assert_true(s.start(Vector3.ZERO, Vector3(1, 0, 0)), "arranca")
		_run_scene(s, 2.0)
		assert_true(s.hook != null, "gancho bajando")
		s.reset()
		assert_true(not s.is_active() and s.hook == null and s.mounted_chip == null, "R lo deja limpio")
		assert_true(lines.is_empty(), "cortada antes del texto: no gasta la linea")
		assert_true(s.start(Vector3.ZERO, Vector3(1, 0, 0)), "reentra tras cortar")
		_run_scene(s, 8.0)
		assert_eq(s.stage, OroxChipScene.Stage.DONE, "repite entera")
		assert_eq(lines.size(), 1, "una sola linea")
		s.free())


func test_scene_needs_text_key() -> void:
	_with_temp_prefs(func() -> void:
		var s: OroxChipScene = OroxChipScene.new()
		assert_false(s.start(Vector3.ZERO, Vector3(0, 0, -1)), "sin texto no arranca")
		s.free())


# --- T-273.6 / T-363: el gancho sigue a Orox tras cine_pose, destello de ojos y 3 sonidos ---

func _audio_node() -> Node:
	var loop: SceneTree = Engine.get_main_loop() as SceneTree
	return loop.root.get_node_or_null("Audio") if loop != null else null


func test_hook_follows_cine_pose() -> void:
	_with_temp_prefs(func() -> void:
		var s: OroxChipScene = _new_scene()
		assert_true(s.start(Vector3(1, 0, 2), Vector3(0, 0, -1)), "arranca")
		var x0: float = s.position.x
		_run_scene(s, 2.0)
		var y_mid: float = s.position.y
		assert_true(s.stage == OroxChipScene.Stage.DESCEND, "baja")
		s.reanchor(Vector3(10, 0, -4), Vector3(1, 0, 0))
		assert_true(absf(s.position.x - (10.0 + 0.35)) < 0.01, "x sigue al nuevo sitio")
		assert_true(absf(s.position.z - (-4.0)) < 0.01, "z sigue al nuevo sitio")
		assert_true(x0 != s.position.x, "se movio")
		assert_eq(s.position.y, y_mid, "la altura no se toca")
		assert_eq(s.stage, OroxChipScene.Stage.DESCEND, "no reinicia la etapa")
		_run_scene(s, 8.0)
		assert_eq(s.stage, OroxChipScene.Stage.DONE, "termina")
		# reanchor en reposo no hace nada
		s.reset()
		var p: Vector3 = s.position
		s.reanchor(Vector3(99, 0, 99), Vector3(0, 0, -1))
		assert_eq(s.position, p, "en reposo no se mueve")
		s.free())


func test_three_sounds_once_per_sequence() -> void:
	if Engine.is_editor_hint():
		skip("Necesita el autoload Audio real: se prueba con run_tests_headless.ps1.")
		return
	var a: Node = _audio_node()
	if a == null:
		skip("sin autoload Audio")
		return
	var plays: Dictionary = a.get("orox_chip_plays")
	var before: Dictionary = plays.duplicate()
	_with_temp_prefs(func() -> void:
		var s: OroxChipScene = _new_scene()
		assert_true(s.start(Vector3.ZERO, Vector3(0, 0, -1)), "arranca")
		_run_scene(s, 8.0)
		for k: StringName in [&"hook_down", &"hook_up", &"pilot_on"]:
			assert_eq(int(plays[k]) - int(before[k]), 1, "%s suena una vez" % k)
		# reentrada cortada: reset y repetir no duplica el chip ni acumula sonidos sueltos
		s.reset()
		assert_true(s.mounted_chip == null, "sin chip tras reset")
		s.free())


func test_chip_yaw_exported() -> void:
	var s: OroxChipScene = OroxChipScene.new()
	assert_eq(s.chip_mount_yaw_deg, 180.0, "chip de frente por defecto")
	s.free()
