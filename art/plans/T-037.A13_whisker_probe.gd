extends SceneTree
# T-037.A13: bigotes y terrones de Tento v31. Args: out_dir fix(none|msaa4|widen|widen_msaa4)
var _out := ""
var _fix := "none"
var _scn: Node3D
var _wh: MeshInstance3D
var _cam: Camera3D
var _views := [["far", 7.0, 30.0], ["mid", 3.0, 30.0], ["close", 1.0, 40.0]]
var _tgt := Vector3(0.02, 1.0, 0.55)

func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	_out = a[0]
	if a.size() > 1:
		_fix = a[1]
	DisplayServer.window_set_size(Vector2i(1280, 720))
	root.size = Vector2i(1280, 720)
	root.msaa_3d = Viewport.MSAA_4X if _fix.ends_with("msaa4") else Viewport.MSAA_2X
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(0.03, 0.03, 0.035)
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color(0.12, 0.12, 0.14)
	env.environment.tonemap_mode = Environment.TONE_MAPPER_AGX
	root.add_child(env)
	var doc := GLTFDocument.new()
	var st := GLTFState.new()
	doc.append_from_file("res://assets/models/characters/tento_v31.glb", st)
	_scn = doc.generate_scene(st)
	root.add_child(_scn)
	_wh = _scn.find_child("Tento_whiskers", true, false)
	var mat := (_wh.mesh as ArrayMesh).surface_get_material(0) as BaseMaterial3D
	if _fix.begins_with("widen"):
		var sm := ShaderMaterial.new()
		sm.shader = load("res://shaders/characters/dy_whisker_min.gdshader")
		sm.set_shader_parameter(&"albedo_tex", mat.albedo_texture)
		sm.set_shader_parameter(&"normal_tex", mat.normal_texture)
		_wh.material_override = sm
	var key := SpotLight3D.new()
	key.light_energy = 14.0
	key.spot_range = 12.0
	key.spot_angle = 35.0
	key.light_color = Color(1.0, 0.82, 0.62)
	key.shadow_enabled = true
	root.add_child(key)
	key.look_at_from_position(_tgt + Vector3(0.8, 1.2, 2.2), _tgt)
	var rim := DirectionalLight3D.new()
	rim.light_energy = 0.8
	rim.light_color = Color(0.55, 0.7, 1.0)
	root.add_child(rim)
	rim.look_at_from_position(Vector3(-1, 1, -2), Vector3.ZERO)
	_cam = Camera3D.new()
	root.add_child(_cam)
	_cam.current = true
	if a.size() > 2:
		_tgt = Vector3(0.0, 0.69, 0.16)
		_views = [["clods", 1.1, 35.0]]
		key.look_at_from_position(_tgt + Vector3(0.6, 0.9, 1.4), _tgt)
	_run.call_deferred()

func _shot() -> Image:
	return root.get_texture().get_image()

func _run() -> void:
	for _w in 10:
		await process_frame
	for v in _views:
		_cam.fov = v[2]
		var dir := Vector3(0.45, 0.2, 1.0).normalized()
		var cnts := []
		for k in 6:
			var off := Vector3(0.0004 * float(k) * float(v[1]), 0.0003 * float(k) * float(v[1]), 0.0)
			_cam.look_at_from_position(_tgt + dir * float(v[1]) + off, _tgt)
			_wh.visible = true
			await process_frame
			await process_frame
			var im := _shot()
			if k == 0:
				im.save_png(_out + "/w_%s_%s.png" % [_fix, v[0]])
			_wh.visible = false
			await process_frame
			await process_frame
			var b := _shot()
			_wh.visible = true
			var ad := im.get_data()
			var bd := b.get_data()
			var c := 0
			for i in range(0, ad.size(), 4):
				if absi(int(ad[i]) - int(bd[i])) + absi(int(ad[i + 1]) - int(bd[i + 1])) + absi(int(ad[i + 2]) - int(bd[i + 2])) > 6:
					c += 1
			cnts.append(c)
		print("WH_PX ", _fix, " | ", v[0], " | ", cnts)
	quit()
