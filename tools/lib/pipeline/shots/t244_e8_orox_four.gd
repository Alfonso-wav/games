extends RefCounted
## T-244.3: hoja E8 (daltonismo). Orox junto a un 4 / atravesandolo / gemela sin Orox, camara a 3,2 m.
## Mide, no retoca: luz y look del juego tal cual. Imprime "T244" con posiciones en pantalla.

const CELL := Vector2i(5, 5)

func run(runner: SceneTree, main: Node, out_dir: String) -> void:
	var gs: Node = runner.root.get_node("GameState")
	var board: Node = main.get_node("World/Board")
	var mole: Node3D = main.get_node("%Mole")
	var dirs: Array = main.find_children("*", "CineDirector", true, false)
	var waited: float = 0.0
	while not dirs.is_empty() and dirs[0].state != dirs[0].State.DONE and waited < 90.0:
		await runner.seconds(1.0)
		waited += 1.0
	if gs.is_paused:
		gs.set_paused(false)
	gs.new_round()
	await runner.seconds(1.5)
	var t = board._tiles[CELL]
	t._glyph_spin_min = 0.0
	t._glyph_spin_extra = 0.0
	t._glyph_bob_amp_m = 0.0
	t.open(4, gs.config.number_colors.get(4, Color.BLACK))
	var tpos: Vector3 = t.global_position
	await runner.seconds(2.5)
	var gc: Camera3D = main.get_viewport().get_camera_3d()
	# La camara de juego (la del rig) se queda quieta y se coloca a 3,2 m: sin duplicar, mismo FOV y entorno.
	var rig: Node = main.get_node("%CameraRig")
	rig.set_process(false)
	rig.set_physics_process(false)
	var cam: Camera3D = gc
	print("T244 cam fov=", cam.fov, " env=", cam.environment, " viewport=", main.get_viewport().get_visible_rect().size)
	# A: Orox 1,0 m al lado del 4 (en X); B: encima; C: gemela de B/A sin Orox (visible=false).
	var sets: Array = [["A_next", Vector3(1.0, 0, 0), true], ["C_base_next", Vector3(1.0, 0, 0), false], ["B_through", Vector3.ZERO, true], ["D_base_through", Vector3.ZERO, false]]
	var cam_set: bool = false
	for s: Array in sets:
		mole.global_position = tpos + s[1]
		# Solo el visual de Orox (la rama del topo que contiene los ojos); el resto del topo sigue.
		var eye0: Node = main.find_children("Orox_eye*", "MeshInstance3D", true, false)[0]
		var vis: Node = eye0
		while vis.get_parent() != mole:
			vis = vis.get_parent()
		(vis as Node3D).visible = s[2]
		print("T244 hide branch=", vis.name, " visible=", s[2])
		await runner.seconds(1.0)
		if s[2]:
			# Orox de cara a la camara (0,+Z): gira el topo hasta que sus ojos miren a +Z.
			var ey: Array = main.find_children("Orox_eye*", "MeshInstance3D", true, false)
			var bd: MeshInstance3D = main.find_children("Orox_body", "MeshInstance3D", true, false)[0]
			var m: Vector3 = Vector3.ZERO
			for e: MeshInstance3D in ey:
				m += e.global_transform * e.get_aabb().get_center()
			m /= ey.size()
			var bc: Vector3 = bd.global_transform * bd.get_aabb().get_center()
			var f: Vector3 = Vector3(m.x - bc.x, 0.0, m.z - bc.z)
			print("T244 fwd0=", f.normalized(), " facing_deg=", mole.facing_deg)
			mole.rotation.y -= atan2(f.x, f.z)
			await runner.seconds(1.0)
		if not cam_set:
			# Camara fija: 3,2 m delante de la cabeza de Orox junto al 4, desde arriba (0,0.55,1).
			var eyes0: Array = main.find_children("Orox_eye*", "MeshInstance3D", true, false)
			var mid0: Vector3 = Vector3.ZERO
			for e: MeshInstance3D in eyes0:
				mid0 += e.global_transform * e.get_aabb().get_center()
			mid0 /= eyes0.size()
			var target: Vector3 = mid0 * 0.5 + t._glyph.global_position * 0.5
			cam.global_position = mid0 + Vector3(0, 0.55, 1.0).normalized() * 3.2
			cam.look_at(target, Vector3.UP)
			cam_set = true
		var d: Vector3 = cam.global_position - t._glyph.global_position
		t._glyph.rotation.y = atan2(d.x, d.z)
		await runner.frames(4)
		await runner.shot(s[0], 2)
		print("T244 dbg ", s[0], " vis=", t._glyph.visible, " transp=", t._glyph_transparency, " power=", t._glyph_power, " tento=", t._tento_fading, " near=", t._near_opacity, " gas=", t._glyph_gas_loss, " y=", t._glyph.global_position.y)
		print("T244 ", s[0], " glyph=", cam.unproject_position(t._glyph.global_position), " glyph_scale=", t._glyph.scale)
		if s[2]:
			for m: Node in main.find_children("Orox_eye*", "MeshInstance3D", true, false):
				var mi: MeshInstance3D = m
				var c: Vector3 = mi.global_transform * mi.get_aabb().get_center()
				print("T244 ", s[0], " ", mi.name, " screen=", cam.unproject_position(c), " dist=", cam.global_position.distance_to(c))
