extends Node3D
# Laboratorio RTX: escena A (estudio steampunk). Args tras "--": probe=1 | pt=0/1 spp=N out=ruta
var args := {}
func _ready():
	for a in OS.get_cmdline_user_args():
		var kv = a.split("=")
		if kv.size() == 2: args[kv[0]] = kv[1]
	var room: Node = load("res://assets/study_room.glb").instantiate()
	add_child(room)
	if args.get("probe", "0") == "1":
		_probe(room); get_tree().quit(); return
	print("RTX_LAB renderer=", RenderingServer.get_video_adapter_name(), " api=", RenderingServer.get_video_adapter_api_version())
	_build(room)

func _probe(n: Node):
	for c in n.get_children():
		if c is MeshInstance3D:
			var a: AABB = c.global_transform * c.get_aabb()
			var m = c.mesh.surface_get_material(0)
			print(c.name, " ", a.position.snapped(Vector3.ONE*0.01), " ", a.size.snapped(Vector3.ONE*0.01), " ", m.resource_name if m else "-", " ", c.mesh.surface_get_format(0) & Mesh.ARRAY_FORMAT_COLOR != 0)
		_probe(c)

var env: Environment
var frames := 0
var times: Array = []

func _mat(n: String) -> Material:
	var m := StandardMaterial3D.new()
	m.resource_name = n
	var c := Color(0.5, 0.5, 0.5); var rough := 0.7; var metal := 0.0
	if "plaster" in n: c = Color(0.62, 0.58, 0.5); rough = 0.9
	elif "paper" in n: c = Color(0.7, 0.65, 0.5); rough = 0.9
	elif "brass" in n: c = Color(0.78, 0.58, 0.25); metal = 1.0; rough = 0.35
	elif "copper" in n: c = Color(0.72, 0.38, 0.22); metal = 1.0; rough = 0.4
	elif "iron" in n: c = Color(0.22, 0.22, 0.24); metal = 0.9; rough = 0.5
	elif "leather" in n: c = Color(0.22, 0.11, 0.07); rough = 0.55
	elif "mahog" in n: c = Color(0.3, 0.1, 0.06); rough = 0.45
	elif "walnut" in n: c = Color(0.22, 0.13, 0.08); rough = 0.5
	elif "oak" in n: c = Color(0.4, 0.26, 0.14); rough = 0.55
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

func _apply(n: Node, cache: Dictionary):
	if n is MeshInstance3D:
		for i in n.mesh.get_surface_count():
			var o = n.mesh.surface_get_material(i)
			var key: String = o.resource_name if o else "x"
			if not cache.has(key): cache[key] = _mat(key)
			n.set_surface_override_material(i, cache[key])
	for c in n.get_children(): _apply(c, cache)

func _build(room: Node):
	_apply(room, {})
	var we := WorldEnvironment.new()
	env = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.02, 0.03, 0.06)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.05, 0.07, 0.12)
	env.ambient_light_energy = 0.4
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.ssao_enabled = args.get("pt", "0") != "1"
	if args.get("pt", "0") == "1":
		env.pathtracing_enabled = true
		env.pathtracing_denoiser = RenderingServer.PT_DENOISER_DLSS_RAY_RECONSTRUCTION if args.get("dn", "1") == "1" else RenderingServer.PT_DENOISER_NONE
		env.pathtracing_max_bounces = int(args.get("bounces", "3"))
		env.pathtracing_samples_per_pixel = int(args.get("spp", "1"))
	we.environment = env
	add_child(we)
	var moon := DirectionalLight3D.new()
	moon.light_color = Color(0.45, 0.6, 1.0); moon.light_energy = 2.0; moon.shadow_enabled = true
	moon.light_angular_distance = 1.0
	moon.rotation_degrees = Vector3(-35, 160, 0)  # entra por la ventana norte (z negativo) hacia +z
	add_child(moon)
	for p in [Vector3(-1.95, 1.4, 1.52), Vector3(-0.04, 2.0, 0.21)]:
		var l := OmniLight3D.new()
		l.position = p; l.light_color = Color(1, 0.62, 0.3)
		l.light_energy = 3.0 if p.y > 1.8 else 4.0
		l.omni_range = 7.0; l.shadow_enabled = true; l.light_size = 0.05
		add_child(l)
	var cam := Camera3D.new()
	cam.position = Vector3(0.9, 1.6, 2.2); cam.fov = 70
	add_child(cam)
	cam.look_at(Vector3(-0.9, 1.1, -1.5))
	cam.current = true
	get_viewport().scaling_3d_mode = Viewport.SCALING_3D_MODE_DLSS if args.get("dlss", "1") == "1" else Viewport.SCALING_3D_MODE_BILINEAR
	if args.get("pt", "0") == "1":
		print("RTX_LAB pt_enabled_on_env=", env.pathtracing_enabled, " denoiser=", env.pathtracing_denoiser, " spp=", env.pathtracing_samples_per_pixel)

func _process(dt):
	frames += 1
	if frames > int(args.get("warm", "90")): times.append(dt)
	if frames == int(args.get("warm", "90")) + 60:
		var avg := 0.0
		for t in times: avg += t
		avg /= times.size()
		var vram := RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / 1048576.0
		print("RTX_LAB stats ms=%.2f fps=%.1f vram_MB=%.0f" % [avg * 1000.0, 1.0 / avg, vram])
		var img := get_viewport().get_texture().get_image()
		img.save_png(args.get("out", "res://out.png"))
		print("RTX_LAB saved ", img.get_size())
		get_tree().quit()
