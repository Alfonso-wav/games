extends RefCounted
## Escenario de godot_shot_runner para T-023 (minesweeper3d): arte real montado, a cámara de juego.
## Hace una partida por script (L-012): sondeo central con cascada, banderas, y una derrota.
## Capturas: 01_start, 02_board_full, 03_tento_close, 04_tento_back, 05_defeat, 06_defeat_wide,
## 07_tento_34 (A3/A4) y 08_stick_shadow (A8) (T-027 segunda vuelta).
## Variables de entorno opcionales para calibrar la luz sin tocar ficheros (T-027): T027_KEY (energia de la clave),
## T027_AMB (background_energy_multiplier), T027_TONE (0 lineal, 2 filmic, 3 aces, 4 agx), T027_FILL (energia de relleno), T027_WHITE, T027_EXP.
## Escribe «PLAY ...» con contadores para comprobar que la lógica sigue viva.

## 08 (fase 8): vara entera. Encuadre ajustable por entorno para recalibrar.
var T08_PITCH: float = float(OS.get_environment("T027_08PITCH")) if OS.has_environment("T027_08PITCH") else 58.0
var T08_DIST: float = float(OS.get_environment("T027_08DIST")) if OS.has_environment("T027_08DIST") else 3.6
var T08_FACING: float = float(OS.get_environment("T027_08FACING")) if OS.has_environment("T027_08FACING") else 315.0
var _runner: SceneTree
var _main: Node
var _board: Node
var _mole: Node3D
var _cam: Node
var _marker: Node3D


func _unpause() -> void:
	var gs: Node = _runner.root.get_node("GameState")
	if gs.is_paused:
		gs.set_paused(false)


func _look(target: Vector3, yaw: float, pitch: float, dist: float) -> void:
	_cam.yaw_deg = yaw
	_cam.pitch_deg = pitch
	_cam.distance_m = dist
	_cam._target_distance_m = dist
	_marker.global_position = target - Vector3.UP * 1.0
	_cam.target = _marker


