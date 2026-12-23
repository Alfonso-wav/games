class_name MoleAnimatorTree
extends MoleAnimator
## Implementación de MoleAnimator con AnimationTree (T-021.E7) para el modelo con esqueleto.
## Crea el árbol en código a partir de board.json v3 (GameConfig): ningún tiempo vive aquí.
##
## Árbol (nombres de la API 4.8, plans/T-021-api-4.8.md):
##   StateMachine: Start → Locomotion; Locomotion → victory / defeat (end_state_xfade_s);
##                 victory → victory_loop y defeat → defeat_loop (At End, sin fundido).
##   Locomotion (BlendTree):
##     idle ─────────────────────────────┐
##     Gait (BlendSpace1D walk/run) → GaitScale (TimeScale) ─ Move (Blend2) ─ action (OneShot) → output
##     probe / flag → ActionSelect (Transition) ──────────────────────────────┘ (entrada «shot»)
##
## Por qué idle no está dentro del BlendSpace1D de walk/run: con sync_mode CYCLIC_MUTABLE el motor
## sincroniza todas las entradas a un ciclo = media de longitudes ponderada por peso (medido en 4.8).
## Con idle (3 s) dentro, a 0,6 m/s walk iría a 0,36x. Por eso idle entra por un Blend2 (sin
## sincronía) y solo walk/run comparten fase (contact con contact, spec §6.5).
##
## Marcas (impact, plant, step_l, step_r): se leen de board.json (sección animation y los
## *_impact_delay_s de character, redondeados a frames de 30 fps como dice la spec §14) y se
## detectan cuando el cabezal de cada clip cruza su tiempo (parámetro current_position del nodo).
## No se usan pistas de método: en una mezcla dispararían walk y run a la vez (la spec pide que
## solo suene el clip dominante), exigirían inyectarlas en el glb al importar y duplicarían los
## frames que ya están en datos. Así, cambiar un frame en board.json no pide reimportar.

const STATE_LOCOMOTION: StringName = &"Locomotion"
## T-049p2: estado de los clips de cine que no son de la spec (cine_lying). Su AnimationNodeAnimation
## cambia de clip en play(); vuelve a Locomotion con snap_to_rest como victory/defeat.
const STATE_CINE: StringName = &"Cine"
## Nombre de la marca de cada footstep del clip, por orden de frame (spec §14: contact f0 = pie izquierdo).
const STEP_MARKERS: Array[StringName] = [MARKER_STEP_L, MARKER_STEP_R]
## Marcas opcionales de walk/run: animation.<clip>_<clave>_frame → marca (no son pasos).
const OPTIONAL_MARKER_KEYS: Dictionary[String, StringName] = {
	"drag_start": MARKER_DRAG,
	"stick_plant": MARKER_STICK_PLANT,
}
## T-037.A14r: marcas por lista de frames: clave de animation → [clip, marca]. Solo en victory y defeat_loop.
const LIST_MARKER_KEYS: Dictionary[String, Array] = {
	"victory_hit_frames": [ANIM_VICTORY, MARKER_VICTORY_HIT],
}
## Marcas que el animador retransmite además en Events.mole_marker (las oye Audio).
const EVENT_MARKERS: Array[StringName] = [MARKER_VICTORY_HIT]
## Clips que solo se sondean mientras emiten (probe, flag, victory, defeat_loop).
const GATED_CLIPS: Array[StringName] = [ANIM_PROBE, ANIM_FLAG, ANIM_FLAG_V5, ANIM_FLAG_THROW, ANIM_UNFLAG, ANIM_VICTORY, ANIM_DEFEAT_LOOP]
## T-037.A14oo: clips de acción cuyas marcas salen TODAS por Events.mole_marker (en flag_v5 y unflag también plant).
const EVENT_CLIPS: Array[StringName] = [ANIM_FLAG_V5, ANIM_FLAG_THROW, ANIM_UNFLAG]
## Marcas por defecto (frame a 30 fps) de flag_v5 y unflag; mole.flag_v5_marks / mole.unflag_marks las sobrescriben.
const V5_MARK_FRAMES: Dictionary[StringName, Dictionary] = {
	ANIM_FLAG_V5: {&"collar": 2, &"banner": 3, &"plant": 4, &"release": 5},
	ANIM_UNFLAG: {&"grab": 3, &"stow": 13},
	# T-392.1: clip de 16 f, release f7 (spec T-003 v2.7, opcion A); mole.flag_throw_marks la mueve ±2 f.
	ANIM_FLAG_THROW: {&"grab": 3, &"release": 7},
}
const V5_MARK_KEYS: Dictionary[StringName, String] = {ANIM_FLAG_V5: "flag_v5_marks", ANIM_UNFLAG: "unflag_marks",
		ANIM_FLAG_THROW: "flag_throw_marks"}
## Estados de los que sale el reinicio (board_reset) cuando animation.reset_xfade_s > 0.
const END_STATES: Array[StringName] = [ANIM_VICTORY, ANIM_VICTORY_LOOP, ANIM_DEFEAT, ANIM_DEFEAT_LOOP, STATE_CINE]
## Clips que el respaldo anima en el pivote además de los suplentes (lo devuelve al reposo al moverse).
const LOCOMOTION_CLIPS: Array[StringName] = [ANIM_IDLE, ANIM_WALK, ANIM_RUN]
## Clips de bucle de la spec §14: un suplente de estos se crea con LOOP_LINEAR.
const LOOPED_CLIPS: Array[StringName] = [ANIM_IDLE, ANIM_WALK, ANIM_RUN, ANIM_VICTORY_LOOP, ANIM_DEFEAT_LOOP]
## Clave de board.json (sección animation) con la longitud en frames de los clips de ciclo; el resto
## usa «<clip>_frames» (revisión T-021.E15 R2).
const CLIP_FRAMES_KEYS: Dictionary[StringName, String] = {
	ANIM_WALK: "walk_cycle_frames",
	ANIM_RUN: "run_cycle_frames",
}

