extends SceneTree
# T-064f: tras las hojas mide el parpadeo del grano (diff medio entre frames con la cabeza oscilando 0,3°), hash vs scissor.
# T-064d (copia de T-064b con rutas por argumento y pose):
# T-064b: sonda aislada de las aletas de silueta (se copia a la copia de %TEMP%, nunca corre sobre game/).
# Uso: Godot_console.exe --path <copia>/game -s res://_probe_t064b.gd -- <base.glb> <out_dir> [fins.glb] [head_yaw_deg=0] [fin_normal_zup=false] [tag]
# Cabeza de Tento_game con capas (dy_fur_shell, procedural) frente a capas + aletas (hash y scissor),
# en tres vistas: perfil a 90° del contorno, 3/4 y perfil cercano. Mide ms de GPU por estado.
const LAYERS := 32
const TILE := 900
var _base_path := ""
var _fins_path := "res://assets/models/characters/fins_test/tento_fins_head_skin.glb"
var _yaw := 0.0
var _zup := false
var _tag := "skin"
var _fins_root: Node3D
var _base_root: Node3D
var _posed := false
var _busy := false
var _quit_later := false
var _out := ""
var _fins: MeshInstance3D
var _cam: Camera3D
var _mat_hash: ShaderMaterial
var _mat_sc: ShaderMaterial
var _c := Vector3.ZERO
var _states: Array = []
var _si := 0
var _f := 0
var _acc := 0.0
var _n := 0
var _tiles: Array = []
var _report := PackedStringArray()

func _load_mesh(path: String) -> ArrayMesh:
	var doc := GLTFDocument.new()
	var st := GLTFState.new()
	var err := doc.append_from_file(path, st)
	if err != OK:
		push_error("glb no carga: %s (%d)" % [path, err])
		return null
	var scn := doc.generate_scene(st)
	for n in scn.find_children("*", "MeshInstance3D", true, false):
		return (n as MeshInstance3D).mesh
	return null

func _load_scene(path: String) -> Node3D:
	var doc := GLTFDocument.new()
	var st := GLTFState.new()
	if doc.append_from_file(path, st) != OK:
		push_error("glb no carga: " + path)
		return null
	var scn := doc.generate_scene(st) as Node3D
	root.add_child(scn)
	return scn

func _pose(scn: Node3D) -> void:
	if is_zero_approx(_yaw):
		return
	for sk in scn.find_children("*", "Skeleton3D", true, false):
		var s := sk as Skeleton3D
		var i := s.find_bone("Head")
		if i < 0:
			print("POSE sin hueso Head")
			continue
		var par := s.get_bone_parent(i)
		var par_rot := s.get_bone_global_pose(par).basis.get_rotation_quaternion() if par >= 0 else Quaternion.IDENTITY
		var glob := s.get_bone_global_pose(i).basis.get_rotation_quaternion()
		var q := par_rot.inverse() * Quaternion(Vector3.UP, deg_to_rad(_yaw)) * glob
		s.set_bone_pose_rotation(i, q)
		print("POSE Head yaw=", _yaw, " skeleton=", s.get_path(), " bones=", s.get_bone_count())

