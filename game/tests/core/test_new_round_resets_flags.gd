@tool
extends McpTestSuite
## T-615 (F1 de T-611): R (new_round con advance) suelta pausa, cine, negro y fogonazo en cada fase.


func suite_name() -> String:
	return "new_round_resets_flags"


func test_new_round_resets_flags() -> void:
	if Engine.is_editor_hint():
		skip("Necesita GameState/Events reales: se prueba con run_tests_headless.ps1.")
		return
	for ph: int in GameState.Phase.values():
		GameState.phase = ph as GameState.Phase
		GameState.set_paused(true)
		GameState.set_cine(true)
		GameState.set_blackout(true)
		GameState.set_defeat_flash(true)
		GameState.new_round(true)
		var tag: String = "fase %d" % ph
		assert_false(GameState.is_paused, "is_paused a false, " + tag)
		assert_false(GameState.is_cine, "is_cine a false, " + tag)
		assert_false(GameState.is_blackout, "is_blackout a false, " + tag)
		assert_false(GameState.is_defeat_flash, "is_defeat_flash a false, " + tag)
