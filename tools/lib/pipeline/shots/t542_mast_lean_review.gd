extends RefCounted
## T-542: hoja de revision del cabeceo de Tento (D-073). Solo captura: no toca luz, escenas ni juego en disco (corre sobre la copia de godot_shoot).
## Exposicion de captura subida (EXPO, defecto 3.0, env T542_EXPO) y vista lateral ORTOGRAFICA cercana de Tento: reposo, acelerando, frenando.
## Referencias: plomada vertical del mundo (cian) y eje vertical del cuerpo (naranja, hijo de _visual): su separacion = cabeceo.
## Reentrante. python tools/lib/pipeline/contact_sheet.py game/tests/captures/T-542_contact "v=@tools/lib/pipeline/shots/t542_mast_lean_review.gd" --cols 3


func _act(action: StringName, pressed: bool) -> void:
	var ev := InputEventAction.new()
	ev.action = action
	ev.pressed = pressed
	ev.strength = 1.0 if pressed else 0.0
	Input.parse_input_event(ev)


var expo_scale: float = 3.0


func _bar(parent: Node, size: Vector3, col: Color) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	mi.mesh = bm
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = col / maxf(expo_scale, 1.0)
	m.no_depth_test = true
	m.render_priority = 20 if size.x < 0.02 else 10
	mi.material_override = m
	parent.add_child(mi)
	return mi


func run(runner: SceneTree, main: Node, _out_dir: String) -> void:
	var expo: float = float(OS.get_environment("T542_EXPO")) if OS.get_environment("T542_EXPO") != "" else 3.0
	expo_scale = expo * 1.6
	var dirs: Array = main.find_children("*", "CineDirector", true, false)
	if not dirs.is_empty():
		var d: Node = dirs[0]
		if d.state != d.State.DONE:
			d._end_opening()
			d._finish()
	await runner.seconds(0.5)
	var gs: Node = runner.root.get_node("GameState")
	if gs.is_paused:
		gs.set_paused(false)
	gs.new_round()
	await runner.seconds(1.5)
	var mole: Node = main.get_node("World/Mole")
	# Exposicion solo de captura (copia del proyecto).
	for we: Node in main.find_children("*", "WorldEnvironment", true, false):
		var env: Environment = (we as WorldEnvironment).environment
		if env != null:
			env.tonemap_exposure *= expo
			env.adjustment_enabled = true
			env.adjustment_brightness = 1.15
		var ca: CameraAttributes = (we as WorldEnvironment).camera_attributes
		if ca is CameraAttributesPractical:
			(ca as CameraAttributesPractical).dof_blur_far_enabled = false
			(ca as CameraAttributesPractical).dof_blur_near_enabled = false
	var vis: Node3D = mole._visual
	for cl: Node in main.find_children("*", "CanvasLayer", true, false):
		(cl as CanvasLayer).visible = false
	# Tento arranca pegado a un muro que tapa su mitad trasera de perfil: se adelanta por el rumbo.
	mole.global_position += -vis.global_basis.z.normalized() * float(OS.get_environment("T542_FWD") if OS.get_environment("T542_FWD") != "" else "0")
	await runner.seconds(0.3)
	var fill := OmniLight3D.new()
	fill.light_energy = 2.0
	fill.omni_range = 8.0
	fill.shadow_enabled = false
	main.add_child(fill)
	fill.global_position = vis.global_position + Vector3(-1.5, 1.5, 1.5)
	# Camara lateral ortografica.
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.size = 2.3
	cam.near = 0.05
	cam.far = 30.0
	main.add_child(cam)
	# Referencias.
	var plumb := _bar(main, Vector3(0.012, 2.4, 0.012), Color(0.1, 0.9, 1.0))
	var horiz := _bar(main, Vector3(0.012, 0.012, 3.0), Color(1.0, 1.0, 1.0))
	var axis := _bar(vis, Vector3(0.05, 2.4, 0.05), Color(1.0, 0.45, 0.05))
	axis.position = Vector3(0, 1.2, 0)
	_act(&"flag", true)
	await runner.seconds(0.1)
	_act(&"flag", false)
	await runner.seconds(3.0)
	await _view(runner, cam, mole, vis, plumb, horiz, "a_reposo")
	_act(&"move_forward", true)
	var best: float = 0.0
	for i in 400:
		await runner.seconds(0.02)
		if absf(mole.accel_lean_deg) > absf(best):
			best = mole.accel_lean_deg
		if absf(mole.accel_lean_deg) > 0.9:
			break
	await _view(runner, cam, mole, vis, plumb, horiz, "b_acelerando_%.1fgrados" % rad_to_deg(vis.rotation.x))
	await runner.seconds(1.5)
	_act(&"move_forward", false)
	for i in 400:
		await runner.seconds(0.02)
		if mole.accel_lean_deg > 0.9:
			break
	await _view(runner, cam, mole, vis, plumb, horiz, "c_frenando_%.1fgrados" % rad_to_deg(vis.rotation.x))
	print("T542 best_accel=", best, " expo=", expo)


func _view(runner: SceneTree, cam: Camera3D, mole: Node, vis: Node3D, plumb: Node3D, horiz: Node3D, tag: String) -> void:
	var p: Vector3 = vis.global_position
	var side: Vector3 = vis.global_basis.x.normalized()
	cam.global_position = p + side * 2.5 + Vector3(0, 0.95, 0)
	cam.look_at(p + Vector3(0, 0.95, 0), Vector3.UP)
	# Plomada y horizonte justo detras de Tento, en el plano de la vista.
	plumb.global_position = p + Vector3(0, 1.2, 0)
	horiz.global_position = p + Vector3(0, 1.0, 0)
	horiz.global_basis = Basis.looking_at(-vis.global_basis.z, Vector3.UP)
	cam.make_current()
	await runner.shot(tag, 5)
