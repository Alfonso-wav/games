class_name Tile
extends Node3D
## Vista de UNA losa (spec T-003 §4). Sin reglas: Board le dice qué mostrar.
## Hijos: Lid (tapa que baja lid_drop_m al abrirse; dentro, Covered / Open / Boom según el estado),
## Glyph (1-8, parte de arriba hacia −Z), Flag, Mine, MineBroken (EXPLODED), WrongFlagMark
## (billboard) y DebugMineMark (F1). Sin colisión propia: el suelo de colisión es uno solo (spec §1).
## Para cambiar los placeholders por arte basta con sustituir los hijos de esos nodos: el script
## solo mueve, escala y muestra u oculta los nodos por su nombre. Contrato en ARCHITECTURE.md §4.

## Estados visuales de la spec §4.
enum Visual { COVERED, FLAGGED, OPEN, EXPLODED, MINE_REVEALED, FLAG_WRONG }

## Material tintado de la cara Boom, compartido por todas las losas: «id del original:color» → copia.
static var _boom_materials: Dictionary[String, StandardMaterial3D] = {}

var cell: Vector2i = Vector2i.ZERO

var _open_anim_s: float = 0.12
var _lid_drop_m: float = 0.05
var _flag_pop_in_s: float = 0.15
var _flag_pop_out_s: float = 0.15
var _flag_pop_off_s: float = 0.25
var _flag_pop_off_rise_m: float = 0.5
var _mine_reveal_pop_s: float = 0.15
var _flag_rest_position: Vector3 = Vector3.ZERO
var _cross_scale: float = 1.0
## T-629.5: escala de las piezas del nivel (GameConfig.piece_scale; 1 con la losa de 2 m). Solo para lo que
## viene de modelos o medidas fijas: el número, la cruz y las alturas de la tapa ya salen de datos.
var _piece_scale: float = 1.0
var _lid_tween: Tween
# --- T-037.4: número 3D flotando (glyph_3d en board.json; GDD v2 §6.6) ---
## Mallas y materiales compartidos por todas las losas. Son estáticos y sobreviven al cambio de nivel, así
## que su clave lleva las medidas del número (_glyph_geometry_key), además del número y el color.
static var _glyph_meshes: Dictionary[String, Mesh] = {}
static var _glyph_materials: Dictionary[String, ShaderMaterial] = {}
## Alcance de la luz del piloto con la losa de 2 m (T-629.5: el nivel lo multiplica por piece_scale).
const BEACON_LIGHT_RANGE_M: float = 1.2
## Look-dev T-037.A4 (Ximena): shaders del estudio para el número y las losas, y charco de luz por decal.
const GLYPH_SHADER: Shader = preload("res://shaders/fx/dy_emissive_glyph.gdshader")
const LOOKDEV_COVERED: Material = preload("res://materials/environment/tile_hydraulic.tres")
const LOOKDEV_OPEN: Material = preload("res://materials/environment/tile_pit.tres")
## Charco de luz del número (guía §B5.2): decal emisivo radial, no una luz real.
@export var pool_radius_m: float = 0.8
@export var pool_energy: float = 0.9
## Baliza (spec 2.0 V.8): piloto rojo que late. Placeholder hasta que exista el modelo (L6 de look-dev).
@export var beacon_pilot_color: Color = Color("#FF2A1A")
@export var beacon_pilot_energy: float = 1.6
## Energía del halo rojo del piloto sobre la tapa (decal, look-dev T-037.11).
@export var beacon_halo_energy: float = 1.3
## T-079b (Ximena): la baliza pintada en la tapa. Decal que recibe la luz de la sala (albedo + normal de Miri)
## y un hilo de neón emisivo tenue en el borde de la losa. Sin luz en la sala solo queda el hilo (L-085).
const BEACON_DECAL_ALBEDO: Texture2D = preload("res://assets/textures/baliza_decal_albedo.png")
const BEACON_DECAL_NORMAL: Texture2D = preload("res://assets/textures/baliza_decal_normal.png")
## Importado con premult_alpha: el decal suma el RGB de la emisión sin mirar el alfa.
const BEACON_NEON_EDGE: Texture2D = preload("res://assets/textures/baliza_neon_edge.png")
## Lado del decal en metros. El hilo de la textura está al 7 % del borde: 2,14 lo deja a 0,92 m del centro
## (losa visible de 1,9 m), justo dentro del canto.
@export_range(1.5, 2.4, 0.01) var beacon_decal_size_m: float = 2.14
## Energía del hilo de neón en el pico del latido. La textura va premultiplicada (núcleo de 1 px, halo de
## alfa bajo), así que la radiancia real queda en ~1,5 o menos: tenue y sin lavarse a naranja con AgX (L-076).
## Por debajo de ~1,5 el hilo desaparece a la cámara de juego en la zona oscura del tablero.
@export_range(0.0, 6.0, 0.05) var beacon_neon_energy: float = 3.0
## Fracción de la energía del neón en el valle del latido. El hilo nunca se apaga del todo: late con el piloto.
@export_range(0.0, 1.0, 0.05) var beacon_neon_floor: float = 0.55
## T-045i: chisporroteo del tubo cuando Tento lo disuelve (one-shot, bus SFX). El player se crea al primer uso.
@export var dissolve_sound: AudioStream = preload("res://assets/audio/sfx/neon_flicker.ogg")
@export var dissolve_sound_db: float = -7.7
## T-049i.5: peso (eje wght) por número cuando hud_font rompe el TextMesh. 8 -> 540 (a font_size 64, ≥ 560 falla).
@export var glyph_weight_override: Dictionary = {8: 540}
## Números cuyo SDF de trazo aún no vale (glyph_sdf_8.png salió vacío): usan el trazo analítico.
@export var glyph_sdf_skip: Array[int] = []
var _dissolve_player: AudioStreamPlayer3D
static var _pool_texture: GradientTexture2D
var _glyph_pool: Decal
static var _glyph_font: Font
## T-049i.5: SDF de trazo por número (glifo v4 de Ximena). Rects en espacio local del TextMesh.
const GLYPH_SDF_DIR: String = "res://materials/glyph_sdf/"
static var _glyph_sdf_rects: Dictionary = {}
var _glyph_3d: bool = false
## Las dos caras (espalda con espalda) del glifo 3D, hijas de Glyph.
var _glyph_faces: Array[MeshInstance3D] = []
var _glyph_base_y: float = 0.0
var _glyph_height_m: float = 0.75
var _glyph_depth_m: float = 0.06
var _glyph_spin_min: float = deg_to_rad(45.0)
var _glyph_spin_extra: float = deg_to_rad(255.0)
var _glyph_bob_amp_m: float = 0.04
var _glyph_bob_period_s: float = 3.0
var _glyph_appear_s: float = 0.15
var _glyph_near_fade_m: float = 1.5
var _glyph_near_transparency: float = 0.7
## Spec V.7 (glyph_3d.dim_numbers / dim_energy): números con el glifo atenuado (el 8, guía §B5.4).
var _glyph_dim_numbers: Array[int] = [8]
var _glyph_dim_energy: float = 1.2
## T-114: dígitos de cubos (VoxelGlyph) en vez de TextMesh. glyph_3d.voxel / voxel_* en board.json.
var _glyph_voxel: bool = true
var _glyph_voxel_cell_m: float = 0.1
var _glyph_voxel_gap: float = 0.13
var _glyph_voxel_jitter_m: float = 0.0
# T-114e/f (Miriam): píxel LED. glyph_3d.dead_cell_ratio (probabilidad de UNA celda muerta por dígito, nunca dos; T-114c) y glyph_3d.cell_core_whiten (blanqueo del núcleo).
var _glyph_dead_cell_ratio: float = 0.25
var _glyph_cell_core_whiten: float = 0.18
var _glyph_avoid_radius_m: float = 0.9
var _glyph_avoid_scale: float = 0.25
var _glyph_avoid_lerp: float = 10.0
## Spec V.7 (2.0.2): sentido del giro (+1/−1), parpadeo de encendido y rampa del desvanecido por cámara.
var _glyph_spin_dir: float = 1.0
## T-629.8: inclinación (rad) del número hacia la cámara en niveles de vista fija (glyph_3d.fixed_tilt_deg). 0 = como siempre.
var _glyph_fixed_tilt: float = 0.0
var _glyph_flicker_s: float = 0.12
var _glyph_near_fade_s: float = 0.15
## D2 (GDD «Decisiones T-037.8», spec V.7 2.0.3): disuelto con ruido cuando Tento cruza el glifo.
var _tento_fade_radius_m: float = 0.9
var _tento_fade_exit_m: float = 1.1
var _tento_fade_opacity: float = 0.15
var _tento_fade_s: float = 0.25
var _tento_fading: bool = false
## Opacidades actuales (1 = entero) de las dos atenuaciones; manda la menor (nunca el producto).
var _tento_opacity: float = 1.0
var _near_opacity: float = 1.0
## Últimos valores escritos en las caras (solo se escriben si cambian).
var _glyph_power: float = 1.0
var _glyph_gas_loss: float = 0.0
var _glyph_transparency: float = 0.0
var _glyph_phase: float = 0.0
var _glyph_time: float = 0.0
var _glyph_scale: float = 1.0
var _flag_tween: Tween
var _beacon_tween: Tween
var _beacon_pilot: MeshInstance3D
var _beacon_light: OmniLight3D
var _beacon_halo: Decal
var _beacon_decal: Decal
var _beacon_period_s: float = 2.0
var _beacon_min_ratio: float = 0.25
var _beacon_phase: float = 0.0
var _reveal_tween: Tween

