extends RefCounted
## T-114d: fila de numeros 1-8 con sus number_colors reales (solo mide; no cambia nada del juego).
## Abre 8 losas contiguas con Tile.open(n, color) (camino real), congela el giro y las orienta a camara.
## Salidas: row_1_8, close_1_8 (cerca) + prints "T114D n sx sy" con la posicion en pantalla de cada cifra.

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
	print("T114D gamecam pos=", gc.global_position, " rot=", gc.global_rotation_degrees, " fov=", gc.fov)
	var tiles: Dictionary = board._tiles
	var row: int = 5
	var list: Array = []
	for n: int in range(1, 9):
		var t = tiles[Vector2i(n, row)]
		t._glyph_spin_min = 0.0
		t._glyph_spin_extra = 0.0
		t.open(n, gs.config.number_colors.get(n, Color.BLACK))
		list.append(t)
		print("T114D color n=", n, " ", gs.config.number_colors.get(n, Color.BLACK).to_html(false))
	await runner.seconds(2.5)
	var mid: Vector3 = (list[0].global_position + list[7].global_position) * 0.5
	var cam: Camera3D = gc.duplicate()
	runner.root.add_child(cam)
	cam.fov = 75.0
	cam.global_position = mid + Vector3(0, 2.6, 8.5)
	cam.look_at(mid + Vector3(0, 1.2, 0), Vector3.UP)
	cam.make_current()
	for t in list:
		var g: Node3D = t._glyph
		var d: Vector3 = cam.global_position - g.global_position
		g.rotation.y = atan2(d.x, d.z)
	await runner.frames(6)
	await runner.shot("row_1_8", 2)
	for n: int in 8:
		var p: Vector2 = cam.unproject_position(list[n]._glyph.global_position)
		print("T114D pos n=", n + 1, " ", p)
	# Cerca: 6 y 8 juntos, a unos 2,3 m.
	var m68: Vector3 = (list[5]._glyph.global_position + list[7]._glyph.global_position) * 0.5
	cam.global_position = m68 + Vector3(0, 0.5, 4.6)
	cam.look_at(m68, Vector3.UP)
	cam.fov = 50.0
	for t in list:
		var g2: Node3D = t._glyph
		var d2: Vector3 = cam.global_position - g2.global_position
		g2.rotation.y = atan2(d2.x, d2.z)
	await runner.frames(6)
	await runner.shot("close_6_7_8", 2)
	for n: int in [5, 6, 7]:
		print("T114D posclose n=", n + 1, " ", cam.unproject_position(list[n]._glyph.global_position))
