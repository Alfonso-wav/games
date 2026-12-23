@tool
extends McpTestSuite
## Mole con sus animadores y su cápsula (T-021.E7c, T-014 F2). El Mole se monta con Mole.new() y
## sus hijos a mano: en el editor _ready no corre y no hay autoloads, así que solo se prueban los
## métodos que no los necesitan.

var _config: GameConfig
var _mole: Mole


func suite_name() -> String:
	return "mole"


func setup() -> void:
	_config = GameConfig.load_from_file(GameConfig.DEFAULT_PATH)
	_mole = Mole.new()
	var collision := CollisionShape3D.new()
	collision.name = "CollisionShape"
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.1
	capsule.height = 0.5
	collision.shape = capsule
	_mole.add_child(collision)
	_mole._load_tuning(_config)


func teardown() -> void:
	if is_instance_valid(_mole):
		_mole.free()


func _with_animator(animator: MoleAnimator) -> void:
	_mole.add_child(animator)
	_mole.animator = animator


func test_tree_animator_disables_distance_footsteps() -> void:
	# T-014 F2: con MoleAnimatorTree los pasos salen de sus marcas, nunca por distancia.
	_with_animator(MoleAnimatorTree.new())
	assert_false(_mole.uses_distance_footsteps(), "con el árbol no hay respaldo")
	var steps: int = 0
	for i: int in 100:
		if _mole._tick_footsteps(0.1):
			steps += 1
	assert_eq(steps, 0, "10 m andados con el árbol: 0 pasos por distancia")


func test_placeholder_and_no_animator_use_distance_footsteps() -> void:
	assert_true(_mole.uses_distance_footsteps(), "sin animador: respaldo")
	_with_animator(MolePlaceholderPoser.new())
	assert_true(_mole.uses_distance_footsteps(), "placeholder: respaldo")
	var steps: int = 0
	for i: int in 100:
		if _mole._tick_footsteps(0.1):
			steps += 1
	var expected: float = 10.0 / _config.footstep_fallback_distance_m
	assert_true(absf(steps - expected) <= 1.0, "un paso cada %.2f m: %d en 10 m" % [_config.footstep_fallback_distance_m, steps])


func test_capsule_comes_from_spec_data() -> void:
	# Spec §6: radio 0,3 y alto 1,4 (board.json character.capsule_*). La base queda en los pies.
	_mole.apply_capsule(_config)
	var collision := _mole.get_node(^"CollisionShape") as CollisionShape3D
	var capsule := collision.shape as CapsuleShape3D
	# La forma guarda float de 32 bits: se compara con tolerancia.
	assert_true(is_equal_approx(capsule.radius, _config.get_float("character", "capsule_radius_m")),
			"radio desde los datos: %f" % capsule.radius)
	assert_true(is_equal_approx(capsule.height, _config.get_float("character", "capsule_height_m")),
			"alto desde los datos: %f" % capsule.height)
	assert_true(collision.position.is_equal_approx(Vector3(0.0, capsule.height * 0.5, 0.0)),
			"base de la cápsula en y = 0: %s" % collision.position)


func test_mole_scene_animator_is_swappable_node() -> void:
	# E8: el animador es Visual/Animator, hermano del pivote del modelo; cambiarlo no mueve el modelo.
	var state: SceneState = (load("res://scenes/mole/mole.tscn") as PackedScene).get_state()
	var props: Dictionary = {}  # "ruta:propiedad" → valor
	var paths: Array[String] = []
	for i: int in state.get_node_count():
		var path: String = String(state.get_node_path(i))
		paths.append(path)
		for p: int in state.get_node_property_count(i):
			props["%s:%s" % [path, state.get_node_property_name(i, p)]] = state.get_node_property_value(i, p)
	assert_eq(props.get(".:animator"), NodePath("Visual/Animator"), "Mole.animator → Visual/Animator")
	assert_true(paths.has("./Visual/Pivot/Model"), "modelo bajo Visual/Pivot: %s" % [paths])
	assert_eq(props.get("./Visual/Animator:target"), NodePath("../Pivot"), "el animador apunta al pivote")
	assert_false(props.has(".:use_footstep_fallback_timer"), "sin el interruptor de pasos (F2)")
	# T-014b: target es de la base, así sobrevive al cambio de script de E8 sin tocar la escena.
	var tree_animator := MoleAnimatorTree.new()
	var has_target: bool = tree_animator.get_property_list().any(func(p: Dictionary) -> bool:
		return p["name"] == "target")
	tree_animator.free()
	assert_true(has_target, "MoleAnimatorTree hereda target de MoleAnimator")


