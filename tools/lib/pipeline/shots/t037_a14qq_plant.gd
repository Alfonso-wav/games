extends RefCounted
## T-037.A14qq: partida real con flag v5 encendido. Tento planta el mastil (camino real _try_flag).
## Una captura: 01_plant_v5 (a mitad del gesto). Reutiliza el montaje de t023_minesweeper3d (L-012).

func run(runner: SceneTree, main: Node, out_dir: String) -> void:
	var gs: Node = runner.root.get_node("GameState")
	var board: Node = main.get_node("World/Board")
	var mole: Node3D = main.get_node("World/Mole")
	var cam: Node = main.get_node("World/CameraRig")
	# La apertura es un cine real: se espera a que acabe (State.DONE) antes de jugar.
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
	if gs.is_paused:
		gs.set_paused(false)
	var geo = mole._geometry
	var stand := Vector2i(-1, -1)
	for r: int in 10:
		for c: int in 10:
			var o := Vector2i(c, r)
			var t: Vector2i = geo.target_cell(o, 0)
			if board.get_tile_state(o) == 2 and geo.is_in_bounds(t) and board.get_tile_state(t) == 0 and stand.x < 0:
				stand = o
	print("PLAY flag_v5=", mole._flag_v5, " stand=", stand)
	var w: Vector3 = geo.cell_to_world(stand)
	mole.global_position = Vector3(w.x, 0.05, w.z)
	mole.facing_sector = 0
	mole.facing_deg = 0.0
	await runner.frames(6)
	var tgt: Vector2i = mole._target_cell
	mole._try_flag()
	print("PLAY flag_try target=", tgt, " state_before=", board.get_tile_state(tgt))
	await runner.seconds(0.7)
	var marker := Node3D.new()
	main.add_child(marker)
	marker.global_position = mole.global_position
	cam.yaw_deg = 60.0
	cam.pitch_deg = 28.0
	cam.distance_m = 5.0
	cam._target_distance_m = 5.0
	cam.target = marker
	await runner.shot("01_plant_v5", 12)
	await runner.seconds(1.5)
	print("PLAY after state=", board.get_tile_state(tgt), " mast_world=", mole.mast_world, " flags=", board.model.get_flag_count())
