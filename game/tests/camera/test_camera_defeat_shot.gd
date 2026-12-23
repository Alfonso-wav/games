@tool
extends McpTestSuite
## Plano de derrota (T-132, revisión T-125 ajuste 1): claves en board.json y cálculo del rumbo.
## El plano gira ±offset hacia el lado donde el topo no tapa la losa detonada. Solo matemática estática.

const KEYS: Array[String] = ["defeat_cam_distance_m", "defeat_cam_pitch_deg", "defeat_cam_yaw_offset_deg",
		"defeat_cam_pivot", "defeat_cam_pivot_height_m", "defeat_cam_shoulder_offset_m"]


func suite_name() -> String:
	return "camera_defeat_shot"


func _config() -> GameConfig:
	return GameConfig.load_from_file(GameConfig.DEFAULT_PATH)


func test_keys_present_with_review_values() -> void:
	var camera: Dictionary = _config().get_section("camera")
	for key: String in KEYS:
		assert_true(camera.has(key), "camera.%s en board.json" % key)
	_assert_near(float(camera.get("defeat_cam_distance_m", 0.0)), 5.0, 0.001, "distancia 5,0 m")
	_assert_near(float(camera.get("defeat_cam_pitch_deg", 0.0)), 38.0, 0.001, "pitch 38°")
	_assert_near(float(camera.get("defeat_cam_yaw_offset_deg", 0.0)), 25.0, 0.001, "yaw ±25°")
	assert_eq(str(camera.get("defeat_cam_pivot", "")), "blast", "pivote en la losa detonada")


func test_orbit_position_matches_distance_and_pitch() -> void:
	var pivot := Vector3(5.0, 0.8, -5.0)
	var cam: Vector3 = CameraRig.orbit_camera_position(pivot, 0.0, 38.0, 5.0)
	_assert_near(cam.distance_to(pivot), 5.0, 0.001, "distancia al pivote")
	_assert_near(cam.y - pivot.y, 5.0 * sin(deg_to_rad(38.0)), 0.001, "altura = d·sin(pitch)")
	assert_true(cam.z > pivot.z, "yaw 0 mira al norte: la cámara queda al sur")


## Topo al este de la losa, cámara mirando al norte: con +25 la cámara se va al oeste y deja el topo a un
## lado de la explosión; con −25 la cámara iría al este. Gana el lado con más separación angular.
func test_yaw_side_avoids_subject_blocking_blast() -> void:
	var blast := Vector3(10.0, 0.8, -10.0)
	var east_mole := Vector3(11.0, 0.0, -9.0)
	var west_mole := Vector3(9.0, 0.0, -9.0)
	var yaw_e: float = CameraRig.defeat_shot_yaw_deg(0.0, 25.0, blast, east_mole, 38.0, 5.0)
	var yaw_w: float = CameraRig.defeat_shot_yaw_deg(0.0, 25.0, blast, west_mole, 38.0, 5.0)
	assert_true(is_equal_approx(yaw_e, 25.0) or is_equal_approx(yaw_e, 335.0), "rumbo actual ±25")
	assert_ne(yaw_e, yaw_w, "el lado depende de dónde está el topo")
	for pair: Array in [[yaw_e, east_mole], [yaw_w, west_mole]]:
		var chosen: float = pair[0]
		var other: float = 335.0 if is_equal_approx(chosen, 25.0) else 25.0
		assert_true(_separation(chosen, blast, pair[1]) > _separation(other, blast, pair[1]),
				"el lado elegido separa más topo y losa (yaw %.0f)" % chosen)


func test_yaw_wraps_and_ties_to_positive() -> void:
	var blast := Vector3(10.0, 0.8, -10.0)
	var yaw: float = CameraRig.defeat_shot_yaw_deg(350.0, 25.0, blast, Vector3(10.0, 0.0, -10.0), 38.0, 5.0)
	_assert_near(yaw, 15.0, 0.001, "350 + 25 = 15 (topo sobre la losa: empate, gana +)")


## Rig real: game_lost + vuelta del negro → corte en seco (sin interpolar) al plano; board_reset lo deshace.
## R durante el negro (fase READY al quitarlo) no corta.
func test_rig_cuts_on_blackout_end_and_restores_on_reset() -> void:
	if Engine.is_editor_hint():
		skip("Necesita Events/GameState reales: se prueba con run_tests_headless.ps1.")
		return
	var root: Window = (Engine.get_main_loop() as SceneTree).root
	# T-519: en el editor el script de CameraRig no es @tool y la instancia es un placeholder sin `target`;
	# se comprueba antes de tipar/asignar para no dejar «Invalid assignment» en el log.
	var instance: Node = (load("res://scenes/camera/camera_rig.tscn") as PackedScene).instantiate()
	if not instance is CameraRig:
		instance.free()
		skip("CameraRig no es instanciable como script vivo aquí: se prueba con run_tests_headless.ps1.")
		return
	var rig: CameraRig = instance as CameraRig
	var mole := Node3D.new()
	root.add_child(mole)
	mole.global_position = Vector3(11.0, 0.0, -9.0)
	root.add_child(rig)
	rig.target = mole
	var pitch0: float = rig.pitch_deg
	var dist0: float = rig.distance_m
	var cell := Vector2i(4, 4)  # centro (9, 0, -9)
	var prev_phase: int = GameState.phase
	GameState.phase = GameState.Phase.LOST
	Events.game_lost.emit(cell)
	GameState.set_blackout(true)
	_assert_near(rig.distance_m, dist0, 0.001, "durante el negro no hay corte")
	GameState.set_blackout(false)
	_assert_near(rig.distance_m, 5.0, 0.001, "distancia del plano al momento, sin interpolar")
	_assert_near(rig.pitch_deg, 38.0, 0.001, "pitch del plano")
	var pivot: Vector3 = rig.global_position
	_assert_near(pivot.x, 9.0, 0.001, "pivote en x de la losa")
	_assert_near(pivot.z, -9.0, 0.001, "pivote en z de la losa")
	rig._process(0.1)
	_assert_near(rig.global_position.x, 9.0, 0.001, "el pivote no sigue al topo en el plano")
	GameState.phase = GameState.Phase.READY
	Events.board_reset.emit()
	_assert_near(rig.distance_m, dist0, 0.001, "R: distancia anterior en seco")
	_assert_near(rig.pitch_deg, pitch0, 0.001, "R: pitch anterior")
	# R durante el negro: la fase ya es READY al quitarlo.
	GameState.phase = GameState.Phase.LOST
	Events.game_lost.emit(cell)
	GameState.set_blackout(true)
	GameState.phase = GameState.Phase.READY
	GameState.set_blackout(false)
	_assert_near(rig.distance_m, dist0, 0.001, "R durante el negro no corta")
	Events.board_reset.emit()
	GameState.phase = prev_phase
	rig.free()
	mole.free()


func _separation(yaw: float, blast: Vector3, subject: Vector3) -> float:
	var cam: Vector3 = CameraRig.orbit_camera_position(blast, yaw, 38.0, 5.0)
	return absf(Vector2(blast.x - cam.x, blast.z - cam.z).angle_to(Vector2(subject.x - cam.x, subject.z - cam.z)))


func _assert_near(actual: float, expected: float, tolerance: float, message: String = "") -> void:
	assert_true(absf(actual - expected) <= tolerance, "%s (%.4f, esperado %.4f)" % [message, actual, expected])
