extends RefCounted
## T-413: lanzamiento de bandera a camara de juego. Seis vistas: sacar, soltar, vuelo, impacto (hitstop), polvo, oscilando.
## El hitstop se alarga a 0,5 s SOLO en el escenario para poder fotografiarlo. Reentrante (cierra la intro, L-192).
## python tools/lib/pipeline/contact_sheet.py game/tests/captures/T-392/T-413_contacto "v=@tools/lib/pipeline/shots/t413_flag_throw.gd" --cols 3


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
	await runner.seconds(0.12)
	await runner.shot("01_sacar", 0)
	var guard: int = 0
	while not mole._throw_released and guard < 300:
		await runner.frames(1)
		guard += 1
	var _fwd: Vector3 = -mole._visual.global_transform.basis.z
	var _rt: Vector3 = _fwd.cross(Vector3.UP)
	print("T413 lado_origen=", (mole._throw_a - mole.global_position).dot(_rt), " (+ = derecha de Tento)")
	await runner.shot("02_soltar", 0)
	await runner.seconds(0.15)
	await runner.shot("03_vuelo", 0)
	guard = 0
	while mole._stick_cell == Vector2i(-1000, -1000) and guard < 300:
		await runner.frames(1)
		guard += 1
	await runner.frames(2)
	print("T413 fov_en_hitstop=", rig._camera.fov, " kick_offset=", rig._kick_offset.length())
	await runner.shot("04_impacto", 0)
	await runner.seconds(0.6)
	await runner.shot("05_polvo", 0)
	await runner.seconds(0.15)
	await runner.shot("06_oscila", 0)
	await runner.seconds(1.0)
	print("T413 fov_final=", rig._camera.fov, " igual=", rig._camera.fov == base_fov, " flagged=", board.get_tile_state(tgt))
