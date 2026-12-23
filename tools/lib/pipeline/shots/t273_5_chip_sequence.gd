extends RefCounted
## T-273.5: secuencia del chip (gancho bajando, chip montado, piloto en pico y en minimo, con y sin glow) a camara de juego
## y a una vista cercana. Vuelca coords de pantalla del piloto y los ojos en screen.json y restaura el flag de UserPrefs.
## python tools/lib/pipeline/godot_shoot.py tools/lib/pipeline/shots/t273_5_chip_sequence.gd <salida> --res 1280x720 --import

var _out: Dictionary = {}


func _pilot_mesh(n: Node) -> MeshInstance3D:
	var mi: MeshInstance3D = n as MeshInstance3D
	if mi != null:
		for s in mi.get_surface_override_material_count():
			var m: Material = mi.get_surface_override_material(s)
			if m != null and m.resource_name.contains("accent"):
				return mi
	for c: Node in n.get_children():
		var r: MeshInstance3D = _pilot_mesh(c)
		if r != null:
			return r
	return null


func _mark(runner: SceneTree, key: String, cam: Camera3D, pos: Vector3) -> void:
	_out[key] = [cam.unproject_position(pos).x, cam.unproject_position(pos).y]


func run(runner: SceneTree, main: Node, out_dir: String) -> void:
	var was: bool = UserPrefs.get_bool(UserPrefs.SECTION_PROGRESS, UserPrefs.KEY_CHIP_SHOWN, false)
	UserPrefs.set_bool(UserPrefs.SECTION_PROGRESS, UserPrefs.KEY_CHIP_SHOWN, false)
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
	var cs: OroxChipScene = main.find_children("ChipScene", "", true, false)[0]
	var gc: Camera3D = main.get_viewport().get_camera_3d()
	var env: Environment = main.get_viewport().world_3d.environment
	if env == null:
		var we: Array = main.find_children("*", "WorldEnvironment", true, false)
		env = (we[0] as WorldEnvironment).environment if not we.is_empty() else null
	_out["glow"] = [env.glow_enabled, env.glow_intensity, env.glow_hdr_threshold] if env != null else []
	# Sin game_won: la cinematica de victoria mueve a Orox; se arranca el gancho a mano con su posicion real.
	await runner.frames(5)
	var eyes: Array = main.find_children("orox_eye*", "MeshInstance3D", true, false)
	var mole: Node3D = cs.get_parent() as Node3D
	var vis: Node3D = mole.get_node(^"Visual") as Node3D
	var fw: Vector3 = -vis.global_basis.z
	fw.y = 0.0
	fw = fw.normalized()
	# Hallazgo T-273.5: la cinematica teletransporta a Orox tras game_won; se re-ancla el gancho a la posicion real (ver informe).
	var hook0: Vector3 = cs._hook_target
	_out["start_ok"] = cs.start(mole.global_position, fw)
	var em0: Vector3 = Vector3.ZERO
	for e0: MeshInstance3D in eyes:
		em0 += e0.global_transform * e0.get_aabb().get_center()
	em0 /= maxf(eyes.size(), 1)
	var base: Vector3 = Vector3(em0.x, 0.0, em0.z)
	var ox: Node3D = mole.get_node_or_null(^"Visual/Pivot/Orox") as Node3D
	_out["dbg"] = {"fw": [fw.x, fw.z], "em0": [em0.x, em0.y, em0.z], "mole": [mole.global_position.x, mole.global_position.y, mole.global_position.z], "hook_before": [hook0.x, hook0.y, hook0.z], "hook_target": [cs._hook_target.x, cs._hook_target.y, cs._hook_target.z]}
	var fix: Camera3D = Camera3D.new()
	fix.near = 0.05
	fix.fov = 70.0
	main.get_viewport().add_child(fix)
	fix.global_position = base + fw * 1.3 + Vector3(0, 0.95, 0)
	fix.look_at(base + Vector3(0, 0.9, 0), Vector3.UP)
	fix.make_current()
	gc = fix
	var did: Dictionary = {}
	var t: float = 0.0
	while t < 12.0 and not did.has("min"):
		await runner.frames(1)
		fix.make_current()
		t += 1.0 / 60.0
		if cs.stage == OroxChipScene.Stage.DESCEND and cs._t >= 0.5 and not did.has("hook"):
			did["hook"] = true
			fix.make_current()
			await runner.shot("hook", 2)
		if cs.mounted_chip != null:
			var pm: MeshInstance3D = _pilot_mesh(cs.mounted_chip)
			if pm == null:
				continue
			var pc: Vector3 = pm.global_transform * pm.get_aabb().get_center()
			if not _out.has("chipdbg"):
				var ch: Node3D = cs.mounted_chip as Node3D
				var bs: Basis = ch.global_basis
				var pl: Vector3 = ch.global_transform.affine_inverse() * pc
				_out["chipdbg"] = {"chip_pos": [ch.global_position.x, ch.global_position.y, ch.global_position.z], "chip_x": [bs.x.x, bs.x.y, bs.x.z], "chip_y": [bs.y.x, bs.y.y, bs.y.z], "chip_z": [bs.z.x, bs.z.y, bs.z.z], "pilot_local": [pl.x, pl.y, pl.z], "par": str(ch.get_parent().get_path())}
			if cs._pilot_t >= 0.8 and not did.has("mounted"):
				did["mounted"] = true
				fix.make_current()
				await runner.shot("mounted", 2)
			if cs._pilot_t >= 1.075 and not did.has("peak"):
				did["peak"] = true
				_out["pilot_energy_peak"] = cs.pilot_energy(cs._pilot_t)
				_mark(runner, "pilot", gc, pc)
				var em: Vector3 = Vector3.ZERO
				for e: MeshInstance3D in eyes:
					em += e.global_transform * e.get_aabb().get_center()
				if not eyes.is_empty():
					em /= eyes.size()
					_mark(runner, "eyes", gc, em)
					_mark(runner, "eye_L", gc, eyes[0].global_transform * eyes[0].get_aabb().get_center())
				_out["pilot_world"] = [pc.x, pc.y, pc.z]
				_out["cam_world"] = [gc.global_position.x, gc.global_position.y, gc.global_position.z]
				fix.make_current()
				await runner.shot("peak", 2)
				# sin glow
				if env != null:
					env.glow_enabled = false
					await runner.shot("peak_noglow", 2)
					env.glow_enabled = true
				# vista cercana a la cadera
				var cam: Camera3D = Camera3D.new()
				main.get_viewport().add_child(cam)
				var fwd: Vector3 = (gc.global_position - pc)
				fwd.y = 0.0
				cam.global_position = pc + Vector3(-0.45, 0.05, 0.0)
				cam.look_at(pc, Vector3.UP)
				cam.fov = 35.0
				cam.make_current()
				await runner.shot("peak_close", 3)
				cam.global_position = pc + Vector3(-0.1, 0.45, -0.1)
				cam.look_at(pc, Vector3(0, 0, -1))
				cam.make_current()
				await runner.shot("peak_top", 3)
				gc.make_current()
				cam.queue_free()
			if cs._pilot_t >= 2.325 and did.has("peak") and not did.has("min"):
				did["min"] = true
				_out["pilot_energy_min"] = cs.pilot_energy(cs._pilot_t)
				fix.make_current()
				await runner.shot("min", 2)
	_out["did"] = did.keys()
	var f: FileAccess = FileAccess.open(out_dir.path_join("screen.json"), FileAccess.WRITE)
	f.store_string(JSON.stringify(_out, "  "))
	f.close()
	UserPrefs.set_bool(UserPrefs.SECTION_PROGRESS, UserPrefs.KEY_CHIP_SHOWN, was)
