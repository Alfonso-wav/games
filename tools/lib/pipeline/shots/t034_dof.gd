extends RefCounted
## Escenario de godot_shoot (T-034): borde lejano del tablero a zoom 6, 10 y 14 m con el DOF atado a la
## profundidad real del borde. Pivote cerca del borde norte para que se vea a los tres zooms.
## Imprime «DOF zoom depth start» por captura. Uso: godot_shoot.py <este.gd> <salida> --res 1280x720

func run(runner: SceneTree, main: Node, out_dir: String) -> void:
	var gs: Node = runner.root.get_node("GameState")
	if gs.is_paused:
		gs.set_paused(false)
	gs.config.debug_seed = 11
	gs.new_round()
	await runner.frames(10)
	var cam: CameraRig = main.get_node("World/CameraRig")
	var marker := Node3D.new()
	main.add_child(marker)
	marker.global_position = Vector3(10, -0.5, -14)
	cam.target = marker
	cam.yaw_deg = 0.0
	cam.pitch_deg = 45.0
	for zoom: int in [6, 10, 14]:
		cam.set_distance_now(float(zoom))
		await runner.frames(5)
		var attrs := cam.get_node("Yaw/Pitch/Camera").attributes as CameraAttributesPractical
		var corners: Array[Vector3] = CameraRig.board_footprint_corners(10, 10, 2.0, 0.3)
		var depth: float = CameraRig.far_edge_depth_m(cam.get_node("Yaw/Pitch/Camera").global_transform, corners)
		print("DOF zoom=", zoom, " depth=", depth, " start=", attrs.dof_blur_far_distance)
		await runner.shot("zoom%02d_far_edge" % zoom, 15)
	# Caso de T-033: pivote en la plataforma de salida (9, 0, 1), zoom 14 m, borde lejano a ~29,6 m.
	marker.global_position = Vector3(9, 0.05, 1)
	cam.set_distance_now(14.0)
	await runner.frames(5)
	var cam_node: Camera3D = cam.get_node("Yaw/Pitch/Camera")
	var corners2: Array[Vector3] = CameraRig.board_footprint_corners(10, 10, 2.0, 0.3)
	var a2 := cam_node.attributes as CameraAttributesPractical
	print("DOF start_pose zoom=14 depth=", CameraRig.far_edge_depth_m(cam_node.global_transform, corners2), " start=", a2.dof_blur_far_distance)
	await runner.shot("zoom14_start_pose", 15)
