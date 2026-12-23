class_name CameraRig
extends Node3D
## Cámara orbital (spec T-003 §9). No es hija del topo: sigue a target con suavizado exponencial
## (camera.follow_lerp_speed; T-037.4: 3.ª persona cercana, sobre el hombro con shoulder_offset_m).
## yaw horario desde el norte (rotation.y del nodo Yaw = −yaw), pitch 30-70°, zoom 6-14 m,
## sacudida en mine_exploded. El ratón solo gira la cámara con el cursor capturado (lo captura
## y libera Main). En pausa no procesa (está en World). Emite Events.camera_quadrant_changed
## para girar los glifos (§9.4). Hijos: Yaw / Pitch / Camera. Contrato en ARCHITECTURE.md §4.
## T-629.6: un nivel puede pedir una vista fija (camera.mode = nombre de una de camera.fixed_views) y grupos
## de nodos que se ocultan mientras la vista lo exige (techo, pared). Contrato en ARCHITECTURE.md §7.

## camera.mode por defecto: la cámara del jugador (orbital). Otro valor nombra una vista de camera.fixed_views.
const MODE_ORBIT: String = "orbit"

## Lo asigna Main.
var target: Node3D
## Rumbo de la cámara, horario desde el norte (0 = mira al norte).
var yaw_deg: float = 0.0
## Inclinación sobre la horizontal.
var pitch_deg: float = 45.0
## Distancia real al pivote (se acerca a la objetivo con suavizado).
var distance_m: float = 10.0

## DOF lejano (T-034): empieza en la profundidad real del borde lejano del tablero (bordillo incluido,
## medida como (punto − cámara)·adelante) más este margen. Vale para cualquier zoom y ángulo: el tablero
## queda nítido y solo se desenfoca lo que hay más allá del bordillo (guía de luz §6.3).
@export var dof_edge_margin_m: float = 0.5

var _target_distance_m: float = 10.0
var _quadrant: int = 0
var _shake_left_s: float = 0.0
var _shake_offset: Vector3 = Vector3.ZERO
## T-413: kick de impacto de la bandera lanzada (FOV y temblor), en reloj sin escala (ignora time_scale).
var _kick_until_ms: int = 0
var _kick_total_ms: int = 0
var _kick_fov_deg: float = 0.0
var _kick_shake_m: float = 0.0
var _kick_base_fov: float = 0.0
var _kick_active: bool = false
var _kick_offset: Vector3 = Vector3.ZERO
var _pad_zoom_in_held: bool = false
var _pad_zoom_out_held: bool = false

