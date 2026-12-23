extends Node3D
# T-628.2b: Tento en el estudio con path tracing (laboratorio rtx_lab). Args tras "--":
#   pt=0/1 spp=N dn=0/1 bounces=N shells=N fur=0/1 room=0/1 tento=0/1 light=v0/v1/v2 cam=wide/close/track
#   mode=still|bench|movie  t=segundos de paseo  out=ruta  warm=N  frames=N  tag=texto
# Los source_color por defecto se fijan de forma explicita (issue #19 del fork).
var args := {}
var env: Environment
var actor: Node3D
var cam: Camera3D
var frame := 0
var times: Array = []
var gpu_times: Array = []
var clip := &"walk_limp"
var clip_len := 1.0
var stride := 0.85
const PRE := 30

func A(k: String, d: String) -> String: return args.get(k, d)
func _v3(t: String) -> Vector3:
	var p := t.split(","); return Vector3(float(p[0]), float(p[1]), float(p[2]))

func _ready():
	for a in OS.get_cmdline_user_args():
		var kv = a.split("=", true, 1)
		if kv.size() == 2: args[kv[0]] = kv[1]
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	if A("bl", "1") == "1":  # T-628.2c: ventana sin borde de 1920x1080 exactos (con marco salian 1920x1061)
		DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_BORDERLESS, true)
		DisplayServer.window_set_size(Vector2i(1920, 1080)); DisplayServer.window_set_position(Vector2i(0, 0))
	Engine.max_fps = 0
	var room: Node = null
	if A("room", "1") == "1":
		room = (load("res://assets/study_room.glb") as PackedScene).instantiate()
		add_child(room)
		var ra := AABB()
		for n in room.find_children("*", "MeshInstance3D", true, false): ra = ra.merge(n.global_transform * n.get_aabb())
		print("LAB_TENTO room_aabb=", ra)
		if A("noceil", "0") == "1":
			for n in room.find_children("ceil*", "MeshInstance3D", true, false): n.visible = false
		_apply(room, {})
	_env()
	_lights()
	if A("tento", "1") == "1": _tento()
	_camera()
	var vp := get_viewport()
	vp.scaling_3d_mode = Viewport.SCALING_3D_MODE_DLSS
	RenderingServer.viewport_set_measure_render_time(vp.get_viewport_rid(), true)
	if actor != null and A("campos", "") != "":  # distancia camara-Tento (horizontal+cuerpo) a lo largo del clip
		var dmin := 99.0; var dmax := 0.0
		for i in 301:
			var q: Vector3 = _path(i / 30.0)[0] + Vector3(0, 0.88, 0)
			var d := q.distance_to(cam.position); dmin = min(dmin, d); dmax = max(dmax, d)
		print("LAB_TENTO dist_cam_min=", dmin, " max=", dmax)
	print("LAB_TENTO vp=", vp.get_visible_rect().size, " win=", DisplayServer.window_get_size())
	print("LAB_TENTO args=", args, " adapter=", RenderingServer.get_video_adapter_name())

func _env():
	var we := WorldEnvironment.new()
	env = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.01, 0.015, 0.03)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.05, 0.07, 0.12)
	env.ambient_light_energy = 0.4 if A("light", "v0") == "v0" else (0.06 if A("light", "v0") == "v4" else 0.15)
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	var pt := A("pt", "0") == "1"
	env.ssao_enabled = not pt
	if pt:
		env.pathtracing_enabled = true
		env.pathtracing_denoiser = RenderingServer.PT_DENOISER_DLSS_RAY_RECONSTRUCTION if A("dn", "1") == "1" else RenderingServer.PT_DENOISER_NONE
		env.pathtracing_max_bounces = int(A("bounces", "3"))
		env.pathtracing_samples_per_pixel = int(A("spp", "1"))
	we.environment = env
	add_child(we)