@onready var _lid: Node3D = $Lid
@onready var _lid_covered: Node3D = $Lid/Covered
@onready var _lid_open: Node3D = $Lid/Open
@onready var _lid_boom: Node3D = $Lid/Boom
@onready var _glyph: MeshInstance3D = $Glyph
@onready var _flag: Node3D = $Flag
@onready var _mine: Node3D = $Mine
@onready var _mine_broken: Node3D = $MineBroken
@onready var _wrong_flag_mark: Node3D = $WrongFlagMark
@onready var _debug_mine_mark: Node3D = $DebugMineMark


## Lo llama Board justo después de añadir la losa al árbol. Lee los tiempos y tamaños de board.json.
func setup(p_cell: Vector2i, config: GameConfig) -> void:
	cell = p_cell
	name = "Tile_%d_%d" % [cell.x, cell.y]
	_piece_scale = config.piece_scale
	# Tapa y marca de depuración solo en planta: sus alturas salen de datos (covered_top_y_m, lid_drop_m).
	_lid.scale = Vector3(_piece_scale, 1.0, _piece_scale)
	_debug_mine_mark.scale = Vector3(_piece_scale, 1.0, _piece_scale)
	_mine_broken.scale = Vector3.ONE * _piece_scale
	_open_anim_s = config.get_float("timing", "tile_open_anim_s", _open_anim_s)
	_lid_drop_m = config.get_float("board", "lid_drop_m", _lid_drop_m)
	_flag_pop_in_s = config.get_float("timing", "flag_pop_in_s", _flag_pop_in_s)
	_flag_pop_out_s = config.get_float("timing", "flag_pop_out_s", _flag_pop_out_s)
	_flag_pop_off_s = config.get_float("timing", "flag_pop_off_s", _flag_pop_off_s)
	_flag_pop_off_rise_m = config.get_float("timing", "flag_pop_off_rise_m", _flag_pop_off_rise_m)
	_mine_reveal_pop_s = config.get_float("timing", "mine_reveal_pop_s", _mine_reveal_pop_s)
	var open_top: float = config.get_float("board", "open_top_y_m", 0.0)
	_glyph.position.y = open_top + config.get_float("board", "glyph_height_above_top_m", 0.005)
	_glyph.scale = Vector3.ONE * config.get_float("board", "glyph_size_m", 1.25)
	_setup_glyph_3d(config, open_top)
	_wrong_flag_mark.position.y = config.get_float("hud", "wrong_flag_cross_height_m", 1.2)
	_cross_scale = config.get_float("hud", "wrong_flag_cross_size_m", 1.0)
	_apply_lookdev_material(_lid_covered, LOOKDEV_COVERED)
	_apply_lookdev_material(_lid_open, LOOKDEV_OPEN)
	_tint_boom_face(config.get_color("vfx", "exploded_tile_color", Color("#F2A38C")))
	_flag_rest_position = _flag.position
	_setup_beacon_pilot(config)
	reset()


