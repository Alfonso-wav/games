extends RefCounted
## T-137: derrota real con cine. Pisa una mina y captura el plano de la losa a 0,1 s y ~1 s tras la explosión.
## Reutiliza el montaje de t037_a14qq_plant (espera a la apertura, semilla 11, primer sondeo en 5,5).

func run(runner: SceneTree, main: Node, out_dir: String) -> void:
	var gs: Node = runner.root.get_node("GameState")
	var board: Node = main.get_node("World/Board")
	var dirs: Array = main.find_children("*", "CineDirector", true, false)
	var waited: float = 0.0
	while not dirs.is_empty() and dirs[0].state != dirs[0].State.DONE and waited < 90.0:
		await runner.seconds(1.0)
		waited += 1.0
	print("PLAY cine_wait_s=", waited)
	if gs.is_paused:
		gs.set_paused(false)
	gs.config.debug_seed = 11
	gs.new_round()
	await runner.frames(10)
	board.resolve_probe(Vector2i(5, 5))
	await runner.seconds(2.0)
	var mine := Vector2i(-1, -1)
	for r: int in 10:
		for c: int in 10:
			if mine.x < 0 and board.model.is_mine(Vector2i(c, r)):
				mine = Vector2i(c, r)
	print("PLAY mine=", mine)
	var ends: Array = main.find_children("*", "CineEndDirector", true, false)
	var end: Node = ends[0]
	board.resolve_probe(mine)
	# Se sincroniza con el reloj del plano de la losa (no con el reloj de pared: el primer fotograma se atasca).
	while end._lead_left_s <= 0.0 or end._lead_left_s > end.defeat_lead_in_s - 0.1:
		await runner.frames(1)
	print("PLAY lead_left=", end._lead_left_s)
	await runner.shot("01_losa_0p1s", 0)
	while end._lead_left_s > end.defeat_lead_in_s - 1.0:
		await runner.frames(1)
	print("PLAY lead_left=", end._lead_left_s)
	await runner.shot("02_humo_1s", 0)
	while end._lead_left_s > 0.0:
		await runner.frames(1)
	await runner.frames(3)
	print("PLAY tras el plano: shot_idx=", end._shot, " camara=", main.get_viewport().get_camera_3d().get_path())