func test_tree_animator_finds_player_under_target() -> void:
	# E8: con el glb bajo Visual/Pivot/Model, el árbol encuentra solo su AnimationPlayer.
	var pivot := Node3D.new()
	var model := Node3D.new()
	pivot.add_child(model)
	var player := AnimationPlayer.new()
	model.add_child(player)
	assert_eq(MoleAnimatorTree.find_animation_player(pivot), player, "AnimationPlayer bajo el pivote")
	assert_eq(MoleAnimatorTree.find_animation_player(null), null, "sin target → null")
	pivot.free()


func test_mole_scene_uses_rig_with_fallback() -> void:
	# T-021.E6: el topo del juego usa mole_v2_rig con MoleAnimatorTree; idle → idle_grip y las acciones sin clip
	# las anima el placeholder (Visual/Animator/Fallback) sobre el pivote. Respaldo: mole_block.tscn.
	var mole_scene := load("res://scenes/mole/mole.tscn") as PackedScene
	var mole := mole_scene.instantiate()
	var model: Node = mole.get_node(^"Visual/Pivot/Model")
	# T-049y-z: tento_v31 provisional (idle_limp, walk_limp, walk_limp_slow); v2 queda en mole_v2.tscn.
	assert_eq(model.scene_file_path, "res://assets/models/characters/tento_v31.glb", "modelo con rig v31")
	assert_true((model as Node3D).basis.z.z < -0.99,
			"girado 180° (frente del glb en +Z, L-023)")
	var animator := mole.get_node(^"Visual/Animator") as MoleAnimatorTree
	assert_true(animator != null, "Visual/Animator es MoleAnimatorTree")
	assert_eq(animator.clip_aliases.get(&"idle"), &"idle_limp", "idle → idle_limp")
	assert_eq(animator.clip_aliases.get(&"walk"), &"walk_limp_slow", "walk → walk_limp_slow")
	assert_eq(animator.clip_aliases.get(&"run"), &"walk_limp", "run → walk_limp")
	assert_true(animator.fallback_animator is MolePlaceholderPoser, "respaldo placeholder")
	assert_eq(animator.fallback_animator.target, mole.get_node(^"Visual/Pivot"), "el respaldo mueve el pivote")
	mole.free()
	var backup := load("res://scenes/mole/mole_block.tscn") as PackedScene
	assert_true(backup != null and backup.can_instantiate(), "mole_block.tscn disponible para volver atrás")
	var v2 := load("res://scenes/mole/mole_v2.tscn") as PackedScene
	assert_true(v2 != null and v2.can_instantiate(), "mole_v2.tscn disponible para volver a v2")


func test_cine_pose_turns_visual_not_root() -> void:
	# T-049y-v: el marcador gira _visual; la raíz no gira nunca (ni en el cine ni al soltarlo).
	# Necesita el árbol (global_*) y, dentro, Mole._ready lee GameState.config: solo headless.
	if Engine.is_editor_hint():
		skip("Mole._ready necesita GameState real: se prueba con run_tests_headless.ps1.")
		return
	var visual := Node3D.new()
	visual.name = "Visual"
	_mole.add_child(visual)
	_mole._visual = visual
	var root: Window = (Engine.get_main_loop() as SceneTree).root
	var marker := Node3D.new()
	root.add_child(_mole)
	root.add_child(marker)
	marker.global_transform = Transform3D(Basis(Vector3.UP, PI), Vector3(2.0, 0.05, 3.0))
	_mole.cine_pose(&"idle", marker)
	assert_true(_mole.global_basis.is_equal_approx(Basis.IDENTITY), "la raíz no gira en el cine")
	assert_true(_mole.global_position.is_equal_approx(Vector3(2.0, 0.05, 3.0)), "sitio del marcador")
	assert_true(visual.global_basis.z.is_equal_approx(marker.global_basis.z), "Visual mira como el marcador")
	# T-076: en el cine no entra nada, tampoco _input (dispositivo de las marchas), y la marcha se apaga.
	_mole._fast_gear = true
	_mole.set_cine_control(true)
	assert_false(_mole.is_processing_input(), "_input apagado en el cine")
	assert_false(_mole.is_processing_unhandled_input(), "_unhandled_input apagado en el cine")
	assert_false(_mole._fast_gear, "la marcha rápida no sobrevive al cine")
	_mole._visual_deg = 90.0
	_mole.set_cine_control(false)
	assert_true(_mole.is_processing_input(), "_input vuelve al soltar")
	assert_true(_mole.global_basis.is_equal_approx(Basis.IDENTITY), "la raíz sigue sin girar al soltar")
	assert_true(is_equal_approx(visual.rotation.y, BoardGeometry.heading_to_rotation_y(90.0)), "Visual vuelve al rumbo de partida")
	root.remove_child(_mole)
	marker.free()


