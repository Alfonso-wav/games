extends RefCounted
## T-483: lata can_0417 en el cobro de la primera victoria: t = 1,5 / 2,0 / 2,7 / 3,4 s y medidas (I2-I6, I10).
## Camara 3/4 cercana (la lata mide 0,17 m), SIN luz anadida: solo la luz real de la escena.
## CONTACT_SHEET_IMPORT=1 python tools/lib/pipeline/contact_sheet.py game/tests/captures/T-483_can_0417 "v=@tools/lib/pipeline/shots/t483_can_0417.gd" --cols 2


func run(runner: SceneTree, main: Node, _out_dir: String) -> void:
	var gs: Node = runner.root.get_node("GameState")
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
	var cs: Node = mole.can_scene
	UserPrefs.set_bool(UserPrefs.SECTION_PROGRESS, UserPrefs.KEY_CHIP_SHOWN, false)
	var dir: Vector3 = BoardGeometry.heading_to_direction(0.0)
	var ok: bool = cs.start(mole.global_position, dir)
	print("T483 start=", ok)
	var right: Vector3 = dir.cross(Vector3.UP)
	var cam := Camera3D.new()
	main.add_child(cam)
	cam.fov = 35.0
	var times: Array = [1.5, 2.0, 2.7, 3.4]
	var names: Array = ["01_t1.5", "02_t2.0", "03_t2.7", "04_t3.4"]
	for i: int in 4:
		var guard: int = 0
		while cs._t < float(times[i]) and guard < 1500:
			await runner.frames(1)
			guard += 1
		var h: Node3D = cs.hook
		if h == null:
			print("T483 hook null at ", times[i])
			continue
		var can: Node3D = h.get_node_or_null("Can0417")
		if can != null:
			var aabb: AABB = _aabb(can)
			print("T483 t=", times[i], " children=", h.get_children().map(func(n): return n.name), " scale=", can.scale, " rotY=", can.rotation.y, " rotX_deg=", rad_to_deg(can.rotation.x), " pivot=", cs._can_pivot, " pos=", can.position, " aabb_h=", aabb.size.y, " lid=", cs._lid_node != null)
			if cs._lid_node != null:
				print("T483 lidrotx_deg=", rad_to_deg(cs._lid_node.rotation.x))
			var c: Vector3 = can.global_position + Vector3.UP * 0.09
			cam.global_position = c + right * -0.18 + dir * 0.50 + Vector3.UP * 0.10
			cam.look_at(c, Vector3.UP)
			cam.make_current()
		await runner.shot(String(names[i]), 2)
	print("T483 can_scene children after: ", cs.get_children().map(func(n): return n.name))
	cs.reset()
	await runner.frames(3)
	print("T483 after reset children: ", cs.get_children().size(), " hook=", cs.hook)
	cam.current = false
	rig._camera.make_current()
	cam.queue_free()


func _aabb(n: Node3D) -> AABB:
	var out := AABB()
	var first := true
	for m in n.find_children("*", "MeshInstance3D", true, false):
		var mi: MeshInstance3D = m
		var a: AABB = mi.global_transform * mi.get_aabb()
		out = a if first else out.merge(a)
		first = false
	return out
