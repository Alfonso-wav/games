extends McpTestSuite
## T-629.8: escena real del recibidor (casa, choques, grupos, reentrada y alturas de números).

const SCENE: String = "res://scenes/levels/house_hall/house_hall.tscn"
var _root: Node


func suite_name() -> String:
	return "house_hall_scene"


func suite_setup(_ctx: Dictionary) -> void:
	if Engine.is_editor_hint():
		skip_suite("necesita el árbol de juego")


func teardown() -> void:
	if _root != null and is_instance_valid(_root):
		_root.get_parent().remove_child(_root)
		_root.free()
	_root = null
	GameState.set_cine(false)
	GameState.load_level()


func _open() -> Node:
	var scene := load(SCENE) as PackedScene
	_root = scene.instantiate()
	(Engine.get_main_loop() as SceneTree).root.add_child(_root)
	return _root


## Las consultas físicas no ven cuerpos recién creados hasta el primer paso de física, así que
## se comprueban las cajas de HallCollision con geometría directa (AABB).
func _boxes() -> Array[AABB]:
	var out: Array[AABB] = []
	for sh: Node in _root.get_node("HallCollision").get_children():
		var cs := sh as CollisionShape3D
		var size: Vector3 = (cs.shape as BoxShape3D).size
		out.append(AABB(cs.position - size * 0.5, size))
	return out


func _free_at(p: Vector3, radius: float) -> bool:
	for b: AABB in _boxes():
		var q := Vector3(clampf(p.x, b.position.x, b.end.x), clampf(p.y, b.position.y, b.end.y), clampf(p.z, b.position.z, b.end.z))
		if q.distance_to(p) < radius:
			return false
	return true


func _hit(from: Vector3, to: Vector3) -> bool:
	for b: AABB in _boxes():
		if b.intersects_segment(from, to):
			return true
	return false


func test_21_tiles_inside_room_and_reachable() -> void:
	_open()
	var r: float = GameState.config.get_float("character", "capsule_radius_m", 0.45)
	assert_eq(GameState.config.board_width * GameState.config.board_height, 21)
	for row in range(3):
		for col in range(7):
			var p := Vector3(col + 0.5, 0.55, -(row + 0.5))
			assert_true(_free_at(p, r), "losa %d,%d libre para Tento" % [row, col])
			assert_true(_hit(p + Vector3(0, 1.0, 0), p + Vector3(0, -1.0, 0)), "suelo bajo %d,%d" % [row, col])
	assert_true(_free_at(Vector3(1.27, 0.55, 0.5), r), "Tento cabe en la puerta (umbral)")
	assert_true(_free_at(Vector3(1.27, 0.55, -0.5), r), "y avanza a la primera fila")


## T-629.9b: el suelo de la casa no puede ser coplanar con la cara de la losa abierta (y=0,
## tile.tscn: Lid/Open +0,05 menos lid_drop_m 0,05). Se mide con los triángulos reales de recib_shell_*.
func test_house_floor_below_open_tile_face() -> void:
	_open()
	var house: Node = _root.get_node("World/HouseReal")
	var tris: Array = []  # [a, b, c] en mundo, solo caras que miran hacia arriba
	for n: Node in house.find_children("recib_shell_*", "MeshInstance3D", true, false):
		var mi := n as MeshInstance3D
		if mi.mesh == null:
			continue
		for s in range(mi.mesh.get_surface_count()):
			var arr: Array = mi.mesh.surface_get_arrays(s)
			var verts: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
			var idx = arr[Mesh.ARRAY_INDEX]
			var count: int = verts.size() if idx == null or (idx as PackedInt32Array).is_empty() else (idx as PackedInt32Array).size()
			for t in range(0, count - 2, 3):
				var v: Array = []
				for k in range(3):
					var vi: int = t + k if idx == null or (idx as PackedInt32Array).is_empty() else (idx as PackedInt32Array)[t + k]
					v.append(mi.global_transform * verts[vi])
				var nrm: Vector3 = (v[2] - v[0]).cross(v[1] - v[0])  # Godot: caras frontales en sentido horario
				if nrm.length() > 0.0 and nrm.normalized().y > 0.5:
					tris.append(v)
	assert_true(tris.size() > 0, "hay triángulos de suelo en recib_shell_*")
	var open_face_y: float = 0.0
	var worst: float = -INF
	var offs: Array[Vector2] = [Vector2(0, 0), Vector2(-0.4, -0.4), Vector2(0.4, -0.4), Vector2(-0.4, 0.4), Vector2(0.4, 0.4)]
	for row in range(3):
		for col in range(7):
			for o: Vector2 in offs:
				var px: float = col + 0.5 + o.x
				var pz: float = -(row + 0.5) + o.y
				for t: Array in tris:
					var y: Variant = _tri_y_at(t, px, pz)
					if y != null:
						worst = maxf(worst, float(y))
	print("SUELO casa: cota máxima bajo las losas = %.4f (cara abierta %.2f)" % [worst, open_face_y])
	assert_true(worst > -INF, "el suelo cubre las losas")
	assert_true(worst <= open_face_y - 0.01, "suelo al menos 1 cm bajo la losa abierta (%.4f)" % worst)


