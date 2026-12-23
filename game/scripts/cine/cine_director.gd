class_name CineDirector
extends Node
## T-049i (plan §1): secuenciador de la apertura en frío. Lee la tabla de planos (CineTimeline,
## data/minesweeper3d/cine_shots.json) y la recorre con un único _process: corte seco, sin await ni
## timers, para poder saltar o abortar en seco. Hijo de Main (lo crea main.gd si no viene en la escena).
## Degrada sin escenario: si falta el Marker3D de un plano (cine_stage.tscn, T-049i.3), ese plano sale
## a negro. Las tarjetas T1/T2 y el T3 posterior salen por ChapterCard.

enum State { IDLE, PLAYING, POST, DONE }  # POST = T3 tras el plano 12 (fase 2: T-049i.5).

## Pantallas CRT (CrtScreens) y marcadores de plano (Marker3D con el nombre de «camera»).
@export var crt_path: NodePath = ^"../World/Lighting/Monitors"
@export var shots_path: NodePath = ^"Shots"
@export var chapter_card_scene: PackedScene = preload("res://scenes/ui/chapter_card.tscn")
@export var room_lights_group: StringName = &"room_lights"
@export var sfx_dir: String = "res://assets/audio/sfx/"
## T-049i.5: Tento (Mole) y su marcador opcional por plano (<marcador>_Tento en Shots; si no existe,
## Tento se queda donde está y solo cambia de pose).
@export var mole_path: NodePath = ^"../World/Mole"
@export var mole_marker_suffix: String = "_Tento"
## Reproductores de sfx a la vez (hallazgo 1 de T-049i-plan §9.3: un plano con varios no se corta).
@export var sfx_pool_size: int = 6
## T-073 (#8): pool del cine a -5; (#1, #7) nivel propio, absoluto, de los SFX que destacan.
## El nivel propio de los SFX que destacan está en cine_shots.json > audio_t056c.sfx_level_db (T-078b).
@export var sfx_volume_db: float = -5.0
## Corte de los bucles al pasar a un plano mudo sin fundido propio (cine_shots: «corta 0,1 s»).
@export var loop_cut_s: float = 0.1
## Plano con cam_overlay: acercamiento de la CineCamera (T-049r, Carla: +15 %).
@export var cam_overlay_zoom: float = 1.15

var state: State = State.IDLE
var timeline: CineTimeline
var _t: float = 0.0
var _shot: int = -1
var _card: ChapterCard
var _camera: Camera3D
var _prev_camera: Camera3D
var _crt: Node
var _audio: CineAudioPool  # T-078b: pool de SFX y bucles (studio_lib).
var _pending_sfx: Array = []  # [[segundo en el plano, nombre], ...] por disparar del plano actual.
var _mole: Mole
var _overlay: CineCamOverlay
var _base_fov: float = 75.0
var _text: UiText
var _lights_off: Array[Light3D] = []
var _skippable: bool = false
## T-078: true mientras la apertura tiene el cine (GameState.is_cine y Tento). El T3 sin bloqueo lo suelta
## antes de acabar; si en ese hueco empieza un final (CineEndDirector), _finish no puede quitárselo.
var _owns_cine: bool = false


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	set_process(false)
	_text = UiText.load_from_file()
	_card = get_node_or_null("CardLayer") as ChapterCard
	if _card == null:
		_card = chapter_card_scene.instantiate() as ChapterCard
		_card.name = "CardLayer"
		_card.cancel_on_reset = false  # La apertura repone el tablero por debajo sin quitar su tarjeta.
		add_child(_card)
	_camera = get_node_or_null("CineCamera") as Camera3D
	if _camera == null:
		_camera = Camera3D.new()
		_camera.name = "CineCamera"
		add_child(_camera)
	_base_fov = _camera.fov
	_audio = CineAudioPool.new()
	_audio.name = "CineAudio"
	_audio.label = "CineDirector"
	add_child(_audio)
	_audio.setup(Audio.BUS_SFX, sfx_dir, sfx_pool_size, sfx_volume_db)
	_overlay = CineCamOverlay.new()
	_overlay.name = "CamOverlay"
	add_child(_overlay)
	_crt = get_node_or_null(crt_path)
	_mole = get_node_or_null(mole_path) as Mole


