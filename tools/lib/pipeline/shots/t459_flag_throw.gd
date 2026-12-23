extends RefCounted
## T-459: flag_throw con clip: sacar, suelta (f7, bandera sale de la mano), vuelo.
## El hitstop se alarga a 0,5 s SOLO en el escenario para poder fotografiarlo. Reentrante (cierra la intro, L-192).
## python tools/lib/pipeline/contact_sheet.py game/tests/captures/T-459_flag_throw "v=@tools/lib/pipeline/shots/t459_flag_throw.gd" --cols 3


func run(runner: SceneTree, main: Node, _out_dir: String) -> void:
	var gs: Node = runner.root.get_node("GameState")
	var board: Node = main.get_node("World/Board")
	var mole: Node3D = main.get_node("World/Mole")
	var rig: Node = main.get_node("World/CameraRig")
	var dirs: Array = main.find_children("*", "CineDirector", true, false)
	if not dirs.is_empty() and dirs[0].state != dirs[0].State.DONE:
		dirs[0]._end_opening()
		dirs[0]._finish()
	await runner.seconds(0.5)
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
	var w: Vector3 = geo.cell_to_world(stand)
	mole.global_position = Vector3(w.x, 0.05, w.z)
	mole.facing_sector = 0
	mole.facing_deg = 0.0
	await runner.frames(6)
	var tgt: Vector2i = mole._target_cell
	var base_fov: float = rig._camera.fov
	var section: Dictionary = gs.config.get_section("mole")
	section["flag_throw_hitstop_s"] = 0.5
	mole._ft["flag_throw_hitstop_s"] = 0.5
	print("T413 target=", tgt, " base_fov=", base_fov, " state=", board.get_tile_state(tgt))
	mole._try_flag()
	print("T459 clip=", mole._throw_use_clip, " hide_on=", mole._ft.get("flag_quiver_hide_on"))
	await runner.seconds(0.1)
	await runner.shot("01_sacar", 0)
	var guard: int = 0
	while not mole._throw_released and guard < 300:
		await runner.frames(1)
		guard += 1
	print("T459 respaldo=", mole.throws_release_fallback, " origen=", mole._throw_a, " quiver_vis=", mole.quiver_visible_count())
	await runner.shot("02_suelta", 0)
	await runner.seconds(0.1)
	await runner.shot("03_vuelo", 0)
