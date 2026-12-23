extends SceneTree
## Lado Godot de la prueba de equivalencia de anim_metrics.py (T-021.E3).
## Reconstruye la marcha sintetica de game/tests/studio_lib/test_anim_metrics.gd, mide con AnimMetrics
## (GDScript) y vuelca un JSON con todos los casos. Lo lanza test_anim_metrics_bpy.py sobre una COPIA del
## proyecto (nunca en game/ con el editor abierto):
##   Godot_console.exe --headless --path <copia> -s res://../tools/... (ver test_anim_metrics_bpy.py)
##   argumentos de usuario tras "--": <ruta_salida.json>

const AnimMetricsScript := preload("res://addons/studio_lib/anim/anim_metrics.gd")
const RATE_HZ := 120.0
const SPEED_MPS := 1.2
const CYCLE_S := 2.0 / 3.0
const DUTY := 0.6
const ANKLE_Y := 0.08
const LIFT_M := 0.12
const HIP_Y := 0.5
const FORWARD := Vector3(0.0, 0.0, -1.0)
const BONES := ["root", "hips", "foot.L", "foot.R", "stick"]
const WALK_CONFIG := {"feet": ["foot.L", "foot.R"], "hips": "hips", "loop_bones": ["hips", "foot.L", "foot.R"]}
const STICK_OFFSET := Vector3(0.0, 0.9, 0.0)


func _make_skeleton() -> Skeleton3D:
	var skeleton := Skeleton3D.new()
	for bone_name: String in BONES:
		skeleton.add_bone(bone_name)
	skeleton.set_bone_parent(1, 0)
	skeleton.set_bone_parent(2, 0)
	skeleton.set_bone_parent(3, 0)
	skeleton.set_bone_parent(4, 1)
	skeleton.set_bone_rest(1, Transform3D(Basis.IDENTITY, Vector3(0.0, HIP_Y, 0.0)))
	skeleton.set_bone_rest(4, Transform3D(Basis.IDENTITY, Vector3(0.2, 0.0, 0.0)))
	skeleton.reset_bone_poses()
	return skeleton


func _foot(p: float, author_speed: float, slip_m: float) -> Vector2:
	var stance_len := author_speed * DUTY * CYCLE_S
	if p < DUTY:
		var u := p / DUTY
		return Vector2(stance_len * 0.5 - stance_len * u + slip_m * u, ANKLE_Y)
	var u := (p - DUTY) / (1.0 - DUTY)
	var p0 := -stance_len * 0.5 + slip_m
	var p1 := stance_len * 0.5
	var m := -author_speed * (1.0 - DUTY) * CYCLE_S
	var u2 := u * u
	var u3 := u2 * u
	var f := (2.0 * u3 - 3.0 * u2 + 1.0) * p0 + (u3 - 2.0 * u2 + u) * m \
			+ (-2.0 * u3 + 3.0 * u2) * p1 + (u3 - u2) * m
	return Vector2(f, ANKLE_Y + LIFT_M * sin(PI * u))


func _pose(skeleton: Skeleton3D, t: float, opts: Dictionary) -> void:
	var author: float = opts.get("author_speed", SPEED_MPS)
	var phase := fposmod(t / CYCLE_S, 1.0)
	var foot_l := _foot(phase, author, opts.get("slip_m", 0.0))
	var foot_r := _foot(fposmod(phase + 0.5, 1.0), author, 0.0)
	skeleton.set_bone_pose_position(2, Vector3(-0.1, foot_l.y, 0.0) + FORWARD * foot_l.x)
	skeleton.set_bone_pose_position(3, Vector3(0.1, foot_r.y, 0.0) + FORWARD * foot_r.x)
	var hip_amp: float = opts.get("hip_amp_m", 0.02)
	skeleton.set_bone_pose_position(1, Vector3(0.0, HIP_Y + hip_amp * cos(TAU * 2.0 * t / CYCLE_S), 0.0))
	var yaw_deg := 5.0 * sin(TAU * t / CYCLE_S) + float(opts.get("hip_drift_deg", 0.0)) * t / CYCLE_S
	skeleton.set_bone_pose_rotation(1, Quaternion(Vector3.UP, deg_to_rad(yaw_deg)))
	var peak: float = opts.get("stick_peak_s", -1.0)
	if peak >= 0.0:
		var swing := deg_to_rad(90.0) / (1.0 + exp(-(t - peak) / 0.02))
		skeleton.set_bone_pose_rotation(4, Quaternion(Vector3.RIGHT, swing))


func _capture(opts: Dictionary, duration_s: float, root_speed: float = SPEED_MPS) -> RefCounted:
	var skeleton := _make_skeleton()
	var metrics: RefCounted = AnimMetricsScript.new(PackedStringArray(BONES), RATE_HZ)
	for frame in int(round(duration_s * RATE_HZ)) + 1:
		var t := frame / RATE_HZ
		_pose(skeleton, t, opts)
		metrics.capture_with_root(skeleton, t, Transform3D(Basis.IDENTITY, FORWARD * root_speed * t))
	skeleton.free()
	return metrics


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var out_path: String = args[0] if args.size() > 0 else "anim_metrics_godot.json"
	var marker := {"name": "impact", "bone": "stick", "offset": [STICK_OFFSET.x, STICK_OFFSET.y, STICK_OFFSET.z], "expected_s": 0.10}
	var cfg_marker := {"markers": [marker]}
	var cases := {
		"walk": _capture({}, CYCLE_S * 2.5).analyze(WALK_CONFIG),
		"slip": _capture({"slip_m": 0.05}, CYCLE_S * 2.5).analyze(WALK_CONFIG),
		"speed": _capture({}, CYCLE_S * 2.5, SPEED_MPS * 1.1).analyze(WALK_CONFIG),
		"flat_hips": _capture({"hip_amp_m": 0.0}, CYCLE_S * 2.5).analyze(WALK_CONFIG),
		"drift": _capture({"hip_drift_deg": 2.0}, CYCLE_S).analyze(WALK_CONFIG),
		"marker": _capture({"stick_peak_s": 0.10}, 0.5, 0.0).analyze(cfg_marker),
	}
	var f := FileAccess.open(out_path, FileAccess.WRITE)
	if f == null:
		push_error("no puedo escribir " + out_path)
		quit(1)
		return
	f.store_string(JSON.stringify(cases, "\t"))
	f.close()
	print("anim_metrics_reference: ", cases.size(), " casos -> ", out_path)
	quit(0)
