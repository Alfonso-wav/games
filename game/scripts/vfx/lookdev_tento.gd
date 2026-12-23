class_name LookdevTento
extends Node
## Look-dev provisional de Tento v2 (T-037.A5, Ximena Rauch). Solo presentación: no toca lógica.
## - Sustituye los materiales de plástico por los de game/materials/tento_v2_dark/ (casco de chapa
##   gastada, chaleco de lona sucia, cuero, hierro, piel con SSS, ojos húmedos).
## - Pelo por capas: crea fur_layers copias de tento_body con piel compartida (mismo esqueleto) y
##   dy_fur_shell con shell_t creciente. Las copias no proyectan sombra (coste y acné).
## - T-037.8a (GDD «Decisiones T-037.8», D1): los dos únicos trucos de personaje.
##   T1 contraluz «hero»: direccional desde el respiradero L4 hacia Tento, color de L4 rebajado por la
##   niebla, energía = 25 % de la clave L1 que llega a Tento (35 % con cámara < 2 m). Solo capa 4 (Tento).
##   T2 luz de ojos: direccional desde L1 o L2 (la más cercana a la cámara), solo capa 3 («eyes»).
##   Los dos sin sombra y con niebla volumétrica 0; se apagan con el fogonazo y el corte a negro.
## - T-037.22 (GDD D1.1): T1 = min(max(ratio · clave, RIM_FLOOR), RIM_CAP). RIM_CAP = ratio · clave con Tento
##   a 2 m en planta de la bombilla (la bombilla cuelga a ~3,2 m sobre la cabeza: la distancia 3D nunca baja
##   de ahí, así que los «2 m» y los «4 m» de D1.1 se leen en planta). La banda ancha (≤ 6 px a 1080p, solo
##   del lado de L4) la pinta dy_fur_shell en su light() con rim_light_dir, que se escribe aquí cada frame.
## - T-064 (fase 2): aletas de silueta (dy_fur_fin) bajo el mismo Skeleton3D que el cuerpo, si fins_scene está puesto y
##   sus poses de bind casan con las del cuerpo (el Tento v2 no casa con las aletas del v31: no se montan y avisa).
##   bind_model() se puede volver a llamar al cambiar de modelo (escena de prueba scenes/tests/fins_v31_test.tscn).
## Medir: LookdevTento.set_tricks_enabled(false), LookdevTento.set_fur_enabled(false) o LookdevTento.set_fur_layers(n) desde game_eval.

const FUR_SHADER: Shader = preload("res://shaders/characters/dy_fur_shell.gdshader")
## T-626.2: material de pelo v2 del Tento v3.1 (dy_fur_shell_v2). Se duplica por superficie (lomo y vientre).
const FUR_MATERIAL_V2 := "res://materials/characters/tento_fur.tres"
## T-626.2: inercia del pelo. Desplazamiento de puntas (m) por m/s del cuerpo, en sentido contrario, con tope.
const FUR_INERTIA_GAIN := 0.0025
const FUR_INERTIA_MAX_M := 0.004
const FUR_INERTIA_SMOOTH := 6.0
## T-626.3: cartas de pelo (Tento_fur_cards del glb): material propio, alpha scissor, doble cara, sin sombra, sin shell.
const FUR_CARDS_NAME := &"Tento_fur_cards"
const FUR_CARDS_MATERIAL := "res://materials/characters/tento_fur_cards.tres"
const MAT_DIR := "res://materials/tento_v2_dark/"
const EYES_LAYER_BIT := 4 # capa de render 3
## Capa de render 4: solo Tento y lo que lleva (no losas, banderas ni minas, que comparten la capa 2).
const TENTO_LAYER_BIT := 8
## T-079c: capa de render 5 = solo el pelo de Tento (cuerpo, capas y aletas). La usa el relleno frío T3: el cuero y el
## hierro tienen más albedo que el pelo y se ponían azules antes de que el lomo se leyera.
const FUR_LAYER_BIT := 16
## Malla → material de toda la malla.
const MESH_MATERIALS := {
	"tento_helmet": "tento_helmet.tres",
	"tento_vest": "tento_vest.tres",
	"tento_quiver": "tento_leather.tres",
	"tento_stick": "tento_iron.tres",
	"tento_claws_L": "tento_claw.tres",
	"tento_claws_R": "tento_claw.tres",
	"tento_fingers_R": "tento_skin.tres",
	"tento_eye_L": "tento_eye.tres",
	"tento_eye_R": "tento_eye.tres",
	"tento_lid_L": "tento_skin.tres",
	"tento_lid_R": "tento_skin.tres",
	"tento_whiskers": "tento_claw.tres",
}