## La cara «Boom» es una copia de la losa abierta del glb (T-023): su superficie 0 (la de arriba) lleva
## una copia del material con el color de vfx.exploded_tile_color. La copia se hace una vez y la
## comparten las 100 losas (T-014 F7 / revisión E7c: antes eran 100 materiales iguales).
func _tint_boom_face(color: Color) -> void:
	var meshes: Array[Node] = _lid_boom.find_children("*", "MeshInstance3D", true, false)
	if meshes.is_empty():
		push_warning("Tile: Lid/Boom sin MeshInstance3D; la losa explotada sale sin tintar")
		return
	var mesh_node: MeshInstance3D = meshes[0] as MeshInstance3D
	if mesh_node.mesh == null or mesh_node.mesh.get_surface_count() == 0:
		return
	var top := mesh_node.mesh.surface_get_material(0) as StandardMaterial3D
	if top == null:
		return
	var key: String = "%d:%s" % [top.get_instance_id(), color.to_html()]
	var tinted: StandardMaterial3D = _boom_materials.get(key) as StandardMaterial3D
	if tinted == null:
		tinted = top.duplicate() as StandardMaterial3D
		tinted.albedo_color = color
		_boom_materials[key] = tinted
	mesh_node.set_surface_override_material(0, tinted)


## board_reset: tapada, sin glifo, bandera, mina, cruz ni VFX. Al instante.
func reset() -> void:
	StudioTween.kill(_lid_tween)
	StudioTween.kill(_flag_tween)
	StudioTween.kill(_reveal_tween)
	_lid.position.y = 0.0
	_show_lid_face(_lid_covered)
	_glyph.visible = false
	if _dissolve_player != null:
		_dissolve_player.stop()
	if _glyph_pool != null:
		_glyph_pool.visible = false
	_reset_glyph_fades()
	_flag.visible = false
	_flag.position = _flag_rest_position
	_flag.scale = Vector3.ONE * _piece_scale
	_set_beacon_pulse(false)
	_mine.visible = false
	_mine.scale = Vector3.ONE * _piece_scale
	_mine_broken.visible = false
	_wrong_flag_mark.visible = false
	_wrong_flag_mark.scale = Vector3.ONE * _cross_scale
	_debug_mine_mark.visible = false


## Abre la losa (tapa abajo en tile_open_anim_s con ease-out; glifo al final si number >= 1).
func open(number: int, number_color: Color) -> void:
	StudioTween.kill(_lid_tween)
	_show_lid_face(_lid_open)
	_glyph.visible = false
	if number >= 1 and _glyph_3d:
		var glyph_mesh: Mesh = _glyph_mesh_for(number)
		# Centra la tinta (no la caja de avance): si no, la cara trasera, girada 180°, sale al lado (un «1» parecía «11»).
		var ink: Vector3 = glyph_mesh.get_aabb().get_center()
		var dead_cell: Vector2 = _pick_dead_cell(number)
		for side: int in _glyph_faces.size():
			var face: MeshInstance3D = _glyph_faces[side]
			face.mesh = glyph_mesh
			face.material_override = _glyph_material_for(number, number_color)
			if _glyph_voxel:
				face.set_instance_shader_parameter(&"number_seed", float(number) * 3.7 + float(cell.x * 13 + cell.y * 7))
				face.set_instance_shader_parameter(&"dead_cell", dead_cell)
			var sgn: float = 1.0 if side == 0 else -1.0
			face.position = Vector3(-ink.x * sgn, -ink.y, _glyph_depth_m * 0.5 * sgn)
		_glyph_scale = 1.0
		_glyph_time = 0.0
		_reset_glyph_fades()
		_glyph.scale = Vector3.ONE
		_glyph.position.y = _glyph_base_y - _glyph_height_m
		if _glyph_pool != null:
			_glyph_pool.modulate = number_color
	elif number >= 1:
		_glyph.set_instance_shader_parameter(&"glyph_index", number - 1)
		_glyph.set_instance_shader_parameter(&"fill_color", number_color)
	_lid_tween = create_tween().set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
	_lid_tween.tween_property(_lid, "position:y", -_lid_drop_m, _open_anim_s)
	if number >= 1:
		_lid_tween.tween_callback(_glyph.show)
		if _glyph_pool != null and _glyph_3d:
			_lid_tween.tween_callback(_glyph_pool.show)


## T-037.A14ww: con flag_mast.enabled el mastil sustituye a la banderita v4: se oculta solo su modelo.
## La baliza (piloto, halo, decal) cuelga de Flag y se queda.
func set_flag_model_enabled(on: bool) -> void:
	var model_node := _flag.get_node_or_null(^"Model") as Node3D
	if model_node != null:
		model_node.visible = on


