class_name FlagMasts
extends Node3D
## Mastil plantado en cada casilla con baliza (T-037.A14dd/ff). Dos MultiMesh (tubo y banderola)
## = 2 draw calls, sea cual sea el numero de balizas. Escucha Events.flag_placed/flag_removed y
## board_reset. La malla y el material son @export para enchufar el modelo de Bruno; mientras no
## esten se usan un cilindro y un quad provisionales (PLACEHOLDER_).

@export var mast_mesh: Mesh
@export var mast_material: Material
@export var banner_mesh: Mesh
@export var banner_material: Material

const LOD_SCENE := "res://assets/models/props/flag_mast_lod.glb"
const NEON_MATERIAL := "res://materials/props/flag_mast_neon.tres"
const LOD_MAST_NODE := "flag_mast_lod_mast"
const LOD_BANNER_NODE := "flag_mast_lod_banner"

var height_m: float = 1.65
var radius_m: float = 0.045
var banner_scale: float = 0.7
var banner_width_m: float = 0.45
var banner_height_m: float = 0.3

## Con el LOD real: transform local de cada pieza en el glb (origen centrado) y subida para que la base
## quede en y = 0 de la losa. Con placeholders: solo la mitad de la altura.
var using_lod: bool = false
var mast_lift_m: float = 0.0
## T-629.5: escala de las piezas del nivel (GameConfig.piece_scale). Las medidas de arriba son a losa de 2 m.
var piece_scale: float = 1.0
var _mast_local: Transform3D = Transform3D.IDENTITY
var _banner_local: Transform3D = Transform3D.IDENTITY
var _geometry: BoardGeometry
## T-037.A14oo: posicion de mundo del mastil por casilla (Mole.mast_world, flag v5). Sin entrada: centro de la losa.
var mast_positions: Dictionary = {}
const MARK_PLANT := &"plant"
const MARK_GRAB := &"grab"
const MARK_STOW := &"stow"
const MARK_RELEASE := &"release"
## cell -> {mark, seen, event, placing}: cambios de mastil ligados a una marca del clip (T-037.A14qq).
var _gates: Dictionary[Vector2i, Dictionary] = {}
var _mast_mm: MultiMeshInstance3D
var _banner_mm: MultiMeshInstance3D
## cell -> slot en el MultiMesh; _slot_cells es la inversa para retirar con swap-remove.
var _slots: Dictionary[Vector2i, int] = {}
var _slot_cells: Array[Vector2i] = []
## T-392.1: pose por casilla (inclinacion/vibracion de la bandera lanzada) y hundimiento en metros. Pivote = base del mastil.
var _poses: Dictionary[Vector2i, Basis] = {}
var _sinks: Dictionary[Vector2i, float] = {}


func setup(geometry: BoardGeometry, section: Dictionary, p_piece_scale: float = 1.0) -> void:
	_geometry = geometry
	piece_scale = p_piece_scale
	height_m = float(section.get("height_m", height_m))
	radius_m = float(section.get("radius_m", radius_m))
	banner_scale = float(section.get("banner_scale", banner_scale))
	banner_width_m = float(section.get("banner_width_m", banner_width_m))
	banner_height_m = float(section.get("banner_height_m", banner_height_m))
	_build()
	if not Events.flag_placed.is_connected(_on_flag_placed):
		Events.flag_placed.connect(_on_flag_placed)
	if not Events.flag_removed.is_connected(_on_flag_removed):
		Events.flag_removed.connect(_on_flag_removed)
	if not Events.board_reset.is_connected(clear):
		Events.board_reset.connect(clear)
	if not Events.mole_marker.is_connected(_on_mole_marker):
		Events.mole_marker.connect(_on_mole_marker)
	# Derrota o victoria a mitad del gesto: el clip se corta y la marca no llega; se cierran los gates pendientes.
	if not Events.mine_exploded.is_connected(_on_round_interrupt):
		Events.mine_exploded.connect(_on_round_interrupt)
	if not Events.game_won.is_connected(_on_round_interrupt):
		Events.game_won.connect(_on_round_interrupt)


func _on_round_interrupt(_arg: Variant = null) -> void:
	for cell: Vector2i in _gates.keys():
		_gates[cell]["seen"] = true
		_try_apply(cell)


func count() -> int:
	return _slot_cells.size()


func has_mast(cell: Vector2i) -> bool:
	return _slots.has(cell)


func plant(cell: Vector2i) -> void:
	if _slots.has(cell) or _geometry == null:
		return
	var capacity: int = _mast_mm.multimesh.instance_count
	if _slot_cells.size() >= capacity:
		push_warning("FlagMasts: MultiMesh lleno (%d), no se planta %s" % [capacity, cell])
		return
	var slot: int = _slot_cells.size()
	_slots[cell] = slot
	_slot_cells.append(cell)
	_write(slot, cell)
	_apply_count()


