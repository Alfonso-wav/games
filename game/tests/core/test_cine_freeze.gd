@tool
extends McpTestSuite
## T-284: flash_at_s del cine final (retraso del fogonazo en reloj del plano) y reentrada cine -> R -> cine.
## El congelado en `impact` (freeze_frame) se prueba en test_mole_animator_tree (play_frozen).

const STEP_S := 1.0 / 60.0
const FRAME_S := 1.0 / 30.0


func suite_name() -> String:
	return "cine_freeze"


## Reproduce el final hasta que el fogonazo se ve; devuelve segundos desde que entró el plano. -1 = nunca.
func _flash_delay(d: CineEndDirector, shot_idx: int) -> float:
	var guard: int = 0
	while d.is_playing and d._shot < shot_idx and guard < 2000:
		d._process(STEP_S)
		guard += 1
	if d._shot != shot_idx:
		return -1.0
	var start: float = d.block.starts[shot_idx]
	var visible_before: bool = d._flash.visible
	while d.is_playing and d._shot == shot_idx and guard < 4000:
		if d._flash.visible:
			return d._t - start
		d._process(STEP_S)
		guard += 1
	return -2.0 if visible_before else -1.0


func _flash_shot(d: CineEndDirector) -> int:
	for i: int in d.block.shots.size():
		if float((d.block.shots[i] as Dictionary).get("flash_at_s", -1.0)) >= 0.0:
			return i
	return -1


func test_flash_fires_at_flash_at_s_and_reentry_repeats() -> void:
	if Engine.is_editor_hint():
		skip("Necesita Events/GameState reales: se prueba con run_tests_headless.ps1.")
		return
	var root: Window = (Engine.get_main_loop() as SceneTree).root
	var d := CineEndDirector.new()
	d.keep_defeat_block = true
	root.add_child(d)
	for pass_i: int in 2:
		d.play(false)
		assert_true(d.is_playing, "pasada %d: el cine arranca" % pass_i)
		var idx: int = _flash_shot(d)
		assert_true(idx >= 0, "pasada %d: hay un plano con flash_at_s" % pass_i)
		if idx < 0:
			d.abort()
			continue
		var want: float = float((d.block.shots[idx] as Dictionary)["flash_at_s"])
		var got: float = _flash_delay(d, idx)
		assert_true(got >= 0.0, "pasada %d: el fogonazo sale (%s)" % [pass_i, got])
		assert_true(absf(got - want) <= FRAME_S, "pasada %d: fogonazo a %.3f s, pedido %.3f s (+-1 frame)" % [pass_i, got, want])
		d.abort()  # R: el plano se corta con el fogonazo a medias
		assert_false(d._flash.visible, "pasada %d: abort apaga el fogonazo" % pass_i)
		assert_eq(d._flash_at_s, -1.0, "pasada %d: abort cancela el retraso pendiente" % pass_i)
		assert_false(GameState.is_cine, "pasada %d: abort suelta is_cine" % pass_i)
	d.free()
	GameState.set_cine(false)