func _tune(main: Node) -> void:
	var lt: Node = main.get_node("World/Lighting")
	var env: Environment = lt.get_node("WorldEnvironment").environment
	if OS.has_environment("T027_KEY"):
		lt.get_node("KeyLight").light_energy = float(OS.get_environment("T027_KEY"))
	if OS.has_environment("T027_AMB"):
		env.background_energy_multiplier = float(OS.get_environment("T027_AMB"))
	if OS.has_environment("T027_TONE"):
		env.tonemap_mode = int(OS.get_environment("T027_TONE"))
	if OS.has_environment("T027_NOGI"):
		env.ssil_enabled = false
		lt.get_node("VoxelGI").visible = false
	if OS.has_environment("T027_NOSSIL"):
		env.ssil_enabled = false
	if OS.has_environment("T027_VOXE"):
		lt.get_node("VoxelGI").data.energy = float(OS.get_environment("T027_VOXE"))
		print("PLAY vox energy ", lt.get_node("VoxelGI").data.energy, " interior ", lt.get_node("VoxelGI").data.interior)
	if OS.has_environment("T027_NOVOX"):
		lt.get_node("VoxelGI").visible = false
	if OS.has_environment("T027_LIDSPEC"):
		var m: StandardMaterial3D = load("res://assets/materials/pbr/pal_tile_lid.tres")
		m.metallic_specular = 0.0
		m.roughness = 1.0
		print("PLAY lidmat ", m.albedo_color, " ", m.shading_mode, " ", m.vertex_color_use_as_albedo)
	if OS.has_environment("T027_CONTRAST"):
		env.adjustment_enabled = true
		env.adjustment_contrast = float(OS.get_environment("T027_CONTRAST"))
		env.adjustment_brightness = float(OS.get_environment("T027_BRIGHT")) if OS.has_environment("T027_BRIGHT") else 1.0
	if OS.has_environment("T027_AMBCOL"):
		env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
		env.ambient_light_color = Color("E6EBF2")
		env.ambient_light_energy = float(OS.get_environment("T027_AMBCOL"))
	if OS.has_environment("T027_NOSSAO"):
		env.ssao_enabled = false
	if OS.has_environment("T027_WHITE"):
		env.tonemap_white = float(OS.get_environment("T027_WHITE"))
	if OS.has_environment("T027_EXP"):
		env.tonemap_exposure = float(OS.get_environment("T027_EXP"))
	# Fase 6 (v3)
	if OS.has_environment("T027_SKYC"):
		env.ambient_light_sky_contribution = float(OS.get_environment("T027_SKYC"))
	if OS.has_environment("T027_AMBHEX"):
		env.ambient_light_color = Color(OS.get_environment("T027_AMBHEX"))
	if OS.has_environment("T027_AMBSRC"):
		env.ambient_light_source = int(OS.get_environment("T027_AMBSRC"))
	if OS.has_environment("T027_AMBE"):
		env.ambient_light_energy = float(OS.get_environment("T027_AMBE"))
	if OS.has_environment("T027_SAT"):
		env.adjustment_enabled = true
		env.adjustment_saturation = float(OS.get_environment("T027_SAT"))
	if OS.has_environment("T027_AOAFF"):
		env.ssao_light_affect = float(OS.get_environment("T027_AOAFF"))
	if OS.has_environment("T027_AGXC"):
		env.tonemap_agx_contrast = float(OS.get_environment("T027_AGXC"))
	if OS.has_environment("T027_DOFD") or OS.has_environment("T027_DOFT") or OS.has_environment("T027_DOFA"):
		var attr: CameraAttributesPractical = main.get_node("World/CameraRig").find_child("Camera", true, false).attributes
		if OS.has_environment("T027_DOFD"):
			attr.dof_blur_far_distance = float(OS.get_environment("T027_DOFD"))
		if OS.has_environment("T027_DOFT"):
			attr.dof_blur_far_transition = float(OS.get_environment("T027_DOFT"))
		if OS.has_environment("T027_DOFA"):
			attr.dof_blur_amount = float(OS.get_environment("T027_DOFA"))
	if OS.has_environment("T027_DGAIN") or OS.has_environment("T027_HGAIN"):
		var seen: Array = []
		_gain_walk(main, seen)
	# Fase 8 (v4)
	var key: DirectionalLight3D = lt.get_node("KeyLight")
	if OS.has_environment("T027_SUNEL"):
		key.rotation_degrees = Vector3(-float(OS.get_environment("T027_SUNEL")), float(OS.get_environment("T027_SUNYAW")) if OS.has_environment("T027_SUNYAW") else -60.0, 0.0)
	if OS.has_environment("T027_NBIAS"):
		key.shadow_normal_bias = float(OS.get_environment("T027_NBIAS"))
	if OS.has_environment("T027_BIAS"):
		key.shadow_bias = float(OS.get_environment("T027_BIAS"))
	if OS.has_environment("T027_SSAOR"):
		env.ssao_radius = float(OS.get_environment("T027_SSAOR"))
	if OS.has_environment("T027_SSAOI"):
		env.ssao_intensity = float(OS.get_environment("T027_SSAOI"))
	if OS.has_environment("T027_CONTRAST4"):
		env.adjustment_contrast = float(OS.get_environment("T027_CONTRAST4"))
	if OS.has_environment("T027_RIM"):
		main.get_node("World/CameraRig/Yaw/RimLight").light_energy = float(OS.get_environment("T027_RIM"))
	if OS.has_environment("T027_CURBR"):
		for mn: String in ["pal_curb", "pal_curb_cap"]:
			(load("res://assets/materials/pbr/%s.tres" % mn) as StandardMaterial3D).roughness = float(OS.get_environment("T027_CURBR"))
	if OS.has_environment("T027_NOVIG") and main.has_node("Vignette"):
		main.get_node("Vignette").visible = false
	if OS.has_environment("T027_FILL"):
		main.get_node("World/CameraRig/Yaw/FillLight").light_energy = float(OS.get_environment("T027_FILL"))


func _gain_walk(n: Node, seen: Array) -> void:
	if n is GeometryInstance3D:
		var mats: Array = [n.material_override]
		if n is MeshInstance3D and n.mesh:
			for i: int in n.mesh.get_surface_count():
				mats.append(n.get_active_material(i))
		for m in mats:
			if m is ShaderMaterial and not seen.has(m) and m.shader and m.shader.code.contains("display_gain"):
				seen.append(m)
				if OS.has_environment("T027_DGAIN"):
					m.set_shader_parameter("display_gain", float(OS.get_environment("T027_DGAIN")))
				if OS.has_environment("T027_HGAIN"):
					m.set_shader_parameter("halo_gain", float(OS.get_environment("T027_HGAIN")))
	for c in n.get_children():
		_gain_walk(c, seen)


