@tool
extends Node3D
## Casa real del paseo de Tento (T-628.4b): une house_exterior.glb y house_interior.glb sin tocarlos.
## Mismo contrato que house_greybox.gd: `Door_Main` (pivote en la bisagra) y `Source_<id>`.
## Los .glb ya vienen en Y arriba y con el mismo origen. Las fuentes que los .glb no traen
## (bombillas, ventanas, farol) se crean aquí con la malla real o con un panel emisivo.

const EXTERIOR := preload("res://assets/models/buildings/house_exterior.glb")
const INTERIOR := preload("res://assets/models/rooms/house_interior.glb")
## Mallas que no estorban a un cuerpo (suelo exterior, cristal, ventanas, fuentes, la hoja va aparte).
const NOT_SOLID := ["glass", "win_", "filament", "Source_", "gas"]
const GROUND := ["terrain", "dirt"]
const WINDOWS := {
	"window_hall": [Vector3(1.55, 2.3, 4.215), Vector2(1.2, 1.4)],
	"window_upper_south": [Vector3(-1.2, 5.6, 4.32), Vector2(1.3, 1.4), 0.11],
}

## Luces de cine (T-628.5). Cada una cuelga del `Source_<id>` del objeto que la justifica, así que hereda su
## parpadeo, su apagado y su visibilidad. `at` en mundo (Godot); con `aim` es un foco, sin él un omni.
## size = radio del emisor (penumbra). Los apliques nuevos (`fixture`) son malla pequeña fuera del paso; su valor es el giro en Y.
## `bedroom_sky` es la luz de cielo nocturno que entra por la ventana oeste del dormitorio.
const LIGHTS := [
	{"id": "studio_bulb", "at": Vector3(-2.4, 2.62, -1.6), "color": "FFBE86", "energy": 0.5, "range": 6.0, "size": 0.03},
	{"id": "studio_gas", "at": Vector3(-4.4, 1.9, -0.3), "color": "FFC68A", "energy": 1.6, "range": 7.0, "size": 0.05},
	{"id": "hall_sconce", "at": Vector3(2.35, 2.0, 0.76), "color": "FFC68A", "energy": 0.75, "range": 6.0, "size": 0.04, "fixture": 90.0},
	{"id": "bedroom_bulb", "at": Vector3(-2.45, 5.95, -1.75), "color": "FFBE86", "energy": 0.65, "range": 6.0, "size": 0.03},
	{"id": "bedroom_sky", "at": Vector3(-7.5, 5.9, -3.2), "aim": Vector3(-1.6, 4.6, -1.3), "angle": 14.0, "color": "8FAAD6", "energy": 9.0, "range": 12.0, "size": 0.25},
	{"id": "upper_corridor", "at": Vector3(1.42, 5.72, -1.6), "color": "FFC68A", "energy": 0.9, "range": 5.0, "size": 0.04, "fixture": 0.0},
	{"id": "porch_lantern", "at": Vector3(-0.32, 2.2, 4.98), "color": "FFC27A", "energy": 2.0, "range": 9.0, "size": 0.05},
	# T-628.5b: el recibidor con la puerta cerrada se lee. La luz del farol se cuela por la rendija (foco rasante),
	# rebota en la hoja por dentro y la luna entra por la ventana del recibidor.
	{"id": "porch_lantern", "at": Vector3(-1.24, 0.05, 4.05), "aim": Vector3(-1.24, 0.0, 2.2), "angle": 62.0, "color": "FFC27A", "energy": 0.9, "range": 5.0, "size": 0.02},
	{"id": "porch_lantern", "at": Vector3(-1.24, 1.0, 3.6), "color": "FFC27A", "energy": 0.1, "range": 3.0, "size": 0.04},
	{"id": "hall_moon", "at": Vector3(2.4, 3.6, 7.6), "aim": Vector3(0.6, 0.0, 1.5), "angle": 24.0, "color": "8FAAD6", "energy": 3.0, "range": 14.0, "size": 0.3},
	{"id": "boiler_fire", "at": Vector3(-6.31, 1.65, 1.2), "aim": Vector3(-6.0, 0.4, 4.0), "color": "FF8A3C", "energy": 4.0, "range": 8.0, "size": 0.15},
]