## T-064: mallas de cuerpo reconocidas. v2 = tento_body (lomo, vientre, hocico); v3.1 = Tento_game (todo pelo).
const BODY_NAMES: Array[StringName] = [&"tento_body", &"Tento_game"]
## T-064: tolerancia (m) al comparar las poses de bind de las aletas con las del cuerpo.
const BIND_TOLERANCE_M := 0.002

static var _instances: Array[LookdevTento] = []

@export var model_root: NodePath = ^"../Pivot/Model"
@export var fur_enabled: bool = true
## T-037.7: 64 por defecto (+0,8 ms de GPU a 1080p y 2,4 m); 128 solo para primeros planos (+1,7 ms).
@export_range(0, 128) var fur_layers: int = 64
## Largo del pelo (m). Exagerado respecto al topo real para leerse a 2,6 m de cámara.
@export_range(0.0, 0.08) var fur_length_m: float = 0.022
## T2: energía de la luz de ojos (D1: la mínima que dé brillo; partida 0,2–0,5).
@export_range(0.0, 1.0) var eye_light_energy: float = 0.3
## T1: fracción de la clave L1 en Tento con la cámara de juego (D1: ≤ 0,25) y en planos < 2 m (≤ 0,35).
@export_range(0.0, 0.25) var rim_key_ratio: float = 0.25
@export_range(0.0, 0.35) var rim_key_ratio_close: float = 0.35
## T-037.22 RIM_FLOOR: energía mínima constante de T1 (sin parpadeo). Se recorta a RIM_CAP si lo supera.
## Valor de partida calculado (ver libreta y plan T-037.22): 0,20. A 4 m en planta el 25 % da 0,164 y el tope
## (2 m en planta) es 0,268 con la bombilla de 9 de energía, rango 20 y atenuación 1,6.
## Fase 2 (medido a 1080p, 4 m en planta): con 0,20 el borde quedaba a −71 % del suelo; el suelo sube al
## tope (0,27; RIM_CAP medido 0,273) y el resto lo pone rim_band_strength = 3,4 en dy_fur_shell (+20 %).
@export_range(0.0, 0.5) var rim_floor: float = 0.27
## T-037.22: distancia en planta (m) de Tento a la bombilla que define RIM_CAP.
@export_range(0.5, 6.0) var rim_cap_plan_distance_m: float = 2.0
## T1: color. T-049p3 (orden de Johannes, T-079): el magenta de L4 era lo que más alejaba a Tento de la
## identidad; ahora es el ámbar de la bombilla (~2.600 K) apenas rebajado por la niebla. Antes: (0.86, 0.34, 0.56).
@export var rim_color: Color = Color(0.95, 0.64, 0.36)
## T-049p3 (T-079): RIM_CAP a la mitad. Escala el tope calculado (y con él el suelo, que se recorta al tope).
@export_range(0.0, 1.0) var rim_cap_scale: float = 0.5
## T-049p3: T1 es un contraluz. Si L4 queda del lado de la cámara (dot(hacia L4, hacia cámara) en la cabeza
## sube de rim_front_fade.x a .y), T1 se apaga en fundido: de frente no es borde, es un baño magenta.
## Con la cámara de juego (detrás y al sur) el dot ronda −0,3 y no cambia nada.
@export var rim_front_fade: Vector2 = Vector2(0.2, 0.6)
## T-049p3: planos de cine (cámaras CineCamera y EndCamera). Cada plano trae su luz; T1 se multiplica por esto.
@export_range(0.0, 1.0) var rim_in_cine: float = 0.0
## Rutas de las fuentes reales (relativas a la escena en curso).
@export var key_light_path: NodePath = ^"/root/Main/World/Lighting/BulbAnchor/Bulb/BulbLight"
@export var vent_light_path: NodePath = ^"/root/Main/World/Lighting/Vent/VentLight"
## T-064: glb de aletas skineado con el esqueleto del cuerpo (vacío = sin aletas). Para el v3.1:
## res://assets/models/characters/fins_test/tento_fins_head_skin.glb (hasta que salga el de cuerpo entero).
@export var fins_scene: PackedScene = null
## T-064: material de las aletas (dy_fur_fin, alpha hash, fin_normal_zup = false).
@export var fins_material: Material = preload("res://materials/tento_v2_dark/tento_fur_fins.tres")