func _exit_tree() -> void:
	# Si el director se libera a medias, Tento no puede quedarse sin control (plan §9.2).
	if _owns_cine:  # T-078: no suelta a Tento si ya lo tiene un final.
		_release_mole()
		GameState.set_cine(false)  # T-611: el flag de cine no queda a true si el director sale a medias.


## Plan §1.3: nunca en headless ni con --no-cine; siempre con --cine-force; si no, siempre (la primera
## vez obligatoria, luego saltable con cualquier tecla).
func should_play_opening() -> bool:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	if args.has("--cine-force") or args.has("--cine-force=opening"):
		return true
	if cine_force_kind(args) != "":
		return false  # T-078c: --cine-force=defeat|victory lanza solo ese final.
	if DisplayServer.get_name() == "headless" or args.has("--no-cine"):
		return false
	return true


## T-078c: «defeat» o «victory» si args trae --cine-force=<tipo>; si no, "".
static func cine_force_kind(args: PackedStringArray) -> String:
	for kind: String in ["defeat", "victory"]:
		if args.has("--cine-force=" + kind):
			return kind
	return ""


func play_opening() -> void:
	if state == State.PLAYING:
		return  # T-611: reentrada; un segundo play_opening no pisa el _prev_camera ni el reloj.
	timeline = CineTimeline.load_from_file()
	if timeline == null:
		return
	var cine: Dictionary = GameState.config.get_section("cine") if GameState.config != null else {}
	_audio.set_levels(timeline.sfx_level_db)
	_skippable = UserPrefs.cine_seen() and bool(cine.get("opening_skippable_after_first_run", true))
	_prev_camera = get_viewport().get_camera_3d()
	GameState.set_cine(true)
	_owns_cine = true
	if _mole != null:
		_mole.set_cine_control(true)
	_t = 0.0
	_shot = -1
	state = State.PLAYING
	set_process(true)
	print("[cine] start opening")
	_enter_shot(0)


func _process(delta: float) -> void:
	if state != State.PLAYING:
		return
	_t += delta
	if _t >= timeline.total_s:
		# M-3 (T-078): con un tirón al final no se salta ningún plano ni lo que vencía en el último.
		while _shot < timeline.shots.size() - 1:
			_enter_shot(_shot + 1)
		_fire_due_sfx(float(timeline.shots[_shot].get("dur_s", 0.0)))
		_end_opening()
		return
	var i: int = timeline.shot_at(_t)
	while _shot < i:  # Hallazgo 4: con un tirón no se salta ningún plano ni sus sonidos.
		_enter_shot(_shot + 1)
	_fire_due_sfx(_t - timeline.starts[_shot])


func _input(event: InputEvent) -> void:
	if state == State.IDLE or state == State.DONE:
		return
	if state == State.POST and not GameState.is_cine:
		return  # Hallazgo 2: T3 sin bloqueo (blocks_input=false) deja pasar la entrada.
	var pressed: bool = (event is InputEventKey or event is InputEventMouseButton or event is InputEventJoypadButton) \
			and event.is_pressed() and not event.is_echo()
	if pressed and _skippable and state == State.PLAYING:
		var t1: int = timeline.find_card("T1")
		if t1 > _shot:
			_pending_sfx.clear()  # Saltar no dispara lo que quedaba del plano.
			_t = timeline.starts[t1]
			_enter_shot(t1)
	get_viewport().set_input_as_handled()  # La primera vez la entrada se consume sin efecto.