func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	_base_path = args[0]
	_out = args[1]
	if args.size() > 2 and args[2] != "":
		_fins_path = args[2]
	if args.size() > 3:
		_yaw = float(args[3])
	if args.size() > 4:
		_zup = args[4] == "true"
	if args.size() > 5:
		_tag = args[5]
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	DisplayServer.window_set_size(Vector2i(TILE, TILE))
	root.size = Vector2i(TILE, TILE)
	RenderingServer.viewport_set_measure_render_time(root.get_viewport_rid(), true)
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(0.05, 0.05, 0.055)
	env.environment.ambient_light_color = Color(0.05, 0.05, 0.06)
	env.environment.tonemap_mode = Environment.TONE_MAPPER_AGX
	root.add_child(env)
	var base_scn := _load_scene(_base_path)
	var base_mi: MeshInstance3D = base_scn.find_children("*", "MeshInstance3D", true, false)[0]
	var base := base_mi.mesh
	_fins_root = _load_scene(_fins_path)
	var fin_mi: MeshInstance3D = _fins_root.find_children("*", "MeshInstance3D", true, false)[0]
	var fin_mesh := fin_mi.mesh
	print("FIN_SKIN ", fin_mi.skin != null, " skel=", fin_mi.skeleton, " base_skin=", base_mi.skin != null)
	var arr := fin_mesh.surface_get_arrays(0)
	var cols: PackedColorArray = arr[Mesh.ARRAY_COLOR]
	print("FIN_COLOR0 ", cols[0], " FIN_COLOR2 ", cols[2], " tris=", fin_mesh.get_faces().size() / 3, " base_tris=", base.get_faces().size() / 3)
	var aabb := fin_mesh.get_aabb()
	_c = aabb.get_center() + Vector3(0, 0, -0.18) # el centro del AABB cae en el hocico; se retrasa hacia el cráneo
	print("FIN_AABB ", aabb)
	var key := SpotLight3D.new()
	key.light_energy = 14.0
	key.spot_range = 6.0
	key.spot_angle = 40.0
	key.shadow_enabled = true
	key.light_color = Color(1.0, 0.86, 0.68)
	root.add_child(key)
	key.look_at_from_position(_c + Vector3(0.9, 1.0, 1.6), _c)
	var rim := DirectionalLight3D.new()
	rim.light_energy = 1.2
	rim.light_color = Color(0.55, 0.7, 1.0)
	root.add_child(rim)
	rim.look_at_from_position(_c + Vector3(-1.0, 0.8, -2.0), _c)
	var shell := ShaderMaterial.new()
	shell.shader = load("res://shaders/characters/dy_fur_shell.gdshader")
	shell.set_shader_parameter(&"fur_length", 0.03)
	shell.set_shader_parameter(&"root_color", Color("#1C1D21"))
	shell.set_shader_parameter(&"fur_color", Color("#2E3036"))
	shell.set_shader_parameter(&"tip_color", Color("#454950"))
	for i in LAYERS + 1:
		var mi: MeshInstance3D = base_mi if i == 0 else base_mi.duplicate() as MeshInstance3D
		mi.material_override = shell
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if i > 0 else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		if i > 0:
			base_mi.get_parent().add_child(mi)
		mi.set_instance_shader_parameter(&"shell_t", float(i) / float(LAYERS))
	_mat_hash = ShaderMaterial.new()
	_mat_hash.shader = load("res://shaders/characters/dy_fur_fin.gdshader")
	_mat_sc = ShaderMaterial.new()
	_mat_sc.shader = load("res://shaders/characters/dy_fur_fin_scissor.gdshader")
	# T-064c: el glb viejo trae la normal de la aleta en ejes de Blender; el valor por defecto ya es false.
	_mat_hash.set_shader_parameter(&"fin_normal_zup", _zup)
	_mat_sc.set_shader_parameter(&"fin_normal_zup", _zup)
	print("FIN_NORMAL_ZUP ", _zup)
	_fins = fin_mi
	_fins.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_base_root = base_scn
	_cam = Camera3D.new()
	root.add_child(_cam)
	_cam.current = true
	# vistas: [nombre, dirección desde el centro, distancia, fov]
	var views := [["perfil90", Vector3(1, 0, 0), 2.2, 30.0], ["tres_cuartos", Vector3(0.7, 0.3, 0.65), 2.2, 30.0], ["perfil_cerca", Vector3(1, 0, 0), 2.2, 9.0]]
	var cfgs := ["capas", "capas+aletas_hash", "capas+aletas_scissor"]
	for v in views:
		for c in cfgs:
			_states.append([v, c])
	_apply()

func _apply() -> void:
	var v: Array = _states[_si][0]
	var c: String = _states[_si][1]
	var target := _c
	if v[0] == "perfil_cerca":
		target = _c + Vector3(0, 0.0, -0.12) # contorno del hocico
	_cam.fov = v[3]
	_cam.look_at_from_position(target + (v[1] as Vector3).normalized() * float(v[2]), target)
	_fins_root.visible = c != "capas"
	_fins.material_override = _mat_sc if c.ends_with("scissor") else _mat_hash
	_f = 0
	_acc = 0.0
	_n = 0

