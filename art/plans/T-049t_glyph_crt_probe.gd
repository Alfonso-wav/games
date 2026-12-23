extends SceneTree
# T-049t + T-057 (Ximena): sonda aislada, Vulkan real, sin editor (L-097). Se copia a la copia de
# %TEMP%\dy_godot_headless\default\game\_probe\ y se lanza con la consola de Godot SIN --headless:
#   godot_console.exe --path <copia> -s res://_probe/T-049t_glyph_crt_probe.gd -- glyph <dir_capturas> <dir_sdf>
#   godot_console.exe --path <copia> -s res://_probe/T-049t_glyph_crt_probe.gd -- crt <dir_capturas>
# glyph: hornea el SDF del trazo de los números 1–8 (TextMesh real del juego, rasterizado en ortográfica
# y con transformada de distancia), lo guarda en <dir_sdf> y captura el 3 con gas 1, 0,5 y 0.
# crt: captura una pantalla dy_crt de cerca con el shader anterior (res://_probe/dy_crt_before.gdshader) y el nuevo.

const RES := 256
const GLYPH_H := 0.75 # tile.gd: _glyph_height_m
const GLYPH_DEPTH := 0.06
var _mode := "glyph"
var _out := ""
var _sdf_dir := ""
var _suffix := "_v4" # 4.º argumento (v5: "_v5")
var _light := "warm" # 5.º argumento (v6): warm = bombilla cálida del nivel; neutral = blanco neutro, solo gas 1
var _frame := 0
var _bake: Array = [] # [n, SubViewport, TextMesh, rect]
var _glyph_mi: MeshInstance3D
var _glyph_mat: ShaderMaterial
var _crt_mat: ShaderMaterial
var _cam: Camera3D
var _sdf3: ImageTexture
var _rect3 := Vector4()
var _rects := {}

func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	_mode = a[0] if a.size() > 0 else "glyph"
	_out = a[1] if a.size() > 1 else "user://"
	_sdf_dir = a[2] if a.size() > 2 else "user://"
	_suffix = a[3] if a.size() > 3 else "_v4"
	_light = a[4] if a.size() > 4 else "warm"
	root.size = Vector2i(400, 400)
	DisplayServer.window_set_size(Vector2i(400, 400))
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	var e := env.environment
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color(0.008, 0.008, 0.01)
	e.ambient_light_color = Color(0.03, 0.03, 0.035)
	e.tonemap_mode = Environment.TONE_MAPPER_AGX
	e.glow_enabled = true
	e.glow_intensity = 0.6
	e.glow_hdr_threshold = 0.9
	root.add_child(env)
	if _mode == "glyph":
		_setup_bake()
	else:
		_setup_crt()

func _glyph_mesh(n: int) -> TextMesh:
	var m := TextMesh.new()
	m.text = str(n)
	m.font = load("res://scenes/ui/hud_font.tres") as Font
	m.font_size = 64
	m.pixel_size = GLYPH_H / 64.0
	m.depth = GLYPH_DEPTH
	return m

func _setup_bake() -> void:
	for n in range(1, 9):
		var vp := SubViewport.new()
		vp.size = Vector2i(RES, RES)
		vp.own_world_3d = true
		vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		root.add_child(vp)
		var we := WorldEnvironment.new()
		we.environment = Environment.new()
		we.environment.background_mode = Environment.BG_COLOR
		we.environment.background_color = Color.BLACK
		vp.add_child(we)
		var tm := _glyph_mesh(n)
		var mi := MeshInstance3D.new()
		mi.mesh = tm
		var um := StandardMaterial3D.new()
		um.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		um.cull_mode = BaseMaterial3D.CULL_DISABLED
		um.albedo_color = Color.WHITE
		mi.material_override = um
		vp.add_child(mi)
		var bb := tm.get_aabb()
		var side := maxf(bb.size.x, bb.size.y) * 1.2
		var c := bb.get_center()
		var cam := Camera3D.new()
		cam.projection = Camera3D.PROJECTION_ORTHOGONAL
		cam.size = side
		cam.position = Vector3(c.x, c.y, 2.0)
		cam.current = true
		vp.add_child(cam)
		_bake.append([n, vp, tm, Vector4(c.x - side * 0.5, c.y - side * 0.5, side, side)])

