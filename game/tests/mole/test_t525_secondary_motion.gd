@tool
extends McpTestSuite
## T-525: estructura y datos de bigotes/cabeceo. El comportamiento en frames reales (0 NaN, reentrada,
## fps 30/60/144) lo cubre tests/mole/t525_frames.gd (script de SceneTree: Skeleton3D.advance() no
## ejecuta los modificadores de forma sincrona y las suites no pueden esperar frames).

const MOLE_SCENE := "res://scenes/mole/mole.tscn"
const DT := 1.0 / 60.0

var _holder: Node3D


func _setup_mole() -> Array:
	var mole: Node = (load(MOLE_SCENE) as PackedScene).instantiate()
	((mole.get_node_or_null("OroxEyeController")) as OroxEyeController).warn_no_eyes = false
	mole.set("use_orox", false)
	_holder = Node3D.new()
	(Engine.get_main_loop() as SceneTree).root.add_child(_holder)
	_holder.add_child(mole)
	var skel: Skeleton3D = _find_skel(mole)
	return [mole, skel]


func _find_skel(n: Node) -> Skeleton3D:
	if n is Skeleton3D:
		return n as Skeleton3D
	for c: Node in n.get_children():
		var s: Skeleton3D = _find_skel(c)
		if s != null:
			return s
	return null


func _cfg() -> Dictionary:
	var d: Variant = JsonFile.load_dictionary("res://data/minesweeper3d/board.json", "t525", true)
	return (d if d != null else {}).get("mole", {})


func _angle_from_rest(skel: Skeleton3D, bone: int) -> float:
	var rest: Quaternion = skel.get_bone_rest(bone).basis.get_rotation_quaternion()
	var cur: Quaternion = skel.get_bone_pose_rotation(bone)
	return rad_to_deg(rest.angle_to(cur))


func _all_finite(skel: Skeleton3D) -> bool:
	for i: int in skel.get_bone_count():
		var t: Transform3D = skel.get_bone_global_pose(i)
		if not (t.origin.is_finite() and t.basis.x.is_finite() and t.basis.y.is_finite() and t.basis.z.is_finite()):
			return false
	return true


func suite_name() -> String:
	return "t525"


func test_setup_structure() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads: se prueba con run_tests_headless.ps1.")
		return
	var pair: Array = _setup_mole()
	var skel: Skeleton3D = pair[1]
	var sm := MoleSecondaryMotion.new()
	assert_true(sm.setup(skel, _cfg()), "el rig trae whisker_L/R y Head")
	assert_eq(sm.simulator.get_setting_count(), 2, "2 cadenas")
	assert_eq(sm.simulator.get_end_bone_name(0), "whisker_L", "cadena 0 = whisker_L")
	assert_true(sm.simulator.is_end_bone_extended(0), "extend_end_bone activo")
	assert_true(sm.simulator.get_index() < sm.head.get_index(), "simulador antes que HeadLean")
	assert_eq(skel.modifier_callback_mode_process, Skeleton3D.MODIFIER_CALLBACK_MODE_PROCESS_IDLE, "T-540.2: modo idle (con physics el modificador corria 2-3 veces por tick)")
	var before: int = skel.get_child_count()
	assert_true(sm.setup(skel, _cfg()), "setup idempotente")
	assert_eq(skel.get_child_count(), before, "no duplica nodos")
	_holder.free()


func test_data_keys_and_copies() -> void:
	var game_cfg: Dictionary = _cfg()
	for key: String in ["whisker_enabled", "whisker_end_length_m", "whisker_stiffness", "whisker_drag", "whisker_gravity",
			"whisker_radius_m", "head_lean_enabled", "head_lean_max_deg", "head_lean_spring_omega",
			"head_lean_spring_zeta", "head_lean_counter_ratio"]:
		assert_true(game_cfg.has(key), "board.json mole.%s" % key)
	var length: float = float(game_cfg.get("whisker_end_length_m", 0.0))
	assert_true(length >= 0.15 and length <= 0.20, "end_bone_length 0,15-0,20 m")
	var twin: String = "res://../design/data/minesweeper3d/board.json"
	if FileAccess.file_exists(twin):
		assert_eq(FileAccess.get_file_as_string(twin), FileAccess.get_file_as_string("res://data/minesweeper3d/board.json"), "copias de datos identicas")