# Tuning (board.json, se lee en _ready).
var _pivot_height_m: float = 1.0
var _initial_yaw_deg: float = 0.0
var _reset_yaw: bool = true
var _pitch_min: float = 30.0
var _pitch_max: float = 70.0
var _distance_min: float = 6.0
var _distance_max: float = 14.0
var _zoom_step_m: float = 1.0
var _zoom_lerp_speed: float = 10.0
var _mouse_sensitivity: float = 0.15
var _invert_y: bool = false
var _pad_yaw_speed: float = 180.0
var _pad_pitch_speed: float = 90.0
var _pad_zoom_speed: float = 6.0
var _pad_deadzone: float = 0.2
var _quadrant_hysteresis: float = 10.0
## Esquinas del tablero (con bordillo) en el suelo, para el DOF. Se rellenan en _load_tuning.
var _board_corners: Array[Vector3] = []
var _shake_amplitude_m: float = 0.15
var _shake_duration_s: float = 0.25
# T-037.4: seguimiento suave, encuadre sobre el hombro y DOF centrado en el topo.
var _follow_lerp_speed: float = 0.0
var _shoulder_offset_m: float = 0.0
var _dof_mode: String = "board"
var _dof_subject_far_margin_m: float = 5.0
## Pivote suavizado (sin la altura ni la sacudida). Se inicializa en el primer frame con target.
var _pivot: Vector3 = Vector3.ZERO
var _pivot_ready: bool = false
## Brazo con muelle (GDD v2 §7.1): capa de las paredes y techo, y margen antes del choque.
var _collision_mask: int = 0
var _collision_margin_m: float = 0.25
## Vista «Mirar» (GDD v2 §7.3): cámara de vigilancia fija; se activa mientras se mantiene la acción look.
var _look_camera: Camera3D
## Temblor de cámara al hombro (spec 2.0 V.5): dos senos en yaw y pitch; interruptor en GameState.
var _handheld_deg: float = 0.3
var _handheld_hz: float = 0.35
var _handheld_time_s: float = 0.0
## Plano de derrota (T-132, revisión T-125 ajuste 1): al volver la imagen tras el negro, corte en seco a un
## plano fijo con pivote en la losa detonada. Valores en board.json → camera.defeat_cam_*.
var _defeat_distance_m: float = 5.0
var _defeat_pitch_deg: float = 38.0
var _defeat_yaw_offset_deg: float = 25.0
var _defeat_pivot_mode: String = "blast"
var _defeat_pivot_height_m: float = 0.8
var _defeat_shoulder_offset_m: float = 0.0
var _tile_size_m: float = 2.0
## Derrota en curso a la espera de que vuelva la imagen, y celda detonada.
var _defeat_pending: bool = false
var _defeat_cell: Vector2i = Vector2i.ZERO
## Plano de derrota activo: pivote fijo, sin seguimiento ni giro del jugador hasta board_reset.
var _defeat_shot: bool = false
## Encuadre del jugador antes del plano de derrota (se repone en seco al reiniciar).
var _saved_pitch_deg: float = 0.0
var _saved_distance_m: float = 0.0
## T-629.6: vista fija del nivel. El rumbo, la inclinación y la distancia salen de la propia vista.
var _fixed: bool = false
var _fixed_eye: Vector3 = Vector3.ZERO
## Grupos que oculta cada vista. En la orbital, ninguno.
var _view_hide_groups: Array[StringName] = []
var _look_hide_groups: Array[StringName] = []
## Grupos ocultos ahora y estado original de cada malla: id de instancia → [cast_shadow, layers].
var _hidden_groups: Array[StringName] = []
var _hidden_nodes: Dictionary[int, Array] = {}

@onready var _yaw: Node3D = $Yaw
@onready var _pitch: Node3D = $Yaw/Pitch
@onready var _camera: Camera3D = $Yaw/Pitch/Camera


func _ready() -> void:
	# Se mueve en _process (T-014 F6): sin interpolación propia; sigue la posición interpolada del topo,
	# que se mueve en el paso de física. Así no tiembla a 120/144 Hz.
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_load_tuning(GameState.config)
	yaw_deg = _initial_yaw_deg
	pitch_deg = GameState.config.get_float("camera", "pitch_default_deg", pitch_deg)
	distance_m = GameState.config.get_float("camera", "distance_default_m", distance_m)
	_target_distance_m = distance_m
	_camera.fov = GameState.config.get_float("camera", "fov_deg", _camera.fov)
	_load_fixed_view(GameState.config.get_section("camera"))
	Events.board_reset.connect(_on_board_reset)
	Events.mine_exploded.connect(_on_mine_exploded)
	Events.game_lost.connect(_on_game_lost)
	Events.defeat_blackout_changed.connect(_on_defeat_blackout_changed)
	_apply_transform()


func _exit_tree() -> void:
	_set_hidden_groups([])


func _process(delta: float) -> void:
	_update_look()
	_update_hidden_groups()
	_apply_gamepad(delta)
	_update_pivot(delta)
	distance_m += (_target_distance_m - distance_m) * (1.0 - exp(-_zoom_lerp_speed * delta))
	_update_quadrant()
	_update_shake(delta)
	_update_kick()
	_apply_transform()
	_apply_handheld(delta)