func _enter_shot(i: int) -> void:
	if _shot >= 0 and _shot < i:
		_fire_due_sfx(float(timeline.shots[_shot].get("dur_s", 0.0)))  # Lo vencido del plano que se va.
	_shot = i
	var shot: Dictionary = timeline.shots[i]
	_restore_room()
	_pending_sfx = CineTimeline.sfx_schedule(shot)
	_update_loops(i)
	_apply_mole(shot.get("mole"))
	var overlay_on: bool = bool(shot.get("cam_overlay", false))
	if overlay_on:
		_overlay.show_overlay()
	else:
		_overlay.hide_overlay()
	_camera.fov = rad_to_deg(2.0 * atan(tan(deg_to_rad(_base_fov) * 0.5) / cam_overlay_zoom)) if overlay_on else _base_fov
	var keys: Array = shot.get("text", [])
	var card: String = shot.get("card", "")
	var dur: float = float(shot.get("dur_s", 0.0))
	if not card.is_empty():
		var l1: String = _tx(keys[0]) if keys.size() >= 2 else ""
		var l2: String = _tx(keys[keys.size() - 1]) if not keys.is_empty() else ""
		_card.show_card(l1, l2, dur + 0.5, true)  # +0,5: el plano siguiente la corta, no el reloj.
	else:
		var marker := _marker(String(shot.get("camera", "")))
		if marker != null:
			_card.cancel()
			_camera.global_transform = marker.global_transform
			_camera.make_current()
		else:
			_card.show_card("", "", dur + 0.5, true)  # Sin escenario: plano a negro.
	_apply_crt(shot.get("crt", {}), keys)
	if not bool(shot.get("lights", true)):
		_room_lights_off()
	_fire_due_sfx(0.0)


func _apply_crt(crt: Dictionary, keys: Array) -> void:
	if _crt == null or crt.is_empty():
		return
	for id: String in crt:
		match String(crt[id]):
			"text_only":
				var power: Array[StringName] = [StringName(id)]
				_crt.set_power(power)
				_crt.show_text_only(StringName(id), _tx(keys[0]) if not keys.is_empty() else "")
			var other:  # T-049y: ledger_loss y demás estados con nombre de Kenji (CrtScreens.CINE_STATES).
				if _crt.has_method("show_cine_state") and not _crt.show_cine_state(StringName(id), String(other)):
					push_warning("CineDirector: estado de CRT desconocido «%s»" % other)


func _end_opening() -> void:
	state = State.POST
	UserPrefs.set_cine_seen(true)
	if not _pending_sfx.is_empty():  # M-3: un sfx_at_s >= dur_s del último plano nunca suena.
		push_warning("CineDirector: SFX fuera del último plano, no suenan: %s" % [_pending_sfx])
	_pending_sfx.clear()
	_audio.stop_loops(loop_cut_s)
	_overlay.hide_overlay()
	_camera.fov = _base_fov
	_release_mole()
	_restore_room()
	if _crt != null:
		_crt.restore()
	if _prev_camera != null and is_instance_valid(_prev_camera):
		_prev_camera.make_current()
	GameState.new_round(false)  # Repone tablero y Tento sin contar ronda (plan §1.3).
	var post: Dictionary = timeline.post_opening[0] if not timeline.post_opening.is_empty() else {}
	var enabled: bool = GameState.config == null or bool(GameState.config.get_section("round_title").get("enabled", true))
	if post.is_empty() or not enabled:
		_finish()
		return
	var keys: Array = post.get("text", [])
	var offset: int = int(GameState.config.get_section("house").get("chapter_number_offset", 0)) if GameState.config != null else 0
	var l1: String = _tx(keys[0], {"n": GameState.round_index + offset}) if keys.size() >= 1 else ""
	var l2: String = _tx(keys[1]) if keys.size() >= 2 else ""
	_card.card_finished.connect(_finish, CONNECT_ONE_SHOT)
	_card.show_card(l1, l2, float(post.get("dur_s", 1.2)), String(post.get("bg", "black")) == "black")
	for sfx: Variant in post.get("sfx", []):
		_audio.play(String(sfx))
	if not bool(post.get("blocks_input", true)):
		GameState.set_cine(false)
		_owns_cine = false


func _finish() -> void:
	if state != State.DONE:
		print("[cine] end opening")
	state = State.DONE
	set_process(false)
	if _card.card_finished.is_connected(_finish):
		_card.card_finished.disconnect(_finish)  # T-546.4: la conexion ONE_SHOT no se dispara en la tarjeta siguiente.
	_card.cancel()
	_overlay.hide_overlay()
	_audio.stop_loops(loop_cut_s)
	if _owns_cine:
		_owns_cine = false
		_release_mole()
		GameState.set_cine(false)


func _release_mole() -> void:
	if _mole != null and is_instance_valid(_mole):
		_mole.set_cine_control(false)


