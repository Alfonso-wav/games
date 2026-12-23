extends RefCounted
## T-275: serie E8 (regla B, pulso del halo). 85 fotogramas a 10 fps de Orox en idle junto a un 4.
## Distancia de camara por entorno: T275_DIST (m, por defecto 2.4). Numero de fotogramas: T275_FRAMES (85).
## Determinista: el controlador de ojos, el tic y el glifo (giro + vaivén EN VIVO) avanzan con dt fijo 0,1 s
## llamando a step()/advance()/_update_glyphs() a mano; fase, semilla del tic y reloj del glifo se fijan antes.
## Mide, no retoca: luz y look del juego tal cual. Imprime "T275" con posiciones en pantalla.

const CELL := Vector2i(5, 5)
const DT := 0.1

func run(runner: SceneTree, main: Node, out_dir: String) -> void:
	var dist: float = float(OS.get_environment("T275_DIST")) if OS.get_environment("T275_DIST") != "" else 2.4
	var n: int = int(OS.get_environment("T275_FRAMES")) if OS.get_environment("T275_FRAMES") != "" else 85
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
	# Orox de cara a la camara (+Z)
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
	var target: Vector3 = mid * 0.5 + t._glyph.global_position * 0.5
	cam.global_position = mid + Vector3(0, 0.55, 1.0).normalized() * dist
	cam.look_at(target, Vector3.UP)
	# --- determinismo: todo avanza a mano con dt fijo
	var ctrl: Node = main.find_children("*", "OroxEyeController", true, false)[0]
	var tic: Node = null
	var tics: Array = main.find_children("*", "OroxEyeTic", true, false)
	if not tics.is_empty():
		tic = tics[0]
	ctrl.enabled = false
	ctrl.set_process(false)
	board.set_process(false)
	if tic != null:
		tic.set_process(false)
		tic._rng.seed = 275
	if ctrl.get_state() != &"idle":
		ctrl.set_state(&"idle")
		for i: int in 30:
			ctrl.step(DT)
	ctrl.set_pulse_enabled(true, true)
	ctrl._phase = 0.0
	t._glyph_time = 10.0
	t._glyph.rotation.y = 0.7
	_log(out_dir, "T275 dist=", dist, " state=", ctrl.get_state(), " tic=", tic != null, " bob_amp=", t._glyph_bob_amp_m, " spin_min=", t._glyph_spin_min)
	for e: MeshInstance3D in ey:
		var mt: Material = e.get_active_material(0)
		_log(out_dir, "T275 eyemat %s mat=%s shader=%s tic_eyes=%d bound=%s" % [e.name, str(mt), str((mt as ShaderMaterial).shader.resource_path) if mt is ShaderMaterial else "-", tic.eye_count() if tic != null else -1, str(ctrl._bound)])
	_log(out_dir, "T275 pulse_gain=", ctrl.pulse_gain(), " on=", ctrl.is_pulse_enabled(), " frozen=", ctrl._is_frozen(), " paused=", gs.is_paused)
	for i: int in n:
		ctrl.step(DT)
		if i % 5 == 0:
			var iu = "na"
			if not ctrl._eyes.is_empty() and tic != null:
				iu = (ctrl._eyes[0]["material"] as ShaderMaterial).get_shader_parameter(tic.iris_energy_uniform)
			_log(out_dir, "T275 f%d phase=%.3f bf_iris=%.3f bf_core=%.3f m_iris=%.3f eyes=%d iris_u=%s" % [i, ctrl._phase, ctrl.breath_factor(&"iris"), ctrl.breath_factor(&"core"), ctrl.channel_mult(&"iris"), ctrl._eyes.size(), str(iu)])
		if tic != null:
			tic.advance(DT)
		board._update_glyphs(DT)
		await runner.frames(2)
		await runner.shot("f%04d" % i, 1)
		if i == 0 or i == 21:
			_log(out_dir, "T275 f", i, " glyph=", cam.unproject_position(t._glyph.global_position), " gl_y=", t._glyph.global_position.y)
			for e: MeshInstance3D in main.find_children("orox_eye_*", "MeshInstance3D", true, false):
				var c: Vector3 = e.global_transform * e.get_aabb().get_center()
				_log(out_dir, "T275 f", i, " ", e.name, " screen=", cam.unproject_position(c), " dist=", cam.global_position.distance_to(c))


## godot_shoot solo devuelve los ultimos 3000 caracteres: las posiciones van a un fichero.
func _log(out_dir: String, a = "", b = "", c = "", d = "", e = "", f = "", g = "", h = "", i = "", j = "", k = "") -> void:
	var line: String = "".join([str(a), str(b), str(c), str(d), str(e), str(f), str(g), str(h), str(i), str(j), str(k)])
	var fa := FileAccess.open(out_dir.path_join("positions.txt"), FileAccess.READ_WRITE if FileAccess.file_exists(out_dir.path_join("positions.txt")) else FileAccess.WRITE)
	fa.seek_end()
	fa.store_line(line)