func _lights():
	var v := A("light", "v0")
	var moon_e := 2.0; var warm_a := 3.0; var warm_b := 4.0; var ca := Color(0.45, 0.6, 1.0)
	if v == "v1": moon_e = 6.0; warm_a = 0.7; warm_b = 1.1; ca = Color(0.5, 0.65, 1.0)
	if v == "v2": moon_e = 9.0; warm_a = 0.45; warm_b = 0.9; ca = Color(0.45, 0.62, 1.0)
	if v == "v3": moon_e = 6.0; warm_a = 0.7; warm_b = 1.1; ca = Color(0.5, 0.65, 1.0)
	if v == "v3":
		# v3 = v1 + llave calida baja y contraluz frio sobre el recorrido de Tento
		var tk := OmniLight3D.new()
		tk.position = Vector3(1.6, 1.0, 1.3); tk.light_color = Color(1, 0.7, 0.4); tk.light_energy = 5.0
		tk.omni_range = 4.5; tk.shadow_enabled = true; tk.light_size = 0.15
		add_child(tk)
		var rim := OmniLight3D.new()
		rim.position = Vector3(-0.5, 1.6, -0.6); rim.light_color = Color(0.5, 0.7, 1.0); rim.light_energy = 4.0
		rim.omni_range = 4.0; rim.shadow_enabled = true; rim.light_size = 0.15
		add_child(rim)
	if v == "v4":
		# v4 (look final de prueba): luna fria tenue, lamparas calidas contenidas, llave calida baja y pequena, contraluz frio
		moon_e = 1.3; warm_a = 0.14; warm_b = 0.3; ca = Color(0.56, 0.67, 0.84)
		var tk4 := OmniLight3D.new()
		tk4.position = Vector3(1.5, 0.9, 1.2); tk4.light_color = Color(1, 0.76, 0.48); tk4.light_energy = 1.8
		tk4.omni_range = 3.2; tk4.shadow_enabled = true; tk4.light_size = 0.12
		add_child(tk4)
		var rim4 := OmniLight3D.new()
		rim4.position = Vector3(-0.9, 1.5, -0.7); rim4.light_color = Color(0.5, 0.68, 1.0); rim4.light_energy = 2.2
		rim4.omni_range = 3.6; rim4.shadow_enabled = true; rim4.light_size = 0.12
		add_child(rim4)
	var moon := DirectionalLight3D.new()
	moon.light_color = ca; moon.light_energy = moon_e; moon.shadow_enabled = true
	moon.light_angular_distance = 1.0
	moon.rotation_degrees = Vector3(-35, 160, 0)
	add_child(moon)
	if v != "v0" and v != "v4":
		var k := OmniLight3D.new()
		k.position = Vector3(1.2, 1.5, 1.4); k.light_color = Color(1, 0.78, 0.55); k.light_energy = 1.6
		k.omni_range = 5.0; k.shadow_enabled = true; k.light_size = 0.1
		add_child(k)
	for p in [Vector3(-1.95, 1.4, 1.52), Vector3(-0.04, 2.0, 0.21)]:
		var l := OmniLight3D.new()
		l.position = p; l.light_color = Color(1, 0.62, 0.3)
		l.light_energy = warm_a if p.y > 1.8 else warm_b
		l.omni_range = 7.0; l.shadow_enabled = true; l.light_size = 0.05
		add_child(l)

func _tento():
	var m: Node3D = (load("res://assets/models/characters/tento_v31.glb") as PackedScene).instantiate()
	add_child(m)
	m.set_script(load("res://scripts/cinematics/tento_actor.gd"))
	m.shell_count = int(A("shells", "16"))
	m.setup()
	actor = m
	clip_len = m.clip_length(clip)
	if A("fur", "1") == "1":
		m.build_fur()
		for n in m.skeleton.get_children():
			if n is MeshInstance3D:
				_fix_mat(n.material_override)
				for s in n.mesh.get_surface_count(): _fix_mat(n.get_surface_override_material(s))
	else:
		var cards = m.skeleton.find_child("Tento_fur_cards", true, false)
		if cards: cards.visible = false
	var aabb := AABB()
	for n in m.find_children("*", "MeshInstance3D", true, false):
		aabb = aabb.merge(n.global_transform * n.get_aabb())
	print("LAB_TENTO clip_len=", clip_len, " aabb=", aabb)
	_pose(0.0)