func remove(cell: Vector2i) -> void:
	if not _slots.has(cell):
		return
	var slot: int = _slots[cell]
	var last: int = _slot_cells.size() - 1
	if slot != last:
		var moved: Vector2i = _slot_cells[last]
		_slot_cells[slot] = moved
		_slots[moved] = slot
		_write(slot, moved)
	_slot_cells.remove_at(last)
	_slots.erase(cell)
	_poses.erase(cell)
	_sinks.erase(cell)
	_apply_count()


func clear() -> void:
	_gates.clear()
	_slots.clear()
	_slot_cells.clear()
	_poses.clear()
	_sinks.clear()
	if _mast_mm != null:
		_apply_count()


func get_multimesh_instances() -> Array[MultiMeshInstance3D]:
	return [_mast_mm, _banner_mm]


func _build() -> void:
	var capacity: int = _geometry.width * _geometry.height
	for old: Node in [_mast_mm, _banner_mm]:
		if old != null and is_instance_valid(old):
			remove_child(old)
			old.free()
	_mast_mm = null
	_banner_mm = null
	_slots.clear()
	_slot_cells.clear()
	if using_lod:  # mallas que cargamos nosotros: se recargan
		mast_mesh = null
		banner_mesh = null
	using_lod = false
	if mast_mesh == null and banner_mesh == null:
		_load_lod()
	if mast_mesh == null:
		var cyl := CylinderMesh.new()  # PLACEHOLDER_flag_mast
		cyl.top_radius = radius_m
		cyl.bottom_radius = radius_m
		cyl.height = height_m
		cyl.radial_segments = 8
		cyl.rings = 1
		mast_mesh = cyl
	if mast_material == null and not using_lod:
		var m := StandardMaterial3D.new()  # PLACEHOLDER_
		m.albedo_color = Color("#6B6258")
		m.roughness = 0.92
		mast_material = m
	if banner_mesh == null:
		var quad := QuadMesh.new()  # PLACEHOLDER_flag_banner
		quad.size = Vector2(banner_width_m * banner_scale, banner_height_m * banner_scale)
		banner_mesh = quad
	if using_lod and banner_material == null and ResourceLoader.exists(NEON_MATERIAL):
		# T-108: el neon (2,4) va en el material de la superficie de la malla, sin material_override.
		var neon := load(NEON_MATERIAL) as Material
		if neon != null and banner_mesh.get_surface_count() > 0:
			banner_mesh = banner_mesh.duplicate()
			banner_mesh.surface_set_material(0, neon)
	if banner_material == null and not using_lod:
		var b := StandardMaterial3D.new()  # PLACEHOLDER_
		b.albedo_color = Color("#7A2E26")
		b.cull_mode = BaseMaterial3D.CULL_DISABLED
		banner_material = b
	_mast_mm = _make_mmi("MastMM", mast_mesh, mast_material, capacity, true)
	_banner_mm = _make_mmi("BannerMM", banner_mesh, banner_material, capacity, false)


## Saca mallas y materiales del glb. Si falta o no trae los nodos, quedan los placeholders.
func _load_lod() -> void:
	if not ResourceLoader.exists(LOD_SCENE):
		return
	var packed := load(LOD_SCENE) as PackedScene
	if packed == null:
		return
	var root: Node = packed.instantiate()
	var mast := root.find_child(LOD_MAST_NODE, true, false) as MeshInstance3D
	var banner := root.find_child(LOD_BANNER_NODE, true, false) as MeshInstance3D
	if mast != null and banner != null and mast.mesh != null and banner.mesh != null:
		mast_mesh = mast.mesh
		banner_mesh = banner.mesh
		_mast_local = _local_in(root, mast)
		_banner_local = _local_in(root, banner)
		var aabb: AABB = _mast_local * mast_mesh.get_aabb()
		mast_lift_m = -aabb.position.y
		using_lod = true
	root.free()


func _local_in(root: Node, n: Node3D) -> Transform3D:
	var t: Transform3D = Transform3D.IDENTITY
	var cur: Node3D = n
	while cur != null and cur != root:
		t = cur.transform * t
		cur = cur.get_parent() as Node3D
	return t


func _make_mmi(node_name: String, mesh: Mesh, material: Material, capacity: int, shadow: bool) -> MultiMeshInstance3D:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = mesh
	mm.instance_count = capacity
	mm.visible_instance_count = 0
	var inst := MultiMeshInstance3D.new()
	inst.name = node_name
	inst.multimesh = mm
	inst.material_override = material
	inst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shadow else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(inst)
	return inst


## Transform del mastil en el mundo para una casilla (lo que se escribe en el MultiMesh).
func mast_transform(cell: Vector2i) -> Transform3D:
	var pivot: Transform3D = _pivot_of(cell)
	if using_lod:
		return pivot * Transform3D(Basis.IDENTITY, Vector3.UP * mast_lift_m) * _mast_local
	return pivot * Transform3D(Basis.IDENTITY, Vector3.UP * (height_m * 0.5))