## Bandera: pop de entrada/salida. by_cascade = salto de 0,5 m y desaparición (spec §5.4).
func set_flag_visible(visible_flag: bool, by_cascade: bool = false) -> void:
	StudioTween.kill(_flag_tween)
	if not visible_flag and not _flag.visible:
		return  # T-380: un Tween vacío da «started with no Tweeners»; solo se crea si hay tweeners.
	_flag_tween = create_tween()
	if visible_flag:
		_set_beacon_pulse(true)
		_flag.visible = true
		_flag.position = _flag_rest_position
		_flag.scale = Vector3.ONE * StudioTween.MIN_SCALE
		_flag_tween.set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)
		_flag_tween.tween_property(_flag, "scale", Vector3.ONE * _piece_scale, _flag_pop_in_s)
		return
	if not _flag.visible:
		return
	if by_cascade:
		# Salta y se desvanece. PLACEHOLDER: el fundido se hace encogiendo (el placeholder es opaco).
		var rise_y: float = _flag_rest_position.y + _flag_pop_off_rise_m * _piece_scale
		_flag_tween.set_parallel(true)
		_flag_tween.tween_property(_flag, "position:y", rise_y, _flag_pop_off_s) \
				.set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
		_flag_tween.tween_property(_flag, "scale", Vector3.ONE * StudioTween.MIN_SCALE, _flag_pop_off_s) \
				.set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
		_flag_tween.chain().tween_callback(_hide_flag)
	else:
		_flag_tween.set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_BACK)
		_flag_tween.tween_property(_flag, "scale", Vector3.ONE * StudioTween.MIN_SCALE, _flag_pop_out_s)
		_flag_tween.tween_callback(_hide_flag)


## Estados de la derrota (spec §4 y §5.6). COVERED, FLAGGED y OPEN no cambian nada aquí.
func show_loss_state(state: Visual) -> void:
	match state:
		Visual.EXPLODED:
			_drop_lid_now(_lid_boom)
			_mine_broken.visible = true
		Visual.MINE_REVEALED:
			_drop_lid_now(_lid_open)
			_pop_in(_mine, _piece_scale)
		Visual.FLAG_WRONG:
			_pop_in(_wrong_flag_mark, _cross_scale)


## Gira el glifo: rotation.y = −quadrant × 90° (spec §9.4).
func set_glyph_quadrant(quadrant: int) -> void:
	if _glyph_3d:
		return  # T-037.4: el número 3D gira solo; no sigue a la cámara.
	_glyph.rotation.y = deg_to_rad(-90.0 * quadrant)


## Marca de depuración de mina (F1, spec §16).
func set_debug_mine_visible(visible_mark: bool) -> void:
	_debug_mine_mark.visible = visible_mark


func _show_lid_face(face: Node3D) -> void:
	_lid_covered.visible = face == _lid_covered
	_lid_open.visible = face == _lid_open
	_lid_boom.visible = face == _lid_boom


func _drop_lid_now(face: Node3D) -> void:
	StudioTween.kill(_lid_tween)
	_show_lid_face(face)
	_lid.position.y = -_lid_drop_m


func _pop_in(node: Node3D, final_scale: float) -> void:
	StudioTween.kill(_reveal_tween)
	node.visible = true
	node.scale = Vector3.ONE * StudioTween.MIN_SCALE
	_reveal_tween = create_tween().set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)
	_reveal_tween.tween_property(node, "scale", Vector3.ONE * final_scale, _mine_reveal_pop_s)


func _hide_flag() -> void:
	_set_beacon_pulse(false)  # T-615 #13: el tween del faro es infinito; sin esto queda huérfano.
	_flag.visible = false
	_flag.position = _flag_rest_position
	_flag.scale = Vector3.ONE * _piece_scale


# --- T-037.4: número 3D flotando ------------------------------------------------------

