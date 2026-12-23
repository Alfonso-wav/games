@tool
extends McpTestSuite
## T-546.8: R (board_reset) corta la cola de los stings de victoria y derrota. Reentrante.


func suite_name() -> String:
	return "sting_single"


func suite_setup(_ctx: Dictionary) -> void:
	if Engine.is_editor_hint():
		skip_suite("Necesita el autoload Audio real: se prueba con run_tests_headless.ps1.")


func test_r_stops_sting_tails_and_repeats() -> void:
	if Engine.is_editor_hint():
		return
	var win: AudioStreamPlayer = Audio._sting_win
	var lose: AudioStreamPlayer = Audio._sting_lose
	if win == null or lose == null or win.stream == null or lose.stream == null:
		skip("Sin streams de sting importados.")
		return
	for cycle: int in 2:  # reentrada: el ciclo se repite sin estado roto
		GameState.new_round()
		Audio._play(win)
		Audio._play(lose)
		assert_true(win.playing, "ciclo %d: sting_win suena antes de R" % cycle)
		assert_true(lose.playing, "ciclo %d: sting_lose suena antes de R" % cycle)
		GameState.new_round()  # R en mitad del sting
		assert_false(win.playing, "ciclo %d: R para sting_win" % cycle)
		assert_false(lose.playing, "ciclo %d: R para sting_lose" % cycle)