## T-392.1: base del mastil con la pose (giro sobre la base) y el hundimiento de la bandera lanzada.
func _pivot_of(cell: Vector2i) -> Transform3D:
	var base: Vector3 = _base_of(cell) - Vector3.UP * float(_sinks.get(cell, 0.0)) * piece_scale
	var pose: Basis = _poses.get(cell, Basis.IDENTITY)
	return Transform3D(pose.scaled(Vector3.ONE * piece_scale), base)


## T-392.1: fija la pose de una bandera plantada (vibracion, reposo torcido). Sin mastil, no hace nada.
func set_pose(cell: Vector2i, basis: Basis, sink_m: float = 0.0) -> void:
	_poses[cell] = basis
	_sinks[cell] = sink_m
	if _slots.has(cell) and _mast_mm != null:
		_write(_slots[cell], cell)


func get_pose(cell: Vector2i) -> Basis:
	return _poses.get(cell, Basis.IDENTITY)


## T-392.1: nodo propio con la misma malla que la bandera plantada, pivote en la base (proyectil del lanzamiento).
func make_projectile() -> Node3D:
	var root := Node3D.new()
	root.name = "FlagProjectile"
	var mast := MeshInstance3D.new()
	mast.mesh = mast_mesh
	mast.material_override = mast_material
	var banner := MeshInstance3D.new()
	banner.mesh = banner_mesh
	banner.material_override = banner_material
	if using_lod:
		var lift := Transform3D(Basis.IDENTITY, Vector3.UP * mast_lift_m)
		mast.transform = lift * _mast_local
		banner.transform = lift * _banner_local
	else:
		mast.position = Vector3.UP * (height_m * 0.5)
		var bw: float = banner_width_m * banner_scale
		var bh: float = banner_height_m * banner_scale
		banner.position = Vector3(radius_m + bw * 0.5, height_m - bh * 0.5, 0.0)
	# La escala va en los hijos: quien lanza la bandera reescribe el transform de la raíz en cada paso.
	var resize := Transform3D(Basis.IDENTITY.scaled(Vector3.ONE * piece_scale), Vector3.ZERO)
	mast.transform = resize * mast.transform
	banner.transform = resize * banner.transform
	root.add_child(mast)
	root.add_child(banner)
	return root


func _base_of(cell: Vector2i) -> Vector3:
	var base: Vector3 = _geometry.cell_to_world(cell)
	if mast_positions.has(cell):
		var w: Vector3 = mast_positions[cell]
		return Vector3(w.x, base.y, w.z)
	return base


func _write(slot: int, cell: Vector2i) -> void:
	var pivot: Transform3D = _pivot_of(cell)
	if using_lod:
		_mast_mm.multimesh.set_instance_transform(slot, mast_transform(cell))
		_banner_mm.multimesh.set_instance_transform(slot, pivot * Transform3D(Basis.IDENTITY, Vector3.UP * mast_lift_m) * _banner_local)
		return
	_mast_mm.multimesh.set_instance_transform(slot, mast_transform(cell))
	var bw: float = banner_width_m * banner_scale
	var bh: float = banner_height_m * banner_scale
	_banner_mm.multimesh.set_instance_transform(slot, pivot * Transform3D(Basis.IDENTITY, Vector3(radius_m + bw * 0.5, height_m - bh * 0.5, 0.0)))


func _apply_count() -> void:
	_mast_mm.multimesh.visible_instance_count = _slot_cells.size()
	_banner_mm.multimesh.visible_instance_count = _slot_cells.size()


## T-037.A14qq: con el clip v5 presente, Mole pide ligar el mastil a la marca del clip (plant / grab).
## El cambio ocurre cuando han llegado las dos cosas: el evento logico y la marca (cualquier orden).
## Sin gate (sin clip) manda el temporizador de impacto como antes.
func gate_to_marker(cell: Vector2i, placing: bool) -> void:
	_gates[cell] = {"mark": MARK_PLANT if placing else MARK_GRAB, "seen": false, "event": false, "placing": placing}


func has_gate(cell: Vector2i) -> bool:
	return _gates.has(cell)


func _on_mole_marker(marker: StringName) -> void:
	for cell: Vector2i in _gates.keys():
		var g: Dictionary = _gates[cell]
		if g["mark"] == marker:
			g["seen"] = true
			_try_apply(cell)
		elif marker == MARK_STOW or marker == MARK_RELEASE:
			g["seen"] = true  # red de seguridad: fin del gesto sin marca
			_try_apply(cell)


func _try_apply(cell: Vector2i) -> void:
	var g: Dictionary = _gates[cell]
	if not (g["seen"] and g["event"]):
		return
	_gates.erase(cell)
	if g["placing"]:
		plant(cell)
	else:
		remove(cell)


func _on_flag_placed(cell: Vector2i, _auto: bool) -> void:
	if _gates.has(cell) and _gates[cell]["placing"]:
		_gates[cell]["event"] = true
		_try_apply(cell)
		return
	plant(cell)


func _on_flag_removed(cell: Vector2i, _by_cascade: bool) -> void:
	if _gates.has(cell) and not _gates[cell]["placing"]:
		_gates[cell]["event"] = true
		_try_apply(cell)
		return
	remove(cell)
