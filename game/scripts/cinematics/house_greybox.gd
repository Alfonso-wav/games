@tool
extends Node3D
## Casa del paseo de Tento en cajas grises (T-628.4a), levantada desde un JSON.
## Contrato que hereda la casa real: `Door_Main` (pivote en la bisagra) y `Source_<id>`
## (Node3D con su luz y su malla emisiva debajo). El director solo busca esos nombres.

const DATA_PATH := "res://data/cinematics/house_greybox.json"

var _solids: Array[AABB] = []
var _materials: Dictionary = {}
var _built: bool = false


func _ready() -> void:
	build()


## Se puede llamar sin árbol (tests). Repetir la llamada no duplica nada.
func build() -> void:
	if _built:
		return
	_built = true
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(DATA_PATH))
	for key: String in data["colors"]:
		var mat := StandardMaterial3D.new()
		mat.albedo_color = Color.html(data["colors"][key])
		mat.roughness = 0.85
		_materials[key] = mat
	var shell := _group("Shell")
	for wall: Dictionary in data["walls"]:
		_build_wall(shell, wall)
	var props := _group("Boxes")
	for box: Array in data["boxes"]:
		_add_box(props, box[0], box[1], box.slice(2))
	for roof: Dictionary in data["roofs"]:
		_add_roof(shell, roof)
	_add_door(data["door"])
	for leaf: Dictionary in data.get("fixed_leaves", []):
		_add_fixed_leaf(leaf)
	for source: Dictionary in data["sources"]:
		_add_source(source)


## Volúmenes macizos (sin la hoja de la puerta), para comprobar que la cámara no los roza.
func solids() -> Array[AABB]:
	return _solids


static func to_godot(x: float, y: float, z: float) -> Vector3:
	return Vector3(x, z, -y)


func _group(group_name: String) -> Node3D:
	var node := Node3D.new()
	node.name = group_name
	add_child(node)
	return node


func _build_wall(parent: Node3D, wall: Dictionary) -> void:
	var along_x: bool = wall["axis"] == "x"
	var holes: Array = wall["holes"].duplicate()
	holes.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	var cursor: float = wall["span"][0]
	var z0: float = wall["z"][0]
	var z1: float = wall["z"][1]
	var pieces: Array = []
	for hole: Array in holes:
		pieces.append([cursor, hole[0], z0, z1])
		pieces.append([hole[0], hole[1], z0, hole[2]])
		pieces.append([hole[0], hole[1], hole[3], z1])
		cursor = hole[1]
	pieces.append([cursor, wall["span"][1], z0, z1])
	var index := 0
	for p: Array in pieces:
		if p[1] - p[0] < 0.001 or p[3] - p[2] < 0.001:
			continue
		var at: Array = wall["at"]
		var box: Array = [p[0], p[1], at[0], at[1], p[2], p[3]] if along_x else [at[0], at[1], p[0], p[1], p[2], p[3]]
		_add_box(parent, "%s_%d" % [wall["n"], index], wall["c"], box)
		index += 1


func _add_box(parent: Node3D, box_name: String, color: String, b: Array) -> void:
	var aabb := _aabb(b)
	var mesh := BoxMesh.new()
	mesh.size = aabb.size
	_solids.append(aabb)
	_add_mesh(parent, box_name, mesh, aabb.get_center(), _materials[color])


func _add_roof(parent: Node3D, roof: Dictionary) -> void:
	var aabb := _aabb(roof["box"])
	if roof["shape"] == "prism":
		var prism := PrismMesh.new()
		prism.size = aabb.size
		_add_mesh(parent, roof["n"], prism, aabb.get_center(), _materials[roof["c"]])
		return
	var cone := CylinderMesh.new()
	cone.top_radius = 0.0
	cone.bottom_radius = aabb.size.x * 0.5 * sqrt(2.0)
	cone.height = aabb.size.y
	cone.radial_segments = 4
	var node := _add_mesh(parent, roof["n"], cone, aabb.get_center(), _materials[roof["c"]])
	node.rotation_degrees.y = 45.0


func _add_door(door: Dictionary) -> void:
	var pivot := Node3D.new()
	pivot.name = "Door_Main"
	var hinge: Array = door["hinge"]
	pivot.position = to_godot(hinge[0], hinge[1], hinge[2])
	add_child(pivot)
	var size: Array = door["size"]
	var mesh := BoxMesh.new()
	mesh.size = Vector3(size[0], size[2], size[1])
	_add_mesh(pivot, "Leaf", mesh, Vector3(size[0] * 0.5, size[2] * 0.5, 0.0), _materials[door["c"]])


## Hoja interior fija (T-628.4c): bisagra en planta, rumbo en grados antihorarios desde +x (Blender).
## Su caja envolvente entra en solids() para que la cámara y Tento no la atraviesen.
func _add_fixed_leaf(leaf: Dictionary) -> void:
	var hinge: Array = leaf["hinge"]
	var size: Array = leaf["size"]
	var pivot := Node3D.new()
	pivot.name = leaf["n"]
	pivot.position = to_godot(hinge[0], hinge[1], hinge[2])
	pivot.rotation_degrees.y = leaf["heading"]
	add_child(pivot)
	var mesh := BoxMesh.new()
	mesh.size = Vector3(size[0], size[2], size[1])
	_add_mesh(pivot, "Leaf", mesh, Vector3(size[0] * 0.5, size[2] * 0.5, 0.0), _materials[leaf["c"]])
	var local := AABB(Vector3(0.0, 0.0, -size[1] * 0.5), Vector3(size[0], size[2], size[1]))
	_solids.append(pivot.transform * local)


func _add_source(source: Dictionary) -> void:
	var root := Node3D.new()
	root.name = "Source_" + str(source["id"])
	var pos: Array = source["pos"]
	root.position = to_godot(pos[0], pos[1], pos[2])
	add_child(root)
	var color := Color.html(source["color"])
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.05, 0.05, 0.05)
	mat.emission_enabled = true
	mat.emission = color
	mat.emission_energy_multiplier = source["emission"]
	var size: Array = source["size"]
	var mesh := BoxMesh.new()
	mesh.size = Vector3(size[0], size[2], size[1])
	var glow := _add_mesh(root, "Glow", mesh, Vector3.ZERO, mat)
	glow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if float(source["energy"]) <= 0.0:
		return
	var light := OmniLight3D.new()
	light.name = "Light"
	light.light_color = color
	light.light_energy = source["energy"]
	light.omni_range = source["range"]
	light.light_size = source["light_size"]
	light.shadow_enabled = true
	var offset: Array = source.get("light_offset", [0.0, 0.0, 0.0])
	light.position = to_godot(offset[0], offset[1], offset[2])
	root.add_child(light)


func _add_mesh(parent: Node3D, mesh_name: String, mesh: Mesh, pos: Vector3, mat: Material) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.name = mesh_name
	node.mesh = mesh
	node.position = pos
	node.material_override = mat
	parent.add_child(node)
	return node


static func _aabb(b: Array) -> AABB:
	var low := to_godot(b[0], b[3], b[4])
	var high := to_godot(b[1], b[2], b[5])
	return AABB(low, high - low)
