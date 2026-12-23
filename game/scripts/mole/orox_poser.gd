class_name OroxPoser
extends MolePlaceholderPoser
## T-164: animador de Orox (orox_block_rig.glb). Acciones (probe, flag, victory, defeat) con los tweens del
## placeholder sobre el pivote. Locomoción (T-164d, spec T-171 §2b): AnimationTree construido por código con
## StateMachine Idle/Move; dentro de Move, BlendSpace1D walk/run con sync Cyclic Mutable y un único TimeScale a
## la salida. Histéresis idle/move, permanencia mínima y detector de pasos por fase (señal `footstep`) en código.
## Sin clips reales queda el bob procedimental y, si el glb trae `walk_test`, su ciclo. Sin clip no falla.
##
## Verificado en 4.8 (test headless, T-164d): el parámetro del TimeScale es `parameters/Move/Scale/scale`;
## con Cyclic Mutable los dos hijos del BlendSpace avanzan con la misma fase y el ciclo mezclado dura
## lerp(T_walk, T_run, w) (get_current_length() devuelve la longitud de un hijo, pero pos/len da la fase
## común); el TimeScale escala una sola vez (walk a 0,5 avanza la mitad, sin duplicar el ajuste de ciclo).

## Pie que apoya (&"L" / &"R") y marcha que suena (&"walk" / &"run", por peso de run). El audio lo reproduce Mole (T-173) con Audio.play_orox_step.
signal footstep(foot: StringName, gait: StringName)
## T-309: gesto del chip con la mano izquierda (toma f8, encaje f12, clic f13; datos en orox.json).
signal chip_taken(at_frame: int)
signal chip_seated(at_frame: int)
signal chip_clicked(at_frame: int)

## Nodo que balancea al andar (el envoltorio del modelo, hijo de Pivot). Solo sin clips reales.
@export var bob_target: Node3D
@export var bob_height_m: float = 0.04
@export var bob_roll_deg: float = 3.0
@export var bob_pitch_deg: float = 4.0
## Pasos por segundo a velocidad de carrera; el ritmo escala con la velocidad (ritmo = speed * stride_hz_per_mps).
@export var stride_hz_per_mps: float = 0.9
## Clips reales de orox_block_rig.glb (T-165). Umbrales, escalas y fundidos salen de locomotion.json (T-171).
const DATA_PATH: String = "res://data/orox/locomotion.json"
## Nombres de los nodos y parámetros del AnimationTree (T-164d).
const STATE_IDLE: StringName = &"Idle"
const STATE_MOVE: StringName = &"Move"
const PARAM_PLAYBACK: String = "parameters/playback"
const PARAM_MOVING: String = "parameters/conditions/moving"
const PARAM_NOT_MOVING: String = "parameters/conditions/not_moving"
const PARAM_BLEND: String = "parameters/Move/Gait/blend_position"
const PARAM_SCALE: String = "parameters/Move/Scale/scale"
## T-184b: fase a la que llega el primer segmento tras un último pie L (justo antes del contacto R en 0,5).
const HALF_CYCLE_PHASE: float = 0.45
const GAIT_WALK: StringName = &"walk"
const GAIT_RUN: StringName = &"run"
@export var idle_clip: StringName = &"idle"
@export var walk_clip: StringName = &"walk"
@export var run_clip: StringName = &"run"
@export var walk_author_speed_mps: float = 0.97
@export var run_author_speed_mps: float = 2.25
@export var idle_enter_mps: float = 0.08
@export var idle_exit_mps: float = 0.15
## Mezcla walk/run (§2): peso de run = (v - blend_start) / (blend_end - blend_start), acotado a 0..1.
@export var blend_start_mps: float = 1.30
@export var blend_end_mps: float = 1.70
@export var walk_scale_range: Vector2 = Vector2(0.35, 1.3)
@export var run_scale_range: Vector2 = Vector2(0.75, 1.0)
@export var blend_idle_to_walk_s: float = 0.18
@export var blend_walk_to_idle_s: float = 0.25
@export var blend_run_to_idle_s: float = 0.30
## Tras un cambio idle<->Move no se permite el contrario hasta pasado este tiempo (§2).
@export var idle_min_dwell_s: float = 0.1
## Velocidad objetivo mínima con input (§3): Mole la aplica al objetivo (0 o >= este valor).
@export var min_target_speed_mps: float = 0.34
## Fases del ciclo con contacto de talón y su pie (§6).
@export var phase_contacts: PackedFloat32Array = PackedFloat32Array([0.0, 0.5])
@export var phase_contact_feet: Array[StringName] = [&"L", &"R"]
@export var footstep_min_interval_s: float = 0.12
## Peso de run a partir del cual el paso es de run (§6).
## T-184b: tope del empuje de escala y tiempo máximo que puede durar.
@export var half_cycle_push_max: float = 2.5
@export var half_cycle_timeout_s: float = 0.5
@export var footstep_run_weight_min: float = 0.5
## Respaldo sin clips reales (glb sin idle/walk/run): ciclo antiguo de la fase 1.
@export var legacy_walk_clip: StringName = &"walk_test"
@export var legacy_walk_speed_per_mps: float = 0.6

