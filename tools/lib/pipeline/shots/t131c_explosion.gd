extends RefCounted
## T-131c: derrota real; captura el plano de la losa a 0,05 s (fogonazo), 0,6 s y 1,3 s (humo) tras la explosion.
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
	var lead0: float = end._lead_left_s
	while lead0 <= 0.0:
		await runner.frames(1)
		lead0 = end._lead_left_s
	for spec: Array in [["01_fogonazo_0p05s", 0.05], ["02_losa_0p6s", 0.6], ["03_humo_1p3s", 1.3]]:
		while lead0 - end._lead_left_s < spec[1]:
			await runner.frames(1)
		print("PLAY t=", lead0 - end._lead_left_s, " ", spec[0])
		await runner.shot(spec[0], 0)
