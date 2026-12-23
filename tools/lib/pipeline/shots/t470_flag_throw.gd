extends RefCounted
## T-470: flag_throw con clip: sacar, suelta (f7, bandera sale de la mano), vuelo.
## El hitstop se alarga a 0,5 s SOLO en el escenario para poder fotografiarlo. Reentrante (cierra la intro, L-192).
## Necesita CONTACT_SHEET_IMPORT=1 (reimporta la copia) (la cache .godot sin reimportar no trae el clip flag_throw: has_clip=false, T-478).
## CONTACT_SHEET_IMPORT=1 python tools/lib/pipeline/contact_sheet.py game/tests/captures/T-470_flag_throw "v=@tools/lib/pipeline/shots/t470_flag_throw.gd" --cols 3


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
	# T-470: camara propia 3/4 a la altura del pecho + relleno SOLO en la captura (no toca escenas ni luz del juego).
	var dir: Vector3 = BoardGeometry.heading_to_direction(0.0)
	var right: Vector3 = dir.cross(Vector3.UP)
	var cam := Camera3D.new()
	main.add_child(cam)
	var focus: Vector3 = mole.global_position + Vector3.UP * 1.2 + dir * 0.5
	cam.fov = 55.0
	cam.global_position = mole.global_position + Vector3.UP * 1.3 + right * -2.0 + dir * 1.0
	cam.look_at(focus, Vector3.UP)
	cam.make_current()
	var fill := OmniLight3D.new()
	main.add_child(fill)
	fill.global_position = cam.global_position + Vector3.UP * 0.5
	fill.omni_range = 10.0
	fill.light_energy = 85.0
	fill.light_color = Color(1.0, 0.92, 0.82)
	var base_fov: float = rig._camera.fov
	var section: Dictionary = gs.config.get_section("mole")
	section["flag_throw_hitstop_s"] = 0.5
	mole._ft["flag_throw_hitstop_s"] = 0.5
	mole._try_flag()
	await runner.seconds(0.1)
	await runner.shot("01_sacar", 0)
	var guard: int = 0
	while not mole._throw_released and guard < 300:
		await runner.frames(1)
		guard += 1
	await runner.shot("02_suelta", 0)
	# Vuelo: espera a que haya proyectil y a la mitad real de la trayectoria (_throw_t / _throw_time_s).
	guard = 0
	while not mole.has_projectile() and guard < 300:
		await runner.frames(1)
		guard += 1
	var half: float = mole._throw_time_s * 0.5
	guard = 0
	while mole.has_projectile() and mole._throw_t < half and guard < 600:
		await runner.frames(1)
		guard += 1
	await runner.shot("03_vuelo", 0)
	cam.current = false
	rig._camera.make_current()
	cam.queue_free()
	fill.queue_free()
	await runner.frames(2)
