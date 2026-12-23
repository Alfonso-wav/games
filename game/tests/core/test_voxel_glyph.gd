@tool
extends McpTestSuite
## T-114: los números 1–8 del tablero son cubos (VoxelGlyph). Cada dígito da una malla no vacía,
## centrada y con la medida que fija glyph_3d de board.json (L-078: nada de cifras a mano).


func suite_name() -> String:
	return "voxel_glyph"


func _glyph_cfg() -> Dictionary:
	return GameConfig.load_from_file().get_section("glyph_3d")


func test_voxel_enabled_in_data() -> void:
	assert_true(bool(_glyph_cfg().get("voxel", false)), "glyph_3d.voxel encendido (orden del CEO T-114)")


func test_each_digit_builds_non_empty_mesh() -> void:
	var g: Dictionary = _glyph_cfg()
	var cell: float = float(g["height_m"]) / float(VoxelGlyph.ROWS)
	var gap: float = float(g.get("voxel_gap", 0.1))
	var depth: float = cell * (1.0 - gap) * float(g.get("voxel_depth_ratio", 1.0)) * 0.5
	for n: int in range(1, 9):
		var mesh: ArrayMesh = VoxelGlyph.build(n, cell, depth, gap, float(g.get("voxel_jitter_m", 0.0)))
		assert_eq(mesh.get_surface_count(), 1, "El %d tiene superficie" % n)
		if mesh.get_surface_count() == 0:
			continue
		var verts: PackedVector3Array = mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
		assert_eq(verts.size(), VoxelGlyph.cells(n).size() * 20, "El %d: 5 caras de 4 vértices por cubo" % n)
		var aabb: AABB = mesh.get_aabb()
		assert_true(aabb.size.y > float(g["height_m"]) * 0.9, "El %d ocupa la altura del glifo" % n)
		assert_true(absf(aabb.get_center().y) < cell * 0.01, "El %d centrado en vertical" % n)


func test_digits_are_distinct() -> void:
	var seen: Dictionary = {}
	for n: int in range(1, 9):
		var key: String = str(VoxelGlyph.cells(n))
		assert_false(seen.has(key), "El %d no repite la rejilla de otro número" % n)
		seen[key] = true


func test_no_gap_culls_inner_sides() -> void:
	# El 1 tiene cubos vecinos: sin hueco, los laterales internos se quitan.
	var with_gap: ArrayMesh = VoxelGlyph.build(1, 0.1, 0.1, 0.1)
	var no_gap: ArrayMesh = VoxelGlyph.build(1, 0.1, 0.1, 0.0)
	var a: int = (with_gap.surface_get_arrays(0)[Mesh.ARRAY_VERTEX] as PackedVector3Array).size()
	var b: int = (no_gap.surface_get_arrays(0)[Mesh.ARRAY_VERTEX] as PackedVector3Array).size()
	assert_true(b < a, "Sin hueco hay menos caras")


func test_unknown_digit_is_empty() -> void:
	assert_eq(VoxelGlyph.build(0, 0.1, 0.1).get_surface_count(), 0)
	assert_eq(VoxelGlyph.build(9, 0.1, 0.1).get_surface_count(), 0)


func test_tile_open_uses_voxel_mesh() -> void:
	if Engine.is_editor_hint():
		skip("Necesita Events/GameState reales: se prueba con run_tests_headless.ps1.")
		return
	# Integración: una losa real abre cada número con la malla de cubos en sus dos caras.
	var cfg := GameConfig.load_from_file()
	var tile := (load("res://scenes/board/tile.tscn") as PackedScene).instantiate() as Tile
	var root: Window = (Engine.get_main_loop() as SceneTree).root
	root.add_child(tile)
	tile.setup(Vector2i(0, 0), cfg)
	for n: int in range(1, 9):
		tile.open(n, Color.WHITE)
		var glyph := tile.get_node("Glyph") as Node3D
		var faces: Array[Node] = glyph.get_children().filter(func(c: Node) -> bool: return c is MeshInstance3D)
		assert_eq(faces.size(), 2, "Dos caras para el %d" % n)
		for f: Node in faces:
			var m: Mesh = (f as MeshInstance3D).mesh
			assert_true(m is ArrayMesh and m.get_surface_count() == 1, "Cara del %d con cubos" % n)
		tile.reset()
	root.remove_child(tile)
	tile.free()