# Rutas de parámetros como StringName (T-014 F5): _tree.get/set no las convierte en cada frame.
const P_PLAYBACK: StringName = &"parameters/playback"
const P_GAIT_BLEND: StringName = &"parameters/Locomotion/Gait/blend_position"
const P_GAIT_SCALE: StringName = &"parameters/Locomotion/GaitScale/scale"
const P_MOVE_AMOUNT: StringName = &"parameters/Locomotion/Move/blend_amount"
const P_ACTION_SELECT: StringName = &"parameters/Locomotion/ActionSelect/transition_request"
const P_ACTION_REQUEST: StringName = &"parameters/Locomotion/action/request"
const P_ACTION_ACTIVE: StringName = &"parameters/Locomotion/action/active"
## T-606: asentamiento al frenar (T-599). Add2 `settle` (peso = add_amount) sobre un OneShot BLEND neutro -> clip.
const P_SETTLE_AMOUNT: StringName = &"parameters/Locomotion/settle/add_amount"
const P_SETTLE_REQUEST: StringName = &"parameters/Locomotion/settle_shot/request"
const P_SETTLE_ACTIVE: StringName = &"parameters/Locomotion/settle_shot/active"
const P_SETTLE_SUB: StringName = &"parameters/Locomotion/settle_delta/sub_amount"
## Huesos de la capa de asentamiento (spec T-599 §1, lista validada en T-602): pelvis, columna, pierna mala y brazo derecho.
const SETTLE_BONES: Array[String] = ["Hips", "Spine", "Chest", "LeftUpperLeg", "LeftLowerLeg", "LeftFoot",
		"RightUpperLeg", "RightLowerLeg", "RightFoot", "RightUpperArm", "RightLowerArm", "RightHand"]
## Cabezal de cada clip con marcas (los puntos del BlendSpace1D llevan el nombre del clip).
const P_CLIP_POSITION: Dictionary[StringName, StringName] = {
	ANIM_WALK: &"parameters/Locomotion/Gait/walk/current_position",
	ANIM_RUN: &"parameters/Locomotion/Gait/run/current_position",
	ANIM_PROBE: &"parameters/Locomotion/probe/current_position",
	ANIM_FLAG: &"parameters/Locomotion/flag/current_position",
	ANIM_FLAG_V5: &"parameters/Locomotion/flag_v5/current_position",
	ANIM_UNFLAG: &"parameters/Locomotion/unflag/current_position",
	ANIM_FLAG_THROW: &"parameters/Locomotion/flag_throw/current_position",
	# T-037.A14r: nodos de la StateMachine (victory, defeat_loop).
	ANIM_VICTORY: &"parameters/victory/current_position",
	ANIM_DEFEAT_LOOP: &"parameters/defeat_loop/current_position",
}

## AnimationPlayer del modelo (glb): solo aporta la librería de clips; el árbol es quien mezcla.
## Vacío = el primero que haya bajo target (Visual/Pivot/Model en mole.tscn): en E8 basta con cambiar
## el script de Visual/Animator y sustituir el modelo (T-014b).
@export var animation_player: AnimationPlayer
@export_group("Biblioteca provisional")
## Velocidad de autor del clip walk de ESTA biblioteca, si no es la de board.json (L-017). 0 = la de
## los datos. Solo para clips de librería provisionales (UAL Walk ≈ 0,33 m/s, A12a §7); con los clips
## propios se deja a 0.
@export var walk_author_speed_override_mps: float = 0.0
## T-622 (BUG-001): cambio maximo por segundo del peso Move (marcha <-> reposo). Parar en seco hacia saltar
## la mano derecha ~99 deg en 1 frame; 6 = 0,17 s de 1 a 0. 0 = sin limite.
@export var move_amount_ramp_per_s: float = 6.0
## T-624.3 (S1): cambio maximo por segundo del peso Move al ARRANCAR (reposo -> marcha). Sin rampa, la pose de f0 de
## walk_limp saltaba hasta 37 deg en 2 frames (mano derecha). 7 = 0,14 s de 0 a 1. 0 = inmediato.
@export var move_amount_ramp_up_per_s: float = 7.0
## T-624.3 (S4): cambio maximo por segundo de blend_position, en fraccion del tramo walk..run (7 = 0,14 s de
## walk puro a run puro). Sin ello, el pie saltaba 13-21 deg al cambiar de marcha. 0 = inmediato.
@export var gait_blend_ramp_per_s: float = 7.0
## Idem para run (UAL Jog_Fwd ≈ 1,95 m/s). 0 = la de los datos.
@export var run_author_speed_override_mps: float = 0.0
@export_group("Clips provisionales")
## Clip de la spec → clip del glb que lo sustituye mientras el glb no lo traiga (T-021.E6:
## idle → idle_grip). Solo se usa si el glb no tiene ya un clip con el nombre de la spec, así que
## cuando llegue el clip propio gana él sin tocar la escena.
@export var clip_aliases: Dictionary[StringName, StringName] = {}
## T-037.A6i: escena (glb) con clips hechos sobre el MISMO esqueleto que el modelo (mismos nombres
## de nodo y hueso, p. ej. tento_v2_limp_test.glb). Solo aporta clips: su malla no se usa.
@export var clip_source: PackedScene
## Clip de la spec → clip de clip_source que lo SUSTITUYE aunque el glb del modelo ya lo traiga
## (idle → idle_limp, walk → walk_limp_slow, run → walk_limp). Los de bucle quedan en LOOP_LINEAR.
@export var clip_overrides: Dictionary[StringName, StringName] = {}
## Animador de respaldo (MolePlaceholderPoser sobre el pivote) para los clips de la spec que el glb
## aún no trae (probe, flag, victory, defeat…). Vacío = sin respaldo: un clip que falte es un error.
@export var fallback_animator: MoleAnimator
## T-274: pose congelada (derrota de Orox de pie); el árbol no avanza.
var _frozen: bool = false
## T-625.3: play_settle pidio FIRE y el arbol aun no lo ha consumido.
var _settle_pending: bool = false
## Pose del cuerpo mientras suena un clip de respaldo: el árbol necesita un clip con pistas para que
## avance su cabezal y salten las marcas (L-015). Su longitud sale de animation.<clip>_frames. Si el
## glb ya no lo trae (llegó el idle propio), se usa idle (revisión T-021.E15 R1).
@export var stand_in_clip: StringName = &"idle_grip"
@export_group("")