## Lee glyph_3d de board.json. Si está activo, Glyph deja de ser el plano del suelo y pasa a ser el pivote
## de dos caras con volumen (cubos de VoxelGlyph, T-114; o TextMesh con voxel = false), espalda con espalda (se leen del derecho por delante y por detrás),
## de pie sobre la losa abierta, con giro frenado, balanceo y fase propia por losa (GDD v2 §6.6).
func _setup_glyph_3d(config: GameConfig, open_top: float) -> void:
	_glyph_3d = config.get_bool("glyph_3d", "enabled", false)
	if not _glyph_3d:
		return
	_glyph_height_m = config.get_float("glyph_3d", "height_m", _glyph_height_m)
	_glyph_depth_m = config.get_float("glyph_3d", "depth_m", _glyph_depth_m)
	_glyph_voxel = config.get_bool("glyph_3d", "voxel", _glyph_voxel)
	if _glyph_voxel:
		# Rejilla de VoxelGlyph.ROWS filas a lo alto del glifo; cada cara del glifo doble lleva medio cubo de fondo.
		_glyph_voxel_cell_m = _glyph_height_m / float(VoxelGlyph.ROWS)
		_glyph_voxel_gap = clampf(config.get_float("glyph_3d", "voxel_gap", _glyph_voxel_gap), 0.0, 0.45)
		_glyph_voxel_jitter_m = maxf(config.get_float("glyph_3d", "voxel_jitter_m", _glyph_voxel_jitter_m), 0.0)
		_glyph_dead_cell_ratio = clampf(config.get_float("glyph_3d", "dead_cell_ratio", _glyph_dead_cell_ratio), 0.0, 1.0)
		_glyph_cell_core_whiten = clampf(config.get_float("glyph_3d", "cell_core_whiten", _glyph_cell_core_whiten), 0.0, 1.0)
		var ratio: float = maxf(config.get_float("glyph_3d", "voxel_depth_ratio", 1.0), 0.05)
		_glyph_depth_m = _glyph_voxel_cell_m * (1.0 - _glyph_voxel_gap) * ratio * 0.5
	_glyph_spin_min = deg_to_rad(config.get_float("glyph_3d", "spin_min_dps", 45.0))
	_glyph_spin_extra = deg_to_rad(config.get_float("glyph_3d", "spin_extra_dps", 255.0))
	_glyph_bob_amp_m = config.get_float("glyph_3d", "bob_amplitude_m", _glyph_bob_amp_m)
	_glyph_bob_period_s = maxf(config.get_float("glyph_3d", "bob_period_s", _glyph_bob_period_s), 0.01)
	_glyph_appear_s = maxf(config.get_float("glyph_3d", "appear_s", _glyph_appear_s), 0.001)
	_glyph_near_fade_m = config.get_float("glyph_3d", "near_fade_distance_m", _glyph_near_fade_m)
	_glyph_near_transparency = config.get_float("glyph_3d", "near_fade_transparency", _glyph_near_transparency)
	var dim: Variant = config.get_section("glyph_3d").get("dim_numbers", _glyph_dim_numbers)
	if dim is Array:
		_glyph_dim_numbers.clear()
		for n: Variant in dim:
			_glyph_dim_numbers.append(int(n))
	_glyph_dim_energy = config.get_float("glyph_3d", "dim_energy", _glyph_dim_energy)
	_glyph_avoid_radius_m = config.get_float("glyph_3d", "avoid_radius_m", _glyph_avoid_radius_m)
	_glyph_avoid_scale = config.get_float("glyph_3d", "avoid_scale", _glyph_avoid_scale)
	_glyph_avoid_lerp = config.get_float("glyph_3d", "avoid_lerp_speed", _glyph_avoid_lerp)
	# spin_direction: solo ±1; cualquier otro valor con signf() y 0 cuenta como +1 (spec V.7).
	_glyph_spin_dir = -1.0 if config.get_float("glyph_3d", "spin_direction", 1.0) < 0.0 else 1.0
	# T-629.8: solo con una vista fija (camera.mode distinto de orbit); el nivel por defecto no lo usa.
	var fixed_view: bool = str(config.get_section("camera").get("mode", "orbit")) != "orbit"
	_glyph_fixed_tilt = deg_to_rad(clampf(config.get_float("glyph_3d", "fixed_tilt_deg", 0.0), 0.0, 85.0)) if fixed_view else 0.0
	_glyph_flicker_s = config.get_float("glyph_3d", "appear_flicker_s", _glyph_flicker_s)
	_glyph_near_fade_s = maxf(config.get_float("glyph_3d", "near_fade_s", _glyph_near_fade_s), 0.001)
	_tento_fade_radius_m = config.get_float("glyph_3d", "tento_fade_radius_m", _tento_fade_radius_m)
	_tento_fade_exit_m = maxf(config.get_float("glyph_3d", "tento_fade_exit_m", _tento_fade_exit_m), _tento_fade_radius_m)
	_tento_fade_opacity = clampf(config.get_float("glyph_3d", "tento_fade_opacity", _tento_fade_opacity), 0.0, 1.0)
	_tento_fade_s = maxf(config.get_float("glyph_3d", "tento_fade_s", _tento_fade_s), 0.001)
	# Centro del glifo: base a base_y_m sobre la losa abierta + media altura.
	_glyph_base_y = open_top + config.get_float("glyph_3d", "base_y_m", 0.5) + _glyph_height_m * 0.5
	_glyph.position.y = _glyph_base_y
	_glyph.scale = Vector3.ONE
	_glyph.rotation = Vector3.ZERO
	if _glyph.mesh != null:
		_glyph.set_surface_override_material(0, null)
	_glyph.mesh = null
	if _glyph_faces.is_empty():
		for side: int in 2:
			var face := MeshInstance3D.new()
			face.name = "Front" if side == 0 else "Back"
			face.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			# TextMesh se extruye centrado en z: cada cara se aparta media profundidad hacia su lado.
			face.position.z = _glyph_depth_m * 0.5 * (1.0 if side == 0 else -1.0)
			face.rotation.y = 0.0 if side == 0 else PI
			_glyph.add_child(face)
			_glyph_faces.append(face)
	if _glyph_pool == null:
		_glyph_pool = _make_glyph_pool(open_top)
		add_child(_glyph_pool)
	# Fase por losa (determinista): las monedas no giran a la vez.
	_glyph_phase = float(absi(hash(cell)) % 6283) / 1000.0
	_glyph.rotation.y = _glyph_phase


## true si la losa tiene el número 3D a la vista: Board solo llama a update_glyph en estas.
func is_glyph_active() -> bool:
	return _glyph_3d and _glyph.visible


## T-037.15 (M3/M7): lo llama Board una vez por frame con la cámara y el topo ya resueltos.
## has_cam = false si no hay cámara; avoid_pos es la posición del topo (INF si no hay).
func update_glyph(delta: float, cam_pos: Vector3, has_cam: bool, avoid_pos: Vector3) -> void:
	var prev_time: float = _glyph_time
	_glyph_time += delta
	var to_cam: Vector3 = Vector3.ZERO
	if has_cam:
		to_cam = cam_pos - _glyph.global_position
	var to_cam_flat := Vector3(to_cam.x, 0.0, to_cam.z)
	if _glyph_fixed_tilt > 0.0:
		to_cam_flat = Vector3(0.0, 0.0, 1.0)  # Vistas fijas miran al norte: el arriba del número va vertical en pantalla.
	if (GameState.is_looking or _glyph_fixed_tilt > 0.0) and to_cam_flat.length_squared() > 0.0001:
		# Vista «Mirar» (y vista fija con inclinación, T-629.8): quietos y de cara a la cámara.
		_glyph.rotation.y = atan2(to_cam_flat.x, to_cam_flat.z)
	else:
		_glyph.rotation.y = wrapf(_glyph.rotation.y + glyph_spin_speed(_glyph.rotation.y, to_cam_flat, _glyph_spin_min, _glyph_spin_extra) * delta * _glyph_spin_dir, -PI, PI)
	_glyph.rotation.x = -_glyph_fixed_tilt  # La cara mira hacia arriba y a la cámara; 0 en el resto.
	# Aparece subiendo desde la losa en appear_s; después, balanceo suave.
	var appear: float = clampf(_glyph_time / _glyph_appear_s, 0.0, 1.0)
	var bob: float = sin(TAU * _glyph_time / _glyph_bob_period_s + _glyph_phase) * _glyph_bob_amp_m
	_glyph.position.y = lerpf(_glyph_base_y - _glyph_height_m, _glyph_base_y, ease(appear, 0.4)) + bob * appear
	# Encoge si el topo está encima (no lo atraviesa).
	var to_mole: Vector3 = avoid_pos - global_position
	to_mole.y = 0.0
	var goal: float = _glyph_avoid_scale if to_mole.length() < _glyph_avoid_radius_m else 1.0
	_glyph_scale = lerpf(_glyph_scale, goal, 1.0 - exp(-_glyph_avoid_lerp * delta))
	_glyph.scale = Vector3.ONE * maxf(_glyph_scale * appear, 0.01)
	# Encendido: dos apagones del uniform power dentro de appear_flicker_s (spec V.7).
	_set_glyph_power(appear_power(prev_time, _glyph_time, _glyph_flicker_s))
	# D2: Tento a menos de tento_fade_radius_m en planta lo disuelve; vuelve por encima de tento_fade_exit_m.
	var was_fading: bool = _tento_fading
	_tento_fading = tento_fade_state(_tento_fading, to_mole.length(), _tento_fade_radius_m, _tento_fade_exit_m)
	if _tento_fading and not was_fading and not GameState.is_looking:
		_play_dissolve_sound()
	var near_goal: float = 1.0
	var tento_goal: float = 1.0
	if not GameState.is_looking:  # En «Mirar» se ignoran las dos atenuaciones.
		if has_cam and to_cam.length() < _glyph_near_fade_m:
			near_goal = 1.0 - _glyph_near_transparency
		if _tento_fading:
			tento_goal = _tento_fade_opacity
	# Rampas con move_toward, sin saltos a la ida ni a la vuelta.
	_near_opacity = move_toward(_near_opacity, near_goal, _glyph_near_transparency / _glyph_near_fade_s * delta)
	_tento_opacity = move_toward(_tento_opacity, tento_goal, (1.0 - _tento_fade_opacity) / _tento_fade_s * delta)
	_apply_glyph_fade(glyph_opacity(_near_opacity, _tento_opacity), _tento_dissolve())