func _unhandled_input(event: InputEvent) -> void:
	if GameState.is_cine or _defeat_shot or _fixed:
		_pad_zoom_in_held = false  # T-546.4: sin cine no queda zoom de mando pegado.
		_pad_zoom_out_held = false
		return  # T-049i: el ratón no gira la cámara del jugador durante el cine. T-132: ni en el plano de derrota.
	if event is InputEventMouseMotion:
		if Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
			return
		# screen_relative: píxeles de pantalla reales, sin el escalado del stretch (spec §9.2: °/px).
		var motion := event as InputEventMouseMotion
		var y_sign: float = -1.0 if _invert_y else 1.0
		_rotate_by(motion.screen_relative.x * _mouse_sensitivity, motion.screen_relative.y * _mouse_sensitivity * y_sign)
	elif event is InputEventMouseButton:
		# Rueda: un paso por evento (spec §9.2).
		if event.is_action_pressed("zoom_in"):
			_set_target_distance(_target_distance_m - _zoom_step_m)
		elif event.is_action_pressed("zoom_out"):
			_set_target_distance(_target_distance_m + _zoom_step_m)
	elif event is InputEventJoypadButton:
		# LB/RB: continuo mientras se mantienen.
		if event.is_action("zoom_in"):
			_pad_zoom_in_held = event.is_pressed()
		elif event.is_action("zoom_out"):
			_pad_zoom_out_held = event.is_pressed()


## Rumbo horizontal de la cámara para el movimiento relativo del topo (spec §6.1).
func get_yaw_deg() -> float:
	return yaw_deg


func get_quadrant() -> int:
	return _quadrant


func _rotate_by(yaw_delta_deg: float, pitch_delta_deg: float) -> void:
	yaw_deg = fposmod(yaw_deg + yaw_delta_deg, 360.0)
	pitch_deg = clampf(pitch_deg + pitch_delta_deg, _pitch_min, _pitch_max)


## Fija la distancia al momento, sin suavizado y limitada al zoom de los datos (escenarios de captura,
## revisión T-021.E15 B5).
func set_distance_now(value: float) -> void:
	_set_target_distance(value)
	distance_m = _target_distance_m


func _set_target_distance(value: float) -> void:
	_target_distance_m = clampf(value, _distance_min, _distance_max)


func _apply_gamepad(delta: float) -> void:
	if _defeat_shot or GameState.is_cine or _fixed:
		_pad_zoom_in_held = false  # T-546.4
		_pad_zoom_out_held = false
		return
	var stick := Vector2(Input.get_axis("camera_left", "camera_right"), Input.get_axis("camera_up", "camera_down"))
	if stick.length() > _pad_deadzone:
		_rotate_by(stick.x * _pad_yaw_speed * delta, stick.y * _pad_pitch_speed * delta)
	var zoom: float = (1.0 if _pad_zoom_out_held else 0.0) - (1.0 if _pad_zoom_in_held else 0.0)
	if zoom != 0.0:
		_set_target_distance(_target_distance_m + zoom * _pad_zoom_speed * delta)


## Cuadrante de los glifos con histéresis (spec §9.4).
func _update_quadrant() -> void:
	var quadrant: int = BoardGeometry.quadrant_from_heading(yaw_deg, _quadrant, _quadrant_hysteresis)
	if quadrant != _quadrant:
		_quadrant = quadrant
		Events.camera_quadrant_changed.emit(_quadrant)


## Sacudida (spec §9.5): desplazamiento aleatorio del pivote que decae linealmente.
func _update_shake(delta: float) -> void:
	if _shake_left_s <= 0.0:
		_shake_offset = Vector3.ZERO
		return
	_shake_left_s = maxf(_shake_left_s - delta, 0.0)
	var strength: float = _shake_amplitude_m * _shake_left_s / maxf(_shake_duration_s, 0.001)
	_shake_offset = Vector3(randf_range(-1.0, 1.0), randf_range(-1.0, 1.0), randf_range(-1.0, 1.0)) * strength


## T-413: golpe de cámara durante el hitstop de la bandera. fov_kick_deg se resta al FOV (acerca) y
## shake_m es la amplitud máxima del temblor; ambos decaen linealmente. Con 0 no hace nada.
func flag_impact_kick(duration_s: float, fov_kick_deg: float, shake_m: float) -> void:
	if duration_s <= 0.0 or (fov_kick_deg == 0.0 and shake_m == 0.0):
		return
	if not _kick_active:
		_kick_base_fov = _camera.fov
	_kick_active = true
	_kick_total_ms = maxi(int(duration_s * 1000.0), 1)
	_kick_until_ms = Time.get_ticks_msec() + _kick_total_ms
	_kick_fov_deg = absf(fov_kick_deg)
	_kick_shake_m = minf(absf(shake_m), 0.01)  # tope de la spec: 1 cm