## T-164c: velocidades propias de Orox (locomotion.json). 0 = sin dato; Mole las usa en vez de las de GameConfig (Tento).
var max_speed_mps: float = 0.0
var walk_speed_mps: float = 0.0

var _speed: float = 0.0
var _frozen: bool = false  # T-274: pose congelada (derrota de pie).
var _phase: float = 0.0
var _player: AnimationPlayer
var _tree: AnimationTree
## Transición Move -> Idle: su fundido depende del peso de run al parar (§4).
var _to_idle: AnimationNodeStateMachineTransition
var _moving: bool = false
var _dwell_s: float = 1.0e6
var _run_weight: float = 0.0
## Fase de Move del último sondeo; < 0 = recién entrado (el primer sondeo cruza el contacto 0).
var _prev_phase: float = -1.0
var _since_step_s: float = 1.0e6
## BUG-003: último pie emitido y salto pendiente a fase 0,5 al reentrar en Move (el pie contrario abre el ciclo).
var _last_foot: StringName = &""
var _pending_half_cycle: bool = false
## T-184b: tiempo desde la reentrada con salto pendiente (timeout del empuje de escala).
var _half_cycle_t: float = 0.0
## Acción en curso (probe, flag...): sin pasos. < 0 = sin fin (bucles de victoria/derrota).
var _action_left_s: float = 0.0
var _chip: OroxChipGesture


func _ready() -> void:
	super._ready()
	_load_data()
	_resolve_player()


## Busca el AnimationPlayer del modelo (en juego _ready puede correr antes de que el glb tenga el suyo, L-205:
## se reintenta en cada uso). Con clips reales construye el AnimationTree la primera vez.
func _resolve_player() -> void:
	if _player != null or target == null:
		return
	_player = MoleAnimatorTree.find_animation_player(target)
	if _player == null:
		return
	for clip: StringName in [idle_clip, walk_clip, run_clip, legacy_walk_clip]:
		if _player.has_animation(clip):
			_player.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
	if has_real_clips() and is_inside_tree():
		_build_tree()


## true si el glb trae idle y al menos walk o run (§7: si falta uno se usa el otro). Sin ellos, bob procedimental.
func has_real_clips() -> bool:
	return _player != null and _player.has_animation(idle_clip) \
			and (_player.has_animation(walk_clip) or _player.has_animation(run_clip))


## AnimationTree de §2b, hijo de este nodo y avanzado a mano en _process (un solo camino en juego y en tests).
func _build_tree() -> void:
	var walk_name: StringName = walk_clip
	var run_name: StringName = run_clip
	if not _player.has_animation(walk_name):
		push_warning("OroxPoser: falta el clip '%s'; se usa '%s'" % [walk_name, run_name])
		walk_name = run_name
	elif not _player.has_animation(run_name):
		push_warning("OroxPoser: falta el clip '%s'; se usa '%s'" % [run_name, walk_name])
		run_name = walk_name
	var gait := AnimationNodeBlendSpace1D.new()
	gait.min_space = 0.0
	gait.max_space = run_author_speed_mps
	gait.blend_mode = AnimationNodeBlendSpace1D.BLEND_MODE_INTERPOLATED
	gait.sync_mode = AnimationNodeBlendSpace1D.SYNC_MODE_CYCLIC_MUTABLE
	gait.add_blend_point(_anim_node(walk_name), walk_author_speed_mps, -1, GAIT_WALK)
	gait.add_blend_point(_anim_node(run_name), run_author_speed_mps, -1, GAIT_RUN)
	var move := AnimationNodeBlendTree.new()
	move.add_node(&"Gait", gait)
	move.add_node(&"Scale", AnimationNodeTimeScale.new())
	move.connect_node(&"Scale", 0, &"Gait")
	move.connect_node(&"output", 0, &"Scale")
	var sm := AnimationNodeStateMachine.new()
	sm.add_node(STATE_IDLE, _anim_node(idle_clip))
	sm.add_node(STATE_MOVE, move)
	sm.add_transition(&"Start", STATE_IDLE, _transition(&"", 0.0))
	sm.add_transition(STATE_IDLE, STATE_MOVE, _transition(&"moving", blend_idle_to_walk_s))
	_to_idle = _transition(&"not_moving", blend_walk_to_idle_s)
	sm.add_transition(STATE_MOVE, STATE_IDLE, _to_idle)
	_tree = AnimationTree.new()
	_tree.name = &"OroxAnimationTree"
	_tree.tree_root = sm
	_tree.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	add_child(_tree)
	_tree.anim_player = _tree.get_path_to(_player)
	_tree.root_node = _tree.get_path_to(_player.get_node(_player.root_node))
	_player.stop()
	_tree.active = true
	_write_conditions()
	_tree.set(PARAM_BLEND, walk_author_speed_mps)
	_tree.set(PARAM_SCALE, 1.0)
	_tree.advance(0.0)