## Pose de Tento en el plano: {marker, clip} del JSON. Sin clip conocido, la más parecida (plan R2).
func _apply_mole(spec: Variant) -> void:
	if _mole == null or not spec is Dictionary:
		return
	var clip: StringName = resolve_mole_clip(spec as Dictionary, _mole)
	var at: Node3D = _marker(String((spec as Dictionary).get("marker", "")) + mole_marker_suffix)
	_mole.cine_pose(clip, at, StringName(String((spec as Dictionary).get("freeze_frame", ""))))


## T-049p2: resolve_clip con los clips de la spec más el pedido si el animador de Tento lo trae
## (cine_lying en tento_v31.glb). La usan la apertura y los finales (EndDirector).
static func resolve_mole_clip(spec: Dictionary, mole: Mole) -> StringName:
	var known: Array = MoleAnimator.REQUIRED_CLIPS.duplicate()
	var wanted := StringName(String(spec.get("clip", "idle")))
	if mole != null and mole.animator != null and mole.animator.has_clip(wanted):
		known.append(wanted)
	return resolve_clip(spec, known)


## false silencia el push_warning de resolve_clip (el test del camino sin clip). Por defecto avisa.
static var warn_unresolved_clip: bool = true
## Ultimo clip que no se pudo resolver (dato para el test en vez de la traza).
static var last_unresolved_clip: StringName = &""


## T-049v: «clip» si Tento lo tiene; si no, «clip_fallback» (cine_lying -> defeat_loop); si tampoco, idle.
## Pura para el test (test_round_end_card): nunca deja a Tento en T-pose.
static func resolve_clip(spec: Dictionary, known: Array) -> StringName:
	var clip := StringName(String(spec.get("clip", "idle")))
	if clip in known:
		return clip
	var fallback := StringName(String(spec.get("clip_fallback", "")))
	if fallback in known:
		return fallback
	last_unresolved_clip = clip
	if warn_unresolved_clip:
		push_warning("CineDirector: clip «%s» sin equivalente ni fallback; uso idle" % clip)
	return MoleAnimator.ANIM_IDLE


## Dispara los sfx del plano con segundo <= t (reloj del director, sin Timer ni await).
func _fire_due_sfx(t: float) -> void:
	while not _pending_sfx.is_empty() and float(_pending_sfx[0][0]) <= t:
		_audio.play(String(_pending_sfx.pop_front()[1]))


## Bucles de ambiente (audio_t056c): arrancan con fade_in_s, cambian de nivel y se apagan al entrar
## un plano mudo con su loop_fade_out_s (plano 9) o con un corte de loop_cut_s (tarjeta del plano 4).
func _update_loops(i: int) -> void:
	var want: Dictionary = timeline.loops_at(i)
	var shot: Dictionary = timeline.shots[i]
	for loop_name: String in _audio.loop_names():
		if not want.has(loop_name):
			var fade: float = float(shot.get("loop_fade_out_s", loop_cut_s)) if String(shot.get("loop", "")) == loop_name else loop_cut_s
			_audio.stop_loop(loop_name, fade)
	for loop_name: String in want:
		var cfg: Variant = timeline.audio.get(loop_name, {})
		var fade_in: float = float((cfg as Dictionary).get("fade_in_s", 0.0)) if cfg is Dictionary else 0.0
		_audio.loop(loop_name, float(want[loop_name]), fade_in, 0.2)  # Ya sonando: cambio de nivel en 0,2 s.


func _marker(marker_name: String) -> Node3D:
	if marker_name.is_empty():
		return null
	var shots := get_node_or_null(shots_path)
	return shots.get_node_or_null(marker_name) as Node3D if shots != null else null


func _room_lights_off() -> void:
	for n: Node in get_tree().get_nodes_in_group(room_lights_group):
		if n is Light3D and (n as Light3D).visible:
			(n as Light3D).visible = false
			_lights_off.append(n)


func _restore_room() -> void:
	for l: Light3D in _lights_off:
		if is_instance_valid(l):
			l.visible = true
	_lights_off.clear()
	if _crt != null and _shot >= 0 and (timeline.shots[_shot].get("crt", {}) as Dictionary).is_empty():
		_crt.restore()


func _tx(key: Variant, params: Dictionary = {}) -> String:
	if _text == null or not _text.has_key(String(key)):
		return String(key)
	return _text.get_text(String(key), params)