func _update_kick() -> void:
	if not _kick_active:
		return
	var left_ms: int = _kick_until_ms - Time.get_ticks_msec()
	if left_ms <= 0:
		_end_kick()
		return
	var k: float = float(left_ms) / float(_kick_total_ms)
	_camera.fov = _kick_base_fov - _kick_fov_deg * k
	_kick_offset = Vector3(randf_range(-1.0, 1.0), randf_range(-1.0, 1.0), randf_range(-1.0, 1.0)) * (_kick_shake_m * k)


## Devuelve FOV y desplazamiento exactamente a su estado inicial.
func _end_kick() -> void:
	if _kick_active:
		_camera.fov = _kick_base_fov
	_kick_active = false
	_kick_offset = Vector3.ZERO


## Posición: pivote − adelante(ψ)·d·cos φ + (0, d·sin φ, 0), mirando al pivote (spec §9.1).
func _apply_transform() -> void:
	if _fixed:
		global_position = _fixed_eye + _shake_offset + _kick_offset
	elif target != null:
		if not _pivot_ready:
			_snap_pivot()
		var height: float = _defeat_pivot_height_m if _defeat_shot else _pivot_height_m
		global_position = _pivot + Vector3.UP * height + _shake_offset + _kick_offset
	_yaw.rotation.y = BoardGeometry.heading_to_rotation_y(yaw_deg)
	_pitch.rotation.x = -deg_to_rad(pitch_deg)
	var shoulder: float = _defeat_shoulder_offset_m if _defeat_shot else _shoulder_offset_m
	if _fixed:
		_camera.position = Vector3.ZERO
	else:
		_camera.position = Vector3(shoulder, 0.0, distance_m)
		_apply_spring_arm()
	var attrs := _camera.attributes as CameraAttributesPractical
	if attrs != null:
		if _dof_mode == "subject" and not _fixed:
			attrs.dof_blur_far_distance = distance_m + _dof_subject_far_margin_m
		else:
			attrs.dof_blur_far_distance = dof_far_start_m(_camera.global_transform, _board_corners, dof_edge_margin_m)


## Brazo con muelle: si entre el pivote y la cámara hay pared o techo (capa collision_mask), la cámara se
## acerca al topo y se queda collision_margin_m antes del choque. Se acerca al momento y se aleja con el zoom.
func _apply_spring_arm() -> void:
	if _collision_mask == 0 or not is_inside_tree():
		return
	var from: Vector3 = global_position
	var to: Vector3 = _camera.global_position
	var length: float = from.distance_to(to)
	if length < 0.01:
		return
	var query := PhysicsRayQueryParameters3D.create(from, to, _collision_mask)
	var hit: Dictionary = get_world_3d().direct_space_state.intersect_ray(query)
	if hit.is_empty():
		return
	var safe: float = maxf(from.distance_to(hit.position) - _collision_margin_m, 0.2)
	_camera.position *= safe / length


## Vista «Mirar»: corte seco a la cámara de vigilancia mientras se mantiene look; al soltar, corte de vuelta.
## Tento no actúa (GameState.is_looking) y el cronómetro sigue. En pausa no procesa (está en World).
func _update_look() -> void:
	if _look_camera == null:
		return
	# Spec 2.0 V.6: vale en READY, PLAYING, WON y LOST; no durante el negro de la derrota.
	var want: bool = Input.is_action_pressed("look_view") and not GameState.is_blackout \
			and not GameState.is_cine and not _defeat_shot  # T-546.4
	if want == GameState.is_looking:
		return
	_set_looking(want)


func _set_looking(active: bool) -> void:
	if active:
		_look_camera.make_current()
	else:
		_camera.make_current()
	GameState.set_looking(active)  # T-037.15 (M1): GameState emite look_view_changed.
	_update_hidden_groups()  # En el mismo frame del corte: sin un fotograma con el techo delante.


## T-629.6: oculta lo que pide la vista que manda. Con otra cámara activa (cine) todo vuelve a verse.
func _update_hidden_groups() -> void:
	if GameState.is_looking:
		_set_hidden_groups(_look_hide_groups)
	elif _camera.current:
		_set_hidden_groups(_view_hide_groups)
	else:
		_set_hidden_groups([])