func _process(_d: float) -> bool:
	if _busy:
		return false
	if not _posed:
		_posed = true
		_pose(_base_root)
		_pose(_fins_root)
		return false
	_f += 1
	if _f > 15 and _f <= 45:
		_acc += RenderingServer.viewport_get_measured_render_time_gpu(root.get_viewport_rid())
		_n += 1
	if _f == 46 and _states[_si][0][0] == "perfil_cerca" and _states[_si][1] != "capas":
		_busy = true
		var imgs: Array = []
		for k in 3:
			_wobble(0.3 * float(k))
			await process_frame
			await process_frame
			var im := root.get_texture().get_image()
			im.convert(Image.FORMAT_L8)
			imgs.append(im)
		_wobble(0.0)
		_busy = false
		var d := 0.0
		for k in 2:
			var a: PackedByteArray = imgs[k].get_data()
			var b: PackedByteArray = imgs[k + 1].get_data()
			var sum := 0
			for i in range(0, a.size(), 3):
				sum += absi(int(a[i]) - int(b[i]))
			d += float(sum) / float(a.size() / 3)
		var fl := "FLICKER %s | %s | mean_abs_diff_L8=%.4f" % [_states[_si][0][0], _states[_si][1], d / 2.0]
		print(fl)
		_report.append(fl)
	if _f == 46:
		var v: Array = _states[_si][0]
		var c: String = _states[_si][1]
		var ms: float = _acc / maxf(_n, 1)
		var line := "STATE %s | %s | gpu_ms=%.3f" % [v[0], c, ms]
		print(line)
		_report.append(line)
		_tiles.append(root.get_texture().get_image())
		_si += 1
		if _si >= _states.size():
			_finish()
			return true
		_apply()
	return false

func _wobble(deg: float) -> void:
	for sk in _base_root.find_children("*", "Skeleton3D", true, false) + _fins_root.find_children("*", "Skeleton3D", true, false):
		var s := sk as Skeleton3D
		var i := s.find_bone("Head")
		if i < 0:
			continue
		var par := s.get_bone_parent(i)
		var par_rot := s.get_bone_global_pose(par).basis.get_rotation_quaternion() if par >= 0 else Quaternion.IDENTITY
		var base_q := Quaternion(Vector3.UP, deg_to_rad(_yaw))
		# El hueso se fija desde la rotación de reposo guardada la primera vez.
		if not s.has_meta(&"rest_q"):
			s.set_meta(&"rest_q", s.get_bone_global_pose(i).basis.get_rotation_quaternion())
		var g: Quaternion = s.get_meta(&"rest_q")
		s.set_bone_pose_rotation(i, par_rot.inverse() * Quaternion(Vector3.UP, deg_to_rad(deg)) * g)

func _finish() -> void:
	var t := 600
	var sheet := Image.create(t * 3, t * 3, false, Image.FORMAT_RGBA8)
	for i in _tiles.size():
		var im: Image = _tiles[i]
		im.convert(Image.FORMAT_RGBA8)
		var sm := im.duplicate()
		sm.resize(t, t, Image.INTERPOLATE_LANCZOS)
		sheet.blit_rect(sm, Rect2i(0, 0, t, t), Vector2i((i % 3) * t, (i / 3) * t))
	print("SAVE_SHEET ", sheet.save_png(_out + "/T-064d_" + _tag + "_sheet.png"))
	var close := Image.create(TILE * 3, TILE, false, Image.FORMAT_RGBA8)
	for i in 3:
		close.blit_rect(_tiles[6 + i], Rect2i(0, 0, TILE, TILE), Vector2i(i * TILE, 0))
	print("SAVE_CLOSE ", close.save_png(_out + "/T-064d_" + _tag + "_closeup.png"))
	_quit_later = true
	var f := FileAccess.open(_out + "/T-064d_" + _tag + "_gpu_ms.log", FileAccess.WRITE)
	f.store_string("\n".join(_report) + "\n")
	f.close()
	quit()