var _tree: AnimationTree
var _playback: AnimationNodeStateMachinePlayback
var _speed: float = 0.0
## Objetivo y valor actual del peso Move (T-622: limita el cambio por segundo, ver move_amount_ramp_per_s).
var _move_target: float = 0.0
var _move_current: float = 0.0
## T-624.3: objetivo y valor actual de blend_position (ver gait_blend_ramp_per_s).
var _blend_target: float = 0.0
var _blend_current: float = 0.0
var _action: StringName = &""
# Tuning (board.json y longitudes de los clips, en setup).
var _gait: MoleGait = MoleGait.new()
var _walk_run_threshold: float = 2.1
var _reset_xfade_s: float = 0.0
## clip → [{time, name}] ordenadas por tiempo.
var _markers: Dictionary[StringName, Array] = {}
## clip → posición del cabezal en el último sondeo.
var _prev_position: Dictionary[StringName, float] = {}
## Clips de la spec que suplen stand_in_clip + fallback_animator (T-021.E6).
var _stubbed: Array[StringName] = []
## T-045h: último estado emitido por state_changed.
var _last_state: StringName = &""


func _ready() -> void:
	# Sin animation_player ni target no hace nada: los tests montan el árbol a mano con setup().
	if _tree != null or (animation_player == null and target == null):
		return
	if animation_player == null:
		animation_player = find_animation_player(target)
		if animation_player == null:
			push_error("MoleAnimatorTree: no hay AnimationPlayer bajo %s" % target.get_path())
			return
	setup(GameState.config, animation_player)


## Primer AnimationPlayer bajo root (incluidos los hijos de una instancia de glb), o null.
static func find_animation_player(root: Node) -> AnimationPlayer:
	if root == null:
		return null
	var found: Array[Node] = root.find_children("*", "AnimationPlayer", true, false)
	return found[0] as AnimationPlayer if not found.is_empty() else null


func _process(delta: float) -> void:
	if _tree != null and not _frozen:
		advance(delta)


## T-274: congela la pose (el árbol deja de avanzar). play() y snap_to_rest() la sueltan.
func freeze_pose() -> void:
	_frozen = true
	if fallback_animator != null:
		fallback_animator.freeze_pose()


## T-284: dispara la acción y congela el árbol en la marca `marker` del clip (p. ej. impact de probe).
## Avance directo del AnimationTree (sin pasar por advance(): no emite la marca ni sonidos) + sondeo
## sincronizado + freeze_pose(). Reentrada: play(), snap_to_rest() y _reset_now() sueltan _frozen.
func play_frozen(anim: StringName, marker: StringName) -> void:
	play(anim)
	if _tree == null:
		return
	_tree.advance(marker_time(anim, marker))
	# El mezclador escribe el esqueleto con un avance de retraso: la pasada de delta 0 deja visible la pose de la marca.
	_tree.advance(0.0)
	_sync_positions()
	freeze_pose()


## Segundo de la marca `marker` en el clip (0 si no existe).
func marker_time(anim: StringName, marker: StringName) -> float:
	for m: Dictionary in _markers.get(anim, []):
		if m["name"] == marker:
			return float(m["time"])
	return 0.0


# --- Montaje ---------------------------------------------------------------------------------

## Crea el AnimationTree hijo con el árbol de build_tree_root y lo deja en reposo. Lo llama _ready
## en juego; los tests lo llaman a mano (en el editor _ready no corre).
func setup(config: GameConfig, player: AnimationPlayer) -> void:
	animation_player = player
	_prepare_clips(config, player)
	_read_tuning(config, player)
	_markers = marker_table(config)
	_tree = AnimationTree.new()
	_tree.name = "AnimationTree"
	# Manual: el animador avanza el árbol y sondea las marcas justo después, en el mismo frame.
	_tree.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	_tree.tree_root = build_tree_root(config)
	add_child(_tree)
	_tree.anim_player = _tree.get_path_to(player)
	_tree.root_node = _tree.get_path_to(player.get_node(player.root_node))
	_apply_settle_filter(player)
	# T-625.3: Sub2 resta el idle entero (delta settle - idle).
	_tree.set(P_SETTLE_SUB, 1.0)
	_tree.active = true
	_playback = _tree.get(P_PLAYBACK) as AnimationNodeStateMachinePlayback
	set_locomotion_speed(0.0, true)
	_reset_now()


## Árbol completo desde los datos. Público para inspección (Q3) y para guardarlo como .tres si
## hiciera falta.
static func build_tree_root(config: GameConfig) -> AnimationNodeStateMachine:
	var machine := AnimationNodeStateMachine.new()
	machine.add_node(STATE_LOCOMOTION, _build_locomotion(config), Vector2(300, 100))
	var start_transition := AnimationNodeStateMachineTransition.new()
	start_transition.advance_mode = AnimationNodeStateMachineTransition.ADVANCE_MODE_AUTO
	machine.add_transition(&"Start", STATE_LOCOMOTION, start_transition)
	var xfade: float = config.get_float("animation", "end_state_xfade_s", 0.15)
	var row: int = 0
	for pair: Array in [[ANIM_VICTORY, ANIM_VICTORY_LOOP], [ANIM_DEFEAT, ANIM_DEFEAT_LOOP]]:
		machine.add_node(pair[0], _clip_node(pair[0]), Vector2(550, row * 150))
		machine.add_node(pair[1], _clip_node(pair[1]), Vector2(800, row * 150))
		var enter := AnimationNodeStateMachineTransition.new()
		enter.xfade_time = xfade
		enter.switch_mode = AnimationNodeStateMachineTransition.SWITCH_MODE_IMMEDIATE
		machine.add_transition(STATE_LOCOMOTION, pair[0], enter)
		var chain := AnimationNodeStateMachineTransition.new()
		chain.xfade_time = 0.0
		chain.switch_mode = AnimationNodeStateMachineTransition.SWITCH_MODE_AT_END
		chain.advance_mode = AnimationNodeStateMachineTransition.ADVANCE_MODE_AUTO
		machine.add_transition(pair[0], pair[1], chain)
		row += 1
	# T-049p2: el clip lo pone play() antes de entrar (start); idle es solo el valor inicial.
	machine.add_node(STATE_CINE, _clip_node(ANIM_IDLE), Vector2(550, row * 150))
	# Reinicio con fundido (solo si animation.reset_xfade_s > 0; la spec §14 pide 0 = instantáneo y
	# entonces snap_to_rest no viaja: salta). ENABLED = solo los usa travel, nunca avanzan solos.
	var reset_xfade: float = config.get_float("animation", "reset_xfade_s", 0.0)
	for state: StringName in END_STATES:
		var back := AnimationNodeStateMachineTransition.new()
		back.xfade_time = reset_xfade
		back.switch_mode = AnimationNodeStateMachineTransition.SWITCH_MODE_IMMEDIATE
		back.advance_mode = AnimationNodeStateMachineTransition.ADVANCE_MODE_ENABLED
		machine.add_transition(state, STATE_LOCOMOTION, back)
	return machine