func run(runner: SceneTree, main: Node, out_dir: String) -> void:
	_tune(main)
	_runner = runner
	_main = main
	_board = main.get_node("World/Board")
	_mole = main.get_node("World/Mole")
	_cam = main.get_node("World/CameraRig")
	_marker = Node3D.new()
	main.add_child(_marker)
	var gs: Node = runner.root.get_node("GameState")
	_unpause()
	gs.config.debug_seed = 11
	gs.new_round()
	await runner.frames(10)
	await runner.shot("01_start", 10)

	# Partida: sondeo central (cascada) y tres banderas sobre minas.
	_unpause()
	_board.resolve_probe(Vector2i(5, 5))
	await runner.seconds(2.0)
	var mines: Array[Vector2i] = []
	for r: int in 10:
		for c: int in 10:
			if _board.model.is_mine(Vector2i(c, r)):
				mines.append(Vector2i(c, r))
	var flagged: Array[Vector2i] = []
	for m: Vector2i in mines:
		if _board.get_tile_state(m) == 0 and flagged.size() < 4:
			_board.resolve_flag(m)
			flagged.append(m)
	await runner.seconds(0.5)
	_unpause()
	print("PLAY mines=", mines.size(), " flagged=", flagged.size(), " phase=", gs.phase)

	_mole.global_position = Vector3(11, 0.05, -11)
	await runner.frames(3)
	var top: float = -1e9
	for mi: Node in _mole.find_children("*", "MeshInstance3D", true, false):
		if (mi as MeshInstance3D).visible and (mi as MeshInstance3D).layers & 2 != 0:
			top = maxf(top, ((mi as MeshInstance3D).global_transform * (mi as MeshInstance3D).get_aabb()).end.y)
			print("PLAY mole_mesh ", mi.name, " top_y=", ((mi as MeshInstance3D).global_transform * (mi as MeshInstance3D).get_aabb()).end.y)
	print("PLAY mole_top_y=", top, " feet_y=", _mole.global_position.y, " sun_elev_deg=", -main.get_node("World/Lighting/KeyLight").global_rotation_degrees.x)
	_look(Vector3(10, 0.5, -10), 20.0, 55.0, 14.0)
	await runner.shot("02_board_full", 15)
	_look(Vector3(10, 0.5, -10), 110.0, 55.0, 14.0)
	await runner.shot("02b_board_yaw90", 15)

	_look(_mole.global_position + Vector3(0, 0.6, 0), 25.0, 35.0, 6.0)
	await runner.shot("03_tento_close", 15)
	_look(_mole.global_position + Vector3(0, 0.6, 0), 205.0, 40.0, 6.0)
	await runner.shot("04_tento_back", 15)
	print("PLAY mole facing_deg=", _mole.facing_deg)
	_look(_mole.global_position + Vector3(0, 0.7, 0), _mole.facing_deg + 180.0 + 25.0, 20.0, 6.0)
	await runner.shot("04b_tento_front", 15)

	# 07: Tento girado 45 deg hacia la camara, losas tapadas detras (A3, A4). Clave por la izquierda (camara mirando al norte).
	_unpause()
	var spot: Vector2i = Vector2i(-1, -1)
	for r: int in range(0, 8):
		for c: int in range(0, 10):
			if _board.get_tile_state(Vector2i(c, r)) != 0 and _board.get_tile_state(Vector2i(c, r + 1)) == 0 and _board.get_tile_state(Vector2i(c, r + 2)) == 0 and not (_board.model.is_mine(Vector2i(c, r))):
				spot = Vector2i(c, r)
	print("PLAY spot34=", spot)
	if spot.x >= 0:
		var sp := Vector3(spot.x * 2 + 1, 0.05, -(spot.y * 2 + 1))
		_mole.global_position = sp
		_mole.facing_deg = 225.0
		_mole.set("_visual_deg", 225.0)
		await runner.frames(5)
		_look(sp + Vector3(0, 0.7, 0), 0.0, 20.0, 4.0)
		await runner.shot("07_tento_34", 15)
		# 08: primer plano cenital de la sombra de la vara.
		# La vara en el lado de la clave (este/norte) para que su sombra no se mezcle con la del cuerpo.
		_mole.facing_deg = T08_FACING
		_mole.set("_visual_deg", T08_FACING)
		await runner.frames(5)
		_look(sp + Vector3(1.3, 0.3, -0.7), 0.0, T08_PITCH, T08_DIST)
		await runner.shot("08_stick_shadow", 15)

	# Derrota: sondea una mina sin bandera.
	var victim: Vector2i = Vector2i(-1, -1)
	for m: Vector2i in mines:
		if not flagged.has(m) and _board.get_tile_state(m) == 0:
			victim = m
			break
	_unpause()
	_board.resolve_probe(victim)
	var vpos := Vector3(victim.x * 2 + 1, 0.0, -(victim.y * 2 + 1))
	_mole.global_position = vpos + Vector3(2, 0.05, 2)
	await runner.seconds(1.8)
	_unpause()
	print("PLAY phase=", gs.phase, " victim=", victim)
	_look(vpos + Vector3(0, 0.3, 0), 20.0, 45.0, 8.0)
	await runner.shot("05_defeat", 20)
	_look(Vector3(10, 0.5, -10), 20.0, 55.0, 14.0)
	await runner.shot("06_defeat_wide", 20)

