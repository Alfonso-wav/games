@tool
extends McpTestSuite
## DOF lejano de la cámara (T-034): empieza en la profundidad real del borde lejano del tablero + margen,
## para cualquier zoom (6, 10, 14 m) y ángulo. Solo matemática estática: en el editor no hay autoloads.

const ZOOMS_M: Array[float] = [6.0, 10.0, 14.0]
const YAWS_DEG: Array[float] = [0.0, 20.0, 90.0, 180.0, 250.0]
const PITCHES_DEG: Array[float] = [30.0, 45.0, 70.0]
## Pivote típico: el topo en la plataforma de salida y en el centro del tablero (altura 1 m).
const PIVOTS: Array[Vector3] = [Vector3(9.0, 1.0, 1.0), Vector3(10.0, 1.0, -10.0), Vector3(19.0, 1.0, -19.0)]
const MARGIN_M: float = 0.5
const TRANSITION_M: float = 6.0


func suite_name() -> String:
	return "camera_dof"


func _corners() -> Array[Vector3]:
	var config: GameConfig = GameConfig.load_from_file(GameConfig.DEFAULT_PATH)
	return CameraRig.board_footprint_corners(
			int(config.get_float("board", "width", 10.0)), int(config.get_float("board", "height", 10.0)),
			config.get_float("board", "tile_size_m", 2.0), config.get_float("board", "curb_width_m", 0.3))


## Mismo montaje que CameraRig: Yaw (−yaw) → Pitch (−pitch) → Camera en (0, 0, d).
func _camera_transform(pivot: Vector3, yaw_deg: float, pitch_deg: float, distance_m: float) -> Transform3D:
	var basis := Basis(Vector3.UP, BoardGeometry.heading_to_rotation_y(yaw_deg)) * Basis(Vector3.RIGHT, -deg_to_rad(pitch_deg))
	return Transform3D(basis, pivot + basis * Vector3(0.0, 0.0, distance_m))


func test_corners_cover_board_and_curb() -> void:
	var corners: Array[Vector3] = _corners()
	assert_eq(corners.size(), 4, "cuatro esquinas")
	var max_x: float = -INF
	var min_z: float = INF
	for corner: Vector3 in corners:
		max_x = maxf(max_x, corner.x)
		min_z = minf(min_z, corner.z)
	assert_true(max_x > 20.0 and min_z < -20.0, "el tablero 20x20 m más el bordillo")


func test_far_start_is_edge_depth_plus_margin_at_6_10_14() -> void:
	var corners: Array[Vector3] = _corners()
	for zoom: float in ZOOMS_M:
		for pivot: Vector3 in PIVOTS:
			for yaw: float in YAWS_DEG:
				for pitch: float in PITCHES_DEG:
					var cam: Transform3D = _camera_transform(pivot, yaw, pitch, zoom)
					var forward: Vector3 = -cam.basis.z
					var expected: float = 0.0
					for corner: Vector3 in corners:
						expected = maxf(expected, (corner - cam.origin).dot(forward))
					var start: float = CameraRig.dof_far_start_m(cam, corners, MARGIN_M)
					var label: String = "zoom %.0f yaw %.0f pitch %.0f pivote %s" % [zoom, yaw, pitch, pivot]
					assert_true(absf(start - (expected + MARGIN_M)) < 0.001, "inicio = borde + margen (%s)" % label)
					# Ninguna esquina cae en la zona desenfocada y el margen es pequeño.
					for corner: Vector3 in corners:
						assert_true((corner - cam.origin).dot(forward) <= start, "esquina nítida (%s)" % label)
					assert_true(start - expected < 1.0, "margen pequeño (%s)" % label)


func test_zoom_14_edge_is_beyond_old_fixed_margin() -> void:
	# T-033: con zoom 14 m el borde lejano queda a ~29,6 m; el margen fijo anterior (distance + 11,8) daba 25,8 m.
	var corners: Array[Vector3] = _corners()
	var cam: Transform3D = _camera_transform(Vector3(9.0, 1.0, 1.0), 0.0, 45.0, 14.0)
	var old_start: float = 14.0 + 11.8
	assert_true(CameraRig.far_edge_depth_m(cam, corners) > old_start, "el borde lejano superaba el inicio antiguo")
	assert_true(CameraRig.dof_far_start_m(cam, corners, MARGIN_M) > old_start, "el inicio nuevo lo supera")


func test_far_depth_grows_with_zoom_out() -> void:
	var corners: Array[Vector3] = _corners()
	var prev: float = 0.0
	for zoom: float in ZOOMS_M:
		var depth: float = CameraRig.far_edge_depth_m(_camera_transform(Vector3(10.0, 1.0, -10.0), 0.0, 45.0, zoom), corners)
		assert_true(depth > prev, "más zoom-out, más profundidad (%.0f m)" % zoom)
		prev = depth