var _built: bool = false
var _door: Node3D
var _static: Array = []   ## [TriangleMesh, Transform3D, inversa, AABB mundo, es_suelo]
var _leaf: Array = []     ## [TriangleMesh, MeshInstance3D]


func _ready() -> void:
	build()


## Se puede llamar sin árbol (tests). Repetir la llamada no duplica nada.
func build() -> void:
	if _built:
		return
	_built = true
	var outside := EXTERIOR.instantiate() as Node3D
	var inside := INTERIOR.instantiate() as Node3D
	outside.name = "Exterior"
	inside.name = "Interior"
	add_child(outside)
	add_child(inside)
	_door = outside.find_child("Door_Main", true, false) as Node3D
	_door.reparent(self, true)
	_door.name = "Door_Main"
	_dim_door_glass()
	_make_source("bedroom_bulb", inside.find_child("bedroom_props_filament", true, false))
	_make_source("studio_bulb", inside.find_child("study_props_filament", true, false))
	_make_source("window_tower", outside.find_child("win_lit", true, false))
	var lantern := outside.find_child("Source_farol", true, false) as Node3D
	lantern.name = "Source_porch_lantern"
	for id: String in WINDOWS:
		_make_window(id, WINDOWS[id])
	_index(self)
	for spec: Dictionary in LIGHTS:
		_make_light(spec)


## T-628.5b: el cristal de la hoja (win_dim) salía como rectángulo blanco quemado; se baja su emisión (solo la hoja).
func _dim_door_glass() -> void:
	for n: Node in _door.find_children("win_dim*", "MeshInstance3D", true, false):
		var mi := n as MeshInstance3D
		for i in mi.mesh.get_surface_count():
			var m := mi.mesh.surface_get_material(i)
			if m is BaseMaterial3D:
				var d := m.duplicate() as BaseMaterial3D
				d.emission_energy_multiplier = 0.12
				mi.set_surface_override_material(i, d)


## Ángulo de la hoja abierta, leído del extra del .glb (no escrito a mano).
func door_open_angle() -> float:
	var extras: Variant = _door.get_meta("extras", {})
	return float(extras.get("open_angle_deg", 95.0)) if extras is Dictionary else 95.0


## Hay `Source_<id>` bajo la casa (director y tests).
func source_position(id: String) -> Vector3:
	var node := find_child("Source_" + id, true, false) as Node3D
	return node.global_position if node != null else Vector3.ZERO


## El rayo (en mundo) toca alguna superficie sólida (sin suelo exterior ni cristal).
func segment_hits(a: Vector3, b: Vector3) -> bool:
	for entry: Array in _static:
		if entry[4]:
			continue
		if _segment_in_aabb(entry[3], a, b) and entry[0].intersect_segment(entry[2] * a, entry[2] * b) != {}:
			return true
	return _leaf_hit(a, b)


## Caja alineada al mundo contra la malla: rayos por sus aristas, caras y ejes.
func box_hits(center: Vector3, half: Vector3) -> bool:
	for seg: Array in _box_segments(center, half):
		if segment_hits(seg[0], seg[1]):
			return true
	return false


## Nombres de las mallas que toca la caja (diagnóstico de los tests).
func box_hit_names(center: Vector3, half: Vector3) -> Array:
	var names := []
	for seg: Array in _box_segments(center, half):
		for entry: Array in _static:
			if entry[4]:
				continue
			if _segment_in_aabb(entry[3], seg[0], seg[1]) and entry[0].intersect_segment(entry[2] * seg[0], entry[2] * seg[1]) != {}:
				var label := "%s %s" % [entry[5], entry[3]]
				if not names.has(label):
					names.append(label)
		if _leaf_hit(seg[0], seg[1]) and not names.has("hoja"):
			names.append("hoja")
	return names


## Altura del suelo bajo `at` (el techo más alto por debajo de `from_above`), o NAN.
func floor_y(at: Vector3, from_above: float = 0.45) -> float:
	var top := Vector3(at.x, at.y + from_above, at.z)
	var bottom := Vector3(at.x, at.y - 3.0, at.z)
	var best := NAN
	for entry: Array in _static:
		if not _segment_in_aabb(entry[3], top, bottom):
			continue
		var hit: Dictionary = entry[0].intersect_segment(entry[2] * top, entry[2] * bottom)
		if hit != {}:
			var y: float = (entry[1] * (hit["position"] as Vector3)).y
			if is_nan(best) or y > best:
				best = y
	return best