## Spec V.7: power = 0 si el tramo [t_from, t_to] (en s desde la aparición) toca un apagón,
## u ∈ [0,25; 0,40) o u ∈ [0,60; 0,75) con u = t / flicker_s. Mirar el tramo y no solo el instante
## garantiza que los apagones de 18 ms se vean aunque el frame dure más.
static func appear_power(t_from: float, t_to: float, flicker_s: float) -> float:
	if flicker_s <= 0.0 or t_from >= flicker_s:
		return 1.0
	var a: float = t_from / flicker_s
	var b: float = t_to / flicker_s
	if (b >= 0.25 and a < 0.40) or (b >= 0.60 and a < 0.75):
		return 0.0
	return 1.0


## D2: histéresis del disuelto por Tento. Dentro de radius entra, por encima de exit_m sale y entre
## los dos conserva el estado anterior (la cojera junto al borde no lo hace parpadear).
static func tento_fade_state(was_fading: bool, distance_m: float, radius_m: float, exit_m: float) -> bool:
	if distance_m < radius_m:
		return true
	if distance_m > exit_m:
		return false
	return was_fading


## D2 + near_fade: manda la opacidad menor, nunca el producto.
static func glyph_opacity(near_opacity: float, tento_opacity: float) -> float:
	return minf(near_opacity, tento_opacity)


## 0..1: cuánto va del disuelto por Tento (0 entero, 1 en tento_fade_opacity). Mueve el ruido del shader.
func _tento_dissolve() -> float:
	if _tento_fade_opacity >= 1.0:
		return 0.0
	return clampf((1.0 - _tento_opacity) / (1.0 - _tento_fade_opacity), 0.0, 1.0)


func _set_glyph_power(value: float) -> void:
	if is_equal_approx(value, _glyph_power):
		return
	_glyph_power = value
	for face: MeshInstance3D in _glyph_faces:
		face.set_instance_shader_parameter(&"power", value)


## Opacidad con GeometryInstance3D.transparency; el ruido del disuelto, con el instance uniform gas_loss
## de dy_emissive_glyph (por losa: los materiales se comparten). El decal del charco no se toca (100 %).
func _apply_glyph_fade(opacity: float, gas_loss: float) -> void:
	var transparency: float = 1.0 - opacity
	if not is_equal_approx(transparency, _glyph_transparency):
		_glyph_transparency = transparency
		for face: MeshInstance3D in _glyph_faces:
			face.transparency = transparency
	if not is_equal_approx(gas_loss, _glyph_gas_loss):
		_glyph_gas_loss = gas_loss
		for face: MeshInstance3D in _glyph_faces:
			face.set_instance_shader_parameter(&"gas_loss", gas_loss)


func _play_dissolve_sound() -> void:
	if dissolve_sound == null or not Audio.has_audio_output():
		return
	if _dissolve_player == null:
		_dissolve_player = AudioStreamPlayer3D.new()
		_dissolve_player.name = "DissolveSound"
		_dissolve_player.stream = dissolve_sound
		_dissolve_player.volume_db = dissolve_sound_db
		_dissolve_player.bus = Audio.BUS_SFX
		_glyph.add_child(_dissolve_player)
	_dissolve_player.play()


## Vuelve al glifo entero y encendido (board_reset y cada aparición).
func _reset_glyph_fades() -> void:
	_tento_fading = false
	_tento_opacity = 1.0
	_near_opacity = 1.0
	_glyph_power = -1.0
	_glyph_gas_loss = -1.0
	_glyph_transparency = -1.0
	_set_glyph_power(1.0)
	_apply_glyph_fade(1.0, 0.0)


## Giro frenado (GDD v2 §6.6): ω = mín + extra·|sen φ|, con φ el ángulo entre la normal de la cara
## (+Z local girado rotation_y) y la dirección horizontal a la cámara. Lento de cara, rápido de canto.
static func glyph_spin_speed(rotation_y: float, to_cam_flat: Vector3, spin_min: float, spin_extra: float) -> float:
	if to_cam_flat.length_squared() < 0.0001:
		return spin_min + spin_extra
	var normal := Vector3(sin(rotation_y), 0.0, cos(rotation_y))
	var sin_phi: float = normal.cross(to_cam_flat.normalized()).y
	return spin_min + spin_extra * absf(sin_phi)


## T-629.5: medidas que cambian la malla o el material del número entre niveles.
func _glyph_geometry_key() -> String:
	return "%s_%.5f_%.5f_%.5f_%.5f_%.5f" % [
		_glyph_voxel, _glyph_height_m, _glyph_voxel_cell_m, _glyph_depth_m, _glyph_voxel_gap, _glyph_voxel_jitter_m]