## Marcas por clip desde board.json: footsteps de walk/run por frame; impact y plant en
## round(delay × fps) (spec §14).
static func marker_table(config: GameConfig) -> Dictionary[StringName, Array]:
	var fps: float = float(config.get_int("animation", "fps", 30))
	var table: Dictionary[StringName, Array] = {}
	for clip: StringName in [ANIM_WALK, ANIM_RUN]:
		var frames: Array = config.get_section("animation").get("%s_footstep_frames" % clip, [])
		var list: Array = []
		for i: int in frames.size():
			list.append({"time": float(frames[i]) / fps, "name": STEP_MARKERS[i % STEP_MARKERS.size()]})
		# Marcas opcionales de un solo frame (L-082: get_section, no get_value). Spec 2.0 V.3 (T-037.A6i):
		# drag_start de la cojera. T-037.A6g: stick_plant (la vara apoya); sin ella la vara va con step_bad.
		for key: String in OPTIONAL_MARKER_KEYS:
			var frame: Variant = config.get_section("animation").get("%s_%s_frame" % [clip, key])
			if frame != null:
				list.append({"time": float(frame) / fps, "name": OPTIONAL_MARKER_KEYS[key]})
		list.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a["time"] < b["time"])
		table[clip] = list
	var impact_frame: float = roundf(config.get_float("character", "probe_impact_delay_s", 0.1) * fps)
	var plant_frame: float = roundf(config.get_float("character", "flag_impact_delay_s", 0.12) * fps)
	for key: String in LIST_MARKER_KEYS:
		var frames: Variant = config.get_section("animation").get(key)
		if frames is Array:
			var pair: Array = LIST_MARKER_KEYS[key]
			var marks: Array = []
			for frame: Variant in frames:
				marks.append({"time": float(frame) / fps, "name": pair[1]})
			marks.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a["time"] < b["time"])
			table[pair[0]] = marks
	table[ANIM_PROBE] = [{"time": impact_frame / fps, "name": MARKER_IMPACT}]
	table[ANIM_FLAG] = [{"time": plant_frame / fps, "name": MARKER_PLANT}]
	var mole_cfg: Dictionary = config.get_section("mole")
	for clip: StringName in V5_MARK_FRAMES:
		var frames_v5: Dictionary = (V5_MARK_FRAMES[clip] as Dictionary).duplicate()
		var override: Variant = mole_cfg.get(V5_MARK_KEYS[clip])
		if override is Dictionary:
			for k: Variant in (override as Dictionary):
				frames_v5[StringName(String(k))] = (override as Dictionary)[k]
		var list_v5: Array = []
		for name_v5: Variant in frames_v5:
			list_v5.append({"time": float(frames_v5[name_v5]) / fps, "name": StringName(String(name_v5))})
		list_v5.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a["time"] < b["time"])
		table[clip] = list_v5
	return table


# --- Velocidad (spec §6.5) --------------------------------------------------------------------

## Las cuentas (punto del BlendSpace, peso idle/marcha y TimeScale con la velocidad de autor separada,
## L-017) están en MoleGait. Esta es la que usa el animador: datos + longitudes reales de los clips.
func get_gait() -> MoleGait:
	return _gait


# --- Interfaz MoleAnimator --------------------------------------------------------------------

func play(anim: StringName) -> void:
	if _tree == null:
		return
	_frozen = false
	# Respaldo (T-021.E6): anima el pivote en los clips suplentes y lo devuelve al reposo al moverse.
	# Solo si el árbol acepta la acción (revisión T-021.E15 B2): probe y flag fuera de Locomotion
	# (en victoria o derrota) el árbol los ignora, y el respaldo tampoco debe hacer el gesto.
	var accepted: bool = not (anim in [ANIM_PROBE, ANIM_FLAG, ANIM_FLAG_V5, ANIM_FLAG_THROW, ANIM_UNFLAG] and get_current_state() != STATE_LOCOMOTION)
	if fallback_animator != null and not _stubbed.is_empty() and accepted \
			and (anim in _stubbed or anim in LOCOMOTION_CLIPS):
		fallback_animator.play(anim)
	match anim:
		ANIM_IDLE, ANIM_WALK, ANIM_RUN:
			_play_locomotion(anim)
		ANIM_PROBE, ANIM_FLAG, ANIM_FLAG_V5, ANIM_FLAG_THROW, ANIM_UNFLAG:
			_fire_action(anim)
		ANIM_VICTORY, ANIM_DEFEAT:
			cancel_settle()
			_playback.travel(anim)
		ANIM_VICTORY_LOOP, ANIM_DEFEAT_LOOP:
			_playback.start(anim)
		_:
			if animation_player != null and animation_player.has_animation(anim):
				_play_cine(anim)
			else:
				push_warning("MoleAnimatorTree: animación desconocida %s" % anim)


## T-049p2: los de la spec y cualquier clip que traiga el glb (p. ej. cine_lying).
func has_clip(anim: StringName) -> bool:
	return anim in REQUIRED_CLIPS or (animation_player != null and animation_player.has_animation(anim))


