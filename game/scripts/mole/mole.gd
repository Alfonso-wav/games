class_name Mole
extends CharacterBody3D
## El topo protagonista (spec T-003 §6-§8). Movimiento relativo a la cámara, orientación
## en 8 sectores con histéresis, losa objetivo, validación al pulsar y bloqueos de acción.
## Emite en Events: target_changed, footstep, probe_started, flag_started, action_blocked.
## No cambia el tablero: en el IMPACTO emite probe_impacted / flag_impacted, que Main
## conecta con Board. Solo lee el tablero con board.get_tile_state().
## Las acciones se leen en _unhandled_input para que el clic que solo recaptura el ratón
## (Main lo marca como manejado, spec §9.3) no sondee. Contrato en ARCHITECTURE.md §4.

## Impacto de la vara (probe_impact_delay_s tras pulsar). cell se capturó al pulsar.
signal probe_impacted(cell: Vector2i)
## Bandera clavada o arrancada (flag_impact_delay_s tras pulsar).
signal flag_impacted(cell: Vector2i)
## T-037.A14qq: gesto v5 con clip real; el mastil del mundo cambia en la marca plant/grab, no en el impacto.
signal mast_gated(cell: Vector2i, placing: bool)

# Nombres de clip y marcas: MoleAnimator.ANIM_* / MARKER_* (única copia, T-014 F1).

## Único nodo de animación del topo (T-021): recibe las animaciones de la spec §14 por nombre.
## Vacío = sin animación (el topo se mueve y juega igual). Si el animador no emite marcas de paso
## (emits_step_markers), Mole da los pasos por distancia (spec §6.5).
@export var animator: MoleAnimator
## T-164: true = personaje jugable Orox (Visual/Orox + OroxAnimator); false = el topo Tento (Model + Animator + Lookdev).
@export var use_orox: bool = false:
	set(value):
		use_orox = value
		GameState.orox_active = value  # T-375: Board, Hud y CineEndDirector leen este espejo.
## T-045i: emite footstep(&"cane") con cada step_bad (la vara apoya con la pierna mala).
@export var cane_on_bad_step: bool = true
## Velocidad con la que se anima «walk» en el sitio durante el cine (T-049i.5).
@export var cine_walk_speed_mps: float = 0.6  # PLACEHOLDER de ajuste: lo afina quien monte el cine.
## T-505 (spec T-003 § Capa procedural): inclinacion del visual por aceleracion o frenado. Eje X local
## (malla a -Z, medido en T-499): acelerar hacia delante = X- (torso delante), frenar = X+. Grados de modulo.
@export var accel_lean_max_deg: float = 8.0
## Grados por m/s2 de aceleracion filtrada (20 m/s2 de arranque x 0,35 = 7 grados).
@export var accel_lean_gain_deg_per_mps2: float = 0.35
## T-522 (R1+R2 T-506): muelle amortiguado (Spring1D) de la capa. omega rad/s: mas alto = mas rapido.
@export var accel_lean_spring_omega: float = 20.0
## zeta: 1 = critico (sin rebote); <1 rebota; >1 mas lento.
@export var accel_lean_spring_zeta: float = 1.0
## Tope del total (lanzamiento + aceleracion) en rotation.x, en grados de modulo.
@export var lean_total_max_deg: float = 14.0
## T-513 (R1 T-506): zona muerta (grados) de la capa de aceleracion, sin temblor a velocidad casi constante.
@export var accel_lean_deadzone_deg: float = 0.3
## T-513: tope de |aceleracion| bruta = ordenada maxima (acel/decel) x este factor. Un choque contra un
## muro (v -> 0 de golpe) no da mas que un frenazo normal.
@export var accel_lean_cap_factor: float = 1.0

## Las asigna Main.
var board: Board
var camera_rig: CameraRig

## Rumbo lógico, horario desde el norte (spec §6.2).
var facing_deg: float = 0.0
var facing_sector: int = 0

var _geometry: BoardGeometry
var _visual_deg: float = 0.0
var _lock_left_s: float = 0.0
var _oneshot_left_s: float = 0.0
var _tap_left_s: float = 0.0
var _had_move_input: bool = false
var _target_cell: Vector2i = BoardModel.NO_CELL
var _has_target: bool = false
var _pending_probe: bool = false
var _pending_flag: bool = false
## Metros que faltan para el siguiente paso de respaldo (0 = el primer paso suena al arrancar).
var _footstep_left_m: float = 0.0
## Respaldo por distancia: alterna step_bad y step_good (spec 2.0 V.3, footstep_fallback_distance_m).
var _fallback_bad_next: bool = false
var _current_anim: StringName = &""

# Tuning (board.json, se lee en _ready).
var _max_speed: float = 3.0
var _acceleration: float = 20.0
var _deceleration: float = 30.0
var _gravity: float = 9.8
var _rest_speed: float = 0.1
var _tap_window_s: float = 0.08
var _turn_speed_dps: float = 1080.0
var _hysteresis_deg: float = 4.0
var _min_walk_ratio: float = 0.4
## T-164d: velocidad objetivo mínima con input (OroxPoser, locomotion.json). 0 = sin cuantizar (Tento).
var _min_target_speed: float = 0.0
var _move_deadzone: float = 0.2
var _turn_only_max: float = 0.45
var _probe_delay_s: float = 0.1
var _probe_lock_s: float = 0.15
var _flag_delay_s: float = 0.12
var _flag_lock_s: float = 0.2
var _footstep_distance_m: float = 0.5
var _walk_run_threshold: float = 2.1
## Empujón de raíz de probe/flag (T-037.A14i). 0 = sin empujón.
var _probe_root_push_m: float = 0.0
var _flag_root_push_m: float = 0.0
var _root_push_max_m: float = 0.45
var _root_push_max_s: float = 0.25
var _root_push_max_diag_m: float = 0.80
var _root_push_max_diag_s: float = 0.40
var _push_tip_target_diag_m: float = 1.55
var _probe_reach_m: float = 0.95
## Alcance medido en el clip v31 (T-037.A14q); respaldo = _probe_reach_m.
var _probe_clip_reach_m: float = 0.95
var _flag_clip_reach_m: float = 0.95
var _push_dir: Vector3 = Vector3.ZERO
var _push_total_m: float = 0.0
var _push_dur_s: float = 0.0
var _push_elapsed_s: float = 0.0
var _push_done_m: float = 0.0
## Flag v5 (T-037.A14mm). false = flag v4 intacto.
var _flag_v5: bool = false
var _v5_lateral_m: float = 0.56
var _v5_forward_m: float = 0.05
var _v5_turn_deg: float = 90.0
var _v5_stand_m: float = 1.0
var _v5_stand_diag_m: float = 1.5
var _v5_push_max_m: float = 1.0
var _v5_push_max_s: float = 0.55
var _v5_push_max_diag_m: float = 1.33
var _v5_push_max_diag_s: float = 0.75
var _v5_push_min_m: float = 0.10
var _v5_unflag_use_mast: bool = true
## Posicion de mundo de cada mastil plantado (para unflag).
var mast_world: Dictionary = {}
## T-392.1 (spec §T.8): lanzamiento de bandera. Main asigna flag_masts; sin el, cae al gesto v5/v4.
var flag_masts: FlagMasts
var _flag_throw: bool = false
## Ajustes del lanzamiento (mole.flag_throw_* en board.json). Ver _load_throw_tuning.
var _ft: Dictionary = {}
var _throw_cell: Vector2i = BoardModel.NO_CELL
var _throw_released: bool = false
var _throw_proj: Node3D
var _throw_t: float = 0.0
var _throw_time_s: float = 0.5
var _throw_g: float = 9.8
var _throw_a: Vector3
var _throw_b: Vector3
var _throw_v0: Vector3
var _throw_dir: Vector3 = Vector3.FORWARD
var _anticip_t: float = -1.0
var _anticip_s: float = 0.25
var _recoil_t: float = -1.0
var _stick_cell: Vector2i = BoardModel.NO_CELL
var _stick_t: float = 0.0
var _stick_hold_until_ms: int = 0
var _stick_dir: Vector3 = Vector3.FORWARD
var _quiver: QuiverModifier
var _secondary: MoleSecondaryMotion  # T-525: bigotes + cabeceo
var _secondary_cfg: Dictionary = {}
# T-459 (spec T.8.6): la suelta la da el marcador `release` del clip; relojes por delta, sin Timer.
var _release_armed: bool = false  # lanzamiento pulsado y aun sin soltar
var _draw_armed: bool = false  # flag_draw pendiente (marca grab o t=0)
var _throw_use_clip: bool = false  # camino decidido en la pulsacion
var _throw_elapsed_s: float = 0.0
var _refill_left_s: float = -1.0  # <0: sin reposicion pendiente
var _release_deadline_s: float = 0.0
var throws_release_fallback: int = 0  # veces que la suelta salio por el reloj de respaldo
## Contadores para tests y QA (T-392.1).
var throws_started: int = 0
var throws_landed: int = 0
## Dos marchas (T-037.A6g): null = velocidad analógica de v2 (character sin gait_mode).
var _gears: MoleGears
var _fast_gear: bool = false
## Último dispositivo de movimiento: stick (cuantiza con histéresis) o teclado (lenta salvo apurarse).
var _stick_input: bool = false
## Capa de inclinacion por aceleracion (T-505): velocidad hacia delante del frame anterior, aceleracion
## filtrada (m/s2) y angulo resultante (grados). Las tres a cero en board_reset.
var _accel_prev_fwd_mps: float = 0.0
var _accel_spring: Spring1D = Spring1D.new()  # T-522: unico suavizado de la capa
var _accel_primed: bool = false  # T-513: tras reset, el primer frame solo muestrea la velocidad (sin pico)
var accel_lean_deg: float = 0.0
## SFX de frenazo (T-530, plan T-529): disparo por deceleracion cruda, con cooldown y retardo.
var sfx_brake_decel_threshold_mps2: float = 18.0
var sfx_brake_min_speed_mps: float = 0.45
var sfx_brake_cooldown_s: float = 0.35
var sfx_brake_delay_s: float = 0.05
var _brake_cooldown: float = 0.0
var _brake_delay: float = -1.0
var _brake_pending_m: float = 0.0
## T-606: asentamiento al frenar (spec T-599). Armado por el evento de frenazo; se lanza al parar y sonar el SFX.
var settle_enabled: bool = true
var settle_arm_window_s: float = 0.15
var settle_weight_slow: float = 1.0
var settle_weight_fast: float = 1.5
var settle_cooldown_s: float = 0.35
var _settle_armed_left: float = -1.0   ## segundos de ventana que quedan; < 0 = desarmado
var _settle_sfx_done: bool = false     ## el SFX del frenazo armado ya sono (el clip arranca con el, o al parar si es despues)
var _settle_cooldown: float = 0.0
var settle_launches: int = 0           ## lanzamientos acumulados (tests y depuracion)
var settle_last_weight: float = 0.0
var settle_last_time_s: float = -1.0   ## reloj de frenazo (_brake_clock_s) del ultimo lanzamiento
var brake_sfx_last_time_s: float = -1.0
var _brake_clock_s: float = 0.0        ## suma de delta de _step_brake_sfx: reloj simulado para medir clip vs SFX

