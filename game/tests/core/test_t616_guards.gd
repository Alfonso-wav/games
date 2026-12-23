@tool
extends McpTestSuite
## T-616 (deuda b del triaje T-611): #12 stop no emite typing_finished, #19 R corta los one-shots,
## #21 sin doble sting con cine, #22 el contador de cortes solo cuenta cortes reales.


func suite_name() -> String:
	return "t616_guards"


func _skip_in_editor() -> bool:
	if Engine.is_editor_hint():
		skip("Necesita Audio/GameState reales: se prueba con run_tests_headless.ps1.")
		return true
	return false


func test_12_stop_does_not_emit_typing_finished() -> void:
	var lbl := TypewriterLabel.new()
	var emitted: Array = [0]
	lbl.typing_finished.connect(func() -> void: emitted[0] += 1)
	lbl.start("hola")
	lbl.stop()
	assert_eq(emitted[0], 0, "stop() no emite typing_finished")
	lbl.start("")
	assert_eq(emitted[0], 1, "start(\"\") vacio si lo emite")
	lbl.free()


func test_19_board_reset_stops_oneshots() -> void:
	if _skip_in_editor():
		return
	for p: AudioStreamPlayer in [Audio._mine_explosion, Audio._probe_hit]:
		if p == null or p.stream == null:
			skip("Sin clip de mina/sonda en este montaje.")
			return
		p.play()
		assert_true(p.playing, "precondicion: %s suena" % p.name)
	Events.board_reset.emit()
	assert_false(Audio._mine_explosion.playing, "R corta la explosion de mina")
	assert_false(Audio._probe_hit.playing, "R corta el golpe de sonda")


func test_21_win_sting_skipped_during_cine() -> void:
	if _skip_in_editor():
		return
	Audio.reset_play_counts()
	Audio._cine_active = true
	Audio._on_game_won(1.0)
	assert_eq(Audio.play_count(&"sting_win"), 0, "con cine en curso no suena el sting de victoria")
	Audio._cine_active = false
	Audio._on_game_won(1.0)
	assert_eq(Audio.play_count(&"sting_win"), 1, "sin cine suena una vez")
	Audio.reset_play_counts()


func test_22_cut_counter_ignores_silent_player() -> void:
	if _skip_in_editor():
		return
	var p: AudioStreamPlayer = Audio._tento_can_rattle_hook
	if p == null:
		skip("Sin reproductor can_rattle_hook.")
		return
	p.stop()
	var before: int = Audio.can_rattle_hook_cuts
	Audio.fade_can_rattle_hook(0.1)
	assert_eq(Audio.can_rattle_hook_cuts, before, "reproductor parado: no cuenta corte")