func get_length(anim: StringName) -> float:
	if animation_player == null or not animation_player.has_animation(anim):
		return 0.0
	var animation: Animation = animation_player.get_animation(anim)
	return animation.length if animation.loop_mode == Animation.LOOP_NONE else 0.0


## board_reset: Locomotion en idle y sin acción. Con animation.reset_xfade_s = 0 (spec §14, pilar 4)
## sin fundido y aplicado en este mismo frame; con > 0, fundido de esa duración (sale de victory/defeat
## por su transición de vuelta y la acción se apaga con su fade-out).
func snap_to_rest() -> void:
	if _tree == null:
		return
	_frozen = false
	if fallback_animator != null and not _stubbed.is_empty():
		fallback_animator.snap_to_rest()
	_action = &""
	set_locomotion_speed(0.0, true)
	if _reset_xfade_s > 0.0:
		_tree.set(P_ACTION_REQUEST, AnimationNodeOneShot.ONE_SHOT_REQUEST_FADE_OUT)
		cancel_settle()
		if get_current_state() != STATE_LOCOMOTION:
			_playback.travel(STATE_LOCOMOTION)
		return
	_reset_now()


func set_locomotion_speed(speed_mps: float, instant: bool = false) -> void:
	_speed = maxf(speed_mps, 0.0)
	if _tree == null:
		return
	_blend_target = _gait.blend_position(_speed)
	if instant or gait_blend_ramp_per_s <= 0.0:
		_blend_current = _blend_target
	_tree.set(P_GAIT_BLEND, _blend_current)
	_move_target = _gait.move_amount(_speed)
	# T-622 limita la bajada (parar); T-624.3 tambien la subida (arrancar), cada una con su ritmo.
	var ramp: float = move_amount_ramp_up_per_s if _move_target >= _move_current else move_amount_ramp_per_s
	if instant or ramp <= 0.0:
		_move_current = _move_target
	_tree.set(P_MOVE_AMOUNT, _move_current)
	_tree.set(P_GAIT_SCALE, _gait.time_scale(_speed))


## Emite step_l / step_r desde walk y run (marcas de board.json): Mole no usa el respaldo (T-014 F2).
func emits_step_markers() -> bool:
	return true


## true si board.json marca stick_plant en walk o run (T-037.A6g): Mole deja de sonar la vara con step_bad.
func emits_cane_marker() -> bool:
	for clip: StringName in [ANIM_WALK, ANIM_RUN]:
		for marker: Dictionary in _markers.get(clip, []):
			if marker["name"] == MARKER_STICK_PLANT:
				return true
	return false


# --- Público para tests y depuración ----------------------------------------------------------

## Avanza el árbol delta segundos y emite las marcas cruzadas. Lo llama _process.
func advance(delta: float) -> void:
	if not is_equal_approx(_move_current, _move_target):
		var ramp: float = move_amount_ramp_up_per_s if _move_target > _move_current else move_amount_ramp_per_s
		if ramp > 0.0:
			_move_current = move_toward(_move_current, _move_target, ramp * delta)
			_tree.set(P_MOVE_AMOUNT, _move_current)
	if gait_blend_ramp_per_s > 0.0 and not is_equal_approx(_blend_current, _blend_target):
		var span: float = maxf(_gait.run_point - _gait.walk_point, MoleGait.MIN_SPAN_MPS)
		_blend_current = move_toward(_blend_current, _blend_target, gait_blend_ramp_per_s * span * delta)
		_tree.set(P_GAIT_BLEND, _blend_current)
	# T-625.3: sin asentamiento en curso, la capa aditiva pesa 0. Antes se quedaba con el peso del último
	# asentamiento (1,0-1,5) y sumaba settle_idle para siempre: postura rota tras la primera parada.
	if not _settle_pending and not is_settle_active() and float(_tree.get(P_SETTLE_AMOUNT)) != 0.0:
		_tree.set(P_SETTLE_AMOUNT, 0.0)
	_tree.advance(delta)
	_settle_pending = false
	var state: StringName = get_current_state()
	# Un clip de estado entra desde 0: el sondeo parte de antes del frame 0 (una marca en f0 cuenta).
	if state != _last_state and P_CLIP_POSITION.has(state) and state in [ANIM_VICTORY, ANIM_DEFEAT_LOOP]:
		_prev_position[state] = -1.0
	_poll_markers()
	if state != _last_state:
		_last_state = state
		state_changed.emit(state)


func get_animation_tree() -> AnimationTree:
	return _tree


## Estado actual de la StateMachine (Locomotion, victory, victory_loop, defeat, defeat_loop).
func get_current_state() -> StringName:
	return _playback.get_current_node() if _playback != null else &""


## T-606: lanza el asentamiento con peso w (1,0 lento .. 1,5 rapido). false si el clip no existe en el modelo.
func play_settle(weight: float) -> bool:
	if _tree == null or animation_player == null or not animation_player.has_animation(ANIM_SETTLE):
		return false
	if get_current_state() != STATE_LOCOMOTION or is_action_active():
		return false
	_tree.set(P_SETTLE_AMOUNT, weight)
	_tree.set(P_SETTLE_REQUEST, AnimationNodeOneShot.ONE_SHOT_REQUEST_FIRE)
	_settle_pending = true
	return true


## T-606: cancela con FADE_OUT (nunca ABORT: no hay salto de pose). Sin efecto si no esta activo.
func cancel_settle() -> void:
	if _tree != null and is_settle_active():
		_tree.set(P_SETTLE_REQUEST, AnimationNodeOneShot.ONE_SHOT_REQUEST_FADE_OUT)


func is_settle_active() -> bool:
	return _tree != null and bool(_tree.get(P_SETTLE_ACTIVE))