@onready var _visual: Node3D = $Visual


func _ready() -> void:
	_select_character()
	var config: GameConfig = GameState.config
	_geometry = config.make_geometry()
	_load_tuning(config)
	apply_capsule(config)
	Events.board_reset.connect(_on_board_reset)
	Events.mine_exploded.connect(_on_mine_exploded)
	Events.game_won.connect(_on_game_won)
	if animator != null:
		animator.marker_reached.connect(_on_animator_marker_reached)
		animator.state_changed.connect(_on_animator_state_changed)
		var orox: OroxPoser = animator as OroxPoser
		if orox != null:
			orox.footstep.connect(_on_orox_footstep)
			orox.chip_taken.connect(func(_f: int) -> void: Audio.play_orox_chip(&"take"))
			orox.chip_seated.connect(func(_f: int) -> void: Audio.play_orox_chip(&"fit"))
			orox.chip_clicked.connect(func(_f: int) -> void: Audio.play_orox_chip(&"click"))
			_setup_chip_scene(orox)
	if animator != null and not use_orox:
		_setup_can_scene()
	_ensure_quiver()
	_ensure_secondary()


## T-273.4b: entrega del primer chip en la primera victoria. Solo con Orox; el gancho cuelga de un nodo propio.
var chip_scene: OroxChipScene
## T-383 (T.5): gancho con la lata 0417 de Tento en la primera victoria. Nodo propio (top_level), nada cuelga del esqueleto.
var can_scene: TentoCanScene


func _setup_can_scene() -> void:
	can_scene = TentoCanScene.new()
	can_scene.name = "CanScene"
	add_child(can_scene)


func _setup_chip_scene(orox: OroxPoser) -> void:
	var skel: Skeleton3D = _find_skeleton(get_node_or_null(^"Visual/Pivot/Orox"))
	chip_scene = OroxChipScene.new()
	chip_scene.name = "ChipScene"
	chip_scene.setup(orox, skel, UiText.load_from_file(UiText.DEFAULT_PATH))
	chip_scene.line_ready.connect(func(line: String) -> void: Events.chip_line_ready.emit(line))
	chip_scene.gesture_done.connect(_on_chip_gesture_done)
	chip_scene.eyes = get_node_or_null(^"OroxEyeController") as OroxEyeController
	add_child(chip_scene)


func _find_skeleton(n: Node) -> Skeleton3D:
	if n == null:
		return null
	if n is Skeleton3D:
		return n as Skeleton3D
	for c: Node in n.get_children():
		var s: Skeleton3D = _find_skeleton(c)
		if s != null:
			return s
	return null


## Fin de la entrega: victory_loop solo si el glb ya lo trae (T-357); si no, se queda en idle.
func _on_chip_gesture_done() -> void:
	if not GameState.is_round_over():
		return
	if animator != null and animator.has_clip(MoleAnimator.ANIM_VICTORY_LOOP):
		_play_anim(MoleAnimator.ANIM_VICTORY_LOOP)
	else:
		_play_anim(MoleAnimator.ANIM_IDLE)


## T-164: deja solo el visual elegido por use_orox y apunta `animator` a su animador. Lo borrado sale
## del árbol al instante (no queda a medias para los hermanos que buscan Pivot/Model).
func _select_character() -> void:
	var drop: Array[NodePath] = [^"Visual/Pivot/Orox", ^"Visual/OroxAnimator"]
	var keep: NodePath = ^"Visual/Animator"
	if not use_orox:
		# T-364b: el ojo de Orox apunta a su visual; sin él, sus nodos escriben en instancias liberadas.
		for extra: String in ["OroxEyeTic", "OroxEyeController", "OroxEyeHum", "OroxEyeHumLayer"]:
			drop.append(NodePath(extra))
	if use_orox:
		drop = [^"Visual/Pivot/Model", ^"Visual/Animator", ^"Visual/Lookdev"]
		keep = ^"Visual/OroxAnimator"
	for p: NodePath in drop:
		var n: Node = get_node_or_null(p)
		if n != null:
			n.get_parent().remove_child(n)
			n.queue_free()
	var chosen: MoleAnimator = get_node_or_null(keep) as MoleAnimator
	if chosen != null:
		animator = chosen


## T-173: paso de Orox por fase del ciclo (OroxPoser.footstep); suena su grupo walk/run.
func _on_orox_footstep(_foot: StringName, gait: StringName) -> void:
	Audio.play_orox_step(gait)


## T-049i.5: la apertura toma a Tento. Activo = sin física ni entrada (no se mueve, no sondea y no
## cambia de dispositivo ni de marcha); al soltarlo vuelve todo y la pose la repone board_reset
## (new_round). Idempotente.
func set_cine_control(active: bool) -> void:
	set_physics_process(not active)
	set_process_input(not active)
	set_process_unhandled_input(not active)
	velocity = Vector3.ZERO
	_pending_probe = false
	_pending_flag = false
	if active:
		_cancel_throw()  # T-546.4: un lanzamiento en vuelo no sobrevive al cine.
	_cancel_push()
	# T-076: la marcha y el toque para girar arrancan de cero; si no, al soltar heredan el estado previo al cine.
	_fast_gear = false
	_had_move_input = false
	_tap_left_s = 0.0
	# T-584: al tomar y al soltar el cine, aceleracion y movimiento secundario vuelven a cero (sin falsa decel).
	_reset_accel_lean()
	if active:
		return
	# T-049y-v: la raíz nunca gira en partida; el rumbo vive en _visual (cine_pose solo giró _visual).
	global_basis = Basis.IDENTITY
	_visual.rotation.y = BoardGeometry.heading_to_rotation_y(_visual_deg)
	if animator != null:
		animator.snap_to_rest()
		_current_anim = &""


## Pose de un plano de cine: clip por nombre (MoleAnimator.ANIM_*) y, si llega, sitio y orientación.
## Los clips de bucle de locomoción se fuerzan con velocidad para que la marcha se vea en el sitio.
## T-284: freeze (freeze_frame del plano, p. ej. &"impact") congela el clip en esa marca; solo si el clip es
## una acción con la marca (probe). Con el clip de respaldo (defeat_loop) no hay nada que congelar.
func cine_pose(clip: StringName, at: Node3D = null, freeze: StringName = &"") -> void:
	if at != null:
		# T-049y-v: solo el sitio en la raíz; la orientación (guiñada) del marcador va a _visual.
		# Girar la raíz dejaba a Tento caminando de espaldas tras el cine y sumaba el rumbo de partida.
		global_position = at.global_position
		global_basis = Basis.IDENTITY
		_visual.global_basis = Basis(Vector3.UP, at.global_rotation.y)
		# T-078: teletransporte; sin esto la interpolación física dibuja el viaje entre marcadores.
		reset_physics_interpolation()
		_reset_accel_lean()  # T-584: teletransporte, sin falsa deceleracion al volver
		# T-273.6 (L-310): si el gancho del chip ya esta en marcha, sigue a Orox a su nuevo sitio.
		if chip_scene != null and chip_scene.is_active():
			chip_scene.reanchor(global_position, -_visual.global_basis.z)
	if animator == null:
		return
	if clip in [MoleAnimator.ANIM_DEFEAT_LOOP, MoleAnimator.ANIM_VICTORY_LOOP, MoleAnimator.ANIM_DEFEAT, MoleAnimator.ANIM_VICTORY]:
		animator.play(clip)
	else:
		animator.snap_to_rest()
		var speed: float = cine_walk_speed_mps if clip in [MoleAnimator.ANIM_WALK, MoleAnimator.ANIM_RUN] else 0.0
		animator.set_locomotion_speed(speed)
		if freeze != &"" and clip == MoleAnimator.ANIM_PROBE:
			animator.play_frozen(clip, freeze)
		else:
			animator.play(clip)
	_current_anim = clip


