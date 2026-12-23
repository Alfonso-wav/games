@tool
extends McpTestSuite
## T-584: contador generico de eventos de audio para QA (Audio.play_count / play_counts).


func suite_name() -> String:
	return "t584_audio_counter"


func suite_setup(_ctx: Dictionary) -> void:
	if Engine.is_editor_hint():
		skip_suite("Necesita el autoload Audio real: se prueba con run_tests_headless.ps1.")


func setup() -> void:
	if Engine.is_editor_hint():
		return
	Audio.reset_play_counts()


func test_play_counts_by_node_name_and_alias() -> void:
	if Engine.is_editor_hint():
		return
	assert_eq(Audio.play_count(&"probe_tap"), 0, "empieza a 0")
	var p: AudioStreamPlayer = Audio._probe_hit
	if p == null or p.stream == null:
		skip("Sin stream de probe_hit importado.")
		return
	Audio._play(p)
	Audio._play(p)
	assert_eq(Audio.play_count(&"probe_hit"), 2, "por nombre de reproductor")
	assert_eq(Audio.play_count(&"probe_tap"), 2, "por alias de la checklist")
	assert_eq(Audio.play_count(&"blocked_tap"), 0, "otro evento sigue a 0")
	Audio.reset_play_counts()
	assert_eq(Audio.play_count(&"probe_tap"), 0, "reset")


func test_null_player_is_not_counted() -> void:
	if Engine.is_editor_hint():
		return
	Audio._play(null)
	assert_true(Audio.play_counts.is_empty(), "un reproductor nulo no cuenta")


func test_brake_min_max_swapped_does_not_break_volume() -> void:
	if Engine.is_editor_hint():
		return
	var lo: float = Audio._brake_db_min
	var hi: float = Audio._brake_db_max
	Audio._brake_db_min = hi
	Audio._brake_db_max = lo
	Audio.play_tento_brake(1.0)
	assert_true(absf(Audio._tento_brake.volume_db - maxf(lo, hi)) < 0.1, "m=1 usa el maximo aunque min/max esten cruzados")
	Audio._brake_db_min = lo
	Audio._brake_db_max = hi
	Audio._tento_brake.stop()