func _glyph_mesh_for(number: int) -> Mesh:
	var key: String = "%d_%s" % [number, _glyph_geometry_key()]
	if _glyph_meshes.has(key):
		return _glyph_meshes[key]
	if _glyph_voxel:
		var voxel: ArrayMesh = VoxelGlyph.build(number, _glyph_voxel_cell_m, _glyph_depth_m, _glyph_voxel_gap, _glyph_voxel_jitter_m)
		_glyph_meshes[key] = voxel
		return voxel
	if _glyph_font == null:
		_glyph_font = load("res://scenes/ui/hud_font.tres") as Font
	var mesh := TextMesh.new()
	mesh.text = str(number)
	mesh.font = _glyph_font_for(number)
	mesh.font_size = 64
	mesh.pixel_size = _glyph_height_m / 64.0
	mesh.depth = _glyph_depth_m
	mesh.curve_step = 1.0
	mesh.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	mesh.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_glyph_meshes[key] = mesh
	return mesh


## T-049i.5: con wght 650 el «8» de Fredoka tiene contornos que se cruzan y TextMesh falla
## («Convex decomposing failed»: solo quedan los laterales). Esos números bajan de peso.
func _glyph_font_for(number: int) -> Font:
	if not glyph_weight_override.has(number) or not _glyph_font is FontVariation:
		return _glyph_font
	var fv := (_glyph_font as FontVariation).duplicate() as FontVariation
	var axes: Dictionary = fv.variation_opentype.duplicate()
	axes[TextServerManager.get_primary_interface().name_to_tag("wght")] = int(glyph_weight_override[number])
	fv.variation_opentype = axes
	return fv


func _glyph_material_for(number: int, color: Color) -> ShaderMaterial:
	var dim: bool = number in _glyph_dim_numbers
	# Un material por número (cada uno lleva su SDF de trazo), color y medidas del número (lleva cell_m).
	var key: String = "%d_%s%s_%s" % [number, color.to_html(), "_dim" if dim else "", _glyph_geometry_key()]
	if _glyph_materials.has(key):
		return _glyph_materials[key]
	var mat := ShaderMaterial.new()
	mat.shader = GLYPH_SHADER
	mat.set_shader_parameter(&"glyph_color", color)
	# La energía base la fija dy_emissive_glyph (guía §B5.2, 3–5). Los de dim_numbers van a dim_energy
	# (spec V.7): se decide por número, nunca comparando colores (M5).
	if dim:
		mat.set_shader_parameter(&"emission_energy", _glyph_dim_energy)
	# El SDF de trazo está horneado sobre la tinta de Fredoka: con los cubos no casa (T-114), relleno plano.
	if not _glyph_voxel:
		_apply_stroke_sdf(mat, number)
	else:
		# T-114e: cada cubo es un píxel LED (dy_emissive_glyph v7). La rejilla es la del VoxelGlyph.
		mat.set_shader_parameter(&"use_cell_mask", true)
		mat.set_shader_parameter(&"cell_m", _glyph_voxel_cell_m)
		mat.set_shader_parameter(&"core_whiten", _glyph_cell_core_whiten)
	_glyph_materials[key] = mat
	return mat


## T-114e: como mucho UNA celda muerta por dígito (T-114c), determinista por casilla y número. Devuelve su id en
## unidades de cell_m del espacio de objeto (el mismo que calcula el shader) o (-99, -99) si no hay.
func _pick_dead_cell(number: int) -> Vector2:
	var none := Vector2(-99.0, -99.0)
	if not _glyph_voxel or _glyph_dead_cell_ratio <= 0.0:
		return none
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(Vector3i(cell.x, cell.y, number)) + 1145
	if rng.randf() >= _glyph_dead_cell_ratio:
		return none
	var cells: Array[Vector2i] = VoxelGlyph.cells(number)
	if cells.is_empty():
		return none
	var p: Vector2i = cells[rng.randi_range(0, cells.size() - 1)]
	return Vector2(float(p.x) - (VoxelGlyph.COLS - 1) * 0.5, (VoxelGlyph.ROWS - 1) * 0.5 - float(p.y))


## Glifo v4 (Ximena): SDF de trazo horneado por número + su rect. Sin PNG o sin rect, se queda el trazo analítico.
func _apply_stroke_sdf(mat: ShaderMaterial, number: int) -> void:
	if number in glyph_sdf_skip:
		return
	if _glyph_sdf_rects.is_empty():
		var parsed: Variant = JsonFile.load_dictionary(GLYPH_SDF_DIR + "glyph_sdf_rects.json", "Tile")
		_glyph_sdf_rects = parsed if parsed is Dictionary else {"_missing": true}
	var rect: Variant = _glyph_sdf_rects.get(str(number))
	var path: String = GLYPH_SDF_DIR + "glyph_sdf_%d.png" % number
	if not rect is Array or (rect as Array).size() != 4 or not ResourceLoader.exists(path):
		return
	var r: Array = rect
	mat.set_shader_parameter(&"stroke_sdf", load(path))
	mat.set_shader_parameter(&"stroke_sdf_rect", Vector4(float(r[0]), float(r[1]), float(r[2]), float(r[3])))
	mat.set_shader_parameter(&"use_stroke_sdf", true)


## Look-dev: material de capas en todas las mallas de una cara de la losa (no toca la de Boom).
static func _apply_lookdev_material(node: Node, mat: Material) -> void:
	if node is MeshInstance3D:
		(node as MeshInstance3D).material_override = mat
	for c: Node in node.get_children():
		_apply_lookdev_material(c, mat)