## Solo detecta el dispositivo para las dos marchas; no consume el evento.
func _input(event: InputEvent) -> void:
	if _gears == null:
		return
	if event is InputEventJoypadMotion:
		if absf((event as InputEventJoypadMotion).axis_value) > _move_deadzone:
			_stick_input = true
	elif event is InputEventKey:
		_stick_input = false


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("probe"):
		_pending_probe = true
	elif event.is_action_pressed("flag"):
		_pending_flag = true


func _physics_process(delta: float) -> void:
	_lock_left_s = maxf(_lock_left_s - delta, 0.0)
	_oneshot_left_s = maxf(_oneshot_left_s - delta, 0.0)
	_step_throw(delta)
	var accepts: bool = GameState.accepts_mole_input()
	var target_velocity: Vector3 = _read_movement(delta, accepts)
	# T-606: cualquier orden de movimiento o giro corta el asentamiento (FADE_OUT) y desarma.
	if target_velocity.length_squared() > 0.0 or not is_equal_approx(_visual_deg, facing_deg):
		_cancel_settle()
	_apply_velocity(target_velocity, delta)
	move_and_slide()
	_step_root_push(delta)
	_visual_deg = MoleMotion.turn_toward_deg(_visual_deg, facing_deg, _turn_speed_dps * delta)
	_visual.rotation.y = BoardGeometry.heading_to_rotation_y(_visual_deg)
	if accepts:
		_update_target()
		_handle_actions()
		_update_locomotion(delta)
	_pending_probe = false
	_pending_flag = false


## Cápsula de colisión desde board.json (spec §6: radio 0,3 m y alto 1,4 m). El radio es jugabilidad:
## decide hasta dónde llega el centro del topo (spec §1, muros y bordillo), así que manda el dato y no
## el modelo. Base de la cápsula en el origen del topo (los pies), centro a media altura.
func apply_capsule(config: GameConfig) -> void:
	var collision := get_node(^"CollisionShape") as CollisionShape3D
	var capsule := collision.shape as CapsuleShape3D
	if capsule == null:
		push_error("Mole: CollisionShape necesita una CapsuleShape3D")
		return
	capsule.radius = config.get_float("character", "capsule_radius_m", capsule.radius)
	capsule.height = maxf(config.get_float("character", "capsule_height_m", capsule.height), capsule.radius * 2.0)
	collision.position = Vector3(0.0, capsule.height * 0.5, 0.0)


## Paso del topo (spec §6.5): lo llaman el temporizador de respaldo o el marcador step_l/step_r.
## Spec 2.0 V.3: footstep(kind). step_l (f0, pierna mala + vara) = step_bad; step_r = step_good.
func emit_footstep(kind: StringName = &"step_good") -> void:
	Events.footstep.emit(kind)
	# T-045i: step_bad es la pierna mala con la vara: el golpe de la vara sale en el mismo paso.
	# T-037.A6g: si el animador marca stick_plant, la vara suena en su frame y no con step_bad.
	if kind == &"step_bad" and cane_on_bad_step and not _animator_marks_cane():
		Events.footstep.emit(&"cane")


func _animator_marks_cane() -> bool:
	return animator != null and animator.emits_cane_marker()


# --- Movimiento ---------------------------------------------------------------------

## Lee la entrada, actualiza la orientación lógica y devuelve la velocidad horizontal objetivo.
func _read_movement(delta: float, accepts: bool) -> Vector3:
	if not accepts or _lock_left_s > 0.0 or _release_armed:
		_had_move_input = false
		_fast_gear = false
		return Vector3.ZERO
	var raw := Vector2(
			Input.get_action_raw_strength("move_right") - Input.get_action_raw_strength("move_left"),
			Input.get_action_raw_strength("move_forward") - Input.get_action_raw_strength("move_back"))
	raw = raw.limit_length(1.0)
	var magnitude: float = raw.length()
	if magnitude <= _move_deadzone:
		_had_move_input = false
		_fast_gear = false
		return Vector3.ZERO
	var yaw: float = camera_rig.get_yaw_deg() if camera_rig != null else 0.0
	var direction: Vector3 = MoleMotion.move_direction(raw, yaw).normalized()
	facing_deg = BoardGeometry.heading_deg(direction)
	facing_sector = BoardGeometry.sector_from_heading(facing_deg, facing_sector, _hysteresis_deg)
	if not _had_move_input:
		_had_move_input = true
		_tap_left_s = _tap_window_s if _horizontal_speed() < _rest_speed else 0.0
	if _tap_left_s > 0.0:
		# Toque para girar (spec §6.4): la orientación cambia, la velocidad objetivo es 0.
		_tap_left_s -= delta
		return Vector3.ZERO
	var ratio: float = MoleMotion.speed_ratio(magnitude, _move_deadzone, _turn_only_max, _min_walk_ratio)
	if _gears != null:
		# T-037.A6g: solo dos velocidades objetivo (lenta / apurarse); la zona de solo girar se mantiene.
		if ratio <= 0.0:
			_fast_gear = false
			return Vector3.ZERO
		_fast_gear = _gears.select_fast(_fast_gear, magnitude, Input.is_action_pressed(_gears.fast_action), _stick_input)
		return direction * _quantize_target(_gears.target_speed(_fast_gear))
	return direction * _quantize_target(_max_speed * ratio)


## T-164d (spec T-171 §3): con input, el objetivo nunca queda entre 0 y _min_target_speed (0 = sin cuantizar, Tento).
func _quantize_target(speed: float) -> float:
	return maxf(speed, _min_target_speed) if speed > 0.0 else speed


func _apply_velocity(target_velocity: Vector3, delta: float) -> void:
	var horizontal := MoleMotion.approach_velocity(Vector2(velocity.x, velocity.z),
			Vector2(target_velocity.x, target_velocity.z), _acceleration, _deceleration, delta)
	if _gears != null:
		horizontal = _shift_gears(horizontal, Vector2(target_velocity.x, target_velocity.z), delta)
	velocity.x = horizontal.x
	velocity.z = horizontal.y
	if is_on_floor():
		velocity.y = 0.0
	else:
		velocity.y -= _gravity * delta


## Entre marchas (T-037.A6g) el módulo cruza el hueco a shift_rate (gear_blend_s), no a la aceleración
## normal: así la mezcla walk/run dura lo que pide el dato. Arrancar, frenar y girar en redondo
## (módulo por debajo de la lenta) siguen con la aceleración de siempre.
func _shift_gears(horizontal: Vector2, target: Vector2, delta: float) -> Vector2:
	var current: float = _horizontal_speed()
	var target_speed: float = target.length()
	if target_speed <= 0.0 or not _gears.in_gear_zone(current) or not _gears.in_gear_zone(horizontal.length()):
		return horizontal
	return horizontal.normalized() * _gears.shift_speed(current, target_speed, delta)


func _horizontal_speed() -> float:
	return Vector2(velocity.x, velocity.z).length()


# --- Objetivo y acciones ----------------------------------------------------------

## Losa objetivo (spec §7): la vecina en la dirección del sector, si está en el tablero.
func _update_target() -> void:
	var target: Vector2i = _geometry.target_cell(_geometry.world_to_cell(global_position), facing_sector)
	var has_target: bool = _geometry.is_in_bounds(target)
	if target == _target_cell and has_target == _has_target:
		return
	_target_cell = target
	_has_target = has_target
	Events.target_changed.emit(_target_cell, _has_target)


## Validación al pulsar (spec §5.2 y §8). probe gana a flag en el mismo frame.
func _handle_actions() -> void:
	# T-392.1: con una bandera en la mano o en el aire, sondear o marcar da blocked_tap (spec §T.8).
	if _throw_cell != BoardModel.NO_CELL and _has_target and (_pending_probe or _pending_flag):
		Events.action_blocked.emit(_target_cell, &"probe" if _pending_probe else &"flag")
		_pending_probe = false
		_pending_flag = false
		return
	if _lock_left_s > 0.0 or not _has_target or board == null:
		return
	if _pending_probe:
		_try_probe()
	elif _pending_flag:
		_try_flag()


func _try_probe() -> void:
	var cell: Vector2i = _target_cell
	if board.get_tile_state(cell) != BoardModel.CellState.COVERED:
		Events.action_blocked.emit(cell, &"probe")
		return
	var probe_push_s: float = _begin_action(_probe_lock_s, MoleAnimator.ANIM_PROBE, _probe_root_push_m, _probe_delay_s, _probe_clip_reach_m)
	Events.probe_started.emit(cell)
	GameState.call_later(maxf(_probe_delay_s, probe_push_s), _on_probe_impact.bind(cell))


