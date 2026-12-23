extends SceneTree
# T-050c: sonda aislada del pelo horneado (se copia a la copia headless, nunca a game/).
const LAYERS := 40
var _frames := 0
var _out := ""

func _shell_sphere(mat: ShaderMaterial, pos: Vector3) -> void:
	var mesh := SphereMesh.new()
	mesh.radius = 0.25
	mesh.height = 0.5
	for i in LAYERS + 1:
		var mi := MeshInstance3D.new()
		mi.mesh = mesh
		mi.material_override = mat
		mi.position = pos
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if i > 0 else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		root.add_child(mi)
		mi.set_instance_shader_parameter(&"shell_t", float(i) / float(LAYERS))

func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	_out = args[0] if args.size() > 0 else "user://fur_probe.png"
	root.size = Vector2i(1280, 540)
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(0.015, 0.014, 0.016)
	env.environment.ambient_light_color = Color(0.05, 0.05, 0.06)
	env.environment.tonemap_mode = Environment.TONE_MAPPER_AGX
	root.add_child(env)
	var key := SpotLight3D.new()

	key.light_energy = 14.0
	key.spot_range = 5.0
	key.spot_angle = 40.0
	key.shadow_enabled = true
	key.light_color = Color(1.0, 0.86, 0.68)
	root.add_child(key)
	key.look_at_from_position(Vector3(0.9, 1.3, 1.6), Vector3(0, 0.3, 0))
	var rim := DirectionalLight3D.new()
	rim.light_energy = 0.6
	rim.light_color = Color(0.55, 0.7, 1.0)
	root.add_child(rim)
	rim.look_at_from_position(Vector3(0, 1, -2), Vector3(0, 0.3, 0))
	var cam := Camera3D.new()
	cam.fov = 24.0
	root.add_child(cam)
	cam.look_at_from_position(Vector3(0, 0.45, 2.4), Vector3(0, 0.3, 0))
	cam.current = true
	var baked: ShaderMaterial = load("res://materials/fur_test/tento_fur_baked_test.tres")
	var proc: ShaderMaterial = baked.duplicate()
	proc.set_shader_parameter(&"use_baked_maps", false)
	var dbg: ShaderMaterial = baked.duplicate()
	dbg.set_shader_parameter(&"baked_debug", 1)
	_shell_sphere(proc, Vector3(-0.65, 0.3, 0))
	_shell_sphere(baked, Vector3(0, 0.3, 0))
	_shell_sphere(dbg, Vector3(0.65, 0.3, 0))

func _process(_d: float) -> bool:
	_frames += 1
	if _frames == 30:
		var img := root.get_texture().get_image()
		print("PROBE_SAVE ", img.save_png(_out), " ", img.get_size(), " fps=", Engine.get_frames_per_second())
		return true
	return false
