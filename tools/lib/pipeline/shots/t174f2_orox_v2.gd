extends RefCounted
## T-174f2: Orox v2 en juego: camara de partida y primer plano de los ojos (override en surface 1).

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
	await runner.shot("game_cam", 4)
	var eyes: Array = main.find_children("Orox_eye*", "MeshInstance3D", true, false)
	for m: Node in eyes:
		var mi: MeshInstance3D = m
		for s: int in mi.mesh.get_surface_count():
			var mat: Material = mi.get_active_material(s)
			print("T174 ", mi.name, " surf", s, " ", mat.resource_name if mat else "null", " ", mat.emission if mat is BaseMaterial3D else "")
	var body: MeshInstance3D = main.find_children("Orox_body", "MeshInstance3D", true, false)[0]
	var mid: Vector3 = Vector3.ZERO
	for e: MeshInstance3D in eyes:
		mid += e.global_transform * e.get_aabb().get_center()
	mid /= eyes.size()
	var bc: Vector3 = body.global_transform * body.get_aabb().get_center()
	var fwd: Vector3 = Vector3(mid.x - bc.x, 0.0, mid.z - bc.z).normalized()
	var cam2: Camera3D = main.get_viewport().get_camera_3d().duplicate()
	runner.root.add_child(cam2)
	cam2.global_position = mid + fwd * 1.6 + Vector3(0, 0.2, 0)
	cam2.look_at(mid, Vector3.UP)
	cam2.make_current()
	await runner.frames(8)
	await runner.shot("eyes", 4)