func _try_flag() -> void:
	var cell: Vector2i = _target_cell
	var state: BoardModel.CellState = board.get_tile_state(cell)
	if state == BoardModel.CellState.OPEN:
		Events.action_blocked.emit(cell, &"flag")
		return
	if _flag_throw and state == BoardModel.CellState.COVERED and flag_masts != null and _geometry != null:
		_try_flag_throw(cell)
		return
	if _flag_v5 and _geometry != null:
		_try_flag_v5(cell, state)
		return
	var flag_push_s: float = _begin_action(_flag_lock_s, MoleAnimator.ANIM_FLAG, _flag_root_push_m, _flag_delay_s, _flag_clip_reach_m)
	Events.flag_started.emit(cell, state == BoardModel.CellState.COVERED)
	GameState.call_later(maxf(_flag_delay_s, flag_push_s), _on_flag_impact.bind(cell))


## Bloqueo de acción: quieto, orientado al centro del sector, animación de la acción.
func _begin_action(lock_s: float, anim: StringName, push_m: float = 0.0, push_s: float = 0.0, reach_m: float = 0.95) -> float:
	_lock_left_s = lock_s
	facing_deg = BoardGeometry.sector_to_heading(facing_sector)
	velocity.x = 0.0
	velocity.z = 0.0
	_play_anim(anim)
	_oneshot_left_s = _anim_length(anim)
	var push_dur: float = _start_root_push(push_m, push_s, reach_m)
	# Si el empujón no cabe antes del impacto, el impacto espera y el bloqueo se alarga lo mismo.
	_lock_left_s = maxf(lock_s, push_dur + maxf(lock_s - push_s, 0.0))
	return push_dur


## Empujón de raíz suave hacia el sector (T-037.A14i): raíz animada, no locomoción (sin pasos ni marcha).
## La losa objetivo ya está fijada (cell en el bind) y el avance nunca cambia de casilla.
## Devuelve la duración del empujón (0 si no hay). push_m es el mínimo; crece hasta que la punta quede dentro de la losa.
func _start_root_push(push_m: float, duration_s: float, reach_m: float = 0.95) -> float:
	_cancel_push()
	if push_m <= 0.0 or duration_s <= 0.0 or _geometry == null:
		return 0.0
	_push_dir = BoardGeometry.heading_to_direction(BoardGeometry.sector_to_heading(facing_sector))
	var center: Vector3 = _geometry.cell_to_world(_geometry.world_to_cell(global_position))
	var along: float = (global_position - center).dot(_push_dir)
	var diag: bool = MoleMotion.is_diagonal_sector(facing_sector)
	var tip_target: float = _push_tip_target_diag_m if diag else MoleMotion.PUSH_TIP_TARGET_M
	var max_m: float = _root_push_max_diag_m if diag else _root_push_max_m
	var max_s: float = _root_push_max_diag_s if diag else _root_push_max_s
	_push_total_m = MoleMotion.dynamic_push(along, reach_m, tip_target, 0.0, push_m, max_m)
	_push_dur_s = MoleMotion.push_duration(_push_total_m, push_m, duration_s, max_s)
	return _push_dur_s


func _cancel_push() -> void:
	_push_total_m = 0.0
	_push_dur_s = 0.0
	_push_elapsed_s = 0.0
	_push_done_m = 0.0


func _step_root_push(delta: float) -> void:
	if _push_total_m <= 0.0 or GameState.is_cine:
		return
	_push_elapsed_s += delta
	var wanted: float = _push_total_m * MoleMotion.push_progress(_push_elapsed_s, _push_dur_s)
	var step: float = wanted - _push_done_m
	var last: bool = _push_elapsed_s >= _push_dur_s
	if step > 0.0:
		var dir2 := Vector2(_push_dir.x, _push_dir.z)
		var center: Vector3 = _geometry.cell_to_world(_geometry.world_to_cell(global_position))
		step = minf(step, MoleMotion.cell_room(Vector2(global_position.x, global_position.z), dir2,
				Vector2(center.x, center.z), _geometry.tile_size))
		if step > 0.0:
			var hit: KinematicCollision3D = move_and_collide(_push_dir * step)
			if hit != null:
				last = true
			_push_done_m += step
		else:
			last = true
	if last:
		_cancel_push()


# --- Animación ----------------------------------------------------------------------

## Locomoción (spec §6.5). Las animaciones de acción no se pisan salvo moviéndose.
func _update_locomotion(delta: float) -> void:
	var speed: float = _horizontal_speed()
	if animator != null:
		animator.set_locomotion_speed(speed)
	if speed > _rest_speed:
		# BUG-006: solo corta un shot activo; NO desarma. El frenazo desde marcha rapida aun va por encima de
		# _rest_speed en los fotogramas siguientes al armado. La orden de movimiento ya desarma en _physics_process.
		if animator != null:
			animator.cancel_settle()
		_oneshot_left_s = 0.0
		# Clip dominante de la mezcla (spec §6.5): el que emite los pasos.
		_play_anim(MoleAnimator.ANIM_RUN if speed >= _walk_run_threshold else MoleAnimator.ANIM_WALK)
		if _tick_footsteps(speed * delta):
			_fallback_bad_next = not _fallback_bad_next
			emit_footstep(&"step_bad" if _fallback_bad_next else &"step_good")
		return
	_footstep_left_m = 0.0
	if _oneshot_left_s > 0.0:
		return
	# Sin clip de giro: gira parado en idle (spec §6.5 y §14).
	_play_anim(MoleAnimator.ANIM_IDLE)


## true si los pasos salen del respaldo por distancia: sin animador o con uno que no emite marcas de
## paso (T-014 F2: lo declara el animador, no un interruptor de la escena).
func uses_distance_footsteps() -> bool:
	return animator == null or not animator.emits_step_markers()


## Respaldo sin marcadores: un paso cada _footstep_distance_m recorridos (spec §6.5). Devuelve true
## si toca dar un paso ahora (lo emite quien llama).
func _tick_footsteps(distance_m: float) -> bool:
	if not uses_distance_footsteps():
		return false
	_footstep_left_m -= distance_m
	if _footstep_left_m > 0.0:
		return false
	_footstep_left_m = maxf(_footstep_left_m + _footstep_distance_m, 0.0)
	return true


## Pide la animación al animador solo cuando cambia; probe y flag se reinician siempre.
func _play_anim(anim: StringName) -> void:
	var restart: bool = anim in [MoleAnimator.ANIM_PROBE, MoleAnimator.ANIM_FLAG, MoleAnimator.ANIM_FLAG_V5, MoleAnimator.ANIM_FLAG_THROW, MoleAnimator.ANIM_UNFLAG]
	if animator != null and (anim != _current_anim or restart):
		animator.play(anim)
		if _secondary != null:
			_secondary.reset()  # T-525: el clip anima los bigotes; el simulador no pelea con el
	_current_anim = anim


func _anim_length(anim: StringName) -> float:
	return animator.get_length(anim) if animator != null else 0.0


