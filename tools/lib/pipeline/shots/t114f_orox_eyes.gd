extends RefCounted
## T-114f: ojos de Orox con emision 3,6 (T-213). 3 vistas: game_cam (camara de juego), eyes_2m (2,2 m) y eyes_1m (1 m).

func run(runner: SceneTree, main: Node, out_dir: String) -> void:
	var gs: Node = runner.root.get_node("GameState")
	var dirs: Array = main.find_children("*", "CineDirector", true, false)
	var waited: float = 0.0
	while not dirs.is_empty() and dirs[0].state != dirs[0].State.DONE and waited < 90.0:
		await runner.seconds(1.0)
		waited += 1.0
	if gs.is_paused:
		gs.set_paused(false)
	gs.new_round()
	await runner.seconds(2.0)
	var gc: Camera3D = main.get_viewport().get_camera_3d()
	await runner.shot("game_cam", 2)
	var eyes: Array = main.find_children("Orox_eye*", "MeshInstance3D", true, false)
	var body: MeshInstance3D = main.find_children("Orox_body", "MeshInstance3D", true, false)[0]
	var mid: Vector3 = Vector3.ZERO
	for e: MeshInstance3D in eyes:
		mid += e.global_transform * e.get_aabb().get_center()
	mid /= eyes.size()
	var bc: Vector3 = body.global_transform * body.get_aabb().get_center()
	var fwd: Vector3 = Vector3(mid.x - bc.x, 0.0, mid.z - bc.z).normalized()
	var cam: Camera3D = gc.duplicate()
	runner.root.add_child(cam)
	for pair: Array in [["eyes_2m", 2.2], ["eyes_1m", 1.0]]:
		cam.global_position = mid + fwd * float(pair[1]) + Vector3(0, 0.2, 0)
		cam.look_at(mid, Vector3.UP)
		cam.make_current()
		await runner.frames(8)
		await runner.shot(pair[0], 2)