## Repone lo oculto y oculta las mallas de groups (el nodo del grupo y sus descendientes). Conservan su sombra:
## la luz del cuarto no cambia al quitar el techo. Repetir la llamada con los mismos grupos no hace nada.
func _set_hidden_groups(groups: Array[StringName]) -> void:
	if groups == _hidden_groups:
		return
	for id: int in _hidden_nodes:
		var shown := instance_from_id(id) as GeometryInstance3D
		if shown != null:
			shown.cast_shadow = _hidden_nodes[id][0]
			shown.layers = _hidden_nodes[id][1]
	_hidden_nodes.clear()
	_hidden_groups = groups
	for group: StringName in groups:
		for node: Node in get_tree().get_nodes_in_group(group):
			_hide_geometry(node)
			for child: Node in node.find_children("*", "GeometryInstance3D", true, false):
				_hide_geometry(child)


func _hide_geometry(node: Node) -> void:
	var geometry := node as GeometryInstance3D
	if geometry == null or _hidden_nodes.has(geometry.get_instance_id()):
		return
	_hidden_nodes[geometry.get_instance_id()] = [geometry.cast_shadow, geometry.layers]
	if geometry.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:
		geometry.layers = 0  # No daba sombra: con SHADOWS_ONLY empezaría a darla.
	else:
		geometry.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY


## Spec 2.0 V.5: ±handheld_shake_deg a handheld_shake_freq_hz, dos senos de frecuencias no múltiplos.
func _apply_handheld(delta: float) -> void:
	if not GameState.camera_shake_enabled or _handheld_deg <= 0.0:
		_camera.rotation = Vector3.ZERO
		return
	_handheld_time_s += delta
	var w: float = TAU * _handheld_hz
	var t: float = _handheld_time_s
	var yaw: float = 0.6 * sin(w * t) + 0.4 * sin(w * 1.73 * t + 1.1)
	var pitch: float = 0.6 * sin(w * 0.87 * t + 2.3) + 0.4 * sin(w * 2.11 * t + 0.4)
	_camera.rotation = Vector3(deg_to_rad(_handheld_deg * pitch), deg_to_rad(_handheld_deg * yaw), 0.0)


func _create_look_camera(config: GameConfig) -> void:
	_look_camera = Camera3D.new()
	_look_camera.name = "LookCamera"
	_look_camera.top_level = true
	_look_camera.fov = config.get_float("camera", "look_fov_deg", 60.0)
	add_child(_look_camera)
	var data: Dictionary = config.get_section("camera")
	var eye: Vector3 = _read_point(data.get("look_position_m", {"x": 10.0, "y": 14.0, "z": -27.0}))
	var aim: Vector3 = _read_point(data.get("look_target_m", {"x": 10.0, "y": 0.0, "z": -9.0}))
	_look_camera.global_transform = Transform3D(Basis.IDENTITY, eye).looking_at(aim, Vector3.UP)
	_look_hide_groups = _read_groups(data.get("look_hide_groups", []))


## T-629.6: camera.mode elige una vista de camera.fixed_views ({position_m, target_m, fov_deg, hide_groups}).
## Sin la clave, u "orbit", la cámara del jugador de siempre. Un nombre que no existe avisa y deja la orbital.
func _load_fixed_view(data: Dictionary) -> void:
	var mode: String = str(data.get("mode", MODE_ORBIT))
	if mode == MODE_ORBIT:
		return
	var view: Variant = (data.get("fixed_views", {}) as Dictionary).get(mode)
	if not view is Dictionary or not (view as Dictionary).has_all(["position_m", "target_m", "fov_deg"]):
		push_error("CameraRig: camera.mode = \"%s\" no es una vista completa de camera.fixed_views (%s)"
				% [mode, GameState.config.source_path])
		return
	_fixed = true
	_fixed_eye = _read_point(view["position_m"])
	var to_target: Vector3 = _read_point(view["target_m"]) - _fixed_eye
	_initial_yaw_deg = fposmod(rad_to_deg(atan2(to_target.x, -to_target.z)), 360.0)
	yaw_deg = _initial_yaw_deg
	pitch_deg = rad_to_deg(atan2(-to_target.y, Vector2(to_target.x, to_target.z).length()))
	distance_m = to_target.length()
	_target_distance_m = distance_m
	_camera.fov = float(view["fov_deg"])
	_view_hide_groups = _read_groups(view.get("hide_groups", []))