func _load_tuning(config: GameConfig) -> void:
	_max_speed = config.max_speed_mps
	_acceleration = config.get_float("character", "acceleration_mps2", _acceleration)
	_deceleration = config.get_float("character", "deceleration_mps2", _deceleration)
	_gravity = config.get_float("character", "gravity_mps2", _gravity)
	_rest_speed = config.get_float("character", "rest_speed_threshold_mps", _rest_speed)
	_tap_window_s = config.get_float("character", "turn_tap_window_s", _tap_window_s)
	_turn_speed_dps = config.get_float("character", "visual_turn_speed_dps", _turn_speed_dps)
	_hysteresis_deg = config.get_float("character", "facing_hysteresis_deg", _hysteresis_deg)
	_min_walk_ratio = config.get_float("character", "gamepad_min_walk_speed_ratio", _min_walk_ratio)
	_probe_delay_s = config.get_float("character", "probe_impact_delay_s", _probe_delay_s)
	_probe_lock_s = config.get_float("character", "probe_action_lock_s", _probe_lock_s)
	_flag_delay_s = config.get_float("character", "flag_impact_delay_s", _flag_delay_s)
	_flag_lock_s = config.get_float("character", "flag_action_lock_s", _flag_lock_s)
	var anim_cfg: Dictionary = config.get_section("animation")
	_probe_root_push_m = float(anim_cfg.get("probe_root_push_min_m", _probe_root_push_m))
	_flag_root_push_m = float(anim_cfg.get("flag_root_push_min_m", _flag_root_push_m))
	_root_push_max_m = float(anim_cfg.get("root_push_max_m", _root_push_max_m))
	_root_push_max_s = float(anim_cfg.get("root_push_max_s", _root_push_max_s))
	_root_push_max_diag_m = float(anim_cfg.get("root_push_max_diag_m", _root_push_max_diag_m))
	_root_push_max_diag_s = float(anim_cfg.get("root_push_max_diag_s", _root_push_max_diag_s))
	_push_tip_target_diag_m = float(anim_cfg.get("push_tip_target_diag_m", _push_tip_target_diag_m))
	_probe_reach_m = float(anim_cfg.get("probe_reach_m", _probe_reach_m))
	_probe_clip_reach_m = float(anim_cfg.get("probe_clip_reach_m", _probe_reach_m))
	_flag_clip_reach_m = float(anim_cfg.get("flag_clip_reach_m", _probe_reach_m))
	var mole_cfg: Dictionary = config.get_section("mole")
	_secondary_cfg = mole_cfg
	if _secondary != null:
		_secondary.apply_tuning(mole_cfg)
	_flag_v5 = bool(mole_cfg.get("flag_v5_enabled", false))
	_load_throw_tuning(mole_cfg)
	# T-513: lean por aceleracion desde datos; el @export queda como valor por defecto si falta la clave.
	accel_lean_max_deg = float(mole_cfg.get("accel_lean_max_deg", accel_lean_max_deg))
	accel_lean_gain_deg_per_mps2 = float(mole_cfg.get("accel_lean_gain_deg_per_mps2", accel_lean_gain_deg_per_mps2))
	accel_lean_spring_omega = float(mole_cfg.get("accel_lean_spring_omega", accel_lean_spring_omega))
	accel_lean_spring_zeta = float(mole_cfg.get("accel_lean_spring_zeta", accel_lean_spring_zeta))
	accel_lean_deadzone_deg = float(mole_cfg.get("accel_lean_deadzone_deg", accel_lean_deadzone_deg))
	accel_lean_cap_factor = float(mole_cfg.get("accel_lean_cap_factor", accel_lean_cap_factor))
	lean_total_max_deg = float(mole_cfg.get("lean_total_max_deg", lean_total_max_deg))
	sfx_brake_decel_threshold_mps2 = float(mole_cfg.get("sfx_brake_decel_threshold_mps2", sfx_brake_decel_threshold_mps2))
	sfx_brake_min_speed_mps = float(mole_cfg.get("sfx_brake_min_speed_mps", sfx_brake_min_speed_mps))
	sfx_brake_cooldown_s = float(mole_cfg.get("sfx_brake_cooldown_s", sfx_brake_cooldown_s))
	sfx_brake_delay_s = float(mole_cfg.get("sfx_brake_delay_s", sfx_brake_delay_s))
	settle_enabled = bool(mole_cfg.get("settle_enabled", settle_enabled))
	settle_arm_window_s = float(mole_cfg.get("settle_arm_window_s", settle_arm_window_s))
	settle_weight_slow = float(mole_cfg.get("settle_weight_slow", settle_weight_slow))
	settle_weight_fast = float(mole_cfg.get("settle_weight_fast", settle_weight_fast))
	settle_cooldown_s = float(mole_cfg.get("settle_cooldown_s", settle_cooldown_s))
	_v5_lateral_m = float(mole_cfg.get("flag_mast_lateral_m", _v5_lateral_m))
	_v5_forward_m = float(mole_cfg.get("flag_mast_forward_m", _v5_forward_m))
	_v5_turn_deg = float(mole_cfg.get("flag_turn_deg", _v5_turn_deg))
	_v5_stand_m = float(mole_cfg.get("flag_stand_dist_m", _v5_stand_m))
	_v5_stand_diag_m = float(mole_cfg.get("flag_stand_dist_diag_m", _v5_stand_diag_m))
	_v5_push_max_m = float(mole_cfg.get("flag_push_max_m", _v5_push_max_m))
	_v5_push_max_s = float(mole_cfg.get("flag_push_max_s", _v5_push_max_s))
	_v5_push_max_diag_m = float(mole_cfg.get("flag_push_max_diag_m", _v5_push_max_diag_m))
	_v5_push_max_diag_s = float(mole_cfg.get("flag_push_max_diag_s", _v5_push_max_diag_s))
	_v5_push_min_m = float(mole_cfg.get("flag_push_min_m", _v5_push_min_m))
	_v5_unflag_use_mast = bool(mole_cfg.get("unflag_use_mast_pos", _v5_unflag_use_mast))
	_footstep_distance_m = config.footstep_fallback_distance_m
	_walk_run_threshold = config.walk_run_threshold_mps
	_move_deadzone = config.get_float("input", "gamepad_move_deadzone", _move_deadzone)
	_turn_only_max = config.get_float("input", "gamepad_turn_only_max", _turn_only_max)
	_gears = MoleGears.from_config(config)
	if _gears != null:
		_gears.ensure_input_action()
	_apply_animator_speeds()


## T-164c: si el animador trae velocidades propias (OroxPoser, locomotion.json) mandan sobre GameConfig,
## que es de Tento. Marcha rápida = max, lenta = paseo; sin dos marchas solo cambia el máximo analógico.
func _apply_animator_speeds() -> void:
	_min_target_speed = 0.0
	var poser: OroxPoser = animator as OroxPoser
	if poser == null or poser.max_speed_mps <= 0.0:
		return
	_max_speed = poser.max_speed_mps
	_min_target_speed = poser.min_target_speed_mps
	if _gears != null:
		_gears.fast_speed = poser.max_speed_mps
		if poser.walk_speed_mps > 0.0 and poser.walk_speed_mps < poser.max_speed_mps:
			_gears.slow_speed = poser.walk_speed_mps


# --- Manejadores ----------------------------------------------------------------------

## Marcadores del animador (T-021). Los tiempos de impacto siguen en board.json: aquí solo
## salen los pasos (solo los emite un animador con emits_step_markers, y entonces no hay respaldo).
func _on_animator_marker_reached(marker: StringName) -> void:
	if MoleAnimator.is_step_marker(marker):
		emit_footstep(&"step_bad" if marker == &"step_l" else &"step_good")
	elif marker == MoleAnimator.MARKER_DRAG:
		emit_footstep(&"drag")
	elif marker == MoleAnimator.MARKER_STICK_PLANT and cane_on_bad_step:
		Events.footstep.emit(&"cane")
	elif marker == MoleAnimator.MARKER_PLANT and _current_anim == MoleAnimator.ANIM_FLAG_V5:
		_on_v5_plant_marker()
	elif marker == MoleAnimator.MARKER_GRAB and _current_anim == MoleAnimator.ANIM_UNFLAG:
		_set_rig_mast_visible(true)
	elif marker == MoleAnimator.MARKER_GRAB and _current_anim == MoleAnimator.ANIM_FLAG_THROW:
		_emit_draw_if_armed()
	elif marker == MoleAnimator.MARKER_RELEASE and _current_anim == MoleAnimator.ANIM_FLAG_THROW \
			and _release_armed and _throw_use_clip:
		_throw_release(_throw_cell)


## T-045h: el cine pone sus propios sonidos; solo la partida retransmite el estado.
func _on_animator_state_changed(state: StringName) -> void:
	if not GameState.is_cine:
		Events.mole_anim_state.emit(state)


func _on_probe_impact(cell: Vector2i) -> void:
	if flag_impact_blocked():
		return  # T-546.4: ronda acabada antes del impacto.
	probe_impacted.emit(cell)


func _on_flag_impact(cell: Vector2i) -> void:
	if flag_impact_blocked():
		return
	flag_impacted.emit(cell)


## T-037.A14ww: derrota o victoria antes del impacto del gesto cancelan la colocacion pendiente.
static func flag_impact_blocked() -> bool:
	return GameState.is_round_over()


## board_reset (spec §3 paso 4): posición inicial, sector 0, velocidad 0, idle, sin bloqueos.
func _on_board_reset() -> void:
	if chip_scene != null:
		chip_scene.reset()
	var config: GameConfig = GameState.config
	global_position = config.start_position
	velocity = Vector3.ZERO
	facing_sector = config.start_facing_sector
	mast_world.clear()
	_reset_accel_lean()
	_cancel_throw()
	# call_later se descarta con el reinicio: si R llega entre plant y el final del clip, el mastil del rig quedaria oculto.
	_set_rig_mast_visible(true)
	facing_deg = BoardGeometry.sector_to_heading(facing_sector)
	_visual_deg = facing_deg
	_visual.rotation.y = BoardGeometry.heading_to_rotation_y(_visual_deg)
	# Teletransporte: sin esto la interpolación física (T-014 F6) dibujaría el viaje desde la posición vieja.
	reset_physics_interpolation()
	_lock_left_s = 0.0
	_oneshot_left_s = 0.0
	_tap_left_s = 0.0
	_had_move_input = false
	_fast_gear = false
	_pending_probe = false
	_pending_flag = false
	_cancel_push()
	_footstep_left_m = 0.0
	if animator != null:
		animator.snap_to_rest()
		animator.set_locomotion_speed(0.0)
	_current_anim = &""
	_play_anim(MoleAnimator.ANIM_IDLE)
	# Se fuerza la emisión: tras el reinicio el objetivo vuelve a ser (0, 4) y Board debe verlo.
	_has_target = false
	_target_cell = BoardModel.NO_CELL
	_update_target()


func _on_mine_exploded(_cell: Vector2i) -> void:
	if chip_scene != null:
		chip_scene.reset()
	_cancel_throw()
	_cancel_push()
	velocity = Vector3.ZERO
	_reset_accel_lean()  # T-505: el frenazo de la derrota no inclina el cuerpo congelado
	_oneshot_left_s = 0.0
	# T-274 (CEO: "Orox NO cae"): sin clip de caida ni tumbado; el cuerpo queda congelado en la pose del impacto.
	# T-383 (spec T.4): Tento si cae: defeat en t = 0 y defeat_loop a los 0,5 s (play_defeat_loop).
	if animator != null:
		if use_orox:
			animator.freeze_pose()
		else:
			_play_anim(MoleAnimator.ANIM_DEFEAT)


