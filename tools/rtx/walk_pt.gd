extends Node3D
# T-628.4e: graba el paseo de Tento (house_walk.tscn del juego, sin tocarlo) con path tracing, un PNG por fotograma.
# Args tras "--" (key=value, sin guiones; los de guiones son del director): 
#   from=S to=S      seccion en segundos (fotograma n <-> t = n/30; se graban los n en [from*30, to*30))
#   out=ruta/        carpeta de PNG (con barra final). Los que ya existen no se repiten (reanudar).
#   scene=real|box|res://...  escena del paseo (por defecto real = house_walk_real.tscn, la casa de los .glb; box = cajas grises)
#   warm=N           fotogramas de calentamiento al inicio de cada tramo (t congelado, camara ya puesta)
#   cwarm=N          lo mismo antes de cada corte de plano dentro del tramo (por defecto = warm; 0 lo desactiva)
#   shells=N spp=N bounces=N pt=0/1 fill=E (solo diagnostico: pisa el ambiente de la escena) shot=1 (sin ventana borderless)
#   stills=a,b,c     fotogramas sueltos en esos segundos (cada uno con su calentamiento), en vez de from/to; siempre se regraban
#   rr=0             sin DLSS-RR (imagen con ruido): solo para comprobar el nivel real de luz
#   mask=1           pinta a Tento de magenta emisivo: con stills= da su mascara para medir (tools/rtx/measure_light.py)
#   dump=ruta times=a,b,c   no renderiza: vuelca pose de Tento y camara en esos instantes y sale
const FPS := 30
const SCENES := {"real": "res://scenes/cinematics/house_walk_real.tscn", "box": "res://scenes/cinematics/house_walk.tscn"}
var args := {}
var walk: Node3D
var env: Environment
var steps: Array = []   # [t, n]; n = -1 en calentamiento
var s := 0
var lag := 2

func A(k: String, d: String) -> String: return args.get(k, d)

func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		var kv = a.split("=", true, 1)
		if kv.size() == 2: args[kv[0]] = kv[1]
	var pt := A("pt", "1") == "1"
	if A("dump", "") == "":
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
		if A("bl", "1") == "1":
			DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_BORDERLESS, true)
			DisplayServer.window_set_size(Vector2i(1920, 1080)); DisplayServer.window_set_position(Vector2i(0, 0))
		Engine.max_fps = 0
	var layout := load("res://default_bus_layout.tres") as AudioBusLayout
	if layout != null: AudioServer.set_bus_layout(layout)
	var sc := A("scene", "real")
	var ps := load(SCENES.get(sc, sc)) as PackedScene
	if ps == null:
		push_error("WALK_PT escena no encontrada: " + sc); get_tree().quit(1); return
	print("WALK_PT escena=", SCENES.get(sc, sc))
	walk = ps.instantiate()
	walk.autoplay = false
	walk.loop = false
	walk.get_node("Tento").shell_count = int(A("shells", "32"))
	add_child(walk)
	env = walk.get_node("WorldEnvironment").environment
	if pt and A("dump", "") == "":
		env.ssao_enabled = false
		# set() y ClassDB para que el mismo script parsee tambien en el motor normal (modo dump)
		env.set("pathtracing_enabled", true)
		env.set("pathtracing_denoiser", ClassDB.class_get_integer_constant("RenderingServer", "PT_DENOISER_NONE" if A("rr", "1") == "0" else "PT_DENOISER_DLSS_RAY_RECONSTRUCTION"))
		env.set("pathtracing_max_bounces", int(A("bounces", "3")))
		env.set("pathtracing_samples_per_pixel", int(A("spp", "4")))
		get_viewport().set("scaling_3d_mode", ClassDB.class_get_integer_constant("Viewport", "SCALING_3D_MODE_BILINEAR" if A("rr", "1") == "0" else "SCALING_3D_MODE_DLSS"))
		if args.has("fill"): _diagnostic_fill()
	var tento: Node3D = walk.get_node("Tento")
	for n in tento.skeleton.get_children():
		if n is MeshInstance3D:
			_fix_mat(n.material_override)
			for i in n.mesh.get_surface_count(): _fix_mat(n.get_surface_override_material(i))
	if A("mask", "0") == "1":
		var flat := StandardMaterial3D.new()
		flat.albedo_color = Color.BLACK
		flat.emission_enabled = true
		flat.emission = Color(1, 0, 1)
		flat.emission_energy_multiplier = 30.0
		for n in tento.find_children("*", "MeshInstance3D", true, false):
			n.material_override = flat
			for i in n.mesh.get_surface_count(): n.set_surface_override_material(i, null)
	if A("dump", "") != "":
		_dump()
		get_tree().quit()
		return
	var f0 := int(round(float(A("from", "0")) * FPS))
	var f1 := int(round(float(A("to", "1")) * FPS))
	var out := A("out", "")
	DirAccess.make_dir_recursive_absolute(out)
	lag = int(A("lag", "2"))
	if args.has("stills"):
		for ts in A("stills", "").split(","):
			for i in int(A("warm", "20")): steps.append([float(ts), -1])
			steps.append([float(ts), int(round(float(ts) * FPS))])
		for i in lag: steps.append([steps[-1][0], -1])
		return
	var first := f0
	while first < f1 and FileAccess.file_exists("%s%08d.png" % [out, first]): first += 1
	if first >= f1:
		print("WALK_PT todo grabado ", f0, "..", f1); get_tree().quit(); return
	for i in int(A("warm", "20")): steps.append([first / float(FPS), -100 - i if A("warmsave", "0") == "1" else -1])
	# cortes de plano: el denoiser arrastra historia del plano anterior; se recalienta justo antes del primer fotograma nuevo
	var cuts := {}
	for i in range(1, walk.timeline.shots.size()): cuts[int(round(float(walk.timeline.shots[i]["start"]) * FPS))] = true
	var cwarm := int(A("cwarm", A("warm", "20")))
	for n in range(first, f1):
		if n > first and cuts.has(n):
			for i in cwarm: steps.append([n / float(FPS), -1])
		steps.append([n / float(FPS), n])
	for i in lag: steps.append([(f1 - 1) / float(FPS), -1])  # vaciado del retardo
	print("WALK_PT secuencia from=", f0, " to=", f1, " primer_pendiente=", first, " pasos=", steps.size())