## T-079c: mapas del groom de Bruno (fur_bake) para el v3.1 (Tento_game). Densidad rala en piernas, mechones y largo.
const V31_FUR_MAPS := {
	&"fur_flow": "res://assets/textures/tento_v31/tento_v31_flow.png",
	&"fur_density": "res://assets/textures/tento_v31/tento_v31c_leg_density.png",
	&"fur_tip": "res://assets/textures/tento_v31/tento_v31d_tip.png",
	# T-079g: piel v3.1d en la capa 0 y en las zonas ralas (hocico, palmas, pierna). Tento_game es una sola superficie.
	&"skin_albedo": "res://assets/textures/tento_v31/tento_v31d_albedo.png",
	&"skin_orm": "res://assets/textures/tento_v31/tento_v31d_orm.png",
	&"skin_normal": "res://assets/textures/tento_v31/tento_v31d_normal.png",
}
## T-079c T3: relleno frío, muy débil de rebote (sala + CRT, ~4.500 K frente a los 2.600 K de la bombilla) solo en Tento.
## Lee el volumen sin rim. Fracción de la clave en Tento, con tope; 0 si no llega clave (L-085) y en cine.
@export var fill_color: Color = Color(0.80, 0.87, 1.0)
## Medido T-079c (cámara de juego, solo capa de pelo): 0,35 no se ve; 0,6–0,7 separa el lomo del suelo; 1,2 ya es
## un baño azul que aplana. Tope 0,6.
@export_range(0.0, 8.0) var fill_key_ratio: float = 4.0
@export_range(0.0, 1.5) var fill_max: float = 0.6
@export_range(0.0, 1.0) var fill_in_cine: float = 0.0

## T-037.A14ss (decisión de Carla, A14rr): rebote cálido del tablero iluminado, solo durante el gesto de bandera.
## PlantBounce = OmniLight3D hija del rig, fuera de room_lights, sin sombra. Sube en bounce_rise_s con collar/plant (flag_v5)
## o grab (unflag) y baja en bounce_fall_s tras release/stow. Si no llega la marca de bajada, cae sola a los bounce_timeout_s.
const BOUNCE_UP_MARKERS: Array[StringName] = [&"collar", &"plant", &"grab"]
const BOUNCE_DOWN_MARKERS: Array[StringName] = [&"release", &"stow"]
@export var bounce_color: Color = Color(1.0, 0.62, 0.35)
@export_range(0.0, 3.0) var bounce_energy: float = 0.9
@export_range(0.5, 6.0) var bounce_range_m: float = 2.6
@export_range(0.0, 0.1) var bounce_rise_s: float = 0.25
@export_range(0.05, 3.0) var bounce_fall_s: float = 0.6
@export_range(0.5, 8.0) var bounce_timeout_s: float = 3.5
## T1 pasa de 0,13 a 0,22 (x1,7) con la misma curva del gesto; en idle k = 0 y T1 no cambia.
@export_range(1.0, 3.0) var rim_gesture_boost: float = 1.7
var _bounce: OmniLight3D = null
var _bounce_target: float = 0.0
var _bounce_k: float = 0.0
var _bounce_hold_s: float = 0.0
## release llega a f5 (0,17 s), antes de que la rampa de 0,25 s llegue arriba: la bajada espera a que el relleno alcance su tope.
var _bounce_down_pending: bool = false