func _anim_node(clip: StringName) -> AnimationNodeAnimation:
	var node := AnimationNodeAnimation.new()
	node.animation = clip
	return node


func _transition(condition: StringName, xfade_s: float) -> AnimationNodeStateMachineTransition:
	var t := AnimationNodeStateMachineTransition.new()
	t.advance_mode = AnimationNodeStateMachineTransition.ADVANCE_MODE_AUTO
	t.switch_mode = AnimationNodeStateMachineTransition.SWITCH_MODE_IMMEDIATE
	t.advance_condition = condition
	t.xfade_time = xfade_s
	t.reset = true
	return t


## Lee locomotion.json (T-171); si falta, quedan los valores de los @export.
func _load_data() -> void:
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(DATA_PATH))
	if not (parsed is Dictionary):
		return
	var d: Dictionary = parsed
	max_speed_mps = float(d.get("max_speed_mps", max_speed_mps))
	walk_speed_mps = float(d.get("walk_speed_mps", walk_speed_mps))
	min_target_speed_mps = float(d.get("min_target_speed_mps", min_target_speed_mps))
	idle_min_dwell_s = float(d.get("idle_min_dwell_s", idle_min_dwell_s))
	var th: Dictionary = d.get("thresholds_mps", {})
	idle_enter_mps = float(th.get("idle_enter", idle_enter_mps))
	idle_exit_mps = float(th.get("idle_exit", idle_exit_mps))
	blend_start_mps = float(th.get("blend_start", blend_start_mps))
	blend_end_mps = float(th.get("blend_end", blend_end_mps))
	var clips: Dictionary = d.get("clips", {})
	walk_author_speed_mps = float(clips.get("walk", {}).get("author_speed_mps", walk_author_speed_mps))
	run_author_speed_mps = float(clips.get("run", {}).get("author_speed_mps", run_author_speed_mps))
	var points: Dictionary = d.get("blend_space", {}).get("points_mps", {})
	walk_author_speed_mps = float(points.get("walk", walk_author_speed_mps))
	run_author_speed_mps = float(points.get("run", run_author_speed_mps))
	var sc: Dictionary = d.get("speed_scale", {})
	var w: Dictionary = sc.get("walk", {})
	walk_scale_range = Vector2(float(w.get("min", walk_scale_range.x)), float(w.get("max", walk_scale_range.y)))
	var r: Dictionary = sc.get("run", {})
	run_scale_range = Vector2(float(r.get("min", run_scale_range.x)), float(r.get("max", run_scale_range.y)))
	var bt: Dictionary = d.get("blend_times_s", {})
	blend_idle_to_walk_s = float(bt.get("idle_to_walk", blend_idle_to_walk_s))
	blend_walk_to_idle_s = float(bt.get("walk_to_idle", blend_walk_to_idle_s))
	blend_run_to_idle_s = float(bt.get("run_to_idle", blend_run_to_idle_s))
	var fs: Dictionary = d.get("footsteps", {})
	if fs.has("phase_contacts"):
		phase_contacts = PackedFloat32Array(fs["phase_contacts"])
	if fs.has("phase_contact_feet"):
		phase_contact_feet.clear()
		for foot: Variant in fs["phase_contact_feet"]:
			phase_contact_feet.append(StringName(str(foot)))
	footstep_min_interval_s = float(fs.get("min_interval_s", footstep_min_interval_s))
	footstep_run_weight_min = float(fs.get("blend_source_weight_min", footstep_run_weight_min))