## Distancia mínima de un punto a una superficie, probando `dirs` direcciones hasta `reach`.
func clearance(point: Vector3, reach: float = 1.0) -> float:
	var best := reach
	for dir: Vector3 in _directions():
		var end := point + dir * best
		for entry: Array in _static:
			if entry[4] or not _segment_in_aabb(entry[3], point, end):
				continue
			var hit: Dictionary = entry[0].intersect_segment(entry[2] * point, entry[2] * end)
			if hit != {}:
				best = minf(best, point.distance_to(entry[1] * (hit["position"] as Vector3)))
		if _leaf.size() > 0:
			var inv := (_leaf[1] as Node3D).global_transform.affine_inverse()
			var lhit: Dictionary = (_leaf[0] as TriangleMesh).intersect_segment(inv * point, inv * end)
			if lhit != {}:
				best = minf(best, point.distance_to((_leaf[1] as Node3D).global_transform * (lhit["position"] as Vector3)))
	return best


func _directions() -> Array[Vector3]:
	var out: Array[Vector3] = []
	for x in [-1, 0, 1]:
		for y in [-1, 0, 1]:
			for z in [-1, 0, 1]:
				if x != 0 or y != 0 or z != 0:
					out.append(Vector3(x, y, z).normalized())
	return out


func _leaf_hit(a: Vector3, b: Vector3) -> bool:
	if _leaf.is_empty():
		return false
	var inv := (_leaf[1] as Node3D).global_transform.affine_inverse()
	return (_leaf[0] as TriangleMesh).intersect_segment(inv * a, inv * b) != {}


static func _segment_in_aabb(box: AABB, a: Vector3, b: Vector3) -> bool:
	return box.grow(0.01).intersects_segment(a, b) or box.has_point(a) or box.has_point(b)


func _box_segments(c: Vector3, h: Vector3) -> Array:
	var out: Array = []
	var xs := [-1.0, 0.0, 1.0]
	for sx in xs:
		for sy in xs:
			for sz in xs:
				var corner := Vector3(sx * h.x, sy * h.y, sz * h.z)
				if corner == Vector3.ZERO:
					continue
				out.append([c, c + corner])
	for sx in [-1.0, 1.0]:
		for sz in [-1.0, 1.0]:
			out.append([c + Vector3(sx * h.x, -h.y, sz * h.z), c + Vector3(sx * h.x, h.y, sz * h.z)])
	for sy in [-1.0, 1.0]:
		for sz in [-1.0, 1.0]:
			out.append([c + Vector3(-h.x, sy * h.y, sz * h.z), c + Vector3(h.x, sy * h.y, sz * h.z)])
		for sx in [-1.0, 1.0]:
			out.append([c + Vector3(sx * h.x, sy * h.y, -h.z), c + Vector3(sx * h.x, sy * h.y, h.z)])
	return out


## Reúne las mallas para consultas. Se llama una vez, con la casa ya en su sitio.
func _index(root: Node) -> void:
	for node: Node in root.find_children("*", "MeshInstance3D", true, false):
		var mesh_node := node as MeshInstance3D
		if mesh_node.mesh == null:
			continue
		var in_door := _door != null and _door.is_ancestor_of(mesh_node)
		var tag := str(mesh_node.name)
		if in_door:
			if tag.begins_with("oak"):
				_leaf = [mesh_node.mesh.generate_triangle_mesh(), mesh_node]
			continue
		var is_ground := false
		for g: String in GROUND:
			if tag.begins_with(g):
				is_ground = true
		if _skip(tag) and not is_ground:
			continue
		var xf := _world_xf(mesh_node)
		var tri := mesh_node.mesh.generate_triangle_mesh()
		_static.append([tri, xf, xf.affine_inverse(), xf * mesh_node.mesh.get_aabb(), is_ground, tag])


func _skip(tag: String) -> bool:
	for key: String in NOT_SOLID:
		if tag.contains(key):
			return true
	return false


static func _world_xf(node: Node3D) -> Transform3D:
	var xf := Transform3D.IDENTITY
	var cur: Node = node
	while cur is Node3D and cur.get_parent() != null:
		xf = (cur as Node3D).transform * xf
		cur = cur.get_parent()
	return xf