var _rim: DirectionalLight3D = null
var _fill: DirectionalLight3D = null
var _eye: DirectionalLight3D = null
var _tricks_on: bool = true
var _gobo: SpotLight3D = null
## T-079g (aviso 1 de Junior, T-078e): la búsqueda de GoboLight recorre el árbol; si no existe, se reintenta cada
## GOBO_RETRY_S en vez de cada frame.
const GOBO_RETRY_S := 1.0
var _gobo_next_search_ms: int = 0
## T-037.24: nodos de _process cacheados al primer uso (antes 3 get_node_or_null por frame).
var _root_node: Node3D = null
var _key_node: OmniLight3D = null
var _vent_node: Light3D = null
## RIM_CAP con el ratio de la cámara de juego (25 %). Se calcula una vez con la bombilla real; < 0 = sin calcular.
var _rim_cap: float = -1.0
## T-079s (revisión T-078g): último rim_light_dir escrito; solo se reescribe en los materiales si cambia.
var _last_rim_dir: Vector3 = Vector3(INF, INF, INF)

var _shells: Array[MeshInstance3D] = []
var _body: MeshInstance3D = null
var _mat_back: ShaderMaterial = null
var _mat_belly: ShaderMaterial = null
## Material de cada superficie del cuerpo (las capas copian los de pelo y ocultan el resto).
var _surf_mats: Array[Material] = []
var _fins: MeshInstance3D = null


func _ready() -> void:
	_instances.append(self)
	bind_model()
	_setup_tricks.call_deferred()
	# T-079s (revisión T-078g): métodos con nombre en vez de lambdas, para poder desconectarlos.
	Events.mine_exploded.connect(_on_mine_exploded)
	Events.defeat_blackout_changed.connect(_on_defeat_blackout_changed)
	Events.board_reset.connect(_on_board_reset)
	Events.mole_marker.connect(_on_bounce_marker)


func _on_mine_exploded(_c: Vector2i) -> void:
	_set_tricks(false)


func _on_defeat_blackout_changed(active: bool) -> void:
	_set_tricks(not active)


func _on_board_reset() -> void:
	_set_tricks(true)
	_bounce_target = 0.0
	_bounce_k = 0.0
	_bounce_down_pending = false


func _on_bounce_marker(marker: StringName) -> void:
	if BOUNCE_UP_MARKERS.has(marker):
		_bounce_target = 1.0
		_bounce_hold_s = 0.0
		_bounce_down_pending = false
	elif BOUNCE_DOWN_MARKERS.has(marker):
		_bounce_down_pending = true


## Curva lineal: sube a k=1 en bounce_rise_s, baja en bounce_fall_s. Devuelve k (0..1).
func _update_bounce(delta: float) -> float:
	if _bounce_target > 0.0:
		_bounce_hold_s += delta
		if _bounce_hold_s > bounce_timeout_s:
			_bounce_target = 0.0
	if _bounce_down_pending and _bounce_k >= 0.999:
		_bounce_target = 0.0
		_bounce_down_pending = false
	var rate: float = (1.0 / maxf(bounce_rise_s, 0.001)) if _bounce_target > _bounce_k else (1.0 / maxf(bounce_fall_s, 0.001))
	_bounce_k = move_toward(_bounce_k, _bounce_target, rate * delta)
	if _bounce == null:
		return _bounce_k
	var root := get_node_or_null(model_root) as Node3D
	var key := get_node_or_null(key_light_path) as Node3D
	if root != null:
		var to_key: Vector3 = Vector3.FORWARD
		if key != null:
			to_key = (key.global_position - root.global_position) * Vector3(1, 0, 1)
		_bounce.global_position = root.global_position + to_key.normalized() * 0.9 + Vector3.UP * 0.25
	_bounce.light_energy = bounce_energy * _bounce_k * (1.0 if _tricks_on else 0.0)
	_bounce.visible = _bounce.light_energy > 0.001
	return _bounce_k


## Materiales, capas de pelo y aletas sobre el modelo de model_root. Se puede repetir tras cambiar model_root.
func bind_model() -> void:
	var root: Node = get_node_or_null(model_root)
	if root == null:
		push_warning("LookdevTento: no encuentro %s" % model_root)
		return
	var body: MeshInstance3D = null
	for m: Node in root.find_children("*", "MeshInstance3D", true, false):
		var mi := m as MeshInstance3D
		if MESH_MATERIALS.has(mi.name):
			mi.material_override = load(MAT_DIR + MESH_MATERIALS[mi.name])
		if BODY_NAMES.has(mi.name):
			body = mi
		if mi.name == FUR_CARDS_NAME:
			mi.material_override = load(FUR_CARDS_MATERIAL)
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if body != null:
		_setup_body(body)
	if _rim != null:
		_tag_layers(root)