## T-173: Orox da sus propios pasos (señal footstep, por fase): Mole no usa el respaldo por distancia.
func emits_step_markers() -> bool:
	return true


# --- Funciones puras (testeables sin árbol) -----------------------------------------------

## Peso de run para una velocidad (§2): 0 hasta blend_start, 1 desde blend_end.
func run_weight_for_speed(speed_mps: float) -> float:
	return clampf((speed_mps - blend_start_mps) / maxf(blend_end_mps - blend_start_mps, 0.001), 0.0, 1.0)


## Entrada del BlendSpace1D (§2b, blend_space.input_mapping).
func blend_position_for_speed(speed_mps: float) -> float:
	return lerpf(walk_author_speed_mps, run_author_speed_mps, run_weight_for_speed(speed_mps))


## TimeScale único (§3): v / v_autor(w), acotado entre los topes de walk y run interpolados por w.
func time_scale_for_speed(speed_mps: float) -> float:
	var w: float = run_weight_for_speed(speed_mps)
	var lo: float = lerpf(walk_scale_range.x, run_scale_range.x, w)
	var hi: float = lerpf(walk_scale_range.y, run_scale_range.y, w)
	return clampf(speed_mps / lerpf(walk_author_speed_mps, run_author_speed_mps, w), lo, hi)


## Histéresis idle/Move (§2): entra en Move por encima de idle_exit y vuelve a idle por debajo de idle_enter.
func moving_for_speed(speed_mps: float, moving: bool) -> bool:
	return speed_mps >= idle_enter_mps if moving else speed_mps > idle_exit_mps


## Cuantiza la velocidad objetivo (§3): 0 se queda en 0; cualquier otra nunca por debajo de min_target_speed_mps.
func quantize_target_speed(speed_mps: float) -> float:
	if speed_mps <= 0.0:
		return 0.0
	return maxf(speed_mps, min_target_speed_mps)


## Índices de contacto que cruza la fase al pasar de `prev` a `cur` (0..1). prev > cur = vuelta del bucle.
func crossed_contacts(prev: float, cur: float) -> Array[int]:
	var out: Array[int] = []
	for i: int in phase_contacts.size():
		var c: float = phase_contacts[i]
		var crossed: bool = (prev < c and c <= cur) if prev <= cur else (c > prev or c <= cur)
		if crossed:
			out.append(i)
	return out


# --- Estado ---------------------------------------------------------------------------------

## true si el árbol está en Move (histéresis aplicada).
func is_moving() -> bool:
	return _moving


func get_run_weight() -> float:
	return _run_weight


func get_tree_node() -> AnimationTree:
	return _tree


## Fase 0..1 del ciclo de Move (-1 si no está en Move o no hay árbol).
func get_move_phase() -> float:
	if _tree == null:
		return -1.0
	var pb: AnimationNodeStateMachinePlayback = _tree.get(PARAM_PLAYBACK)
	if pb == null or pb.get_current_node() != STATE_MOVE:
		return -1.0
	var length: float = pb.get_current_length()
	if length <= 0.0:
		return -1.0
	return fposmod(pb.get_current_play_position() / length, 1.0)


func play(anim: StringName) -> void:
	if anim == ANIM_IDLE or anim == ANIM_WALK or anim == ANIM_RUN:
		_action_left_s = 0.0
		return
	_frozen = false
	_action_left_s = get_length(anim)
	if _action_left_s <= 0.0:
		_action_left_s = -1.0
	super.play(anim)


func set_locomotion_speed(speed_mps: float) -> void:
	_speed = speed_mps
	_resolve_player()
	if _player == null:
		return
	if has_real_clips():
		if _tree == null:
			_resolve_tree()
		if _tree == null:
			return
		_update_tree_inputs(speed_mps)
		return
	if not _player.has_animation(legacy_walk_clip):
		return
	if speed_mps > idle_enter_mps:
		if _player.current_animation != legacy_walk_clip or not _player.is_playing():
			_player.play(legacy_walk_clip)
		_player.speed_scale = speed_mps * legacy_walk_speed_per_mps
	elif _player.is_playing():
		_player.stop()


## El player apareció antes de que este nodo entrase en el árbol: se construye ahora.
func _resolve_tree() -> void:
	if _tree == null and has_real_clips() and is_inside_tree():
		_build_tree()