## Altura y del triángulo (mundo) en el punto (x, z) en planta, o null si queda fuera.
func _tri_y_at(t: Array, x: float, z: float) -> Variant:
	var a: Vector3 = t[0]
	var b: Vector3 = t[1]
	var c: Vector3 = t[2]
	var d: float = (b.z - c.z) * (a.x - c.x) + (c.x - b.x) * (a.z - c.z)
	if absf(d) < 1e-9:
		return null
	var l1: float = ((b.z - c.z) * (x - c.x) + (c.x - b.x) * (z - c.z)) / d
	var l2: float = ((c.z - a.z) * (x - c.x) + (a.x - c.x) * (z - c.z)) / d
	var l3: float = 1.0 - l1 - l2
	if l1 < 0.0 or l2 < 0.0 or l3 < 0.0:
		return null
	return l1 * a.y + l2 * b.y + l3 * c.y


func test_walls_stop_four_directions() -> void:
	_open()
	var c := Vector3(3.5, 0.5, -1.5)
	for d: Vector3 in [Vector3.LEFT, Vector3.RIGHT, Vector3.FORWARD, Vector3.BACK]:
		assert_true(_hit(c, c + d * 6.0), "pared hacia %s" % d)
	assert_false(_hit(Vector3(1.27, 0.5, -0.5), Vector3(1.27, 0.5, 0.6)), "el hueco de la puerta deja entrar")
	assert_true(_hit(Vector3(1.27, 0.5, 0.5), Vector3(1.27, 0.5, 1.5)), "tapa tras el umbral")


func test_ceiling_hidden_and_groups() -> void:
	_open()
	var ceil_node := _root.get_node("World/HouseReal").find_child("recib_ceil_plaster", true, false)
	assert_true(ceil_node != null and ceil_node.is_in_group("camera_hide_above"), "techo en camera_hide_above")
	assert_true(get_tree_group_count() > 3, "varios nodos de planta alta/tejado")
	assert_eq(String(GameState.config.get_section("camera").get("mode", "")), "fixed_high")


func get_tree_group_count() -> int:
	return (Engine.get_main_loop() as SceneTree).get_nodes_in_group("camera_hide_above").size()


func test_reentry_lose_win_twice_and_restore_level() -> void:
	_open()
	for i in range(2):
		GameState.lose(Vector2i(1, 1))
		assert_true(GameState.is_round_over(), "derrota %d" % i)
		GameState.new_round()
		assert_false(GameState.is_round_over(), "reinicio tras perder %d" % i)
		GameState.win()
		assert_true(GameState.is_round_over(), "victoria %d" % i)
		GameState.new_round()
		assert_false(GameState.is_round_over(), "reinicio tras ganar %d" % i)
	teardown()
	assert_true(GameState.config.board_width != 7 or GameState.config.board_height != 3, "el nivel por defecto vuelve")


func test_number_heights_px() -> void:
	# Cálculo puro: número de 0,2 m, cara hacia la cámara e inclinada 60 grados, a 1920x1080.
	var tilt: float = deg_to_rad(60.0)
	for v: Array in [[Vector3(3.5, 5.5, -0.53), 44.0], [Vector3(3.5, 5.5, 2.2), 40.0], [Vector3(3.5, 6.0, -0.975), 44.0]]:
		var cam: Vector3 = v[0]
		var f: float = 0.5 * 1080.0 / tan(deg_to_rad(float(v[1])) * 0.5)
		var xf := Transform3D(Basis(), cam).looking_at(Vector3(3.5, 0, -1.5), Vector3(0, 0, -1))
		for tile: Vector3 in [Vector3(0.5, 0.35, -0.5), Vector3(3.5, 0.35, -1.5), Vector3(6.5, 0.35, -2.5)]:
			var flat := Vector3(0, 0, 1)  # Rumbo fijo al sur, como tile.gd en vista fija.
			var up: Vector3 = Vector3(0, cos(tilt), 0) - flat * sin(tilt)
			var a: Vector3 = xf.affine_inverse() * (tile - up * 0.1)
			var b: Vector3 = xf.affine_inverse() * (tile + up * 0.1)
			var h: float = absf(f * b.y / -b.z - f * a.y / -a.z)
			print("PX cam=%s tile=%s h=%.1f" % [cam, tile, h])
			assert_true(h > 24.0, "número legible (%.1f px)" % h)