## T-383: Tento pasa a defeat_loop (tumbado) dentro del negro. R lo devuelve a idle (board_reset).
func play_defeat_loop() -> void:
	if use_orox or animator == null:
		return
	_play_anim(MoleAnimator.ANIM_DEFEAT_LOOP)


func _on_game_won(_time_s: float) -> void:
	_cancel_push()
	_cancel_throw()
	velocity.x = 0.0
	velocity.z = 0.0
	_reset_accel_lean()  # T-505: sin cabeceo por el frenazo de la victoria
	_oneshot_left_s = 0.0
	_play_anim(MoleAnimator.ANIM_VICTORY)
	if chip_scene != null:
		chip_scene.start(global_position, BoardGeometry.heading_to_direction(facing_deg))
	if can_scene != null:
		can_scene.start(global_position, BoardGeometry.heading_to_direction(facing_deg))


# --- Flag v5 (T-037.A14mm, plan A14kk opcion B) ----------------------------------------
## Giro en sitio (losa a la derecha) + empuje hasta stand ANTES del clip. Solo con mole.flag_v5_enabled.

func _try_flag_v5(cell: Vector2i, state: BoardModel.CellState) -> void:
	var placing: bool = state == BoardModel.CellState.COVERED
	var dir3: Vector3 = BoardGeometry.heading_to_direction(BoardGeometry.sector_to_heading(facing_sector))
	var d := Vector2(dir3.x, dir3.z)
	var diag: bool = MoleMotion.is_diagonal_sector(facing_sector)
	var center: Vector3 = _geometry.cell_to_world(cell)
	var stand: Vector2
	if not placing and _v5_unflag_use_mast and mast_world.has(cell):
		var mast: Vector3 = mast_world[cell]
		stand = MoleMotion.flag_stand_from_mast(Vector2(mast.x, mast.z), d, _v5_lateral_m, _v5_forward_m)
	else:
		stand = MoleMotion.flag_stand_point(Vector2(center.x, center.z), d, _v5_stand_diag_m if diag else _v5_stand_m)
	var max_m: float = _v5_push_max_diag_m if diag else _v5_push_max_m
	var max_s: float = _v5_push_max_diag_s if diag else _v5_push_max_s
	var push_m: float = MoleMotion.flag_push_m(Vector2(global_position.x, global_position.z), stand, d, max_m, _v5_push_min_m)
	var push_s: float = MoleMotion.flag_push_duration(push_m, max_m, max_s)
	_cancel_push()
	# Giro en el sitio: la losa queda a la derecha (frente = d girado 90 grados a la izquierda).
	facing_deg = fposmod(BoardGeometry.sector_to_heading(facing_sector) - _v5_turn_deg, 360.0)
	velocity.x = 0.0
	velocity.z = 0.0
	var clip: StringName = v5_clip_for(placing, animator)
	var clip_len: float = _anim_length(clip)
	if clip != MoleAnimator.ANIM_FLAG:
		mast_gated.emit(cell, placing)
	_oneshot_left_s = push_s + clip_len
	_lock_left_s = push_s + _flag_lock_s
	if clip == MoleAnimator.ANIM_UNFLAG:
		_lock_left_s = push_s + clip_len  # tras grab el clip no se corta hasta stow (plan A14kk 6.3)
	elif clip == MoleAnimator.ANIM_FLAG_V5:
		_set_rig_mast_visible(true)
	if push_m > 0.0:
		_push_dir = dir3
		_push_total_m = push_m
		_push_dur_s = push_s
	if push_s > 0.0:
		GameState.call_later(push_s, _play_anim_v5_guarded.bind(clip))
	else:
		_play_anim(clip)
	Events.flag_started.emit(cell, placing)
	GameState.call_later(push_s + _flag_delay_s, _on_flag_impact_v5.bind(cell, placing, d))


## T-546.4: el clip diferido no arranca si la ronda ya acabo (derrota/victoria durante el empuje).
func _play_anim_v5_guarded(clip: StringName) -> void:
	if flag_impact_blocked():
		return
	_play_anim(clip)


func _on_flag_impact_v5(cell: Vector2i, placing: bool, d: Vector2) -> void:
	if flag_impact_blocked():
		return
	if placing:
		var m: Vector2 = MoleMotion.flag_mast_pos(Vector2(global_position.x, global_position.z), d, _v5_lateral_m, _v5_forward_m)
		mast_world[cell] = Vector3(m.x, 0.0, m.y)
	else:
		mast_world.erase(cell)
	flag_impacted.emit(cell)



## Clip del gesto v5: flag_v5 al plantar y unflag al recoger; si el glb no lo trae, cae a flag (v4).
static func v5_clip_for(placing: bool, anim: MoleAnimator) -> StringName:
	var want: StringName = MoleAnimator.ANIM_FLAG_V5 if placing else MoleAnimator.ANIM_UNFLAG
	if anim != null and anim.has_clip(want):
		return want
	return MoleAnimator.ANIM_FLAG


## Marca plant de flag_v5: el Tento_mast del rig se oculta hasta el final del clip (el mastil ya esta en el mundo).
func _on_v5_plant_marker() -> void:
	_set_rig_mast_visible(false)
	var config: GameConfig = GameState.config
	var fps: float = maxf(float(config.get_int("animation", "fps", 30)), 1.0)
	var plant_frame: float = float(MoleAnimatorTree.V5_MARK_FRAMES[MoleAnimator.ANIM_FLAG_V5][&"plant"])
	var marks: Variant = config.get_section("mole").get("flag_v5_marks")
	if marks is Dictionary and (marks as Dictionary).has("plant"):
		plant_frame = float((marks as Dictionary)["plant"])
	var rest: float = maxf(_anim_length(MoleAnimator.ANIM_FLAG_V5) - plant_frame / fps, 0.0)
	GameState.call_later(rest, _set_rig_mast_visible.bind(true))


func _set_rig_mast_visible(on: bool) -> void:
	var node := find_child("Tento_mast", true, false) as Node3D
	if node != null:
		node.visible = on


# --- Lanzamiento de bandera (T-392.1, spec T-003 §T.8) ------------------------------------
## Saca la bandera del carcaj, anticipa (quieto, sin input), suelta y la bandera vuela en arco punta
## por delante. La casilla pasa a FLAGGED solo en el impacto. Quitar (unflag) sigue por v5/v4.

const THROW_DEFAULTS: Dictionary = {
	"flag_throw_release_s": 0.23, "flag_throw_flight_min_s": 0.45, "flag_throw_flight_max_s": 0.60,
	"flag_throw_near_m": 1.5, "flag_throw_far_m": 3.0, "flag_throw_apex_m": 0.9,
	"flag_throw_hand_up_m": 1.29, "flag_throw_hand_side_m": 0.3, "flag_throw_hand_forward_m": 0.2,
	"flag_throw_land_jitter_m": 0.08, "flag_throw_hitstop_s": 0.05,
	"flag_throw_sink_m": 0.06, "flag_throw_sink_s": 0.08,
	"flag_throw_wobble_s": 0.40, "flag_throw_wobble_deg": 12.0, "flag_throw_wobble_hz": 8.0,
	"flag_throw_wobble_zeta": 0.20, "flag_throw_rest_tilt_deg": 2.0,
	"flag_throw_lean_back_deg": 9.0, "flag_throw_lean_forward_deg": 7.0, "flag_throw_recoil_s": 0.3,
	"flag_quiver_refill_s": 0.60, "flag_throw_release_grace_s": 0.10,
}


func _load_throw_tuning(mole_cfg: Dictionary) -> void:
	_flag_throw = bool(mole_cfg.get("flag_throw_enabled", false))
	_ft.clear()
	for k: String in THROW_DEFAULTS:
		_ft[k] = float(mole_cfg.get(k, THROW_DEFAULTS[k]))
	_ft["flag_quiver_bone"] = String(mole_cfg.get("flag_quiver_bone", "flag_1"))
	_ft["flag_quiver_fade_s"] = float(mole_cfg.get("flag_quiver_fade_s", 0.2))  # spec T.8.1; sin clave en board.json
	_ft["flag_quiver_rest_bone"] = String(mole_cfg.get("flag_quiver_rest_bone", "flag_4"))
	_ft["flag_throw_use_clip"] = bool(mole_cfg.get("flag_throw_use_clip", true))
	_ft["flag_throw_hand_bone"] = String(mole_cfg.get("flag_throw_hand_bone", "RightHand"))
	_ft["flag_quiver_hide_on"] = String(mole_cfg.get("flag_quiver_hide_on", "release"))


func _ftf(key: String) -> float:
	return float(_ft.get(key, THROW_DEFAULTS.get(key, 0.0)))


## T-629.7: escala del nivel para el arco (alturas y desvíos; la distancia entre Tento y la losa no se toca).
func _piece_k() -> float:
	return GameState.config.piece_scale


func is_throwing() -> bool:
	return _throw_cell != BoardModel.NO_CELL