# Distancia (en píxeles) de cada píxel interior al exterior más cercano: chamfer 3-4 en dos pasadas.
func _sdf_image(src: Image) -> Image:
	var w := src.get_width()
	var h := src.get_height()
	var big := 1e9
	var d := PackedFloat32Array()
	d.resize(w * h)
	for y in h:
		for x in w:
			d[y * w + x] = big if src.get_pixel(x, y).r > 0.5 else 0.0
	for y in h:
		for x in w:
			var i := y * w + x
			if d[i] == 0.0:
				continue
			var v := d[i]
			if x > 0: v = minf(v, d[i - 1] + 1.0)
			if y > 0:
				v = minf(v, d[i - w] + 1.0)
				if x > 0: v = minf(v, d[i - w - 1] + 1.4142)
				if x < w - 1: v = minf(v, d[i - w + 1] + 1.4142)
			d[i] = v
	for y in range(h - 1, -1, -1):
		for x in range(w - 1, -1, -1):
			var i := y * w + x
			if d[i] == 0.0:
				continue
			var v := d[i]
			if x < w - 1: v = minf(v, d[i + 1] + 1.0)
			if y < h - 1:
				v = minf(v, d[i + w] + 1.0)
				if x < w - 1: v = minf(v, d[i + w + 1] + 1.4142)
				if x > 0: v = minf(v, d[i + w - 1] + 1.4142)
			d[i] = v
	# Medio ancho del trazo: percentil 95 de las distancias interiores (las juntas no lo inflan).
	var inside := PackedFloat32Array()
	for v in d:
		if v > 0.0: inside.append(v)
	inside.sort()
	var hw := maxf(inside[int(inside.size() * 0.95)], 1.0) if inside.size() > 0 else 1.0
	var out := Image.create(w, h, false, Image.FORMAT_L8)
	for y in h:
		for x in w:
			var v := clampf(d[y * w + x] / hw, 0.0, 1.0)
			out.set_pixel(x, y, Color(v, v, v))
	print("SDF half_width_px=", hw)
	return out

func _finish_bake() -> void:
	DirAccess.make_dir_recursive_absolute(_sdf_dir)
	var meta := {}
	for b in _bake:
		var n: int = b[0]
		var img: Image = (b[1] as SubViewport).get_texture().get_image()
		var sdf := _sdf_image(img)
		var r: Vector4 = b[3]
		print("BAKE ", n, " save=", sdf.save_png(_sdf_dir.path_join("glyph_sdf_%d.png" % n)), " rect=", r)
		meta[str(n)] = [r.x, r.y, r.z, r.w]
		if n == 3:
			_sdf3 = ImageTexture.create_from_image(sdf)
			_rect3 = r
		(b[1] as SubViewport).queue_free()
	meta["note"] = "rect = (x, y, ancho, alto) en espacio de objeto del TextMesh (metros) con font_size 64, pixel_size %s/64; hud_font." % GLYPH_H
	var f := FileAccess.open(_sdf_dir.path_join("glyph_sdf_rects.json"), FileAccess.WRITE)
	f.store_string(JSON.stringify(meta, "\t"))
	f.close()
	_bake.clear()
	_setup_glyph_scene()

func _setup_glyph_scene() -> void:
	var floor_mi := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(6, 6)
	floor_mi.mesh = pm
	var fm := StandardMaterial3D.new()
	fm.albedo_color = Color(0.09, 0.085, 0.08)
	fm.roughness = 0.35
	floor_mi.material_override = fm
	root.add_child(floor_mi)
	# Doble de Tento detrás del glifo (D2: se tiene que ver a través del vidrio muerto).
	var tento := MeshInstance3D.new()
	var cm := CapsuleMesh.new()
	cm.radius = 0.28
	cm.height = 1.0
	tento.mesh = cm
	var tmat := StandardMaterial3D.new()
	# v5: gris pelo de Tento (fur_color #2E3036 aclarado), no marrón: el marrón se leía como vidrio-cuero (T-037.22t).
	# v6: gris NEUTRO (sin tinte), para separar en la revisión el color del vidrio del de lo de detrás.
	tmat.albedo_color = Color(0.2, 0.2, 0.2)
	tmat.roughness = 0.8
	tento.material_override = tmat
	tento.position = Vector3(0.05, 0.5, -0.45)
	root.add_child(tento)
	var bulb := OmniLight3D.new()
	# v6: con "neutral" la bombilla es blanca, para aislar cuánto marrón pone la luz cálida.
	bulb.light_color = Color(1.0, 1.0, 1.0) if _light == "neutral" else Color(1.0, 0.82, 0.6)
	bulb.light_energy = 2.2
	bulb.omni_range = 4.0
	bulb.shadow_enabled = true
	bulb.position = Vector3(-0.6, 2.0, 0.9)
	root.add_child(bulb)
	_glyph_mat = ShaderMaterial.new()
	_glyph_mat.shader = load("res://shaders/fx/dy_emissive_glyph.gdshader")
	_glyph_mat.set_shader_parameter(&"glyph_color", Color("#FF4632"))
	_glyph_mat.set_shader_parameter(&"stroke_sdf", _sdf3)
	_glyph_mat.set_shader_parameter(&"use_stroke_sdf", true)
	_glyph_mat.set_shader_parameter(&"stroke_sdf_rect", _rect3)
	var tm := _glyph_mesh(3)
	_glyph_mi = MeshInstance3D.new()
	_glyph_mi.mesh = tm
	_glyph_mi.material_override = _glyph_mat
	var ink := tm.get_aabb().get_center()
	var holder := Node3D.new()
	holder.position = Vector3(0, 0.75, 0)
	root.add_child(holder)
	holder.add_child(_glyph_mi)
	_glyph_mi.position = Vector3(-ink.x, -ink.y, GLYPH_DEPTH * 0.5)
	var cam := Camera3D.new()
	cam.fov = 40.0
	root.add_child(cam)
	cam.look_at_from_position(Vector3(0.0, 0.95, 1.35), Vector3(0, 0.72, 0))
	cam.current = true

