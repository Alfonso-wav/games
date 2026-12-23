@tool
extends McpTestSuite
## FlagMasts (T-037.A14ff): plantar, quitar, reiniciar, 85 balizas con 2 MultiMesh.


func suite_name() -> String:
	return "flag_masts"


func _make() -> FlagMasts:
	var m := FlagMasts.new()
	m.setup(BoardGeometry.new(10, 10, 2.0), {"height_m": 1.65, "banner_scale": 0.7})
	return m


func test_plant_and_remove() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	var m := _make()
	m.plant(Vector2i(3, 4))
	m.plant(Vector2i(3, 4))
	assert_eq(m.count(), 1, "plantar dos veces la misma casilla cuenta una")
	m.plant(Vector2i(0, 0))
	m.remove(Vector2i(3, 4))
	assert_eq(m.count(), 1)
	assert_false(m.has_mast(Vector2i(3, 4)))
	assert_true(m.has_mast(Vector2i(0, 0)), "swap-remove conserva la otra")
	assert_eq(m.get_multimesh_instances()[0].multimesh.visible_instance_count, 1)
	m.free()


func test_reset_clears() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	var m := _make()
	m.plant(Vector2i(1, 1))
	m.plant(Vector2i(2, 2))
	Events.board_reset.emit()
	assert_eq(m.count(), 0)
	assert_eq(m.get_multimesh_instances()[1].multimesh.visible_instance_count, 0)
	m.free()


func test_events_drive_masts() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	var m := _make()
	Events.flag_placed.emit(Vector2i(5, 5), false)
	assert_eq(m.count(), 1)
	Events.flag_removed.emit(Vector2i(5, 5), true)
	assert_eq(m.count(), 0)
	m.free()


func test_remove_last_slot() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	var m := _make()
	m.plant(Vector2i(1, 1))
	m.plant(Vector2i(2, 2))
	m.remove(Vector2i(2, 2))
	assert_eq(m.count(), 1)
	assert_true(m.has_mast(Vector2i(1, 1)))
	assert_false(m.has_mast(Vector2i(2, 2)))
	m.remove(Vector2i(1, 1))
	assert_eq(m.count(), 0, "quitar el unico slot deja cero")
	assert_eq(m.get_multimesh_instances()[0].multimesh.visible_instance_count, 0)
	m.free()


func test_plant_after_clear() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	var m := _make()
	m.plant(Vector2i(1, 1))
	m.plant(Vector2i(2, 2))
	m.clear()
	assert_eq(m.count(), 0)
	m.plant(Vector2i(3, 3))
	assert_eq(m.count(), 1)
	assert_true(m.has_mast(Vector2i(3, 3)))
	assert_false(m.has_mast(Vector2i(1, 1)))
	assert_eq(m.get_multimesh_instances()[0].multimesh.visible_instance_count, 1)
	m.free()


func test_setup_twice_no_duplicate_connections() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	var m := _make()
	m.setup(BoardGeometry.new(10, 10, 2.0), {})
	var n: int = 0
	for c: Dictionary in Events.flag_placed.get_connections():
		if c["callable"].get_object() == m:
			n += 1
	assert_eq(n, 1, "setup dos veces conecta flag_placed una sola vez")
	Events.flag_placed.emit(Vector2i(5, 5), false)
	assert_eq(m.count(), 1)
	m.free()


func test_85_flags_two_multimeshes() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	var m := _make()
	var n: int = 0
	for row: int in 10:
		for col: int in 10:
			if n < 85:
				m.plant(Vector2i(col, row))
				n += 1
	assert_eq(m.count(), 85)
	var mmis: Array[MultiMeshInstance3D] = []
	for c: Node in m.get_children():
		if c is MultiMeshInstance3D:
			mmis.append(c)
	assert_eq(mmis.size(), 2, "2 MultiMesh = 2 draw calls")
	for i: MultiMeshInstance3D in mmis:
		assert_eq(i.multimesh.visible_instance_count, 85)
	m.free()


func test_lod_base_on_slab() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	var m := _make()
	assert_true(m.using_lod, "carga el LOD real del glb")
	m.plant(Vector2i(2, 3))
	var base: Vector3 = m._geometry.cell_to_world(Vector2i(2, 3))
	var box: AABB = m.mast_transform(Vector2i(2, 3)) * m.mast_mesh.get_aabb()
	assert_true(absf(box.position.y - base.y) < 0.001, "base del mastil en y = losa (box %s base %s)" % [box, base])
	assert_true(box.size.y > 1.5, "altura ~1,65 m")
	m.free()


func test_setup_twice_single_mmi_pair() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	var m := _make()
	m.setup(BoardGeometry.new(10, 10, 2.0), {})
	var n: int = 0
	for c: Node in m.get_children():
		if c is MultiMeshInstance3D:
			n += 1
	assert_eq(n, 2, "setup repetido no duplica MMI")
	m.free()


func test_lod_no_material_override() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	var m := _make()
	assert_true(m.using_lod)
	for i: MultiMeshInstance3D in m.get_multimesh_instances():
		assert_true(i.material_override == null, "con LOD manda el material embebido")
	m.free()
