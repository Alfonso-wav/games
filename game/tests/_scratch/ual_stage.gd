@tool
extends Node3D
## Escenario de capturas de T-021.E4b (scratch). Construye en _ready, sin owner (no se guarda).
const SCALE := 0.78  # maniquí 1,8 m -> altura de Tento 1,40 m
func _ready() -> void:
	var cfg: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://tests/out/stage_cfg.json"))
	var rows: Array = cfg["rows"]
	var phases: Array = cfg["phases"]
	var sp := float(cfg.get("spacing", 1.25))
	var light := DirectionalLight3D.new()
	light.rotation_degrees = Vector3(-50, -35, 0)
	light.shadow_enabled = true
	add_child(light)
	var env := WorldEnvironment.new()
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color(0.957, 0.89, 0.784)
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color(0.85, 0.88, 0.95)
	e.ambient_light_energy = 0.7
	env.environment = e
	add_child(env)
	var floor_mesh := MeshInstance3D.new()
	var pm := PlaneMesh.new(); pm.size = Vector2(30, 30)
	floor_mesh.mesh = pm
	var fm := StandardMaterial3D.new(); fm.albedo_color = Color(0.55, 0.62, 0.45)
	floor_mesh.material_override = fm
	add_child(floor_mesh)
	var zspan := (rows.size() - 1) * 1.3
	for r in rows.size():
		var row: Dictionary = rows[r]
		var scene: PackedScene = load("res://assets/animations/quaternius_ual/%s.glb" % row["glb"])
		for p in phases.size():
			var inst: Node3D = scene.instantiate()
			inst.scale = Vector3.ONE * SCALE
			inst.rotation_degrees.y = float(cfg.get("yaw", 145.0))
			inst.position = Vector3((p - (phases.size() - 1) * 0.5) * sp, 0, (r * 1.3) - zspan * 0.5)
			add_child(inst)
			var sk: Skeleton3D = inst.find_children("*", "Skeleton3D", true, false)[0]
			var ap: AnimationPlayer = inst.find_children("*", "AnimationPlayer", true, false)[0]
			var an := ap.get_animation(row["clip"])
			var t: float = float(phases[p]) * an.length
			sk.reset_bone_poses()
			for tr in an.get_track_count():
				var ty := an.track_get_type(tr)
				var bn := sk.find_bone(an.track_get_path(tr).get_concatenated_subnames())
				if bn < 0: continue
				if ty == Animation.TYPE_POSITION_3D: sk.set_bone_pose_position(bn, an.position_track_interpolate(tr, t))
				elif ty == Animation.TYPE_ROTATION_3D: sk.set_bone_pose_rotation(bn, an.rotation_track_interpolate(tr, t))
	var cam := Camera3D.new()
	cam.fov = 60.0
	add_child(cam)
	var pivot := Vector3(0, 0.7, 0)
	var d: float = float(cfg.get("distance", 6.0))
	cam.look_at_from_position(pivot + Vector3(0, 0.7071, 0.7071) * d, pivot)
	cam.current = true