func _exit_tree() -> void:
	_instances.erase(self)


## T-037.7: rehace las capas con otro número (medición 32/64/128 desde game_eval).
static func set_fur_layers(n: int) -> void:
	for inst: LookdevTento in _instances:
		inst.fur_layers = n
		inst._build_shells()


static func set_fur_enabled(on: bool) -> void:
	for inst: LookdevTento in _instances:
		for s: MeshInstance3D in inst._shells:
			s.visible = on


func _fur_material(belly: bool, baked: bool = false) -> ShaderMaterial:
	var mat: ShaderMaterial
	if baked:
		# T-626.2: pelo v2 (oscuro, brillo rasante Kajiya-Kay, viento e inercia), material en disco.
		var src := load(FUR_MATERIAL_V2) as ShaderMaterial
		if src != null:
			mat = src.duplicate() as ShaderMaterial
		else:
			mat = ShaderMaterial.new()
			mat.shader = FUR_SHADER
			mat.set_shader_parameter(&"use_baked_maps", true)
			mat.set_shader_parameter(&"use_skin_maps", true)
			for k: StringName in V31_FUR_MAPS:
				mat.set_shader_parameter(k, load(V31_FUR_MAPS[k]))
	else:
		mat = ShaderMaterial.new()
		mat.shader = FUR_SHADER
	mat.set_shader_parameter(&"fur_length", fur_length_m)
	if belly:
		mat.set_shader_parameter(&"fur_color", Color("#221D1B")) # T-626.3: antes #4A403C aclaraba el albedo (15/255)
		mat.set_shader_parameter(&"tip_color", Color("#7A6E68"))
	return mat


func _setup_body(body: MeshInstance3D) -> void:
	# Capa 0 = piel bajo el pelo (opaca); superficie 2 = hocico desnudo con SSS.
	# Un material por superficie compartido por todas las capas; shell_t va por instancia.
	_body = body
	var v31: bool = body.name == &"Tento_game"
	_mat_back = _fur_material(false, v31)
	_mat_belly = _fur_material(true, v31)
	# Materiales nuevos: hay que volver a escribirles rim_light_dir.
	_last_rim_dir = Vector3(INF, INF, INF)
	_surf_mats.clear()
	if body.name == &"tento_body":
		_surf_mats.assign([_mat_back, _mat_belly, load(MAT_DIR + "tento_skin.tres")])
	else:
		for i: int in body.mesh.get_surface_count():
			_surf_mats.append(_mat_back)
	for i: int in _surf_mats.size():
		body.set_surface_override_material(i, _surf_mats[i])
	_build_shells()
	_attach_fins()


## T-064: monta las aletas bajo el Skeleton3D del cuerpo. Solo si las poses de bind casan (mismo rig y misma malla).
func _attach_fins() -> void:
	if _fins != null and is_instance_valid(_fins):
		_fins.queue_free()
	_fins = null
	if fins_scene == null or _body == null or _body.skin == null:
		return
	var scn: Node = fins_scene.instantiate()
	var src: MeshInstance3D = null
	for m: Node in scn.find_children("*", "MeshInstance3D", true, false):
		src = m as MeshInstance3D
		break
	if src == null or src.skin == null or not skins_match(src.skin, _body.skin):
		push_warning("LookdevTento: las aletas no casan con el esqueleto de %s; no se montan." % _body.name)
		scn.free()
		return
	src.get_parent().remove_child(src)
	scn.free()
	src.name = "FurFins"
	src.layers = _body.layers
	src.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	src.material_override = fins_material
	_body.get_parent().add_child(src)
	src.skeleton = src.get_path_to(_body.get_parent())
	_fins = src


