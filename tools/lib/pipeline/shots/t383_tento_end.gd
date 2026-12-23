extends RefCounted
## T-383 fase 2: derrota de Tento (caida y bucle) y primera victoria (lata y libro CRT). Reentrante:
## cierra la intro si no esta en DONE (L-192), fuerza primera victoria y restaura KEY_CHIP_SHOWN.
## python tools/lib/pipeline/godot_shoot.py tools/lib/pipeline/shots/t383_tento_end.gd <salida> --res 1280x720


func run(runner: SceneTree, main: Node, _out_dir: String) -> void:
	var gs: Node = runner.root.get_node("GameState")
	var dirs: Array = main.find_children("*", "CineDirector", true, false)
	if not dirs.is_empty():
		var d: Node = dirs[0]
		if d.state != d.State.DONE:
			d._end_opening()
			d._finish()
	await runner.seconds(0.5)
	if gs.is_paused:
		gs.set_paused(false)
	await runner.seconds(0.5)
	var board: Node = main.get_node("World/Board")
	gs.config.debug_seed = 11
	gs.new_round()
	await runner.frames(10)
	board.resolve_probe(Vector2i(5, 5))
	await runner.seconds(1.0)
	var mine := Vector2i(-1, -1)
	for r: int in 10:
		for c: int in 10:
			if mine.x < 0 and board.model.is_mine(Vector2i(c, r)):
				mine = Vector2i(c, r)
	board.resolve_probe(mine)
	for i: int in 8:
		await runner.seconds(0.5)
		await runner.shot("lose_%02d" % i, 0)
	# R y victoria: primera vez
	var prev: bool = UserPrefs.get_bool(UserPrefs.SECTION_PROGRESS, UserPrefs.KEY_CHIP_SHOWN, false)
	UserPrefs.set_bool(UserPrefs.SECTION_PROGRESS, UserPrefs.KEY_CHIP_SHOWN, false)
	gs.new_round()
	await runner.seconds(1.0)
	gs.win()
	for i: int in 14:
		await runner.seconds(0.5)
		await runner.shot("win_%02d" % i, 0)
	UserPrefs.set_bool(UserPrefs.SECTION_PROGRESS, UserPrefs.KEY_CHIP_SHOWN, prev)
