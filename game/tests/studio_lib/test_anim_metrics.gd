@tool
extends McpTestSuite
## AnimMetrics (studio_lib, T-021.E5) sobre un esqueleto sintético: raíz, cadera, dos pies y una
## vara. La marcha se genera por fórmula, así se sabe de antemano qué debe dar cada métrica.
## Andar de Tento v2 (board.json v3): 1,2 m/s, 3 pasos/s → ciclo de 2/3 s.

const RATE_HZ := 120.0
const SPEED_MPS := 1.2
const CYCLE_S := 2.0 / 3.0
const DUTY := 0.6  # fracción del ciclo con el pie en el suelo
const ANKLE_Y := 0.08
const LIFT_M := 0.12
const HIP_Y := 0.5
const FORWARD := Vector3(0.0, 0.0, -1.0)
const BONES := ["root", "hips", "foot.L", "foot.R", "stick"]
const WALK_CONFIG := {"feet": ["foot.L", "foot.R"], "hips": "hips", "loop_bones": ["hips", "foot.L", "foot.R"]}
const STICK_OFFSET := Vector3(0.0, 0.9, 0.0)


func suite_name() -> String:
	return "anim_metrics"


# --- Esqueleto y marcha sintéticos -------------------------------------------------------------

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


## Avance del pie respecto a la raíz (positivo = por delante) y altura, en la fase p ∈ [0, 1).
## En el apoyo el pie retrocede a la velocidad de autor (queda quieto en el mundo); slip_m lo
## arrastra hacia delante durante el apoyo. El vuelo es un Hermite con velocidad cero en el mundo
## en los extremos.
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


## Pone la pose del instante t. opts: author_speed, slip_m, hip_amp_m, hip_drift_deg, stick_peak_s.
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


## Captura en vivo duration_s a 120 Hz, con la raíz a root_speed hacia delante.
func _capture(opts: Dictionary, duration_s: float, root_speed: float = SPEED_MPS) -> AnimMetrics:
	var skeleton := _make_skeleton()
	var metrics := AnimMetrics.new(PackedStringArray(BONES), RATE_HZ)
	for frame in int(round(duration_s * RATE_HZ)) + 1:
		var t := frame / RATE_HZ
		_pose(skeleton, t, opts)
		metrics.capture_with_root(skeleton, t, Transform3D(Basis.IDENTITY, FORWARD * root_speed * t))
	skeleton.free()
	return metrics


func _walk(opts: Dictionary = {}, root_speed: float = SPEED_MPS) -> Dictionary:
	return _capture(opts, CYCLE_S * 2.5, root_speed).analyze(WALK_CONFIG)


# --- Tests ------------------------------------------------------------------------------------

func test_capture_reads_world_pose() -> void:
	var skeleton := _make_skeleton()
	var metrics := AnimMetrics.new(PackedStringArray(["hips", "stick", "missing_bone"]), RATE_HZ)
	metrics.warn_missing = false  # el hueso ausente es a proposito: sin traza en la salida
	metrics.capture_with_root(skeleton, 0.0, Transform3D(Basis.IDENTITY, Vector3(1.0, 0.0, 0.0)))
	skeleton.free()
	assert_eq(metrics.get_frame_count(), 1)
	assert_eq(metrics.missing_bones, PackedStringArray(["missing_bone"]), "Queda registrado el hueso ausente")
	assert_eq(metrics.get_bone_names().size(), 2, "El hueso que no existe se ignora con aviso")
	var data: Dictionary = metrics.analyze({})
	assert_eq(data["frames"], 1)
	assert_false(data["q5_loop_continuity"]["evaluated"], "Un solo frame no permite comparar el bucle")


func test_clean_walk_passes_all() -> void:
	var data := _walk()
	assert_true(data["q1_foot_skate"]["pass"], "Q1 limpio: %s" % [data["q1_foot_skate"]])
	assert_eq(data["q1_foot_skate"]["feet"]["foot.L"]["contacts"], 3, "foot.L apoya 3 veces en 2,5 ciclos")
	assert_true(data["q2_speed_error"]["pass"], "Q2 limpio: %s" % [data["q2_speed_error"]])
	assert_true(data["q4_hip_curve"]["pass"], "Q4 limpio: %s" % [data["q4_hip_curve"]])
	assert_eq(data["q4_hip_curve"]["minima"], 2)
	assert_eq(data["q4_hip_curve"]["maxima"], 2)
	assert_true(absf(float(data["q4_hip_curve"]["cycle_s"]) - CYCLE_S) < 0.02, "Ciclo detectado por los apoyos")
	assert_true(data["q5_loop_continuity"]["pass"], "Q5 limpio: %s" % [data["q5_loop_continuity"]])
	assert_false(data["q8_timing"]["evaluated"], "Sin marcadores no se evalúa Q8")
	assert_true(data["pass"], "Todas las evaluadas en verde")


func test_slipped_foot_fails_q1() -> void:
	var data := _walk({"slip_m": 0.05})
	var q1: Dictionary = data["q1_foot_skate"]
	assert_false(q1["pass"], "Un pie deslizado 5 cm suspende Q1: %s" % [q1])
	assert_true(float(q1["feet"]["foot.L"]["max_skate_m"]) >= 0.045, "Mide el deslizamiento de foot.L")
	assert_true(float(q1["feet"]["foot.R"]["max_skate_m"]) <= 0.02, "foot.R sigue limpio")
	assert_false(data["pass"])


