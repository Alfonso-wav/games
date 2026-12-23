@tool
extends McpTestSuite
## T-116: el juego debe poder oirse. Buses sin mute ni silencio, cadena de envios hasta Master,
## clips de board.json presentes y musica con stream, bus y nivel audibles (y sonando si hay salida real).

const MIN_AUDIBLE_DB: float = -40.0


func suite_name() -> String:
	return "audio_audible"


func _needs_autoloads() -> bool:
	if Engine.is_editor_hint():
		skip("Necesita autoloads reales: se prueba con run_tests_headless.ps1.")
		return true
	return false


func test_buses_not_muted() -> void:
	if _needs_autoloads():
		return
	for name: StringName in [&"Master", Audio.BUS_MUSIC, Audio.BUS_SFX, Audio.BUS_UI, Audio.BUS_PRESSURE]:
		var idx: int = AudioServer.get_bus_index(name)
		assert_true(idx >= 0, "existe el bus %s" % name)
		if idx < 0:
			continue
		assert_false(AudioServer.is_bus_mute(idx), "bus %s sin mute" % name)
		assert_true(AudioServer.get_bus_volume_db(idx) > MIN_AUDIBLE_DB, "bus %s con volumen > %d dB" % [name, MIN_AUDIBLE_DB])


func test_bus_send_chain_reaches_master() -> void:
	if _needs_autoloads():
		return
	for name: StringName in [Audio.BUS_MUSIC, Audio.BUS_SFX, Audio.BUS_UI, Audio.BUS_PRESSURE]:
		var idx: int = AudioServer.get_bus_index(name)
		var hops: int = 0
		while idx > 0 and hops < 8:
			var send: StringName = AudioServer.get_bus_send(idx)
			idx = AudioServer.get_bus_index(send)
			hops += 1
		assert_eq(idx, 0, "el bus %s acaba en Master" % name)


func test_board_clips_exist() -> void:
	var cfg := GameConfig.load_from_file(GameConfig.DEFAULT_PATH)
	var clips: Dictionary = cfg.get_section("audio").get("clips", {})
	assert_false(clips.is_empty(), "board.json audio.clips no vacio")
	for key: String in clips:
		var v: Variant = clips[key]
		for path: Variant in (v as Array if v is Array else [v]):
			assert_true(ResourceLoader.exists(String(path)), "clip %s: %s" % [key, path])


func test_music_player_audible() -> void:
	if _needs_autoloads():
		return
	var music: AudioStreamPlayer = Audio.get_node("Music") as AudioStreamPlayer
	assert_true(music != null, "existe el player Music")
	assert_true(music.stream != null, "la musica tiene stream")
	assert_eq(music.bus, Audio.BUS_MUSIC, "la musica va al bus Music")
	assert_true(music.volume_db > MIN_AUDIBLE_DB, "volumen de la musica > -40 dB")
	if Audio.has_audio_output():
		assert_true(music.playing, "la musica suena con salida de audio real")