# Fija de forma explicita todos los uniforms source_color con su valor por defecto (fork: issue #19).
func _fix_mat(mat: Material):
	if not (mat is ShaderMaterial) or mat.shader == null: return
	var rid: RID = mat.shader.get_rid()
	for u in mat.shader.get_shader_uniform_list():
		if u.hint == PROPERTY_HINT_COLOR_NO_ALPHA or (u.type == TYPE_COLOR) or (u.type == TYPE_VECTOR3 and u.hint_string.contains("source_color")):
			if mat.get_shader_parameter(u.name) == null:
				var d = RenderingServer.shader_get_parameter_default(rid, u.name)
				if d != null: mat.set_shader_parameter(u.name, d)

func _path(t: float) -> Array:
	# Vuelta a la sala: circulo en el suelo libre, a la velocidad que casa con el paso (sin patinar).
	var radius := float(A("radius", "0.9"))
	var speed := stride / clip_len * float(A("spd", "1.0"))
	var ang := speed * t / radius + float(A("a0", "3.4"))
	var c := Vector3(float(A("cx", "0.5")), 0.0, float(A("cz", "0.5")))
	var p := c + Vector3(cos(ang), 0, sin(ang)) * radius
	var tang := Vector3(sin(ang), 0, -cos(ang))  # sentido horario visto desde arriba (crece ang)
	return [p, tang * -1.0 if false else Vector3(-sin(ang), 0, cos(ang)), speed * t / stride]

func _pose(t: float):
	if actor == null: return
	var r := _path(t)
	actor.position = r[0]
	actor.rotation.y = atan2(r[1].x, r[1].z)
	actor.apply_pose(clip, fposmod(r[2], 1.0) * clip_len)

func _camera():
	cam = Camera3D.new()
	var c := A("cam", "wide")
	cam.fov = 60
	add_child(cam)
	if c == "wide":
		cam.position = Vector3(1.5, 1.2, 1.7); cam.look_at(Vector3(0.1, 0.8, 0.2))
	elif c == "close":
		cam.fov = 45
		var tp: Vector3 = _path(float(A("t", "0")))[0]
		cam.position = tp + Vector3(0.9, 0.9, 1.4)
		cam.look_at(tp + Vector3(0, 0.65, 0))
	elif c == "top":
		cam.fov = 75; cam.position = Vector3(0, 5.5, 0); cam.look_at(Vector3(0, 0, 0), Vector3(0, 0, -1))
	if A("campos", "") != "":  # T-628.2c: camara libre. campos=x,y,z camlook=x,y,z lens=mm (36 mm de sensor, horizontal)
		cam.keep_aspect = Camera3D.KEEP_WIDTH
		cam.fov = rad_to_deg(2.0 * atan(18.0 / float(A("lens", "24"))))
		cam.position = _v3(A("campos", "0,1.4,3")); cam.look_at(_v3(A("camlook", "0,0.8,0")))
	cam.current = true

func _apply(n: Node, cache: Dictionary):
	if n is MeshInstance3D:
		for i in n.mesh.get_surface_count():
			var o = n.mesh.surface_get_material(i)
			var key: String = o.resource_name if o else "x"
			if not cache.has(key): cache[key] = _mat(key)
			n.set_surface_override_material(i, cache[key])
	for c in n.get_children(): _apply(c, cache)