func _update_tree_inputs(speed_mps: float) -> void:
	_run_weight = run_weight_for_speed(speed_mps)
	var want: bool = moving_for_speed(speed_mps, _moving)
	if want != _moving and _dwell_s >= idle_min_dwell_s:
		_moving = want
		_dwell_s = 0.0
		if _moving:
			_prev_phase = -1.0
			_pending_half_cycle = _last_foot == &"L"
			_half_cycle_t = 0.0
		else:
			_pending_half_cycle = false
		_write_conditions()
	_tree.set(PARAM_BLEND, blend_position_for_speed(speed_mps))
	var base_scale: float = time_scale_for_speed(speed_mps)
	_tree.set(PARAM_SCALE, maxf(base_scale, half_cycle_push_scale()) if _pending_half_cycle else base_scale)


func _write_conditions() -> void:
	if not _moving and _to_idle != null:
		_to_idle.xfade_time = blend_run_to_idle_s if _run_weight >= footstep_run_weight_min else blend_walk_to_idle_s
	_tree.set(PARAM_MOVING, _moving)
	_tree.set(PARAM_NOT_MOVING, not _moving)


## Avanza el árbol, la permanencia y el detector de pasos. _process la llama; los tests, a mano.
func advance(delta: float) -> void:
	if _frozen:
		return
	if _chip != null:
		_chip.step(delta)
	_dwell_s += delta
	_since_step_s += delta
	if _action_left_s > 0.0:
		_action_left_s = maxf(_action_left_s - delta, 0.0)
	if _tree == null:
		return
	if not _root_node_valid():
		return
	_tree.advance(delta)
	_poll_footsteps()
	_update_half_cycle(delta)


## BUG-004: no se avanza el árbol si su root_node no resuelve (el modelo aún no está en el árbol o fue sustituido).
func _root_node_valid() -> bool:
	if _player == null or not is_instance_valid(_player) or not _player.is_inside_tree() or not _tree.is_inside_tree():
		return false
	var root: Node = _player.get_node_or_null(_player.root_node)
	if root == null:
		return false
	var want: NodePath = _tree.get_path_to(root)
	if _tree.root_node != want:
		_tree.root_node = want
		_tree.anim_player = _tree.get_path_to(_player)
	return true


## T-184b (BUG-003): escala de empuje para llegar a fase 0,45 en lo que dura el fundido Idle->Move
## (0,45 * longitud del ciclo / xfade), con tope. Sustituye al advance() de golpe, que consumía el fundido en 1 frame.
func half_cycle_push_scale() -> float:
	var walk_len: float = _clip_length(walk_clip, run_clip)
	var run_len: float = _clip_length(run_clip, walk_clip)
	var length: float = lerpf(walk_len, run_len, _run_weight)
	if length <= 0.0:
		return 0.0
	return minf(HALF_CYCLE_PHASE * length / maxf(blend_idle_to_walk_s, 0.001), half_cycle_push_max)


func _clip_length(clip: StringName, fallback: StringName) -> float:
	if _player == null:
		return 0.0
	if _player.has_animation(clip):
		return _player.get_animation(clip).length
	return _player.get_animation(fallback).length if _player.has_animation(fallback) else 0.0


## Apaga el empuje al llegar a fase >= 0,45, al salir de Move o por timeout.
func _update_half_cycle(delta: float) -> void:
	if not _pending_half_cycle:
		return
	_half_cycle_t += delta
	var phase: float = get_move_phase()
	if not _moving or phase >= HALF_CYCLE_PHASE or _half_cycle_t >= half_cycle_timeout_s:
		_pending_half_cycle = false


func _poll_footsteps() -> void:
	var phase: float = get_move_phase()
	if not _moving or phase < 0.0 or _action_left_s != 0.0:
		_prev_phase = -1.0 if phase < 0.0 else phase
		return
	var hits: Array[int] = crossed_contacts(_prev_phase, phase)
	_prev_phase = phase
	if _pending_half_cycle:
		# Durante el empuje el primer paso es el contacto 0,5 (pie opuesto): no suena el contacto de fase 0.
		hits = hits.filter(func(i: int) -> bool: return phase_contacts[i] > HALF_CYCLE_PHASE)
	if hits.is_empty() or _since_step_s < footstep_min_interval_s:
		return
	# Con un salto anómalo de fase podrían cruzarse dos contactos a la vez: suena solo el último.
	var i: int = hits[hits.size() - 1]
	_since_step_s = 0.0
	var foot: StringName = phase_contact_feet[i] if i < phase_contact_feet.size() else &"L"
	_last_foot = foot
	footstep.emit(foot, GAIT_RUN if _run_weight >= footstep_run_weight_min else GAIT_WALK)