static func _read_point(raw: Dictionary) -> Vector3:
	return Vector3(float(raw["x"]), float(raw["y"]), float(raw["z"]))


static func _read_groups(raw: Array) -> Array[StringName]:
	var groups: Array[StringName] = []
	for item: Variant in raw:
		groups.append(StringName(str(item)))
	return groups


## Pivote suavizado hacia el topo (T-037.4). follow_lerp_speed 0 = sin retardo (comportamiento T-014).
func _update_pivot(delta: float) -> void:
	if target == null or _defeat_shot:
		return
	if not _pivot_ready:
		_snap_pivot()
		return
	var goal: Vector3 = target.get_global_transform_interpolated().origin
	if _follow_lerp_speed <= 0.0:
		_pivot = goal
	else:
		_pivot = _pivot.lerp(goal, 1.0 - exp(-_follow_lerp_speed * delta))


## Coloca el pivote en el topo sin suavizado (arranque y reinicio).
func _snap_pivot() -> void:
	if target == null:
		return
	_pivot = target.get_global_transform_interpolated().origin
	_pivot_ready = true


## Posición de la cámara para un pivote, rumbo, inclinación y distancia (mismo montaje que Yaw/Pitch/Camera,
## sin hombro ni brazo con muelle).
static func orbit_camera_position(pivot: Vector3, yaw: float, pitch: float, distance: float) -> Vector3:
	var basis := Basis(Vector3.UP, BoardGeometry.heading_to_rotation_y(yaw)) * Basis(Vector3.RIGHT, -deg_to_rad(pitch))
	return pivot + basis * Vector3(0.0, 0.0, distance)


## Rumbo del plano de derrota (T-132): el actual ± offset, hacia el lado donde el sujeto (el topo) no tapa
## la explosión. Gana el lado con más ángulo, en planta, entre cámara→sujeto y cámara→explosión. Empate: +.
static func defeat_shot_yaw_deg(current_yaw: float, offset_deg: float, blast: Vector3, subject: Vector3,
		pitch: float, distance: float) -> float:
	var best_yaw: float = fposmod(current_yaw + offset_deg, 360.0)
	var best_angle: float = -1.0
	for side: float in [1.0, -1.0]:
		var yaw: float = fposmod(current_yaw + side * offset_deg, 360.0)
		var cam: Vector3 = orbit_camera_position(blast, yaw, pitch, distance)
		var to_blast := Vector2(blast.x - cam.x, blast.z - cam.z)
		var to_subject := Vector2(subject.x - cam.x, subject.z - cam.z)
		var angle: float = absf(to_blast.angle_to(to_subject)) if to_subject.length() > 0.001 else PI
		if angle > best_angle + 0.0001:
			best_angle = angle
			best_yaw = yaw
	return best_yaw


## Profundidad de cámara (m) del punto más lejano de `corners`: max((punto − cámara)·adelante).
## La cámara mira a −Z local, así que adelante = −basis.z.
static func far_edge_depth_m(cam_transform: Transform3D, corners: Array[Vector3]) -> float:
	var forward: Vector3 = -cam_transform.basis.z
	var depth: float = 0.0
	for corner: Vector3 in corners:
		depth = maxf(depth, (corner - cam_transform.origin).dot(forward))
	return depth


## Inicio del DOF lejano: borde lejano del tablero + margen.
static func dof_far_start_m(cam_transform: Transform3D, corners: Array[Vector3], margin_m: float) -> float:
	return far_edge_depth_m(cam_transform, corners) + margin_m


## Esquinas del tablero en el suelo (origen SO, +X este, −Z norte), ensanchadas por el bordillo.
static func board_footprint_corners(width: int, height: int, tile_size_m: float, curb_width_m: float) -> Array[Vector3]:
	var x1: float = width * tile_size_m + curb_width_m
	var z1: float = -height * tile_size_m - curb_width_m
	var x0: float = -curb_width_m
	var z0: float = curb_width_m
	return [Vector3(x0, 0.0, z0), Vector3(x1, 0.0, z0), Vector3(x1, 0.0, z1), Vector3(x0, 0.0, z1)]