## T-606: filtro de huesos en el OneShot y el Add2 de settle. Las rutas salen del esqueleto real (nombres sin
## distinguir mayusculas ni prefijos de rig); si no encuentra ningun hueso, deja el filtro apagado (todo el cuerpo).
func _apply_settle_filter(player: AnimationPlayer) -> void:
	var root: Node = player.get_node_or_null(player.root_node)
	var skeleton: Skeleton3D = _find_skeleton(root) if root != null else null
	if skeleton == null:
		return
	var skeleton_path: String = String(root.get_path_to(skeleton))
	var wanted: Dictionary = {}
	for bone: String in SETTLE_BONES:
		wanted[bone.to_lower()] = true
	var paths: Array[NodePath] = []
	for i: int in skeleton.get_bone_count():
		var bone_name: String = skeleton.get_bone_name(i)
		var key: String = bone_name.to_lower().replace("_", "").replace("mixamorig:", "").replace("mixamorig", "")
		if wanted.has(key):
			paths.append(NodePath("%s:%s" % [skeleton_path, bone_name]))
	if paths.is_empty():
		return
	var locomotion := (_tree.tree_root as AnimationNodeStateMachine).get_node(STATE_LOCOMOTION) as AnimationNodeBlendTree
	for node_name: StringName in [&"settle_shot", &"settle"]:
		var node: AnimationNode = locomotion.get_node(node_name)
		node.filter_enabled = true
		for path: NodePath in paths:
			node.set_filter_path(path, true)


static func _find_skeleton(node: Node) -> Skeleton3D:
	if node is Skeleton3D:
		return node as Skeleton3D
	for child: Node in node.get_children():
		var found: Skeleton3D = _find_skeleton(child)
		if found != null:
			return found
	return null


func is_action_active() -> bool:
	return _tree != null and bool(_tree.get(P_ACTION_ACTIVE))


## Clips de la spec que no están en el glb y suple fallback_animator (T-021.E6).
func get_stubbed_clips() -> Array[StringName]:
	return _stubbed.duplicate()


# --- Privado ---------------------------------------------------------------------------------

## T-021.E6: el glb provisional (mole_v2_rig) solo trae walk, run e idle_grip. Sustituye la librería
## por defecto del player por una copia (no se toca el recurso importado, compartido) con los alias y,
## si hay respaldo, con un suplente por cada clip de la spec que falte: stand_in_clip con la longitud
## y el bucle de la spec. Así el árbol es siempre el mismo y no depende de qué traiga cada exportación.
## Si el glb ya trae todos los clips, el player no se toca (revisión T-021.E15 R3): con los clips
## propios el patrón queda inerte aunque mole.tscn siga con alias y respaldo.
func _prepare_clips(config: GameConfig, player: AnimationPlayer) -> void:
	_stubbed.clear()
	if clip_aliases.is_empty() and fallback_animator == null and clip_overrides.is_empty():
		return
	var library := AnimationLibrary.new()
	if player.has_animation_library(&""):
		var source: AnimationLibrary = player.get_animation_library(&"")
		for clip: StringName in source.get_animation_list():
			library.add_animation(clip, source.get_animation(clip))
	var changed: bool = _apply_clip_overrides(library)
	for clip: StringName in clip_aliases:
		var original: StringName = clip_aliases[clip]
		if not library.has_animation(clip) and library.has_animation(original):
			# Copia: el mismo recurso con dos nombres en una librería duplica la conexión de changed.
			var aliased: Animation = library.get_animation(original).duplicate()
			# T-084: el glb importa walk_limp/idle_limp en LOOP_NONE; el clip de bucle por alias debe ciclar
			# (si no, Tento da un paso y se congela). Se hace en código: aguanta reimportaciones.
			if clip in LOOPED_CLIPS:
				aliased.loop_mode = Animation.LOOP_LINEAR
			library.add_animation(clip, aliased)
			changed = true
	if fallback_animator != null:
		var fps: float = float(config.get_int("animation", "fps", 30))
		# Pose suplente: stand_in_clip o, si el glb ya no lo trae, idle (propio o por alias).
		var stand_in: StringName = stand_in_clip if library.has_animation(stand_in_clip) else ANIM_IDLE
		for clip: StringName in REQUIRED_CLIPS:
			if library.has_animation(clip):
				continue
			if not library.has_animation(stand_in):
				push_error("MoleAnimatorTree: falta el clip suplente %s para %s" % [stand_in_clip, clip])
				continue
			var stub: Animation = library.get_animation(stand_in).duplicate()
			var frames_key: String = CLIP_FRAMES_KEYS.get(clip, "%s_frames" % clip)
			var frames: int = config.get_int("animation", frames_key, 0)
			stub.length = float(frames) / fps if frames > 0 else maxf(fallback_animator.get_length(clip), 1.0)
			stub.loop_mode = Animation.LOOP_LINEAR if clip in LOOPED_CLIPS else Animation.LOOP_NONE
			library.add_animation(clip, stub)
			_stubbed.append(clip)
			changed = true
			# Que el gesto del respaldo dure lo mismo que el clip que ve Mole (get_length).
			var length_property: String = "%s_length_s" % clip
			if length_property in fallback_animator:
				fallback_animator.set(length_property, stub.length)
	if not changed:
		return
	if player.has_animation_library(&""):
		player.remove_animation_library(&"")
	player.add_animation_library(&"", library)


## T-037.A6i: copia en library los clips de clip_source según clip_overrides (copias: el recurso
## importado se comparte). Devuelve true si sustituyó alguno. Un clip que falte es un error.
func _apply_clip_overrides(library: AnimationLibrary) -> bool:
	if clip_overrides.is_empty() or clip_source == null:
		return false
	var holder: Node = clip_source.instantiate()
	var source_player: AnimationPlayer = find_animation_player(holder)
	var changed: bool = false
	if source_player == null:
		push_error("MoleAnimatorTree: clip_source %s no tiene AnimationPlayer" % clip_source.resource_path)
	else:
		for clip: StringName in clip_overrides:
			var source_clip: StringName = clip_overrides[clip]
			if not source_player.has_animation(source_clip):
				push_error("MoleAnimatorTree: falta %s en %s" % [source_clip, clip_source.resource_path])
				continue
			var animation: Animation = source_player.get_animation(source_clip).duplicate()
			if clip in LOOPED_CLIPS:
				animation.loop_mode = Animation.LOOP_LINEAR
			if library.has_animation(clip):
				library.remove_animation(clip)
			library.add_animation(clip, animation)
			changed = true
	holder.free()
	return changed