## T-064: las aletas casan si cada hueso de su piel existe en la del cuerpo con la misma pose de bind.
static func skins_match(fins: Skin, body: Skin) -> bool:
	var poses := {}
	for i: int in body.get_bind_count():
		poses[body.get_bind_name(i)] = body.get_bind_pose(i)
	for i: int in fins.get_bind_count():
		var n: StringName = fins.get_bind_name(i)
		if n == &"" or not poses.has(n):
			return false
		var a: Transform3D = poses[n]
		var b: Transform3D = fins.get_bind_pose(i)
		if a.origin.distance_to(b.origin) > BIND_TOLERANCE_M or not a.basis.is_equal_approx(b.basis):
			return false
	return true


func _build_shells() -> void:
	for s: MeshInstance3D in _shells:
		s.queue_free()
	_shells.clear()
	if _body == null or not fur_enabled or fur_layers <= 0:
		return
	var hidden := StandardMaterial3D.new()
	hidden.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	hidden.albedo_color = Color(0, 0, 0, 0)
	for i: int in fur_layers:
		var t: float = float(i + 1) / float(fur_layers)
		var s := MeshInstance3D.new()
		s.name = "FurShell%03d" % (i + 1)
		s.mesh = _body.mesh
		s.skin = _body.skin
		s.layers = _body.layers
		s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for k: int in _surf_mats.size():
			var fur: bool = _surf_mats[k] == _mat_back or _surf_mats[k] == _mat_belly
			s.set_surface_override_material(k, _surf_mats[k] if fur else hidden)
		_body.get_parent().add_child(s)
		s.set_instance_shader_parameter(&"shell_t", t)
		s.skeleton = s.get_path_to(_body.get_parent())
		_shells.append(s)


## Diferido: HeroLayer (padre) pone layers = 3 en su _ready, que corre después del nuestro.
func _setup_tricks() -> void:
	var root: Node = get_node_or_null(model_root)
	if root == null:
		return
	_tag_layers(root)
	if _rim != null:
		return
	_rim = _make_trick("T1_HeroRim", TENTO_LAYER_BIT, rim_color)
	_fill = _make_trick("T3_ColdFill", FUR_LAYER_BIT, fill_color)
	_fill.light_specular = 0.15
	_eye = _make_trick("T2_EyeLight", EYES_LAYER_BIT, Color(1, 1, 1))
	_eye.light_energy = eye_light_energy
	_set_tricks(_tricks_on)
	var rig: Node = root
	_bounce = OmniLight3D.new()
	_bounce.name = "PlantBounce"
	_bounce.light_color = bounce_color
	_bounce.light_energy = 0.0
	_bounce.omni_range = bounce_range_m
	_bounce.omni_attenuation = 1.6
	_bounce.shadow_enabled = false
	_bounce.distance_fade_enabled = true
	_bounce.distance_fade_begin = 4.0
	_bounce.light_volumetric_fog_energy = 0.0
	_bounce.visible = false
	rig.add_child(_bounce)


func _tag_layers(root: Node) -> void:
	for m: Node in root.find_children("*", "VisualInstance3D", true, false):
		var vi := m as VisualInstance3D
		vi.layers |= TENTO_LAYER_BIT
		if vi == _body or vi.name.begins_with("FurShell") or vi.name == &"FurFins" or vi.name == FUR_CARDS_NAME:
			vi.layers |= FUR_LAYER_BIT
		if vi.name.begins_with("tento_eye"):
			vi.layers |= EYES_LAYER_BIT


func _make_trick(n: String, mask: int, col: Color) -> DirectionalLight3D:
	var l := DirectionalLight3D.new()
	l.name = n
	l.light_cull_mask = mask
	l.light_color = col
	l.shadow_enabled = false
	l.light_volumetric_fog_energy = 0.0
	l.light_specular = 0.6
	l.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY
	add_child(l)
	return l


static func set_tricks_enabled(on: bool) -> void:
	for inst: LookdevTento in _instances:
		inst._set_tricks(on)


func _set_tricks(on: bool) -> void:
	_tricks_on = on
	if _rim != null:
		_rim.visible = on
		_eye.visible = on
		_fill.visible = on


var _fur_prev_pos := Vector3(INF, INF, INF)
var _fur_vel := Vector3.ZERO
var _fur_last_inertia := Vector3(INF, INF, INF)