func _load_tuning(config: GameConfig) -> void:
	_board_corners = board_footprint_corners(
			int(config.get_float("board", "width", 10.0)), int(config.get_float("board", "height", 10.0)),
			config.get_float("board", "tile_size_m", 2.0), config.get_float("board", "curb_width_m", 0.3))
	_pivot_height_m = config.get_float("camera", "pivot_height_m", _pivot_height_m)
	_initial_yaw_deg = config.get_float("camera", "initial_yaw_deg", _initial_yaw_deg)
	_reset_yaw = config.get_bool("camera", "reset_yaw_on_restart", _reset_yaw)
	_pitch_min = config.get_float("camera", "pitch_min_deg", _pitch_min)
	_pitch_max = config.get_float("camera", "pitch_max_deg", _pitch_max)
	_distance_min = config.get_float("camera", "distance_min_m", _distance_min)
	_distance_max = config.get_float("camera", "distance_max_m", _distance_max)
	_zoom_step_m = config.get_float("camera", "zoom_step_m", _zoom_step_m)
	_zoom_lerp_speed = config.get_float("camera", "zoom_lerp_speed", _zoom_lerp_speed)
	_mouse_sensitivity = config.get_float("camera", "mouse_sensitivity_deg_per_px", _mouse_sensitivity)
	_invert_y = config.get_bool("camera", "invert_y", _invert_y)
	_pad_yaw_speed = config.get_float("camera", "gamepad_yaw_speed_dps", _pad_yaw_speed)
	_pad_pitch_speed = config.get_float("camera", "gamepad_pitch_speed_dps", _pad_pitch_speed)
	_pad_zoom_speed = config.get_float("camera", "gamepad_zoom_speed_mps", _pad_zoom_speed)
	_pad_deadzone = config.get_float("input", "gamepad_camera_deadzone", _pad_deadzone)
	_quadrant_hysteresis = config.get_float("camera", "glyph_quadrant_hysteresis_deg", _quadrant_hysteresis)
	_shake_amplitude_m = config.get_float("camera", "shake_on_explosion_amplitude_m", _shake_amplitude_m)
	_shake_duration_s = config.get_float("camera", "shake_on_explosion_duration_s", _shake_duration_s)
	_follow_lerp_speed = config.get_float("camera", "follow_lerp_speed", _follow_lerp_speed)
	_shoulder_offset_m = config.get_float("camera", "shoulder_offset_m", _shoulder_offset_m)
	_dof_mode = str(config.get_section("camera").get("dof_mode", _dof_mode))
	_dof_subject_far_margin_m = config.get_float("camera", "dof_subject_far_margin_m", _dof_subject_far_margin_m)
	_collision_mask = config.get_int("camera", "collision_mask", _collision_mask)
	_collision_margin_m = config.get_float("camera", "collision_margin_m", _collision_margin_m)
	_handheld_deg = config.get_float("camera", "handheld_shake_deg", _handheld_deg)
	_handheld_hz = config.get_float("camera", "handheld_shake_freq_hz", _handheld_hz)
	_tile_size_m = config.get_float("board", "tile_size_m", _tile_size_m)
	_defeat_distance_m = config.get_float("camera", "defeat_cam_distance_m", _defeat_distance_m)
	_defeat_pitch_deg = config.get_float("camera", "defeat_cam_pitch_deg", _defeat_pitch_deg)
	_defeat_yaw_offset_deg = config.get_float("camera", "defeat_cam_yaw_offset_deg", _defeat_yaw_offset_deg)
	_defeat_pivot_mode = str(config.get_section("camera").get("defeat_cam_pivot", _defeat_pivot_mode))
	_defeat_pivot_height_m = config.get_float("camera", "defeat_cam_pivot_height_m", _defeat_pivot_height_m)
	_defeat_shoulder_offset_m = config.get_float("camera", "defeat_cam_shoulder_offset_m", _defeat_shoulder_offset_m)
	if InputMap.has_action("look_view"):
		_create_look_camera(config)
	var attrs := _camera.attributes as CameraAttributesPractical
	if attrs != null:
		attrs.dof_blur_far_transition = config.get_float("camera", "dof_far_transition_m", attrs.dof_blur_far_transition)
		attrs.dof_blur_amount = config.get_float("camera", "dof_blur_amount", attrs.dof_blur_amount)