func _setup_crt() -> void:
	var vp := SubViewport.new()
	vp.size = Vector2i(320, 240)
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(vp)
	var bg := ColorRect.new()
	bg.color = Color.BLACK
	bg.size = Vector2(320, 240)
	vp.add_child(bg)
	var lb := Label.new()
	lb.text = "APUESTAS\nABIERTAS\n\n3.172\n20:00:03"
	lb.add_theme_font_size_override("font_size", 30)
	lb.add_theme_color_override("font_color", Color(0.9, 0.9, 0.9))
	lb.position = Vector2(18, 10)
	vp.add_child(lb)
	var rec := Label.new()
	rec.text = "REC"
	rec.add_theme_font_size_override("font_size", 22)
	rec.add_theme_color_override("font_color", Color(1, 0.1, 0.08))
	rec.position = Vector2(250, 10)
	vp.add_child(rec)
	_crt_mat = ShaderMaterial.new()
	_crt_mat.shader = load("res://_probe/dy_crt_before.gdshader")
	_crt_mat.set_shader_parameter(&"content", vp.get_texture())
	var q := MeshInstance3D.new()
	var qm := QuadMesh.new()
	qm.size = Vector2(0.4, 0.3)
	q.mesh = qm
	q.material_override = _crt_mat
	root.add_child(q)
	var cam := Camera3D.new()
	cam.fov = 34.0
	root.add_child(cam)
	cam.look_at_from_position(Vector3(0.0, 0.0, 0.78), Vector3.ZERO)
	cam.current = true
	_cam = cam # T-067: lejos = 2,2 m

func _save(name: String) -> void:
	var img := root.get_texture().get_image()
	var p := _out.path_join(name)
	print("PROBE_SAVE ", name, " ", img.save_png(p), " ", img.get_size(), " fps=", Engine.get_frames_per_second())

func _process(_d: float) -> bool:
	_frame += 1
	if _mode == "glyph":
		match _frame:
			6: _finish_bake()
			20: _glyph_mi.set_instance_shader_parameter(&"gas_loss", 1.0)
			60:
				_save("probe_tube_gas1_close%s.png" % _suffix)
				if _light == "neutral":
					return true
			61: _glyph_mi.set_instance_shader_parameter(&"gas_loss", 0.5)
			80: _save("probe_tube_gas05_close%s.png" % _suffix)
			81: _glyph_mi.set_instance_shader_parameter(&"gas_loss", 0.0)
			100:
				_save("probe_tube_ref_close%s.png" % _suffix)
				return true
	else:
		match _frame:
			40: _save("crt_close_before.png")
			41: _cam.look_at_from_position(Vector3(0.0, 0.0, 2.2), Vector3.ZERO)
			45: _save("crt_far_before.png")
			46:
				_crt_mat.shader = load("res://shaders/fx/dy_crt.gdshader")
				_cam.look_at_from_position(Vector3(0.0, 0.0, 0.78), Vector3.ZERO)
			80: _save("crt_close_after.png")
			81: _cam.look_at_from_position(Vector3(0.0, 0.0, 2.2), Vector3.ZERO)
			85:
				_save("crt_far_after.png")
				return true
	return false