func _mat(n: String) -> Material:
	var m := StandardMaterial3D.new()
	m.resource_name = n
	var c := Color(0.5, 0.5, 0.5); var rough := 0.7; var metal := 0.0
	var v4 := A("light", "v0") == "v4"
	if "plaster" in n: c = Color(0.62, 0.58, 0.5) if not v4 else Color(0.19, 0.18, 0.17); rough = 0.9
	elif "paper" in n: c = Color(0.7, 0.65, 0.5); rough = 0.9
	elif "brass" in n: c = Color(0.78, 0.58, 0.25); metal = 1.0; rough = 0.35
	elif "copper" in n: c = Color(0.72, 0.38, 0.22); metal = 1.0; rough = 0.4
	elif "iron" in n: c = Color(0.22, 0.22, 0.24); metal = 0.9; rough = 0.5
	elif "leather" in n: c = Color(0.22, 0.11, 0.07); rough = 0.55
	elif "mahog" in n: c = Color(0.3, 0.1, 0.06); rough = 0.45
	elif "walnut" in n: c = Color(0.22, 0.13, 0.08); rough = 0.5
	elif "oak" in n: c = Color(0.4, 0.26, 0.14) if not v4 else Color(0.16, 0.12, 0.09); rough = 0.55
	elif "burnt" in n or "soot" in n: c = Color(0.07, 0.06, 0.05); rough = 0.95
	elif "stain" in n: c = Color(0.1, 0.07, 0.05)
	elif "blanket" in n or "cloth" in n: c = Color(0.32, 0.12, 0.1); rough = 0.95
	elif "bone" in n: c = Color(0.75, 0.7, 0.6)
	elif "glass" in n:
		c = Color(0.7, 0.8, 0.85, 0.12); rough = 0.05
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	elif "gas" in n or "filament" in n:
		c = Color(1, 0.7, 0.35); m.emission_enabled = true; m.emission = Color(1.0, 0.65, 0.3)
		m.emission_energy_multiplier = 6.0; m.emission_operator = BaseMaterial3D.EMISSION_OP_ADD
	m.albedo_color = c; m.roughness = rough; m.metallic = metal
	return m

func _smi() -> String:
	var o := []
	OS.execute("nvidia-smi", ["--query-gpu=memory.used,utilization.gpu", "--format=csv,noheader,nounits"], o)
	return String(o[0]).strip_edges() if o.size() > 0 else "?"

func _process(dt):
	frame += 1
	var mode := A("mode", "still")
	var warm := int(A("warm", "90"))
	var t := 0.0
	if mode == "movie": t = max(0, frame - PRE) / 30.0
	elif mode == "still": t = float(A("t", "0"))
	else: t = max(0, frame - warm) * dt  # bench: anda de verdad
	if mode == "bench": t = float(frame) / 60.0
	_pose(t)
	if mode == "movie":
		# --write-movie sale negro con PT en el fork: se guarda cada fotograma desde el viewport (lag de 1: la textura es del frame anterior)
		if A("out", "") != "" and frame > PRE:
			get_viewport().get_texture().get_image().save_png("%s%08d.png" % [A("out", ""), frame - PRE - 1])
		if frame >= int(A("frames", "330")): get_tree().quit()
		return
	if frame > warm:
		times.append(dt)
		gpu_times.append(RenderingServer.viewport_get_measured_render_time_gpu(get_viewport().get_viewport_rid()))
	var n := int(A("frames", "120"))
	if mode == "still": n = 60
	if frame == warm + n:
		var avg := 0.0; var g := 0.0
		for x in times: avg += x
		for x in gpu_times: g += x
		avg /= times.size(); g /= gpu_times.size()
		var vram := RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / 1048576.0
		print("LAB_STATS tag=%s ms=%.2f fps=%.1f gpu_ms=%.2f vram_MB=%.0f smi_used_MB_util=%s" % [A("tag", ""), avg * 1000.0, 1.0 / avg, g, vram, _smi()])
		if A("out", "") != "":
			var img := get_viewport().get_texture().get_image()
			img.save_png(A("out", ""))
		get_tree().quit()
