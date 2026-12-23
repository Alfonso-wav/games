@tool
extends McpTestSuite
## T-629.6: cámara por datos de nivel. En el recibidor las 21 losas entran en cuadro (vistas fijas y «Mirar»),
## el techo se oculta solo mientras la vista lo exige y el nivel por defecto conserva su cámara.

const HALL: String = "res://data/minesweeper3d/levels/house_hall.json"
const RIG: String = "res://scenes/camera/camera_rig.tscn"
const ASPECT: float = 16.0 / 9.0
## El temblor de cámara al hombro (handheld_shake_deg) no puede sacar una losa de cuadro.
const SHAKE_MARGIN_DEG: float = 0.3
const EPS: float = 0.001
const SHADOWS_ONLY := GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY

var _nodes: Array[Node] = []


func suite_name() -> String:
	return "level_camera"


func suite_setup(_ctx: Dictionary) -> void:
	if Engine.is_editor_hint():
		skip_suite("Usa GameState: tools/godot/run_tests_headless.ps1")


func teardown() -> void:
	Input.action_release("look_view")
	_free_nodes()
	GameState.set_cine(false)
	GameState.load_level()


func _free_nodes() -> void:
	for node: Node in _nodes:
		if is_instance_valid(node):
			node.free()
	_nodes.clear()


func _add(node: Node) -> Node:
	(Engine.get_main_loop() as SceneTree).root.add_child(node)
	_nodes.append(node)
	return node


func _make_rig() -> CameraRig:
	var rig := _add((load(RIG) as PackedScene).instantiate()) as CameraRig
	rig._camera.make_current()
	return rig


## Malla suelta en un grupo, como las que marcará la escena de la casa.
func _make_mesh(group: String, shadow := GeometryInstance3D.SHADOW_CASTING_SETTING_ON) -> MeshInstance3D:
	var mesh := MeshInstance3D.new()
	mesh.mesh = BoxMesh.new()
	mesh.cast_shadow = shadow
	if group != "":
		mesh.add_to_group(group)
	return _add(mesh) as MeshInstance3D


## Fuerza una de las vistas fijas de los datos sin tocar el fichero.
func _set_mode(mode: String) -> void:
	GameState.config.get_section("camera")["mode"] = mode


## Grados que le sobran a la esquina de losa peor situada, a 16:9. Negativo = fuera de cuadro.
func _worst_margin_deg(camera: Camera3D) -> float:
	var config: GameConfig = GameState.config
	var half_v: float = deg_to_rad(camera.fov * 0.5)
	var half_h: float = atan(tan(half_v) * ASPECT)
	var to_camera: Transform3D = camera.global_transform.affine_inverse()
	var worst: float = INF
	for col: int in config.board_width + 1:
		for row: int in config.board_height + 1:
			var p: Vector3 = to_camera * Vector3(col * config.tile_size_m, 0.0, -row * config.tile_size_m)
			if p.z >= 0.0:
				return -INF
			worst = minf(worst, half_h - absf(atan2(p.x, -p.z)))
			worst = minf(worst, half_v - absf(atan2(p.y, -p.z)))
	return rad_to_deg(worst)


## Criterio 1.
func test_hall_views_frame_every_tile() -> void:
	for mode: String in ["fixed_high", "dollhouse"]:
		assert_true(GameState.load_level(HALL), "carga el recibidor")
		_set_mode(mode)
		var rig: CameraRig = _make_rig()
		assert_eq(rig._camera.keep_aspect, Camera3D.KEEP_HEIGHT, "el FOV es vertical")
		var fixed: float = _worst_margin_deg(rig._camera)
		var look: float = _worst_margin_deg(rig._look_camera)
		print("[level_camera] %s: margen %.2f grados; mirar: %.2f" % [mode, fixed, look])
		assert_true(fixed > SHAKE_MARGIN_DEG, "%s: 21 losas en cuadro con el temblor (%.2f)" % [mode, fixed])
		assert_true(look > 0.0, "Mirar: 21 losas en cuadro (%.2f)" % look)
		_free_nodes()