func test_speed_mismatch_fails_q2() -> void:
	var data := _walk({}, SPEED_MPS * 1.1)
	var q2: Dictionary = data["q2_speed_error"]
	assert_false(q2["pass"], "Raíz un 10 %% más rápida que el clip: %s" % [q2])
	assert_true(absf(float(q2["error"]) - 0.0909) < 0.01, "error = |1,2 − 1,32| / 1,32")


func test_flat_hips_fail_q4() -> void:
	var low := _walk({"hip_amp_m": 0.01})["q4_hip_curve"] as Dictionary
	assert_false(low["pass"], "Amplitud 2 cm < 3 cm: %s" % [low])
	assert_eq(low["minima"], 2, "La forma sigue siendo correcta")
	var flat := _walk({"hip_amp_m": 0.0})["q4_hip_curve"] as Dictionary
	assert_false(flat["pass"], "Cadera plana")
	assert_eq(flat["maxima"], 0)


func test_drifting_loop_fails_q5() -> void:
	var data: Dictionary = _capture({"hip_drift_deg": 2.0}, CYCLE_S).analyze(WALK_CONFIG)
	var q5: Dictionary = data["q5_loop_continuity"]
	assert_false(q5["pass"], "La cadera gira 2° de más en un ciclo: %s" % [q5])
	assert_eq(q5["worst_bone"], "hips")
	assert_true(absf(float(q5["max_deg"]) - 2.0) < 0.05)


func test_marker_timing_q8() -> void:
	var metrics := _capture({"stick_peak_s": 0.10}, 0.5, 0.0)
	var marker := {"name": "impact", "bone": "stick", "offset": STICK_OFFSET, "expected_s": 0.10}
	var hit: Dictionary = metrics.analyze({"markers": [marker]})["q8_timing"]
	assert_true(hit["pass"], "Pico de la punta a 0,10 s: %s" % [hit])
	assert_true(absf(float(hit["markers"]["impact"]["measured_s"]) - 0.10) <= 1.0 / RATE_HZ)
	var late := marker.duplicate()
	late["expected_s"] = 0.20
	late["offset"] = [0.0, 0.9, 0.0]  # también acepta la forma JSON
	var miss: Dictionary = metrics.analyze({"markers": [late]})["q8_timing"]
	assert_false(miss["pass"], "0,10 s frente a 0,20 s esperado está fuera de ±1 f a 30 fps")


func test_sample_animation_clip_in_place() -> void:
	var skeleton := _make_skeleton()
	var anim := Animation.new()
	anim.length = CYCLE_S
	anim.loop_mode = Animation.LOOP_LINEAR
	var tracks := {}
	for bone: String in ["hips", "foot.L", "foot.R"]:
		var track := anim.add_track(Animation.TYPE_POSITION_3D)
		anim.track_set_path(track, NodePath("Skeleton3D:" + bone))
		tracks[bone] = track
	var hips_rot := anim.add_track(Animation.TYPE_ROTATION_3D)
	anim.track_set_path(hips_rot, NodePath("Skeleton3D:hips"))
	var keys := int(round(CYCLE_S * RATE_HZ))
	for k in keys + 1:
		var t := minf(k / RATE_HZ, CYCLE_S)
		_pose(skeleton, t, {})
		for bone: String in tracks:
			anim.position_track_insert_key(tracks[bone], t, skeleton.get_bone_pose_position(skeleton.find_bone(bone)))
		anim.rotation_track_insert_key(hips_rot, t, skeleton.get_bone_pose_rotation(1))
	var metrics := AnimMetrics.new(PackedStringArray(BONES), RATE_HZ)
	var frames := metrics.sample_animation(anim, skeleton, Transform3D.IDENTITY, FORWARD * SPEED_MPS)
	skeleton.free()
	assert_eq(frames, keys + 1, "De 0 a length, ambos incluidos")
	var config: Dictionary = WALK_CONFIG.duplicate()
	config["cycle_s"] = CYCLE_S
	var data: Dictionary = metrics.analyze(config)
	assert_true(data["q1_foot_skate"]["pass"], "Clip in place a su velocidad: %s" % [data["q1_foot_skate"]])
	assert_true(data["q2_speed_error"]["pass"], "%s" % [data["q2_speed_error"]])
	assert_true(data["q4_hip_curve"]["pass"], "%s" % [data["q4_hip_curve"]])
	assert_true(data["q5_loop_continuity"]["pass"], "Primer y último frame iguales: %s" % [data["q5_loop_continuity"]])


func test_json_has_schema_fields() -> void:
	var metrics := _capture({}, CYCLE_S * 2.5)
	var parsed: Variant = JSON.parse_string(metrics.to_json(WALK_CONFIG))
	assert_true(parsed is Dictionary, "to_json devuelve un objeto JSON válido")
	var data: Dictionary = parsed
	for key in ["tool", "schema_version", "engine", "sample_rate_hz", "frames", "duration_s", "pass",
			"q1_foot_skate", "q2_speed_error", "q4_hip_curve", "q5_loop_continuity", "q8_timing"]:
		assert_has_key(data, key)
	assert_eq(data["tool"], "anim_metrics")
	assert_eq(int(data["sample_rate_hz"]), 120)