## T-626.2: el pelo se queda atrás al moverse Tento (puntas al revés de la velocidad suavizada).
func _update_fur_inertia(delta: float) -> void:
	if _mat_back == null or delta <= 0.0:
		return
	if _root_node == null or not is_instance_valid(_root_node):
		_root_node = get_node_or_null(model_root) as Node3D
	if _root_node == null:
		return
	var p: Vector3 = _root_node.global_position
	if _fur_prev_pos.x == INF:
		_fur_prev_pos = p
	var v: Vector3 = (p - _fur_prev_pos) / delta
	_fur_prev_pos = p
	_fur_vel = _fur_vel.lerp(v, clampf(delta * FUR_INERTIA_SMOOTH, 0.0, 1.0))
	var off: Vector3 = (-_fur_vel * FUR_INERTIA_GAIN).limit_length(FUR_INERTIA_MAX_M)
	if off.distance_to(_fur_last_inertia) < 0.0001:
		return
	_fur_last_inertia = off
	_mat_back.set_shader_parameter(&"inertia_offset", off)
	if _mat_belly != null:
		_mat_belly.set_shader_parameter(&"inertia_offset", off)


func _process(delta: float) -> void:
	var bk: float = _update_bounce(delta)
	_update_fur_inertia(delta)
	if _rim == null or not _tricks_on:
		return
	if _root_node == null or not is_instance_valid(_root_node):
		_root_node = get_node_or_null(model_root) as Node3D
	var root := _root_node
	var cam: Camera3D = get_viewport().get_camera_3d()
	if root == null or cam == null:
		return
	var head: Vector3 = root.global_position + Vector3.UP * 1.0
	if _key_node == null or not is_instance_valid(_key_node):
		_key_node = get_node_or_null(key_light_path) as OmniLight3D
	if _vent_node == null or not is_instance_valid(_vent_node):
		_vent_node = get_node_or_null(vent_light_path) as Light3D
	var key := _key_node
	var vent := _vent_node
	# T1: desde L4 hacia Tento, con un 25 % (35 % de cerca) de la clave que L1 deja en Tento.
	if vent != null:
		_aim(_rim, vent.global_position, head)
	var key_e := 0.0
	if key != null and key.visible:
		key_e = key.light_energy * _omni_falloff(key.global_position.distance_to(head), key.omni_range, key.omni_attenuation)
	# La clave en Tento es la mayor de L1 y L2 (el foco solo si Tento cae dentro de su cono).
	if (_gobo == null or not is_instance_valid(_gobo)) and Time.get_ticks_msec() >= _gobo_next_search_ms:
		_gobo = get_tree().root.find_child("GoboLight", true, false) as SpotLight3D
		_gobo_next_search_ms = Time.get_ticks_msec() + int(GOBO_RETRY_S * 1000.0)
	var gobo: SpotLight3D = _gobo if is_instance_valid(_gobo) else null
	if gobo != null and gobo.is_visible_in_tree():
		var to_t := head - gobo.global_position
		var ang := rad_to_deg(acos(clampf(to_t.normalized().dot(-gobo.global_basis.z), -1.0, 1.0)))
		if ang <= gobo.spot_angle:
			key_e = maxf(key_e, gobo.light_energy * _omni_falloff(to_t.length(), gobo.spot_range, gobo.spot_attenuation))
	var close := cam.global_position.distance_to(head) < 2.0
	var rim_k: float = rim_view_factor(cam, head, vent.global_position if vent != null else head)
	_rim.light_energy = rim_energy(key_e, close) * rim_k * lerpf(1.0, rim_gesture_boost, bk)
	_rim.visible = rim_k > 0.001
	# T3: rebote frío desde el lado contrario a la bombilla, a la altura de las CRT (algo por encima de la cabeza).
	var cine: bool = cam.name == &"CineCamera" or cam.name == &"EndCamera"
	var key_hz: Vector3 = ((key.global_position if key != null else cam.global_position) - head) * Vector3(1, 0, 1)
	var cam_hz: Vector3 = (cam.global_position - head) * Vector3(1, 0, 1)
	var fill_from: Vector3 = head - key_hz.normalized() + cam_hz.normalized() * 0.6 + Vector3.UP * 0.2
	_aim(_fill, fill_from, head)
	_fill.light_energy = minf(key_e * fill_key_ratio, fill_max) * (fill_in_cine if cine else 1.0)
	_fill.visible = _fill.light_energy > 0.001
	# Banda ancha del pelo: dirección hacia T1 (las dos superficies de pelo comparten estos dos materiales).
	var to_rim: Vector3 = _rim.global_basis.z
	if _mat_back != null and not to_rim.is_equal_approx(_last_rim_dir):
		_last_rim_dir = to_rim
		_mat_back.set_shader_parameter(&"rim_light_dir", to_rim)
		_mat_belly.set_shader_parameter(&"rim_light_dir", to_rim)
	# T2: desde L1 o L2, la que esté más cerca de la dirección de la cámara.
	var src: Vector3 = key.global_position if key != null else cam.global_position
	if gobo != null and gobo.is_visible_in_tree() and key != null:
		var to_cam := (cam.global_position - head).normalized()
		if to_cam.dot((gobo.global_position - head).normalized()) > to_cam.dot((key.global_position - head).normalized()):
			src = gobo.global_position
	_aim(_eye, src, head)
	# L-085 (T-079c): sin bombilla ni foco en Tento, tampoco brillo de ojos.
	_eye.visible = key_e > 0.0