## Momento de soltar: marca release del clip flag_throw (mole.flag_throw_marks puede moverla) o,
## sin clip, flag_throw_release_s (anticipacion procedural).
func throw_release_s() -> float:
	if animator == null or not animator.has_clip(MoleAnimator.ANIM_FLAG_THROW):
		return _ftf("flag_throw_release_s")
	var config: GameConfig = GameState.config
	var fps: float = maxf(float(config.get_int("animation", "fps", 30)), 1.0)
	var frame: float = float(MoleAnimatorTree.V5_MARK_FRAMES[MoleAnimator.ANIM_FLAG_THROW][&"release"])
	var marks: Variant = config.get_section("mole").get("flag_throw_marks")
	if marks is Dictionary and (marks as Dictionary).has("release"):
		frame = float((marks as Dictionary)["release"])
	return frame / fps


func _try_flag_throw(cell: Vector2i) -> void:
	_cancel_push()
	_finish_stick()
	_throw_cell = cell
	_throw_released = false
	throws_started += 1
	facing_deg = BoardGeometry.sector_to_heading(facing_sector)
	velocity.x = 0.0
	velocity.z = 0.0
	# Camino decidido una vez en la pulsacion (spec T.8.6): clip o procedural durante todo el lanzamiento.
	_throw_use_clip = bool(_ft.get("flag_throw_use_clip", true)) and animator != null \
			and animator.has_clip(MoleAnimator.ANIM_FLAG_THROW)
	_anticip_s = throw_release_s() if _throw_use_clip else _ftf("flag_throw_release_s")
	_lock_left_s = _anticip_s
	_throw_elapsed_s = 0.0
	_release_armed = true
	_draw_armed = true
	var clip_len: float = 0.0
	if _throw_use_clip:
		_play_anim(MoleAnimator.ANIM_FLAG_THROW)
		clip_len = _anim_length(MoleAnimator.ANIM_FLAG_THROW)
		_oneshot_left_s = clip_len
		_anticip_t = -1.0
	else:
		# PLACEHOLDER_flag_throw: sin clip, inclinacion procedural del cuerpo (atras y latigazo).
		_play_anim(MoleAnimator.ANIM_IDLE)
		_anticip_t = 0.0
	var release_cap: float = _anticip_s if clip_len <= 0.0 else minf(_anticip_s, clip_len)
	_release_deadline_s = release_cap + _ftf("flag_throw_release_grace_s")
	Events.flag_started.emit(cell, true)
	Events.mole_marker.emit(&"flag_strap")  # T-434: roce de correa, f0
	if not _throw_use_clip:
		_emit_draw_if_armed()  # sin clip no hay marca grab: sale en t=0
	# T-418 (spec T.8): la bandera se oculta en la pulsacion (o en la suelta) y reaparece con fundido.
	var hide_on: String = String(_ft.get("flag_quiver_hide_on", "release")) if _throw_use_clip else "press"
	if hide_on != "release":
		_set_quiver_flag(false)
	var refill_at: float = _ftf("flag_quiver_refill_s")
	if hide_on == "release":
		refill_at = maxf(refill_at, _anticip_s + _ftf("flag_quiver_fade_s"))
	_refill_left_s = refill_at


func _emit_draw_if_armed() -> void:
	if _draw_armed:
		_draw_armed = false
		Events.mole_marker.emit(&"flag_draw")


## Posicion mundo de la mano al soltar: hueso con clip; sin hueso o sin clip, desplazamientos de datos.
func _throw_origin() -> Vector3:
	var dir: Vector3 = BoardGeometry.heading_to_direction(facing_deg)
	if _throw_use_clip:
		var skel: Skeleton3D = _find_skeleton(_visual)
		if skel != null:
			var idx: int = skel.find_bone(String(_ft.get("flag_throw_hand_bone", "RightHand")))
			if idx >= 0:
				return (skel.global_transform * skel.get_bone_global_pose(idx)).origin
	var right: Vector3 = dir.cross(Vector3.UP).normalized()
	return global_position + Vector3.UP * _ftf("flag_throw_hand_up_m") \
			+ right * _ftf("flag_throw_hand_side_m") + dir * _ftf("flag_throw_hand_forward_m")


func _throw_release(cell: Vector2i) -> void:
	if not _release_armed or _throw_cell != cell or _throw_released:
		return
	_release_armed = false
	if flag_impact_blocked() or flag_masts == null:
		_cancel_throw()
		return
	_emit_draw_if_armed()  # la suelta llego sin grab: flag_draw justo antes, mismo frame
	_throw_released = true
	_anticip_t = -1.0
	_recoil_t = 0.0 if not _throw_use_clip else -1.0  # con clip no hay latigazo procedural
	if _throw_use_clip and String(_ft.get("flag_quiver_hide_on", "release")) == "release":
		_set_quiver_flag(false)
	var dir: Vector3 = BoardGeometry.heading_to_direction(facing_deg)
	_throw_a = _throw_origin()
	var center: Vector3 = _geometry.cell_to_world(cell)
	_throw_b = FlagThrowMath.landing(center, cell, _ftf("flag_throw_land_jitter_m") * _piece_k())
	var flat := Vector3(_throw_b.x - _throw_a.x, 0.0, _throw_b.z - _throw_a.z)
	_throw_dir = flat.normalized() if flat.length_squared() > 1e-6 else dir
	_throw_time_s = FlagThrowMath.flight_time(flat.length(), _ftf("flag_throw_near_m"), _ftf("flag_throw_far_m"),
			_ftf("flag_throw_flight_min_s"), _ftf("flag_throw_flight_max_s"))
	_throw_g = FlagThrowMath.gravity_for_apex(_throw_b.y - _throw_a.y, _ftf("flag_throw_apex_m") * _piece_k(), _throw_time_s)
	_throw_v0 = FlagThrowMath.launch_velocity(_throw_a, _throw_b, _throw_g, _throw_time_s)
	_throw_t = 0.0
	_throw_proj = flag_masts.make_projectile()
	_throw_proj.top_level = true
	flag_masts.add_child(_throw_proj)
	_throw_proj.global_transform = Transform3D(FlagThrowMath.flight_basis(_throw_v0, 0.0), _throw_a)
	_throw_proj.reset_physics_interpolation()
	Events.mole_marker.emit(&"flag_release")
	Events.mole_marker.emit(&"flag_effort")  # T-434: esfuerzo en la suelta


func _step_throw(delta: float) -> void:
	if _throw_cell != BoardModel.NO_CELL:
		_throw_elapsed_s += delta
		if _release_armed:
			if _throw_use_clip:
				if _throw_elapsed_s >= _release_deadline_s:
					throws_release_fallback += 1
					push_warning("flag_throw: release por respaldo")
					_throw_release(_throw_cell)
			elif _throw_elapsed_s >= _anticip_s:
				_throw_release(_throw_cell)
		if _refill_left_s >= 0.0:
			_refill_left_s -= delta
			if _refill_left_s <= 0.0:
				_refill_left_s = -1.0
				_set_quiver_flag(true, true)
	_step_lean(delta)
	if _throw_released and _throw_proj != null:
		_throw_t = minf(_throw_t + delta, _throw_time_s)
		_throw_proj.global_transform = Transform3D(
				FlagThrowMath.flight_basis(FlagThrowMath.velocity(_throw_v0, _throw_g, _throw_t), 0.0),
				FlagThrowMath.point(_throw_a, _throw_v0, _throw_g, _throw_t))
		if _throw_t >= _throw_time_s:
			_throw_impact()
	_step_stick(delta)


## Anticipacion procedural (sin clip): se echa atras y en la suelta da el latigazo hacia delante.
## Convenio (T-502, D-070 A): la malla mira a -Z, asi que rotation.x > 0 = torso atras (hocico sube)
## y rotation.x < 0 = torso hacia delante. Anticipacion +lean_back, recoil -lean_forward.
func _step_lean(delta: float) -> void:
	if _visual == null:
		return
	var lean: float = 0.0
	if _anticip_t >= 0.0:
		_anticip_t += delta
		lean = _ftf("flag_throw_lean_back_deg") * smoothstep(0.0, 1.0, _anticip_t / maxf(_anticip_s, 0.01))
	elif _recoil_t >= 0.0:
		_recoil_t += delta
		var k: float = _recoil_t / maxf(_ftf("flag_throw_recoil_s"), 0.01)
		if k >= 1.0:
			_recoil_t = -1.0
		else:
			lean = -_ftf("flag_throw_lean_forward_deg") * (1.0 - k) * (1.0 - k)
	_step_accel_lean(delta)
	if _secondary != null:
		_secondary.follow_body_lean(accel_lean_deg, _secondary_cfg)
	# Unico punto que escribe rotation.x: lanzamiento + aceleracion (T-505).
	_visual.rotation.x = deg_to_rad(clampf(lean + accel_lean_deg, -lean_total_max_deg, lean_total_max_deg))


