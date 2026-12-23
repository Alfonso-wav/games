@tool
extends McpTestSuite
## T-378: excavar y duda de Tento suenan por AudioStreamRandomizer (pool de 3, sin repetir).


func suite_name() -> String:
	return "tento_sfx"


func test_dig_and_hesitate_wired() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads reales: se prueba con run_tests_headless.ps1.")
		return
	var audio: Node = Engine.get_main_loop().root.get_node_or_null("Audio")
	if audio == null:
		return
	for pname: String in ["TentoDig", "TentoHesitate"]:
		var p: AudioStreamPlayer = audio.get_node_or_null(pname)
		assert_true(p != null and p.stream is AudioStreamRandomizer, "%s con randomizer" % pname)
		if p != null and p.stream is AudioStreamRandomizer:
			var r: AudioStreamRandomizer = p.stream
			assert_eq(r.streams_count, 3, "%s con 3 clips" % pname)
			assert_eq(r.playback_mode, AudioStreamRandomizer.PLAYBACK_RANDOM_NO_REPEATS, "sin repetir")
	var d: int = audio.tento_dig_plays
	var h: int = audio.tento_hesitate_plays
	Events.probe_started.emit(Vector2i.ZERO)
	Events.hesitated.emit()
	assert_eq(audio.tento_dig_plays - d, 1, "probe_started excava")
	assert_eq(audio.tento_hesitate_plays - h, 1, "hesitated suena la duda")