## Datos de board.json + longitudes reales de los clips (L-015) + velocidades de autor (L-017).
## T-014 F3: lee las dos claves obligatorias que antes nadie usaba.
func _read_tuning(config: GameConfig, player: AnimationPlayer) -> void:
	_gait = MoleGait.from_config(config)
	if walk_author_speed_override_mps > 0.0:
		_gait.walk_author = walk_author_speed_override_mps
	if run_author_speed_override_mps > 0.0:
		_gait.run_author = run_author_speed_override_mps
	_walk_run_threshold = config.walk_run_threshold_mps
	_reset_xfade_s = maxf(config.get_float("animation", "reset_xfade_s", 0.0), 0.0)
	# La mezcla sigue a la velocidad en el mismo frame; la transición la marca la aceleración de Mole.
	var max_transition_s: float = config.get_float("animation", "locomotion_max_transition_s", 0.15)
	var transition_s: float = MoleGait.full_transition_s(config)
	if transition_s > max_transition_s + 0.0001:
		push_warning(("MoleAnimatorTree: reposo → run tarda %.3f s con la aceleración de board.json; "
				+ "la spec §14 pide ≤ %.3f s (animation.locomotion_max_transition_s)") % [transition_s, max_transition_s])
	for clip: StringName in REQUIRED_CLIPS:
		if not player.has_animation(clip):
			push_error("MoleAnimatorTree: falta el clip %s en %s" % [clip, player.get_path()])
	if player.has_animation(ANIM_WALK):
		_gait.walk_length = player.get_animation(ANIM_WALK).length
	if player.has_animation(ANIM_RUN):
		_gait.run_length = player.get_animation(ANIM_RUN).length


static func _clip_node(clip: StringName) -> AnimationNodeAnimation:
	var node := AnimationNodeAnimation.new()
	node.animation = clip
	return node


static func _build_locomotion(config: GameConfig) -> AnimationNodeBlendTree:
	var tree := AnimationNodeBlendTree.new()
	tree.add_node(&"idle", _clip_node(ANIM_IDLE), Vector2(0, 0))
	tree.add_node(&"Gait", _build_gait(config), Vector2(0, 150))
	tree.add_node(&"GaitScale", AnimationNodeTimeScale.new(), Vector2(200, 150))
	tree.add_node(&"Move", AnimationNodeBlend2.new(), Vector2(400, 50))
	tree.add_node(&"probe", _clip_node(ANIM_PROBE), Vector2(0, 300))
	tree.add_node(&"flag", _clip_node(ANIM_FLAG), Vector2(0, 400))
	tree.add_node(&"flag_v5", _clip_node(ANIM_FLAG_V5), Vector2(0, 500))
	tree.add_node(&"unflag", _clip_node(ANIM_UNFLAG), Vector2(0, 600))
	tree.add_node(&"flag_throw", _clip_node(ANIM_FLAG_THROW), Vector2(0, 700))
	var select := AnimationNodeTransition.new()
	select.xfade_time = 0.0
	select.add_input(String(ANIM_PROBE))
	select.add_input(String(ANIM_FLAG))
	select.add_input(String(ANIM_FLAG_V5))
	select.add_input(String(ANIM_UNFLAG))
	select.add_input(String(ANIM_FLAG_THROW))
	tree.add_node(&"ActionSelect", select, Vector2(200, 350))
	var action := AnimationNodeOneShot.new()
	action.fadein_time = config.get_float("animation", "action_fade_in_s", 0.05)
	action.fadeout_time = config.get_float("animation", "action_fade_out_s", 0.10)
	action.mix_mode = AnimationNodeOneShot.MIX_MODE_BLEND
	tree.add_node(&"action", action, Vector2(600, 150))
	tree.connect_node(&"GaitScale", 0, &"Gait")
	tree.connect_node(&"Move", 0, &"idle")
	tree.connect_node(&"Move", 1, &"GaitScale")
	tree.connect_node(&"ActionSelect", 0, &"probe")
	tree.connect_node(&"ActionSelect", 1, &"flag")
	tree.connect_node(&"ActionSelect", 2, &"flag_v5")
	tree.connect_node(&"ActionSelect", 3, &"unflag")
	tree.connect_node(&"ActionSelect", 4, &"flag_throw")
	# T-606: capa aditiva del asentamiento entre Move y action (action sigue encima y la tapa).
	tree.add_node(&"settle_idle", _clip_node(ANIM_IDLE), Vector2(200, -150))
	tree.add_node(&"settle_clip", _clip_node(ANIM_SETTLE), Vector2(200, -250))
	var settle_shot := AnimationNodeOneShot.new()
	settle_shot.mix_mode = AnimationNodeOneShot.MIX_MODE_BLEND
	settle_shot.fadein_time = config.get_float("mole", "settle_fade_in_s", 0.017)
	settle_shot.fadeout_time = config.get_float("mole", "settle_fade_out_s", 0.05)
	tree.add_node(&"settle_shot", settle_shot, Vector2(400, -200))
	tree.add_node(&"settle", AnimationNodeAdd2.new(), Vector2(500, 50))
	tree.connect_node(&"settle_shot", 0, &"settle_idle")
	tree.connect_node(&"settle_shot", 1, &"settle_clip")
	# T-625.3: Add2 suma la entrada contra la pose de reposo, y settle_shot es un clip absoluto (idle o settle):
	# sumarlo tal cual duplicaba la pose (brazo derecho +88°, baston al cielo). Sub2 resta el idle y deja solo
	# el delta settle - idle (0 cuando el OneShot esta inactivo). settle_ref es otra copia del idle: un nodo
	# conectado a dos entradas avanzaria su tiempo dos veces.
	tree.add_node(&"settle_ref", _clip_node(ANIM_IDLE), Vector2(200, -50))
	var settle_delta := AnimationNodeSub2.new()
	tree.add_node(&"settle_delta", settle_delta, Vector2(450, -150))
	tree.connect_node(&"settle_delta", 0, &"settle_shot")
	tree.connect_node(&"settle_delta", 1, &"settle_ref")
	tree.connect_node(&"settle", 0, &"Move")
	tree.connect_node(&"settle", 1, &"settle_delta")
	tree.connect_node(&"action", 0, &"settle")
	tree.connect_node(&"action", 1, &"ActionSelect")
	tree.connect_node(&"output", 0, &"action")
	return tree


