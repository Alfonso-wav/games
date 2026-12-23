extends SceneTree
# T-083a: sonda de legibilidad del lomo de Tento a cámara de juego. Corre sobre copia PRIVADA en %TEMP% (L-097, L-101).
# Uso: Godot_console.exe --path <copia>/game -s res://_probe_t083a.gd -- <salida.png> [param=valor ...] [crop=x,y,w,h]
# Arranca main.tscn, espera a que la cámara se asiente, aplica uniforms a los materiales dy_fur_shell, guarda PNG y
# escribe la luminancia media del recorte (lomo) para comparar A/B.
var _out := ""
var _params := {}
var _crop := Rect2i(0, 0, 0, 0)
var _f := 0
var _main: Node

func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	_out = args[0]
	for a in args.slice(1):
		if String(a).begins_with("--"):
			continue
		var kv := String(a).split("=", true, 1)
		if kv[0] == "crop":
			var p := kv[1].split(",")
			_crop = Rect2i(int(p[0]), int(p[1]), int(p[2]), int(p[3]))
		else:
			_params[kv[0]] = kv[1]
	DisplayServer.window_set_size(Vector2i(1280, 720))
	root.size = Vector2i(1280, 720)
	_main = (load("res://scenes/main/main.tscn") as PackedScene).instantiate()
	root.add_child(_main)

func _apply() -> void:
	var n := 0
	for mi in _main.find_children("*", "MeshInstance3D", true, false):
		var ms: Array = []
		for i in (mi as MeshInstance3D).get_surface_override_material_count():
			ms.append((mi as MeshInstance3D).get_surface_override_material(i))
		ms.append((mi as MeshInstance3D).material_override)
		for m in ms:
			if not (m is ShaderMaterial) or (m as ShaderMaterial).shader == null or not (m as ShaderMaterial).shader.resource_path.ends_with("dy_fur_shell.gdshader"):
				continue
			for k in _params:
				var s := String(_params[k])
				var v: Variant = float(s)
				if s.begins_with("("):
					var c := s.trim_prefix("(").trim_suffix(")").split(",")
					v = Vector2(float(c[0]), float(c[1])) if c.size() == 2 else Vector3(float(c[0]), float(c[1]), float(c[2]))
				(m as ShaderMaterial).set_shader_parameter(k, v)
			n += 1
	print("PARAMS aplicados a ", n, " mallas: ", _params)

func _process(_d: float) -> bool:
	_f += 1
	root.get_node("GameState").set_paused(false)
	if _f == 200:
		_apply()
	if _f == 260:
		var cam := root.get_viewport().get_camera_3d()
		print("CAM ", cam.global_position, " is_cine=", root.get_node("GameState").is_cine)
		var im := root.get_texture().get_image()
		im.save_png(_out)
		var r := _crop if _crop.size.x > 0 else Rect2i(0, 0, im.get_width(), im.get_height())
		var sum := 0.0
		var mx := 0.0
		var cnt := 0
		for y in range(r.position.y, r.position.y + r.size.y):
			for x in range(r.position.x, r.position.x + r.size.x):
				var c := im.get_pixel(x, y)
				var l := c.r * 0.2126 + c.g * 0.7152 + c.b * 0.0722
				sum += l
				mx = maxf(mx, l)
				cnt += 1
		print("LUMA_CROP mean=%.4f max=%.4f n=%d" % [sum / maxf(cnt, 1), mx, cnt])
		quit()
		return true
	return false
