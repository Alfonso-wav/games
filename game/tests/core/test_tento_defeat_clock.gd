@tool
extends McpTestSuite
## T-375 (T-364): con Tento (use_orox = false) la derrota no aplica orox.json > defeat_eyes.
## Board, Hud y CineEndDirector usan el reloj de antes y el cine D1 de caída se monta.


func suite_name() -> String:
	return "tento_defeat_clock"


func _skip_in_editor() -> bool:
	if Engine.is_editor_hint():
		skip("Necesita GameState/Events/Audio reales: se prueba con run_tests_headless.ps1.")
		return true
	return false


func test_helper_filters_by_flag() -> void:
	if _skip_in_editor():
		return
	assert_true(OroxDefeatSequence.load_active_config(false).is_empty(), "Tento: sin defeat_eyes")
	assert_true(OroxDefeatSequence.is_active_config(OroxDefeatSequence.load_active_config(true)), "Orox: derrota activa")
	assert_false(GameState.orox_active, "por defecto no hay Orox")


func test_mole_flag_mirrors_into_game_state() -> void:
	if _skip_in_editor():
		return
	var m := Mole.new()
	m.use_orox = true
	assert_true(GameState.orox_active, "Mole(use_orox=true) lo refleja")
	m.use_orox = false
	assert_false(GameState.orox_active, "Mole(use_orox=false) lo refleja")
	m.free()


func test_hud_uses_old_clock_with_tento() -> void:
	if _skip_in_editor():
		return
	GameState.orox_active = false
	var root: Window = (Engine.get_main_loop() as SceneTree).root
	var hud := (load("res://scenes/ui/hud.tscn") as PackedScene).instantiate() as Hud
	root.add_child(hud)
	var expected: float = float(OroxDefeatSequence.load_timing_config(false).get("message_at_s", 1.35))  # T-383: reloj T.4
	assert_eq(hud._loss_panel_delay_s, expected, "mensaje con message_at_s (T.4)")
	assert_true(OroxDefeatSequence.load_timing_config(false).get("crackle_s") == null, "sin claves de ojos de Orox")
	var pulse: Label = hud.find_child("PausePulse", true, false) as Label
	assert_true(pulse != null and not pulse.visible, "ajuste de pulso oculto con Tento")
	hud.queue_free()


func test_board_uses_old_mine_reveal_with_tento() -> void:
	if _skip_in_editor():
		return
	GameState.orox_active = false
	var root: Window = (Engine.get_main_loop() as SceneTree).root
	var board := (load("res://scenes/board/board.tscn") as PackedScene).instantiate()
	root.add_child(board)
	var expected: float = float(OroxDefeatSequence.load_timing_config(false).get("mines_reveal_at_s", 0.65))  # T-383: reloj T.4
	assert_eq(board._loss_reveal_delay_s, expected, "minas con mines_reveal_at_s (T.4)")
	board.queue_free()


func test_end_director_mounts_d1_with_tento() -> void:
	if _skip_in_editor():
		return
	GameState.orox_active = false
	var root: Window = (Engine.get_main_loop() as SceneTree).root
	var d := CineEndDirector.new()  # keep_defeat_block = false: solo el flag decide
	root.add_child(d)
	assert_true(d._blocks.has("defeat"), "bloque cine D1 de caída montado")
	d.free()
	GameState.orox_active = true
	var d2 := CineEndDirector.new()
	root.add_child(d2)
	assert_false(d2._blocks.has("defeat"), "con Orox no hay D1 de caída")
	d2.free()
	GameState.orox_active = false