# --- Manejadores ----------------------------------------------------------------------

## board_reset (spec §3 paso 5): yaw inicial; se conservan inclinación y distancia.
func _on_board_reset() -> void:
	_defeat_pending = false
	if _defeat_shot:
		# T-132: vuelta en seco al encuadre del jugador, sin interpolar.
		_defeat_shot = false
		pitch_deg = _saved_pitch_deg
		_target_distance_m = _saved_distance_m
		distance_m = _saved_distance_m
	if _reset_yaw:
		yaw_deg = _initial_yaw_deg
	_shake_left_s = 0.0
	_shake_offset = Vector3.ZERO
	_end_kick()
	if GameState.is_looking:
		_set_looking(false)  # si look_view sigue pulsada, _update_look vuelve a entrar en el frame siguiente
	_snap_pivot()
	# El topo puede recolocarse después en este mismo board_reset: se repite al final del frame.
	_snap_pivot.call_deferred()
	_update_quadrant()
	_apply_transform()


@warning_ignore("unused_parameter")
func _on_mine_exploded(cell: Vector2i) -> void:
	_shake_left_s = _shake_duration_s


## T-132: se apunta la losa detonada; el corte llega al volver la imagen tras el negro.
func _on_game_lost(cell: Vector2i) -> void:
	if _defeat_shot:
		return  # T-137: el cine de derrota ya cortó al plano de la losa (begin_defeat_shot_now).
	_defeat_pending = true
	_defeat_cell = cell


## T-137 (D-014 a): el plano de la losa entra en el acto, sin esperar al negro de la derrota. Lo llama
## CineEndDirector al abrir el final: los primeros 1,5 s mandan el plano y luego entra la cine D1.
## Idempotente; sin efecto si la ronda no está perdida (R ya la reinició).
func begin_defeat_shot_now(cell: Vector2i) -> void:
	if _defeat_shot or GameState.phase != GameState.Phase.LOST:
		return
	_defeat_pending = false
	_defeat_cell = cell
	_enter_defeat_shot()


func _on_defeat_blackout_changed(active: bool) -> void:
	# R durante el negro: board_reset pasa la fase a READY antes de quitar el negro, así que no hay corte.
	if active or not _defeat_pending or GameState.phase != GameState.Phase.LOST:
		return
	_defeat_pending = false
	_enter_defeat_shot()


## Corte en seco al plano de derrota: pivote en el centro de la losa detonada, distancia y pitch de los datos,
## rumbo actual ± offset hacia el lado donde el topo no tapa la losa. Sin interpolación.
func _enter_defeat_shot() -> void:
	if _defeat_shot or _fixed:
		return  # T-629.6: la vista fija ya encuadra la losa detonada; el plano de 5 m no cabe en un cuarto.
	_saved_pitch_deg = pitch_deg
	_saved_distance_m = _target_distance_m
	var blast := Vector3((_defeat_cell.x + 0.5) * _tile_size_m, 0.0, -(_defeat_cell.y + 0.5) * _tile_size_m)
	var subject: Vector3 = target.global_position if target != null else blast
	var pivot: Vector3 = blast if _defeat_pivot_mode == "blast" else Vector3(subject.x, 0.0, subject.z)
	yaw_deg = defeat_shot_yaw_deg(yaw_deg, _defeat_yaw_offset_deg, pivot + Vector3.UP * _defeat_pivot_height_m,
			subject, _defeat_pitch_deg, _defeat_distance_m)
	pitch_deg = _defeat_pitch_deg
	distance_m = _defeat_distance_m
	_target_distance_m = _defeat_distance_m
	_pivot = pivot
	_pivot_ready = true
	_shake_left_s = 0.0
	_shake_offset = Vector3.ZERO
	_defeat_shot = true
	_update_quadrant()
	_apply_transform()