func _make_source(id: String, mesh_node: Node3D) -> void:
	var root := Node3D.new()
	root.name = "Source_" + id
	add_child(root)
	var box := (mesh_node as MeshInstance3D).get_aabb()
	root.global_position = mesh_node.global_transform * box.get_center()
	mesh_node.reparent(root, true)
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.05, 0.05, 0.05)
	mat.emission_enabled = true
	mat.emission = Color.html("FF9A45")
	mat.emission_energy_multiplier = 6.0 if id.ends_with("bulb") else 2.0
	(mesh_node as MeshInstance3D).material_override = mat


## spec = [centro, tamaño, altura local del travesaño (opcional)]. El travesaño del .glb mide un píxel a cámara y
## el denoiser se lo come contra el cristal encendido: se refuerza con una barra fina.
func _make_window(id: String, spec: Array) -> void:
	var center: Vector3 = spec[0]
	var size: Vector2 = spec[1]
	var root := Node3D.new()
	root.name = "Source_" + id
	root.position = center
	add_child(root)
	var quad := QuadMesh.new()
	quad.size = size
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.05, 0.05, 0.05)
	mat.emission_enabled = true
	mat.emission = Color.html("FF9A45")
	mat.emission_energy_multiplier = 0.6
	var node := MeshInstance3D.new()
	node.name = "Glow"
	node.mesh = quad
	node.material_override = mat
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(node)
	if spec.size() > 2:
		var box := BoxMesh.new()
		box.size = Vector3(size.x, 0.05, 0.02)
		var wood := StandardMaterial3D.new()
		wood.albedo_color = Color(0.06, 0.045, 0.035)
		wood.roughness = 0.9
		var bar := MeshInstance3D.new()
		bar.name = "Bar"
		bar.mesh = box
		bar.material_override = wood
		bar.position = Vector3(0.0, spec[2], 0.04)
		root.add_child(bar)


func _make_light(spec: Dictionary) -> void:
	var root := find_child("Source_" + spec["id"], true, false) as Node3D
	if root == null:
		root = Node3D.new()
		root.name = "Source_" + str(spec["id"])
		root.position = spec["at"]
		add_child(root)
	var tint := Color.html(spec["color"])
	if spec.has("fixture"):
		root.rotation_degrees.y = spec["fixture"]
		_make_fixture(root, tint)
	var light: Light3D
	if spec.has("aim"):
		var spot := SpotLight3D.new()
		spot.spot_range = spec["range"]
		spot.spot_angle = spec.get("angle", 55.0)
		light = spot
	else:
		var omni := OmniLight3D.new()
		omni.omni_range = spec["range"]
		light = omni
	light.name = "Light"
	light.light_color = tint
	light.light_energy = spec["energy"]
	light.light_size = spec["size"]
	light.shadow_enabled = true
	light.shadow_bias = 0.04
	root.add_child(light)
	var here: Vector3 = spec["at"]
	var basis_world := Basis.IDENTITY
	if spec.has("aim"):
		basis_world = Basis.looking_at((spec["aim"] as Vector3) - here, Vector3.UP)
	light.transform = _world_xf(root).affine_inverse() * Transform3D(basis_world, here)


## Aplique de gas: placa de latón hacia +X local (`fixture` = giro en Y) y globo encendido. Sin sombra: es más pequeño que la luz.
func _make_fixture(root: Node3D, tint: Color) -> void:
	var plate := CylinderMesh.new()
	plate.top_radius = 0.05
	plate.bottom_radius = 0.06
	plate.height = 0.12
	var brass := StandardMaterial3D.new()
	brass.albedo_color = Color(0.23, 0.15, 0.07)
	brass.metallic = 0.9
	brass.roughness = 0.45
	var globe := SphereMesh.new()
	globe.radius = 0.045
	globe.height = 0.11
	var glow := StandardMaterial3D.new()
	glow.albedo_color = Color(0.05, 0.05, 0.05)
	glow.emission_enabled = true
	glow.emission = tint
	glow.emission_energy_multiplier = 4.0
	for part: Array in [["Source_plate", plate, brass, Vector3(0.1, -0.02, 0.0), 90.0], ["Source_globe", globe, glow, Vector3.ZERO, 0.0]]:
		var node := MeshInstance3D.new()
		node.name = part[0]
		node.mesh = part[1]
		node.material_override = part[2]
		node.position = part[3]
		node.rotation_degrees.z = part[4]
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		root.add_child(node)
