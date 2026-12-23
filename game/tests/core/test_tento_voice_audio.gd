@tool
extends McpTestSuite
## Audio de fin de partida. T-045k: golpes de vara de la victoria. T-261 (GDD v3.2 §6.4): sin jadeo ni toses;
## la derrota suena con el chisporroteo eléctrico de los ojos de Orox (silencioso si falta el clip).


func suite_name() -> String:
	return "tento_voice_audio"


func _audio() -> Node:
	return Engine.get_main_loop().root.get_node_or_null("Audio")


func test_no_pant_or_cough_players() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	var audio: Node = _audio()
	if audio == null:
		return
	assert_true(audio.get_node_or_null("TentoPant") == null, "sin reproductor de jadeo")
	assert_true(audio.get_node_or_null("TentoCough") == null, "sin reproductor de tos")


func test_cane_follows_marker_outside_cine() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	var audio: Node = _audio()
	if audio == null:
		return
	var hits: int = audio.victory_hit_plays
	audio._on_mole_marker(&"victory_hit")
	assert_eq(audio.victory_hit_plays - hits, 1, "victory_hit suena la vara")
	audio._on_cine_state_changed(true)
	audio._on_mole_marker(&"victory_hit")
	assert_eq(audio.victory_hit_plays - hits, 1, "en el cine no suena la vara")
	audio._on_cine_state_changed(false)


func test_victory_hit_is_ordered_and_resets_on_victory() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	var audio: Node = _audio()
	if audio == null:
		return
	var player: AudioStreamPlayer = audio.get_node("VictoryHit")
	assert_eq(player.bus, &"SFX", "VictoryHit en el bus SFX")
	audio._on_cine_state_changed(false)
	audio.victory_hit_dbs.assign([-6.0, -3.0])
	audio._on_mole_anim_state(&"victory")
	audio._on_mole_marker(&"victory_hit")
	assert_eq(audio.last_victory_hit_clip, 0, "primera marca: cane_slam_01")
	assert_eq(player.volume_db, -6.0, "primera marca a -6 dB")
	audio._on_mole_marker(&"victory_hit")
	assert_eq(audio.last_victory_hit_clip, 1, "segunda marca: cane_slam_02")
	assert_eq(player.volume_db, -3.0, "segunda marca a -3 dB")
	audio._on_mole_anim_state(&"victory_loop")
	audio._on_mole_anim_state(&"victory")
	audio._on_mole_marker(&"victory_hit")
	assert_eq(audio.last_victory_hit_clip, 0, "al volver a victory se reinicia")


func test_orox_eye_crackle_counts_and_is_silent_without_clip() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	var audio: Node = _audio()
	if audio == null:
		return
	var player: AudioStreamPlayer = audio.get_node("OroxEyeCrackle")
	assert_eq(player.bus, &"SFX", "chisporroteo en el bus SFX")
	var before: int = audio.orox_eye_crackle_plays
	audio.play_orox_eye_crackle()
	assert_eq(audio.orox_eye_crackle_plays - before, 1, "play_orox_eye_crackle cuenta una vez")
	if not ResourceLoader.exists(audio.orox_eye_crackle_clip):
		assert_true(player.stream == null and not player.playing, "sin clip: silencio y sin error")