func _diagnostic_fill() -> void:
	# Solo para ver la geometria a oscuras; el ambiente bueno es el de house_walk_real.tscn (T-628.5).
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.5, 0.6, 0.85)
	env.ambient_light_energy = float(A("fill", "1.5"))

func _fix_mat(mat: Material) -> void:
	if not (mat is ShaderMaterial) or mat.shader == null: return
	var rid: RID = mat.shader.get_rid()
	for u in mat.shader.get_shader_uniform_list():
		if u.hint == PROPERTY_HINT_COLOR_NO_ALPHA or (u.type == TYPE_COLOR) or (u.type == TYPE_VECTOR3 and u.hint_string.contains("source_color")):
			if mat.get_shader_parameter(u.name) == null:
				var d = RenderingServer.shader_get_parameter_default(rid, u.name)
				if d != null: mat.set_shader_parameter(u.name, d)

func _dump() -> void:
	var f := FileAccess.open(A("dump", ""), FileAccess.WRITE)
	var tento: Node3D = walk.get_node("Tento")
	var cam: Camera3D = walk.get_node("Camera")
	for ts in A("times", "0").split(","):
		var t := float(ts)
		walk.evaluate(t)
		var p := tento.global_position
		var fw := -cam.global_transform.basis.z
		var l := "t=%s tento=%.6f,%.6f,%.6f yaw=%.6f cam=%.6f,%.6f,%.6f fwd=%.6f,%.6f,%.6f fov=%.6f door=%.6f vis=%d" % [ts, p.x, p.y, p.z, tento.rotation.y, cam.global_position.x, cam.global_position.y, cam.global_position.z, fw.x, fw.y, fw.z, cam.fov, walk.get_node("House").find_child("Door_Main", true, false).rotation.y, 1 if tento.visible else 0]
		var sk: Skeleton3D = tento.skeleton
		var bones := PackedStringArray()
		for b in range(0, sk.get_bone_count(), 4):
			var o := (sk.global_transform * sk.get_bone_global_pose(b)).origin
			bones.append("%.6f,%.6f,%.6f" % [o.x, o.y, o.z])
		f.store_line(l + " bones=" + ";".join(bones))
	f.close()
	var c := FileAccess.open(A("dump", "") + ".cues", FileAccess.WRITE)
	for q in walk.timeline.cues: c.store_line("%.4f %s" % [q["t"], q["id"]])
	c.close()

func _process(_d: float) -> void:
	if steps.is_empty(): return
	# la imagen que da el viewport llega con retardo de `lag` pasos (medido: 2 con PT+DLSS)
	if s >= lag and s - lag < steps.size():
		var prev: Array = steps[s - lag]
		if prev[1] <= -100:
			get_viewport().get_texture().get_image().save_png("%swarm_%03d.png" % [A("out", ""), -100 - prev[1]])
		if prev[1] >= 0:
			get_viewport().get_texture().get_image().save_png("%s%08d.png" % [A("out", ""), prev[1]])
			if prev[1] % 30 == 0: print("WALK_PT n=", prev[1], " s=", Time.get_ticks_msec() / 1000.0)
	if s >= steps.size():
		if args.has("stills"):
			print("WALK_PT_FIN stills"); get_tree().quit(); return
		var miss := 0
		for n in range(int(round(float(A("from", "0")) * FPS)), int(round(float(A("to", "1")) * FPS))):
			if not FileAccess.file_exists("%s%08d.png" % [A("out", ""), n]): miss += 1
		print("WALK_PT_FIN faltan=", miss, " pasos=", steps.size()); get_tree().quit(); return
	walk.evaluate(steps[s][0])
	s += 1
