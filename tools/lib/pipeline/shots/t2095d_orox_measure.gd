extends RefCounted
## T-209.5d: medidas de Orox v3 (M4-M6, moire, luz EyeContact on/off, escala) en el juego real (dark_room + camara de juego). Capturas a 3,2 m, 4,5 m y cerca (moire).
## Variables: T2095C_TAG (sufijo de los nombres). Mide, no retoca.
const CELL := Vector2i(5, 5)
func run(runner: SceneTree, main: Node, out_dir: String) -> void:
	var tag: String = OS.get_environment("T2095C_TAG")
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
	t.open(4, gs.config.number_colors.get(4, Color.BLACK))
	var tpos: Vector3 = t.global_position
	await runner.seconds(2.5)
	var cam: Camera3D = main.get_viewport().get_camera_3d()
	var rig: Node = main.get_node("%CameraRig")
	rig.set_process(false)
	rig.set_physics_process(false)
	mole.global_position = tpos + Vector3(1.0, 0, 0)
	await runner.seconds(1.0)
	var ey: Array = main.find_children("orox_eye_*", "MeshInstance3D", true, false)
	var bd: MeshInstance3D = main.find_children("Orox_body", "MeshInstance3D", true, false)[0]
	var m: Vector3 = Vector3.ZERO
	for e: MeshInstance3D in ey:
		m += e.global_transform * e.get_aabb().get_center()
	m /= ey.size()
	var bc: Vector3 = bd.global_transform * bd.get_aabb().get_center()
	var f: Vector3 = Vector3(m.x - bc.x, 0.0, m.z - bc.z)
	mole.rotation.y -= atan2(f.x, f.z)
	await runner.seconds(1.0)
	var mid: Vector3 = Vector3.ZERO
	for e: MeshInstance3D in ey:
		mid += e.global_transform * e.get_aabb().get_center()
	mid /= ey.size()
	print("T2095C fov=", cam.fov, " eyes=", ey.size(), " mid=", mid)
	for e: MeshInstance3D in ey:
		for i in e.mesh.get_surface_count():
			print("T2095C eye ", e.name, " ", e.get_active_material(i))
	for b: MeshInstance3D in bd.get_parent().find_children("*", "MeshInstance3D", true, false):
		for i in b.mesh.get_surface_count():
			var mt := b.get_active_material(i)
			print("T2095C mat ", b.name, " s", i, " ", mt.resource_name if mt else "null", " ", mt.get_class() if mt else "")
	var ctrl: Node = main.find_children("*", "OroxEyeController", true, false)[0]
	var tics: Array = main.find_children("*", "OroxEyeTic", true, false)
	ctrl.enabled = false
	ctrl.set_process(false)
	board.set_process(false)
	if not tics.is_empty():
		tics[0].set_process(false)
	if ctrl.get_state() != &"idle":
		ctrl.set_state(&"idle")
		for i: int in 30:
			ctrl.step(0.1)
	ctrl.set_pulse_enabled(true, true)
	ctrl._phase = 0.0
	t._glyph_time = 10.0
	t._glyph.rotation.y = 0.7
	for i: int in 12:
		ctrl.step(0.1)
	for e: MeshInstance3D in ey:
		var ab := e.get_aabb()
		var cc: Vector3 = ab.get_center()
		print("T2095C aabb ", e.name, " pos=", ab.position, " size=", ab.size, " skin=", e.skin != null, " skel=", e.get_skeleton_path(), " basis.z(global)=", e.global_transform.basis.z.normalized(), " scale=", e.global_transform.basis.get_scale(), " to_cam=", (cam.global_position - e.global_transform * cc).normalized())
		var mm: Mesh = e.mesh
		var arr = mm.surface_get_arrays(0)
		var vs: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
		var mx := Vector3(-1e9,-1e9,-1e9)
		var mn := Vector3(1e9,1e9,1e9)
		var cen := Vector3.ZERO
		for v in vs:
			mx = mx.max(v); mn = mn.min(v); cen += v
		cen /= vs.size()
		print("T2095C verts n=", vs.size(), " min=", mn, " max=", mx, " cen=", cen)
	var tic0: Node = tics[0] if not tics.is_empty() else null
	print("T2095C diag driving=", ctrl.is_driving() if ctrl.has_method("is_driving") else "n/a", " bind_empty=", ctrl.get("last_bind_empty"), " tic=", tic0, " tic.eyes=", (tic0.get("_eyes").size() if tic0 and tic0.get("_eyes") != null else -1))
	for e: MeshInstance3D in ey:
		for i in e.mesh.get_surface_count():
			var am := e.get_active_material(i)
			if am is ShaderMaterial:
				print("T2095C sm ", e.name, " s", i, " iris=", am.get_shader_parameter("iris_energy"), " core=", am.get_shader_parameter("core_energy"), " scale=", am.get_shader_parameter("core_scale"))
	print("T2095C ctrl state=", ctrl.get_state(), " pulse_gain=", ctrl.pulse_gain())
	var target: Vector3 = mid * 0.5 + t._glyph.global_position * 0.5
	var lt: Light3D = main.find_children("EyeContact", "Light3D", true, false)[0]
	print("T2095D light energy=", lt.light_energy, " cull=", lt.light_cull_mask, " range=", lt.omni_range, " visible=", lt.visible, " ctrl_lights=", ctrl._lights.size(), " tic_lights=", tic0.get_lights().size() if tic0 else -1)
	var ob: Node = bd.get_parent()
	var meshes: Array = ob.find_children("*", "MeshInstance3D", true, false)
	for mi: MeshInstance3D in meshes:
		print("T2095D layers ", mi.name, " ", mi.layers)
	print("T2095D floor layers ", t.get_class(), " ", (t.find_children("*", "MeshInstance3D", true, false)[0].layers if not t.find_children("*", "MeshInstance3D", true, false).is_empty() else -1))
	var d: float = 3.2
	cam.global_position = mid + Vector3(0, 0.55, 1.0).normalized() * d
	cam.look_at(target, Vector3.UP)
	await runner.shot("on_d32" + tag, 6)
	lt.visible = false
	await runner.shot("off_d32" + tag, 6)
	lt.visible = true
	mole.visible = false
	await runner.shot("base_d32" + tag, 6)
	mole.visible = true
	var red := StandardMaterial3D.new()
	red.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	red.albedo_color = Color(0, 1, 0)
	var mag := StandardMaterial3D.new()
	mag.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mag.albedo_color = Color(1, 0, 1)
	for mi: MeshInstance3D in meshes:
		mi.visible = not String(mi.name).to_lower().begins_with("orox_cornea")
		mi.material_override = red if String(mi.name).to_lower().begins_with("orox_eye") else mag
	var glow_prev: bool = true
	await runner.shot("mask_d32" + tag, 4)
	for mi: MeshInstance3D in meshes:
		mi.visible = true
		mi.material_override = null
	# espalda: Orox de espaldas a la camara, misma camara
	mole.rotation.y += PI
	await runner.seconds(0.5)
	await runner.shot("back_on_d32" + tag, 6)
	for mi: MeshInstance3D in meshes:
		mi.visible = not String(mi.name).to_lower().begins_with("orox_cornea")
		mi.material_override = red if String(mi.name).to_lower().begins_with("orox_eye") else mag
	await runner.shot("back_mask_d32" + tag, 4)
	for mi: MeshInstance3D in meshes:
		mi.visible = true
		mi.material_override = null
	mole.rotation.y -= PI
	await runner.seconds(0.5)
	cam.global_position = mid + Vector3(0, 0.55, 1.0).normalized() * 4.5
	cam.look_at(target, Vector3.UP)
	await runner.shot("on_d45" + tag, 6)
	var bb: Vector3 = bd.global_transform * bd.get_aabb().get_center()
	cam.fov = 30.0
	cam.global_position = bb + Vector3(0.5, 0.4, 1.0).normalized() * 2.0
	cam.look_at(bb, Vector3.UP)
	await runner.shot("close_on" + tag, 6)
	# comportamiento del controlador sobre la luz
	ctrl.set_process(false)
	for st: StringName in [&"idle", &"walk", &"run", &"probe", &"flag"]:
		ctrl.set_state(st)
		for i: int in 40:
			ctrl.step(0.1)
		var es: Array = []
		for i: int in 12:
			ctrl.step(0.1)
			es.append(snappedf(lt.light_energy, 0.001))
		print("T2095D state=", st, " light_energy(12 steps)=", es)