## T-309: gesto del chip. kind = OroxChipGesture.KIND_TAKE o KIND_MOUNT. Devuelve false, sin aviso, si el modelo
## no trae el clip (glb v3 pendiente). Repetible: cada llamada reinicia el reloj de eventos. Con árbol activo
## solo salen las señales; la mezcla del clip con el árbol se cierra al meter el glb v3 (T-273.4).
func play_chip_gesture(kind: StringName) -> bool:
	_resolve_player()
	_ensure_chip_gesture()
	if not _chip.begin(kind, _player):
		return false
	if _tree == null and _player != null:
		_player.stop()
		_player.play(_chip.clip_for(kind))
	return true


## T-273.4b: AnimationPlayer del modelo (null si el glb aun no esta) para que OroxChipDelivery pregunte por los clips.
func chip_player() -> AnimationPlayer:
	_resolve_player()
	return _player


## T-273.4b: reproduce el clip del gesto SIN reloj propio (lo lleva OroxChipDelivery). Con arbol, lo apaga mientras dura
## el gesto. false sin aviso si falta el clip. end_chip_clip() devuelve el control al arbol (reentrante).
func play_chip_clip(clip: StringName) -> bool:
	_resolve_player()
	if _player == null or not _player.has_animation(clip):
		return false
	_player.get_animation(clip).loop_mode = Animation.LOOP_NONE
	if _tree != null:
		_tree.active = false
	_player.stop()
	_player.play(clip)
	return true


func end_chip_clip() -> void:
	if _player != null:
		_player.stop()
	if _tree != null and not _tree.active:
		_tree.active = true
		_tree.advance(0.0)


func chip_gesture() -> OroxChipGesture:
	_ensure_chip_gesture()
	return _chip


func _ensure_chip_gesture() -> void:
	if _chip != null:
		return
	_chip = OroxChipGesture.load_from_file()
	_chip.chip_taken.connect(_on_chip_taken)
	_chip.chip_seated.connect(_on_chip_seated)
	_chip.chip_clicked.connect(_on_chip_clicked)


func _on_chip_taken(f: int) -> void:
	chip_taken.emit(f)


func _on_chip_seated(f: int) -> void:
	chip_seated.emit(f)


func _on_chip_clicked(f: int) -> void:
	chip_clicked.emit(f)


## T-274: Orox NO cae. Deja el esqueleto en la pose del impacto: el árbol y la permanencia dejan de avanzar.
func freeze_pose() -> void:
	_frozen = true
	super.freeze_pose()


func snap_to_rest() -> void:
	_frozen = false
	if _chip != null:
		_chip.cancel()
	super.snap_to_rest()
	_speed = 0.0
	_phase = 0.0
	_action_left_s = 0.0
	_moving = false
	_dwell_s = idle_min_dwell_s
	_prev_phase = -1.0
	_last_foot = &""
	_pending_half_cycle = false
	_half_cycle_t = 0.0
	_apply_bob(0.0)
	_resolve_player()
	if _player == null:
		return
	if has_real_clips():
		_resolve_tree()
		if _tree == null:
			return
		_write_conditions()
		var pb: AnimationNodeStateMachinePlayback = _tree.get(PARAM_PLAYBACK)
		pb.start(STATE_IDLE, true)
		_tree.advance(0.0)
	elif _player.is_playing():
		_player.stop()


func _process(delta: float) -> void:
	advance(delta)
	if bob_target == null or has_real_clips():
		return
	if _speed > 0.05:
		_phase += delta * _speed * stride_hz_per_mps * TAU
		_apply_bob(minf(_speed / 2.0, 1.0))
	elif absf(bob_target.position.y) > 0.0005 or absf(bob_target.rotation.z) > 0.0005:
		_phase = 0.0
		_apply_bob(0.0)


func _apply_bob(amount: float) -> void:
	if bob_target == null:
		return
	bob_target.position = Vector3(0.0, absf(sin(_phase)) * bob_height_m * amount, 0.0)
	bob_target.rotation = Vector3(deg_to_rad(bob_pitch_deg) * amount, 0.0, sin(_phase) * deg_to_rad(bob_roll_deg) * amount)