## T-049p3: 0..1 que apaga T1 cuando deja de ser contraluz (L4 del lado de la cámara) y en los planos de cine.
func rim_view_factor(cam: Camera3D, head: Vector3, vent_pos: Vector3) -> float:
	var k: float = 1.0
	if cam.name == &"CineCamera" or cam.name == &"EndCamera":
		k = rim_in_cine
	var to_vent: Vector3 = (vent_pos - head).normalized()
	var to_cam: Vector3 = (cam.global_position - head).normalized()
	return k * (1.0 - smoothstep(rim_front_fade.x, rim_front_fade.y, to_vent.dot(to_cam)))


## T-037.22 (D1.1): min(max(ratio · clave, RIM_FLOOR), RIM_CAP). De cerca (< 2 m de cámara) el ratio es el
## 35 % de D1 y el tope sube en la misma proporción (35 % de la clave a 2 m en planta).
func rim_energy(key_e: float, close: bool) -> float:
	if _rim_cap < 0.0:
		_rim_cap = _compute_rim_cap()
	var ratio: float = rim_key_ratio_close if close else rim_key_ratio
	# L-085 (prueba de apagado): sin clave en Tento no hay contraluz; el suelo no enciende nada a oscuras.
	if key_e <= 0.0:
		return 0.0
	var cap: float = _rim_cap * rim_cap_scale * ratio / maxf(rim_key_ratio, 0.001)
	var flo: float = minf(rim_floor, cap)
	return minf(maxf(key_e * ratio, flo), cap)


## RIM_CAP: 25 % de la clave L1 en la cabeza de Tento con Tento a rim_cap_plan_distance_m en planta de la
## bombilla. Con la energía de partida de la bombilla (si luego parpadea, el tope no se mueve).
func _compute_rim_cap() -> float:
	var key := get_node_or_null(key_light_path) as OmniLight3D
	var root := get_node_or_null(model_root) as Node3D
	if key == null or root == null:
		return rim_floor
	var dy: float = key.global_position.y - (root.global_position.y + 1.0)
	var d: float = sqrt(rim_cap_plan_distance_m * rim_cap_plan_distance_m + dy * dy)
	return rim_key_ratio * key.light_energy * _omni_falloff(d, key.omni_range, key.omni_attenuation)


## Atenuación de OmniLight3D en Godot 4 (ventana de rango × distancia^−decay), para medir la clave.
static func _omni_falloff(d: float, rng: float, decay: float) -> float:
	var nd := pow(d / maxf(rng, 0.001), 4.0)
	nd = maxf(1.0 - nd, 0.0)
	return nd * nd * pow(maxf(d, 0.0001), -decay)


static func _aim(l: DirectionalLight3D, from: Vector3, to: Vector3) -> void:
	var dir := (to - from).normalized()
	var up := Vector3.UP if absf(dir.y) < 0.95 else Vector3.FORWARD
	l.global_basis = Basis.looking_at(dir, up)
