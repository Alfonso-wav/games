extends RefCounted
## T-114e: píxel LED (dy_emissive_glyph v7). Abre 1-8 en una fila con Tile.open (camino real) y captura:
## game_cam (cámara de juego tal cual), near_6_8 (~1 m, celdas y celda muerta forzada en el 8) y far_6m.
## Prints "T114E" con posiciones en pantalla para medir L* y el par 6/8.

func run(runner: SceneTree, main: Node, out_dir: String) -> void:
	var gs: Node = runner.root.get_node("GameState")
	var board: Node = main.get_node("World/Board")
	var dirs: Array = main.find_children("*", "CineDirector", true, false)
	var waited: float = 0.0
	while not dirs.is_empty() and dirs[0].state != dirs[0].State.DONE and waited < 90.0:
		await runner.seconds(1.0)
		waited += 1.0
	if gs.is_paused:
		gs.set_paused(false)
	gs.new_round()
	await runner.seconds(1.0)
	var gc: Camera3D = main.get_viewport().get_camera_3d()
	var tiles: Dictionary = board._tiles
	var row: int = 5
	var list: Array = []
	for n: int in range(1, 9):
		var t = tiles[Vector2i(n, row)]
		t._glyph_spin_min = 0.0
		t._glyph_spin_extra = 0.0
		t.open(n, gs.config.number_colors.get(n, Color.BLACK))
		list.append(t)
	# Celda muerta forzada en el centro del 8 (id 0,0) para verla en la captura.
	for f: MeshInstance3D in list[7]._glyph_faces:
		f.set_instance_shader_parameter(&"dead_cell", Vector2(0.0, 0.0))
	await runner.seconds(2.5)
	var mo: ShaderMaterial = list[7]._glyph_faces[0].material_override
	print("T114E mat cell=", mo.get_shader_parameter(&"use_cell_mask"), " cell_m=", mo.get_shader_parameter(&"cell_m"), " core=", mo.get_shader_parameter(&"core_whiten"))
	await runner.frames(6)
	await runner.shot("game_cam", 2)
	for n: int in 8:
		print("T114E gamecam n=", n + 1, " ", gc.unproject_position(list[n]._glyph.global_position))
	var cam: Camera3D = gc.duplicate()
	runner.root.add_child(cam)
	cam.make_current()
	var m68: Vector3 = (list[5]._glyph.global_position + list[7]._glyph.global_position) * 0.5
	var p8: Vector3 = list[7]._glyph.global_position
	for pair: Array in [["near_8_1m", 1.0, 40.0, p8], ["pair_6_8", 4.0, 60.0, m68], ["far_6m", 6.0, 70.0, m68]]:
		cam.fov = pair[2]
		cam.global_position = pair[3] + Vector3(0, 0.15, pair[1])
		cam.look_at(pair[3], Vector3.UP)
		for t in list:
			var d: Vector3 = cam.global_position - t._glyph.global_position
			t._glyph.rotation.y = atan2(d.x, d.z)
		await runner.frames(6)
		await runner.shot(pair[0], 2)
		for n: int in [5, 6, 7]:
			print("T114E ", pair[0], " n=", n + 1, " ", cam.unproject_position(list[n]._glyph.global_position))