## Charco de luz bajo el número: decal con emisión radial teñida con el color del número.
func _make_glyph_pool(open_top: float) -> Decal:
	if _pool_texture == null:
		var grad := Gradient.new()
		grad.set_color(0, Color(1, 1, 1, 1))
		grad.set_color(1, Color(0, 0, 0, 0))
		grad.add_point(0.45, Color(0.35, 0.35, 0.35, 0.35))
		_pool_texture = GradientTexture2D.new()
		_pool_texture.gradient = grad
		_pool_texture.fill = GradientTexture2D.FILL_RADIAL
		_pool_texture.fill_from = Vector2(0.5, 0.5)
		_pool_texture.fill_to = Vector2(0.5, 0.0)
		_pool_texture.width = 128
		_pool_texture.height = 128
	var d := Decal.new()
	d.name = "GlyphPool"
	var side_m: float = pool_radius_m * 2.0 * _piece_scale
	d.size = Vector3(side_m, 0.5, side_m)
	d.position.y = open_top + 0.1
	d.texture_emission = _pool_texture
	d.emission_energy = pool_energy
	d.albedo_mix = 0.0
	d.upper_fade = 0.1
	d.lower_fade = 0.1
	d.cull_mask = 1
	d.visible = false
	return d


# --- T-037.9: piloto de la baliza (spec 2.0 V.8) ------------------------------------------

## PLACEHOLDER_BeaconPilot: esfera emisiva + luz corta en la punta de la varilla (beacon.height_m).
## Late con beacon.pulse_period_s entre pulse_min_ratio y 1; fase por celda si phase_per_cell.
func _setup_beacon_pilot(config: GameConfig) -> void:
	_beacon_period_s = maxf(config.get_float("beacon", "pulse_period_s", _beacon_period_s), 0.05)
	_beacon_min_ratio = config.get_float("beacon", "pulse_min_ratio", _beacon_min_ratio)
	if config.get_bool("beacon", "phase_per_cell", true):
		_beacon_phase = float(absi(hash(cell * 7)) % 1000) / 1000.0
	if _beacon_pilot != null:
		_beacon_light.omni_range = BEACON_LIGHT_RANGE_M * _piece_scale
		return
	var height_m: float = config.get_float("beacon", "height_m", 0.9)
	var sphere := SphereMesh.new()
	sphere.radius = 0.035
	sphere.height = 0.07
	sphere.radial_segments = 12
	sphere.rings = 6
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color.BLACK
	mat.emission_enabled = true
	mat.emission = beacon_pilot_color
	sphere.material = mat
	_beacon_pilot = MeshInstance3D.new()
	_beacon_pilot.name = "PLACEHOLDER_BeaconPilot"
	_beacon_pilot.mesh = sphere
	_beacon_pilot.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_beacon_pilot.position.y = height_m
	_flag.add_child(_beacon_pilot)
	_beacon_light = OmniLight3D.new()
	_beacon_light.name = "PilotLight"
	_beacon_light.light_color = beacon_pilot_color
	# El alcance de una omni no hereda la escala del nodo Flag; esfera y halo sí.
	_beacon_light.omni_range = BEACON_LIGHT_RANGE_M * _piece_scale
	_beacon_light.shadow_enabled = false
	_beacon_pilot.add_child(_beacon_light)
	# Look-dev T-037.11 (guía v2.1, L6): halo rojo en la tapa con un decal emisivo de radio 0,4 m que late
	# con el piloto. Finge el rebote sin depender de la omni (L-076: el halo, con decal, no con bloom).
	if _pool_texture == null:
		_make_glyph_pool(0.0).free()
	_beacon_halo = Decal.new()
	_beacon_halo.name = "PilotHalo"
	_beacon_halo.size = Vector3(0.8, 0.6, 0.8)
	_beacon_halo.texture_emission = _pool_texture
	_beacon_halo.modulate = beacon_pilot_color
	_beacon_halo.albedo_mix = 0.0
	_beacon_halo.upper_fade = 0.2
	_beacon_halo.lower_fade = 0.2
	_beacon_halo.cull_mask = 1
	_flag.add_child(_beacon_halo)
	_setup_beacon_decal()
	_apply_beacon_level(0.0)


## T-079b: baliza pintada sobre la tapa, hija de Flag (aparece, se encoge y salta con ella).
## Proyecta hacia abajo desde la cara de arriba de la losa tapada; cull_mask 1 = solo losas y suelo.
func _setup_beacon_decal() -> void:
	_beacon_decal = Decal.new()
	_beacon_decal.name = "BeaconDecal"
	_beacon_decal.size = Vector3(beacon_decal_size_m, 0.2, beacon_decal_size_m)
	_beacon_decal.texture_albedo = BEACON_DECAL_ALBEDO
	_beacon_decal.texture_normal = BEACON_DECAL_NORMAL
	_beacon_decal.texture_emission = BEACON_NEON_EDGE
	_beacon_decal.albedo_mix = 1.0
	_beacon_decal.upper_fade = 0.3
	_beacon_decal.lower_fade = 0.3
	_beacon_decal.cull_mask = 1
	_flag.add_child(_beacon_decal)


func _set_beacon_pulse(active: bool) -> void:
	StudioTween.kill(_beacon_tween)
	if not active or _beacon_pilot == null:
		return
	_beacon_tween = create_tween().set_loops()
	_beacon_tween.tween_method(_apply_beacon_level, _beacon_phase, _beacon_phase + 1.0, _beacon_period_s)


## t en ciclos: 0,5 + 0,5·cos(2πt) entre pulse_min_ratio y 1.
func _apply_beacon_level(t: float) -> void:
	var k: float = lerpf(_beacon_min_ratio, 1.0, 0.5 + 0.5 * cos(TAU * t))
	# Emisión ≤ ~1,7 con AgX (L-076): a 4× el rojo se lavaba a naranja-blanco.
	((_beacon_pilot.mesh as SphereMesh).material as StandardMaterial3D).emission_energy_multiplier = beacon_pilot_energy * 1.05 * k
	_beacon_light.light_energy = beacon_pilot_energy * k
	if _beacon_halo != null:
		_beacon_halo.emission_energy = beacon_halo_energy * k
	if _beacon_decal != null:
		var n: float = (k - _beacon_min_ratio) / maxf(1.0 - _beacon_min_ratio, 0.001)
		_beacon_decal.emission_energy = beacon_neon_energy * lerpf(beacon_neon_floor, 1.0, n)
