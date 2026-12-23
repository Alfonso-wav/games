@tool
extends McpTestSuite
## Geometría de la rejilla y sectores (spec T-003 §1, §6.2, §7, §9.4).


func suite_name() -> String:
	return "board_geometry"


func _geo() -> BoardGeometry:
	return BoardGeometry.new(10, 10, 2.0)


func test_cell_centers_match_spec() -> void:
	var geo := _geo()
	assert_eq(geo.cell_to_world(Vector2i(0, 0)), Vector3(1.0, 0.0, -1.0), "row 0, col 0 en la esquina SO")
	assert_eq(geo.cell_to_world(Vector2i(4, -1)), Vector3(9.0, 0.0, 1.0), "Plataforma (−1, 4)")
	assert_eq(geo.cell_to_world(Vector2i(9, 9)), Vector3(19.0, 0.0, -19.0))


func test_cell_world_roundtrip() -> void:
	var geo := _geo()
	for cell: Vector2i in [Vector2i(0, 0), Vector2i(9, 9), Vector2i(4, -1), Vector2i(3, 7)]:
		assert_eq(geo.world_to_cell(geo.cell_to_world(cell)), cell, "Ida y vuelta de %s" % cell)
	assert_eq(geo.world_to_cell(Vector3(9.0, 0.05, 1.0)), Vector2i(4, -1), "Posición inicial en la plataforma")
	assert_false(geo.is_in_bounds(Vector2i(4, -1)))


func test_sector_from_direction() -> void:
	assert_eq(BoardGeometry.sector_from_direction(Vector3.FORWARD), 0, "Norte (−Z)")
	assert_eq(BoardGeometry.sector_from_direction(Vector3.RIGHT), 2, "Este (+X)")
	assert_eq(BoardGeometry.sector_from_direction(Vector3.BACK), 4, "Sur (+Z)")
	assert_eq(BoardGeometry.sector_from_direction(Vector3.LEFT), 6, "Oeste (−X)")
	assert_eq(BoardGeometry.sector_from_direction(Vector3(1, 0, -1)), 1, "Noreste")
	assert_eq(BoardGeometry.sector_from_heading(350.0), 0, "350° redondea a N")


func test_sector_hysteresis() -> void:
	# Sin histéresis 24° es NE; con 4° (límite 26,5°) se queda en N; a 30° cambia.
	assert_eq(BoardGeometry.sector_from_heading(24.0), 1)
	assert_eq(BoardGeometry.sector_from_heading(24.0, 0, 4.0), 0)
	assert_eq(BoardGeometry.sector_from_heading(30.0, 0, 4.0), 1)
	assert_eq(BoardGeometry.sector_from_heading(335.0, 0, 4.0), 0, "Envuelve por 360°")


func test_camera_quadrant_hysteresis() -> void:
	# Spec §9.4: cambia solo si la diferencia supera 55°.
	assert_eq(BoardGeometry.quadrant_from_heading(50.0, 0, 10.0), 0)
	assert_eq(BoardGeometry.quadrant_from_heading(60.0, 0, 10.0), 1)
	assert_eq(BoardGeometry.quadrant_from_heading(180.0), 2)


func test_targets_from_platform() -> void:
	# Spec §7: desde (−1, 4) solo hay objetivo en los sectores 7, 0 y 1.
	var geo := _geo()
	var start := Vector2i(4, -1)
	assert_eq(geo.target_cell(start, 7), Vector2i(3, 0))
	assert_eq(geo.target_cell(start, 0), Vector2i(4, 0))
	assert_eq(geo.target_cell(start, 1), Vector2i(5, 0))
	for sector: int in [2, 3, 4, 5, 6]:
		assert_false(geo.is_in_bounds(geo.target_cell(start, sector)), "Sector %d sin objetivo" % sector)


func test_heading_helpers() -> void:
	assert_true(BoardGeometry.heading_to_direction(90.0).is_equal_approx(Vector3.RIGHT))
	assert_true(is_equal_approx(BoardGeometry.heading_to_rotation_y(90.0), -PI / 2.0))


func test_sector_to_heading_is_inverse_of_sector_from_heading() -> void:
	for sector: int in BoardGeometry.SECTOR_COUNT:
		var heading: float = BoardGeometry.sector_to_heading(sector)
		assert_eq(BoardGeometry.sector_from_heading(heading), sector, "El centro del sector %d vuelve a su sector" % sector)
	assert_eq(BoardGeometry.sector_to_heading(2), 90.0, "Sector 2 (E) = 90°")
	assert_eq(BoardGeometry.sector_to_heading(-1), 315.0, "Sectores fuera de 0..7 se envuelven")