## T-076a: animador de prueba que marca la vara (como MoleAnimatorTree con stick_plant en board.json).
class CaneMarkAnimator extends MoleAnimator:
	func emits_cane_marker() -> bool:
		return true


func _record_footsteps(action: Callable) -> Array[StringName]:
	var got: Array[StringName] = []
	var cb := func(kind: StringName) -> void: got.append(kind)
	Events.footstep.connect(cb)
	action.call()
	Events.footstep.disconnect(cb)
	return got


func test_cane_only_on_stick_plant_when_animator_marks_it() -> void:
	# En el editor los autoloads son marcadores sin señales: solo headless.
	if Engine.is_editor_hint():
		skip("Necesita Events real: se prueba con run_tests_headless.ps1.")
		return
	_with_animator(CaneMarkAnimator.new())
	_mole.cane_on_bad_step = true
	var bad := _record_footsteps(func() -> void: _mole.emit_footstep(&"step_bad"))
	assert_eq(bad, [&"step_bad"] as Array[StringName], "step_bad con animador que marca la vara: sin cane")
	var plant := _record_footsteps(func() -> void: _mole._on_animator_marker_reached(MoleAnimator.MARKER_STICK_PLANT))
	assert_eq(plant, [&"cane"] as Array[StringName], "stick_plant: suena la vara una vez")


func test_cane_with_step_bad_when_animator_does_not_mark_it() -> void:
	if Engine.is_editor_hint():
		skip("Necesita Events real: se prueba con run_tests_headless.ps1.")
		return
	_with_animator(MoleAnimator.new())
	_mole.cane_on_bad_step = true
	var bad := _record_footsteps(func() -> void: _mole.emit_footstep(&"step_bad"))
	assert_eq(bad, [&"step_bad", &"cane"] as Array[StringName], "sin marca de vara: cane junto a step_bad")


func test_orox_poser_overrides_max_speed_tento_keeps_config() -> void:
	# T-164c: con OroxPoser manda locomotion.json (2,25); sin él (Tento) sigue GameConfig.
	var tento_speed: float = _mole._max_speed
	assert_true(absf(tento_speed - _config.max_speed_mps) < 0.001, "Tento: velocidad de GameConfig")
	var tento_fast: float = _mole._gears.fast_speed if _mole._gears != null else -1.0
	var poser: OroxPoser = OroxPoser.new()
	poser._load_data()
	_with_animator(poser)
	_mole._load_tuning(_config)
	assert_true(absf(_mole._max_speed - 2.25) < 0.001, "Orox: max_speed 2,25")
	if _mole._gears != null:
		assert_true(absf(_mole._gears.fast_speed - 2.25) < 0.001, "Orox: marcha rápida 2,25")
		assert_true(absf(_mole._gears.slow_speed - 0.97) < 0.001, "Orox: marcha lenta 0,97")
	assert_true(absf(_mole._quantize_target(0.15) - 0.34) < 0.001, "Orox: objetivo 0,15 sube a 0,34 (T-171 §3)")
	assert_eq(_mole._quantize_target(0.0), 0.0, "Orox: objetivo 0 sigue 0")
	assert_true(absf(_mole._quantize_target(0.97) - 0.97) < 0.001, "Orox: 0,97 intacto")
	assert_true(absf(_config.max_speed_mps - tento_speed) < 0.001, "GameConfig intacto")
	_mole.animator = null
	_mole._load_tuning(_config)
	assert_true(absf(_mole._max_speed - tento_speed) < 0.001, "sin Orox vuelve a Tento")
	assert_true(absf(_mole._quantize_target(0.15) - 0.15) < 0.001, "Tento: sin cuantizar")
	if _mole._gears != null:
		assert_true(absf(_mole._gears.fast_speed - tento_fast) < 0.001, "Tento conserva su marcha rápida")