func test_fixed_view_ignores_player_and_follow() -> void:
	GameState.load_level(HALL)
	var rig: CameraRig = _make_rig()
	var mover := _add(Node3D.new()) as Node3D
	rig.target = mover
	var eye: Vector3 = rig._camera.global_position
	assert_true(eye.distance_to(Vector3(3.5, 5.5, -0.53)) < EPS, "ojo en su sitio: %s" % eye)
	var aim: Vector3 = (Vector3(3.5, 0.0, -1.5) - eye).normalized()
	assert_true((-rig._camera.global_basis.z).dot(aim) > 1.0 - EPS, "mira al centro")
	mover.position = Vector3(6.0, 0.0, -2.0)
	Input.action_press("camera_right")
	for i: int in 30:
		rig._process(0.1)
	Input.action_release("camera_right")
	assert_true(rig._camera.global_position.distance_to(eye) < EPS, "no sigue al topo ni acumula")
	assert_eq(rig.get_yaw_deg(), 0.0, "arriba en pantalla sigue siendo norte")
	assert_true(rig._camera.attributes.dof_blur_far_distance > rig.far_edge_depth_m(rig._camera.global_transform, rig._board_corners),
			"el tablero queda nítido")
	Events.board_reset.emit()
	assert_true(rig._camera.global_position.distance_to(eye) < EPS, "reiniciar no la mueve")


func test_fixed_view_skips_defeat_shot() -> void:
	GameState.load_level(HALL)
	var rig: CameraRig = _make_rig()
	var eye: Vector3 = rig._camera.global_position
	GameState.phase = GameState.Phase.LOST
	rig._on_game_lost(Vector2i(2, 1))
	rig.begin_defeat_shot_now(Vector2i(2, 1))
	rig._on_defeat_blackout_changed(false)
	assert_false(rig._defeat_shot, "sin plano de derrota en vista fija")
	assert_true(rig._camera.global_position.distance_to(eye) < EPS, "la cámara no se mueve")


## Criterio 2.
func test_ceiling_hides_and_returns() -> void:
	GameState.load_level(HALL)
	var ceiling: MeshInstance3D = _make_mesh("camera_hide_above")
	var no_shadow: MeshInstance3D = _make_mesh("camera_hide_above", GeometryInstance3D.SHADOW_CASTING_SETTING_OFF)
	var south: MeshInstance3D = _make_mesh("camera_hide_south")
	var other: MeshInstance3D = _make_mesh("")
	var child := MeshInstance3D.new()
	ceiling.add_child(child)
	var rig: CameraRig = _make_rig()
	rig._process(0.016)
	assert_eq(ceiling.cast_shadow, SHADOWS_ONLY, "techo oculto, con su sombra")
	assert_eq(child.cast_shadow, SHADOWS_ONLY, "y lo que cuelga de él")
	assert_eq(no_shadow.layers, 0, "lo que no daba sombra se oculta sin empezar a darla")
	assert_eq(no_shadow.cast_shadow, GeometryInstance3D.SHADOW_CASTING_SETTING_OFF, "sigue sin sombra")
	assert_eq(south.cast_shadow, GeometryInstance3D.SHADOW_CASTING_SETTING_ON, "la pared sur se ve en la fija alta")
	assert_eq(other.cast_shadow, GeometryInstance3D.SHADOW_CASTING_SETTING_ON, "lo ajeno no se toca")
	# Otra cámara (cine) manda: todo vuelve; al devolverla, se oculta otra vez.
	var cine := _add(Camera3D.new()) as Camera3D
	cine.make_current()
	rig._process(0.016)
	assert_eq(ceiling.cast_shadow, GeometryInstance3D.SHADOW_CASTING_SETTING_ON, "el techo vuelve con otra cámara")
	assert_eq(no_shadow.layers, 1, "y sus capas")
	rig._camera.make_current()
	rig._process(0.016)
	assert_eq(ceiling.cast_shadow, SHADOWS_ONLY, "oculto de nuevo")
	rig.free()
	assert_eq(ceiling.cast_shadow, GeometryInstance3D.SHADOW_CASTING_SETTING_ON, "al quitar la cámara, techo visible")
	assert_eq(child.cast_shadow, GeometryInstance3D.SHADOW_CASTING_SETTING_ON, "y su hijo")