## walk y run sincronizados por fase (sync_mode, no el `sync` obsoleto: API 4.8 fila 8). Los puntos
## llevan nombre: en 4.8 los puntos sin nombre están en vías de quedar obsoletos.
static func _build_gait(config: GameConfig) -> AnimationNodeBlendSpace1D:
	# Puntos = velocidades de juego (no las de autor del clip, L-017). Espacio no vacío aunque diseño
	# iguale los dos puntos (F4; GameConfig ya da el error).
	var gait := AnimationNodeBlendSpace1D.new()
	gait.max_space = maxf(config.run_anim_speed_mps, config.walk_anim_speed_mps + MoleGait.MIN_SPAN_MPS)
	gait.min_space = config.walk_anim_speed_mps
	gait.blend_mode = AnimationNodeBlendSpace1D.BLEND_MODE_INTERPOLATED
	gait.sync_mode = AnimationNodeBlendSpace1D.SYNC_MODE_CYCLIC_MUTABLE
	gait.value_label = "m/s"
	gait.add_blend_point(_clip_node(ANIM_WALK), config.walk_anim_speed_mps, -1, ANIM_WALK)
	gait.add_blend_point(_clip_node(ANIM_RUN), config.run_anim_speed_mps, -1, ANIM_RUN)
	return gait


func _play_locomotion(anim: StringName) -> void:
	if get_current_state() != STATE_LOCOMOTION:
		# Solo pasa tras board_reset. Con reset_xfade_s > 0 snap_to_rest ya pidió el viaje con fundido y
		# el estado no cambia hasta el siguiente avance: start() aquí lo cortaría (revisión E7c, T-014b).
		if _reset_xfade_s > 0.0:
			_playback.travel(STATE_LOCOMOTION)
		else:
			_playback.start(STATE_LOCOMOTION, true)
		return
	# Moverse corta la acción con su fundido de salida (spec §14: probe interrumpible); idle la deja acabar.
	if anim != ANIM_IDLE and is_action_active():
		_tree.set(P_ACTION_REQUEST, AnimationNodeOneShot.ONE_SHOT_REQUEST_FADE_OUT)
	if anim != ANIM_IDLE:
		cancel_settle()


func _fire_action(anim: StringName) -> void:
	if get_current_state() != STATE_LOCOMOTION:
		return
	cancel_settle()
	_tree.set(P_ACTION_SELECT, String(anim))
	_tree.set(P_ACTION_REQUEST, AnimationNodeOneShot.ONE_SHOT_REQUEST_FIRE)
	# El OneShot consume la petición en un avance sin mover el fundido: se consume ya (delta 0)
	# para que el fade-in empiece en este frame y no en el siguiente.
	_tree.advance(0.0)
	_action = anim
	# Antes del frame 0: una marca en f0 también cuenta.
	_prev_position[anim] = -1.0


## Reposo instantáneo en este mismo frame: acción abortada, Locomotion desde el principio.
## T-049p2: clip de cine fuera de la spec en el estado Cine, desde el principio y sin acción encima.
func _play_cine(anim: StringName) -> void:
	var node := (_tree.tree_root as AnimationNodeStateMachine).get_node(STATE_CINE) as AnimationNodeAnimation
	node.animation = anim
	_tree.set(P_ACTION_REQUEST, AnimationNodeOneShot.ONE_SHOT_REQUEST_ABORT)
	cancel_settle()
	_playback.start(STATE_CINE, true)


func _reset_now() -> void:
	_tree.set(P_ACTION_REQUEST, AnimationNodeOneShot.ONE_SHOT_REQUEST_ABORT)
	# Reinicio instantaneo: aqui si vale ABORT (no hay pose previa que fundir); el resto cancela con FADE_OUT.
	_tree.set(P_SETTLE_REQUEST, AnimationNodeOneShot.ONE_SHOT_REQUEST_ABORT)
	_playback.start(STATE_LOCOMOTION, true)
	_tree.advance(0.0)
	_sync_positions()


func _sync_positions() -> void:
	for clip: StringName in P_CLIP_POSITION:
		_prev_position[clip] = float(_tree.get(P_CLIP_POSITION[clip]))


func _poll_markers() -> void:
	for clip: StringName in _markers:
		# Acción y estados de fin: su sondeo parte de -1 al entrar (_fire_action, advance), así que fuera de
		# ellos no hace falta leer el cabezal cada frame (4 de los 6 get() eran trabajo tirado).
		if clip in GATED_CLIPS and not _clip_emits(clip):
			continue
		var current: float = float(_tree.get(P_CLIP_POSITION[clip]))
		var previous: float = _prev_position.get(clip, current)
		_prev_position[clip] = current
		if current == previous or not _clip_emits(clip):
			continue
		for marker: Dictionary in _markers[clip]:
			if _crossed(previous, current, float(marker["time"])):
				marker_reached.emit(marker["name"])
				if marker["name"] in EVENT_MARKERS or clip in EVENT_CLIPS:
					Events.mole_marker.emit(marker["name"])


## Solo emite el clip dominante de la locomoción (spec §6.5) y la acción en curso; victory y
## defeat_loop (T-037.A14r) solo mientras son el estado actual.
func _clip_emits(clip: StringName) -> bool:
	if clip == ANIM_VICTORY or clip == ANIM_DEFEAT_LOOP:
		return get_current_state() == clip
	if get_current_state() != STATE_LOCOMOTION:
		return false
	match clip:
		ANIM_WALK:
			return _speed > _gait.rest_speed and _speed < _walk_run_threshold
		ANIM_RUN:
			return _speed >= _walk_run_threshold
		_:
			return clip == _action and is_action_active()


## ¿El cabezal pasó por t entre dos sondeos? Si retrocede, el clip de bucle dio la vuelta.
static func _crossed(previous: float, current: float, t: float) -> bool:
	if current > previous:
		return previous < t and t <= current
	return t > previous or t <= current