## Capa procedural de aceleracion (T-505): derivada de la velocidad horizontal proyectada en el forward
## del visual (-Z), suavizada con Spring1D (T-522). Acelerar (a > 0) da X-, frenar da X+, |X| <= max.
func _step_accel_lean(delta: float) -> void:
	if delta <= 0.0:
		return
	var fwd3: Vector3 = -_visual.global_basis.z if _visual.is_inside_tree() else -_visual.basis.z
	var fwd := Vector2(fwd3.x, fwd3.z)
	if fwd.length_squared() < 0.000001:
		return
	var speed: float = Vector2(velocity.x, velocity.z).dot(fwd.normalized())
	if not _accel_primed:
		_accel_primed = true
		_accel_prev_fwd_mps = speed
		_accel_spring.reset(0.0)
		accel_lean_deg = 0.0
		return
	var cap: float = maxf(_acceleration, _deceleration) * accel_lean_cap_factor
	var raw: float = clampf((speed - _accel_prev_fwd_mps) / delta, -cap, cap)
	_step_brake_sfx(raw, _accel_prev_fwd_mps, delta)
	_accel_prev_fwd_mps = speed
	var deg: float = -raw * accel_lean_gain_deg_per_mps2
	deg = signf(deg) * maxf(absf(deg) - accel_lean_deadzone_deg, 0.0)
	_accel_spring.angular_frequency = accel_lean_spring_omega
	_accel_spring.damping_ratio = accel_lean_spring_zeta
	_accel_spring.target = clampf(deg, -accel_lean_max_deg, accel_lean_max_deg)
	accel_lean_deg = clampf(_accel_spring.step(delta), -accel_lean_max_deg, accel_lean_max_deg)


## SFX de frenazo (T-530): cooldown y retardo avanzan cada frame; dispara una vez por parada.
func _step_brake_sfx(raw: float, prev_speed: float, delta: float) -> void:
	_brake_clock_s += delta
	_brake_cooldown = maxf(_brake_cooldown - delta, 0.0)
	if _brake_delay >= 0.0:
		_brake_delay -= delta
		if _brake_delay <= 0.0:
			_brake_delay = -1.0
			Audio.play_tento_brake(_brake_pending_m)
			brake_sfx_last_time_s = _brake_clock_s
			_settle_sfx_done = true
	_step_settle(raw, prev_speed, delta)
	if raw <= -sfx_brake_decel_threshold_mps2 and prev_speed >= sfx_brake_min_speed_mps \
			and _brake_cooldown <= 0.0 and _brake_delay < 0.0:
		_brake_cooldown = sfx_brake_cooldown_s
		_brake_pending_m = clampf(prev_speed / maxf(_max_speed, 0.01), 0.0, 1.0)
		_brake_delay = maxf(sfx_brake_delay_s, 0.0001)
		# T-606: el mismo evento arma el asentamiento (con su cooldown propio).
		if settle_enabled and _settle_cooldown <= 0.0:
			_settle_armed_left = settle_arm_window_s
			_settle_sfx_done = false


## T-606: ventana de armado y lanzamiento. Lanza cuando el topo esta parado y el SFX ya sono: si para antes
## del SFX, espera a este (|t_clip - t_sfx| <= 0,02 s); si para despues, lanza al parar. Pasada la ventana, desarma.
func _step_settle(_raw: float, _prev_speed: float, delta: float) -> void:
	_settle_cooldown = maxf(_settle_cooldown - delta, 0.0)
	if _settle_armed_left < 0.0:
		return
	_settle_armed_left -= delta
	if _settle_armed_left < 0.0:
		_settle_armed_left = -1.0
		return
	if not _settle_sfx_done or _horizontal_speed() > _rest_speed:
		return
	if animator == null:
		_settle_armed_left = -1.0
		return
	if _current_anim != MoleAnimator.ANIM_IDLE and _current_anim != &"":
		return  # aun en walk/run o en una accion: espera dentro de la ventana
	_settle_armed_left = -1.0
	var m_slow: float = sfx_brake_min_speed_mps / maxf(_max_speed, 0.01)
	var k: float = clampf((_brake_pending_m - m_slow) / maxf(1.0 - m_slow, 0.0001), 0.0, 1.0)
	var weight: float = settle_weight_slow + (settle_weight_fast - settle_weight_slow) * k
	if animator.play_settle(weight):
		_settle_cooldown = settle_cooldown_s
		settle_launches += 1
		settle_last_weight = weight
		settle_last_time_s = _brake_clock_s


## T-606: corta el asentamiento con fundido y desarma. Barato si no hay nada activo.
func _cancel_settle() -> void:
	_settle_armed_left = -1.0
	if animator != null:
		animator.cancel_settle()


## Reinicio de la capa de aceleracion en el mismo frame (reentrada, T-505).
func _reset_accel_lean() -> void:
	_accel_prev_fwd_mps = 0.0
	_accel_spring.reset(0.0)
	_accel_spring.target = 0.0
	_accel_primed = false
	accel_lean_deg = 0.0
	_brake_cooldown = 0.0
	_brake_delay = -1.0
	_cancel_settle()
	_settle_cooldown = 0.0
	_settle_sfx_done = false
	if _secondary != null:
		_secondary.reset()


func _throw_impact() -> void:
	var cell: Vector2i = _throw_cell
	_free_projectile()
	_throw_cell = BoardModel.NO_CELL
	_throw_released = false
	if flag_impact_blocked() or board == null or board.get_tile_state(cell) != BoardModel.CellState.COVERED:
		return
	mast_world[cell] = _throw_b
	throws_landed += 1
	flag_impacted.emit(cell)
	Events.mole_marker.emit(&"flag_stick")
	_stick_cell = cell
	_stick_t = 0.0
	_stick_dir = _throw_dir
	# Hitstop local en tiempo real (ignora time_scale): la bandera se queda en la pose del impacto.
	_stick_hold_until_ms = Time.get_ticks_msec() + int(_ftf("flag_throw_hitstop_s") * 1000.0)
	_apply_stick_pose(0.0)


func _step_stick(delta: float) -> void:
	if _stick_cell == BoardModel.NO_CELL:
		return
	if Time.get_ticks_msec() < _stick_hold_until_ms:
		return
	_stick_t += delta
	if _stick_t >= _ftf("flag_throw_wobble_s"):
		_finish_stick()
	else:
		_apply_stick_pose(_stick_t)


func _apply_stick_pose(t: float) -> void:
	if flag_masts == null:
		return
	var deg: float = _ftf("flag_throw_rest_tilt_deg") + FlagThrowMath.wobble_deg(t, _ftf("flag_throw_wobble_deg"),
			_ftf("flag_throw_wobble_hz"), _ftf("flag_throw_wobble_zeta"), _ftf("flag_throw_wobble_s"))
	flag_masts.set_pose(_stick_cell, FlagThrowMath.planted_basis(_stick_dir, deg),
			FlagThrowMath.sink(t, _ftf("flag_throw_sink_m"), _ftf("flag_throw_sink_s")))


## Deja la bandera clavada en reposo (inclinada rest_tilt y hundida sink_m).
func _finish_stick() -> void:
	if _stick_cell == BoardModel.NO_CELL:
		return
	if flag_masts != null:
		flag_masts.set_pose(_stick_cell, FlagThrowMath.planted_basis(_stick_dir, _ftf("flag_throw_rest_tilt_deg")),
				_ftf("flag_throw_sink_m"))
	_stick_cell = BoardModel.NO_CELL


## Reinicio, derrota o victoria: nada en el aire, carcaj lleno, cuerpo recto. Reentrante.
func _cancel_throw() -> void:
	_free_projectile()
	_throw_cell = BoardModel.NO_CELL
	_throw_released = false
	_release_armed = false
	_draw_armed = false
	_throw_elapsed_s = 0.0
	_refill_left_s = -1.0
	_finish_stick()
	_anticip_t = -1.0
	_recoil_t = -1.0
	if _visual != null:
		_visual.rotation.x = 0.0
	_set_quiver_flag(true)


func _free_projectile() -> void:
	if _throw_proj != null and is_instance_valid(_throw_proj):
		_throw_proj.queue_free()
	_throw_proj = null


func has_projectile() -> bool:
	return _throw_proj != null and is_instance_valid(_throw_proj)


## Carcaj del rig (hueso quiver, flag_1..4, malla Tento_flags con skin): oculta una bandera al soltar.
func _set_quiver_flag(on: bool, fade: bool = false) -> void:
	if _ensure_quiver() == null:
		return
	if on:
		if fade:
			_quiver.set_flag_visible(String(_ft.get("flag_quiver_bone", "flag_1")), true, true)
		else:
			_quiver.show_all()
	else:
		_quiver.set_flag_visible(String(_ft.get("flag_quiver_bone", "flag_1")), false)


## Crea el modificador del carcaj (una vez) y oculta el hueso de reposo (flag_4: 3 visibles en reposo).
func _ensure_secondary() -> void:
	if _secondary != null or _visual == null:
		return
	var skel: Skeleton3D = _find_skeleton(_visual)
	if skel == null:
		return
	var sm := MoleSecondaryMotion.new()
	if sm.setup(skel, _secondary_cfg):
		_secondary = sm


func _ensure_quiver() -> QuiverModifier:
	if _quiver != null:
		return _quiver
	var skel: Skeleton3D = _find_skeleton(_visual)
	if skel == null or skel.find_bone(String(_ft.get("flag_quiver_bone", "flag_1"))) < 0:
		return null
	_quiver = QuiverModifier.new()
	_quiver.name = "QuiverModifier"
	_quiver.fade_s = _ftf("flag_quiver_fade_s")
	skel.add_child(_quiver)
	_quiver.set_rest_hidden(String(_ft.get("flag_quiver_rest_bone", "flag_4")))
	return _quiver


func quiver_visible_count() -> int:
	return _ensure_quiver().visible_count() if _ensure_quiver() != null else 0


func quiver_hidden_count() -> int:
	return _quiver.hidden_count() if _quiver != null else 0
