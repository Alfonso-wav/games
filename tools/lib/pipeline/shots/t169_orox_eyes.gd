extends RefCounted
## T-169: ojos de Orox en partida (camara de juego). Imprime la posicion en pantalla de cada ojo para medir color.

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
	var cam: Camera3D = main.get_viewport().get_camera_3d()
	print("EYE cam=", cam.get_path())
	var eyes: Array = main.find_children("Orox_eye*", "MeshInstance3D", true, false)
	var body: MeshInstance3D = main.find_children("Orox_body", "MeshInstance3D", true, false)[0]
	var mid: Vector3 = Vector3.ZERO
	for e: MeshInstance3D in eyes:
		mid += e.global_transform * e.get_aabb().get_center()
	mid /= eyes.size()
	var bc: Vector3 = body.global_transform * body.get_aabb().get_center()
	var fwd: Vector3 = Vector3(mid.x - bc.x, 0.0, mid.z - bc.z).normalized()
	var cam2: Camera3D = cam.duplicate()
	runner.root.add_child(cam2)
	cam2.global_position = mid + fwd * 2.2 + Vector3(0, 0.25, 0)
	cam2.look_at(mid, Vector3.UP)
	cam2.make_current()
	await runner.frames(8)
	cam = cam2
	for m: Node in main.find_children("Orox_eye*", "MeshInstance3D", true, false):
		var mi: MeshInstance3D = m
		var c: Vector3 = mi.global_transform * mi.get_aabb().get_center()
		print("EYE ", mi.name, " screen=", cam.unproject_position(c), " behind=", cam.is_position_behind(c), " vis=", mi.is_visible_in_tree())
		for s: int in mi.mesh.get_surface_count():
			var mat: Material = mi.get_active_material(s)
			print("EYE   surf", s, " ", mat.resource_name if mat else "null", " ", mat.emission if mat is BaseMaterial3D else "")
	var sweep: String = OS.get_environment("EYE_SWEEP")
	if sweep == "":
		await runner.shot("eyes", 4)
		return
	# EYE_SWEEP="energia:r:g:b,energia:r:g:b" (emision lineal)
	var i: int = 0
	for item: String in sweep.split(","):
		var v: PackedStringArray = item.split(":")
		for e: MeshInstance3D in eyes:
			var mat: StandardMaterial3D = e.mesh.surface_get_material(0).duplicate()
			mat.emission_energy_multiplier = float(v[0])
			mat.emission = Color(float(v[1]), float(v[2]), float(v[3]))
			if v.size() > 4:
				mat.albedo_color = Color(float(v[4]), float(v[4]), float(v[4]))
			e.set_surface_override_material(0, mat)
		await runner.shot("sweep_%02d" % i, 6)
		print("EYE sweep ", i, " ", item)
		i += 1