func test_dollhouse_hides_south_wall_except_looking() -> void:
	GameState.load_level(HALL)
	_set_mode("dollhouse")
	var south: MeshInstance3D = _make_mesh("camera_hide_south")
	var rig: CameraRig = _make_rig()
	rig._process(0.016)
	assert_eq(south.cast_shadow, SHADOWS_ONLY, "casa de muñecas: sin pared sur")
	rig._set_looking(true)
	assert_eq(south.cast_shadow, GeometryInstance3D.SHADOW_CASTING_SETTING_ON, "en Mirar vuelve en el mismo frame")
	rig._set_looking(false)
	assert_eq(south.cast_shadow, SHADOWS_ONLY, "al soltar, oculta")


## Criterio 3.
func test_reentry_look_restart_and_level_change() -> void:
	for lap: int in 3:
		assert_true(GameState.load_level(HALL), "vuelta %d: recibidor" % lap)
		var ceiling: MeshInstance3D = _make_mesh("camera_hide_above")
		var rig: CameraRig = _make_rig()
		var before: Transform3D = rig._camera.global_transform
		for i: int in 4:
			Input.action_press("look_view")
			rig._process(0.016)
			assert_true(GameState.is_looking and rig._look_camera.current, "entra en Mirar")
			assert_eq(ceiling.cast_shadow, SHADOWS_ONLY, "techo oculto en Mirar")
			Input.action_release("look_view")
			if i % 2 == 0:
				Events.board_reset.emit()
			rig._process(0.016)
			assert_true(not GameState.is_looking and rig._camera.current, "sale de Mirar")
			assert_true(rig._camera.global_position.distance_to(before.origin) < EPS, "misma cámara")
			assert_eq(rig._camera.fov, 44.0, "mismo FOV")
		rig.free()
		assert_eq(ceiling.cast_shadow, GeometryInstance3D.SHADOW_CASTING_SETTING_ON, "techo repuesto")
		assert_true(GameState.load_level(), "vuelta %d: nivel por defecto" % lap)
		_check_default_camera(_make_rig())
		_free_nodes()


## Criterio 4: valores de board.json antes de T-629.6.
func test_default_level_camera_unchanged() -> void:
	GameState.load_level()
	var camera: Dictionary = GameState.config.get_section("camera")
	for key: String in ["mode", "fixed_views", "look_hide_groups"]:
		assert_false(camera.has(key), "board.json no lleva camera.%s" % key)
	var ceiling: MeshInstance3D = _make_mesh("camera_hide_above")
	var rig: CameraRig = _make_rig()
	_check_default_camera(rig)
	var mover := _add(Node3D.new()) as Node3D
	rig.target = mover
	mover.position = Vector3(10.0, 0.0, -10.0)
	rig._process(0.016)
	assert_eq(ceiling.cast_shadow, GeometryInstance3D.SHADOW_CASTING_SETTING_ON, "la orbital no oculta nada")
	var pitch: float = deg_to_rad(25.0)
	var expected := Vector3(10.45, 1.2 + 3.2 * sin(pitch), -10.0 + 3.2 * cos(pitch))
	assert_true(rig._camera.global_position.distance_to(expected) < EPS, "misma posición: %s" % rig._camera.global_position)
	rig._rotate_by(30.0, 5.0)
	assert_eq(rig.get_yaw_deg(), 30.0, "el jugador sigue girándola")


func _check_default_camera(rig: CameraRig) -> void:
	assert_false(rig._fixed, "orbital")
	assert_eq(rig._camera.fov, 50.0, "FOV")
	assert_eq(rig.yaw_deg, 0.0, "rumbo")
	assert_eq(rig.pitch_deg, 25.0, "inclinación")
	assert_true(absf(rig.distance_m - 3.2) < EPS, "distancia")
	assert_eq(rig._look_camera.fov, 60.0, "FOV de Mirar")
	assert_true(rig._look_camera.global_position.distance_to(Vector3(10.0, 14.5, -20.8)) < EPS, "ojo de Mirar")
	assert_true(rig._look_hide_groups.is_empty() and rig._view_hide_groups.is_empty(), "no oculta nada")
