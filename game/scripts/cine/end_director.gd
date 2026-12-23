class_name CineEndDirector
extends Node
## T-049y: finales con cámara (T-049-cine.md §3, §4 y §4b, aprobada en T-049x). Al perder o ganar
## recorre el bloque «defeat» o «victory» de cine_shots.json (CineEndBlock) con un único _process,
## corte seco, sin await ni timers, como CineDirector. Nodo hermano de CineDirector: lo crea main.gd
## solo si hay cine (RoundEndCard.should_create); headless y --no-cine no crean nada.
##
## Coherencia con RoundEndCard: el último plano (tampón y firma) ES la tarjeta de fin de ronda. Mientras
## este director exista, la tarjeta no sale sola con result_panel_shown (deferred); la lanza el director
## en el fotograma del tampón y sin sus sonidos (los pone la tabla). Mismo mensaje que el HUD.
## R reinicia siempre en el acto (spec: R nunca espera a una tarjeta): aborta y deja que Main reinicie.
## Cualquier otra tecla salta al tampón. Sin marcador: respaldo de marker_fallbacks y, si tampoco, la
## cámara de juego (los End_* los coloca Ximena en cine_stage.tscn).

## T-274: true mantiene el bloque cine "defeat" (D1) aunque Orox no caiga (solo los tests del propio bloque).
var keep_defeat_block: bool = false

@export var shots_path: NodePath = ^"../CineDirector/Shots"
@export var crt_path: NodePath = ^"../World/Lighting/Monitors"
@export var mole_path: NodePath = ^"../World/Mole"
@export var round_end_card_path: NodePath = ^"../RoundEndCard"
@export var mole_marker_suffix: String = "_Tento"
@export var sfx_dir: String = "res://assets/audio/sfx/"
@export var sfx_pool_size: int = 6
## T-073 (#8): pool del cine a -5; los SFX de cine iban 28-32 dB sobre el murmullo.
@export var sfx_volume_db: float = -5.0
## T-073 (#1, #7) y T-078b: el nivel propio de los SFX que destacan está en cine_shots.json >
## audio_t056c.sfx_level_db (CineTimeline.sfx_level_db).
@export var loop_cut_s: float = 0.1
@export var overlay_layer: int = 30  # Debajo de RoundEndCard (31).
@export var skip_to_stamp_on_key: bool = true
## T-137 (D-014 a): rig y plano de la losa antes de la cine D1. 1,5 s por decisión del CEO; se acota a 1,5–1,8 s
## (el humo de la explosión dura 1,8 s). No hay clave en board.json: si diseño la quiere en datos, la añade.
@export var camera_rig_path: NodePath = ^"../World/CameraRig"
@export var defeat_lead_in_s: float = 1.5
## Respaldo por marcador mientras no existan los End_* (cadena: si el respaldo falta, el siguiente).
## Sin ninguno, cámara de juego. Las CRT caen al plano del libro de la apertura.
@export var marker_fallbacks: Dictionary = {
	"End_V1_Gutter_B": "End_V1_Gutter_A",
	"End_D4_Crt": "Shot03_Ledger",
	"End_V3_Crt": "Shot03_Ledger",
	"End_D3_TileTrunk": "Shot02_Floor",
}

var block: CineEndBlock
var is_playing: bool = false
var won: bool = false
var _t: float = 0.0
var _lead_left_s: float = 0.0  # T-137: plano de la losa en curso (>0).
var _shot: int = -1
var _events: Array[Dictionary] = []
var _audio: Dictionary = {}
var _camera: Camera3D
var _prev_camera: Camera3D
var _crt: Node
var _mole: Mole
var _card: RoundEndCard
var _card_at: float = -1.0
var _overlay: CanvasLayer
var _black: ColorRect
var _flash: ColorRect
var _flash_frames: int = 0
var _flash_at_s: float = -1.0  # T-284: fogonazo retrasado (flash_at_s), en reloj del plano; -1 = nada pendiente.
var _dolly: Dictionary = {}  # {a, b, t0, len_s}
var _pool: CineAudioPool  # T-078b: pool de SFX, bucles y niveles (studio_lib).
var _rng := RandomNumberGenerator.new()
var _alt_last: Dictionary = {}  # "a|b" -> último índice (no repetir entre rondas)
var _blocks: Dictionary = {}


static func attach_to(parent: Node, args: PackedStringArray, display_name: String) -> CineEndDirector:
	if not RoundEndCard.should_create(args, display_name):
		return null
	var d := CineEndDirector.new()
	d.name = "CineEndDirector"
	parent.add_child(d)
	return d


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	set_process(false)
	_rng.randomize()
	_pool = CineAudioPool.new()
	_pool.name = "CineAudio"
	_pool.label = "CineEndDirector"
	add_child(_pool)
	_pool.setup(Audio.BUS_SFX, sfx_dir, sfx_pool_size, sfx_volume_db)
	var timeline: CineTimeline = CineTimeline.load_from_file()
	if timeline != null:
		_audio = timeline.audio
		_pool.set_levels(timeline.sfx_level_db)
		# T-274: Orox NO cae. Con falls = false la derrota es la secuencia de OroxDefeatSequence (sin cine D1 ni tumbado).
		var orox_stands: bool = OroxDefeatSequence.is_active_config(OroxDefeatSequence.load_active_config(GameState.orox_active))
		for key: String in ["defeat", "victory"]:
			if key == "defeat" and orox_stands and not keep_defeat_block:
				continue
			var b: CineEndBlock = CineEndBlock.from_dict(key, timeline.end_blocks.get(key))
			if b != null:
				_blocks[key] = b
	_camera = Camera3D.new()
	_camera.name = "EndCamera"
	add_child(_camera)
	_build_overlay()
	_crt = get_node_or_null(crt_path)
	_mole = get_node_or_null(mole_path) as Mole
	_card = get_node_or_null(round_end_card_path) as RoundEndCard
	if _card != null and not _blocks.is_empty():
		_card.deferred = true
	Events.game_lost.connect(func(c: Vector2i) -> void: play(false, c))
	Events.game_won.connect(func(_s: float) -> void: play(true))
	Events.board_reset.connect(abort)
	# T-078c: atajo de depuración --cine-force=defeat|victory (usa el mismo play() que game_lost/game_won).
	var forced: String = CineDirector.cine_force_kind(OS.get_cmdline_user_args())
	if forced != "":
		get_tree().create_timer(0.5).timeout.connect(func() -> void: play(forced == "victory"))


func _exit_tree() -> void:
	if is_playing:
		_release()


## lost_cell (T-137): losa detonada. Con ella, la derrota abre con el plano de la losa (CameraRig) durante
## lead_in_s y solo después entra la cine D1 tal cual. Sin ella (tests, --cine-force) arranca directa.
func play(did_win: bool, lost_cell: Vector2i = Vector2i(-1, -1)) -> void:
	if is_playing:
		return
	var b: CineEndBlock = _blocks.get("victory" if did_win else "defeat")
	if b == null:
		if _card != null:
			_card.deferred = false  # Sin tabla, la tarjeta vuelve a su camino de siempre.
		return
	if _card != null:
		_card.deferred = true  # Un bloque ausente en otro final no deja la tarjeta suelta aquí.
	block = b
	won = did_win
	_events = block.schedule(_audio, loop_cut_s)
	_prev_camera = get_viewport().get_camera_3d()
	_t = 0.0
	_shot = -1
	_card_at = -1.0
	_lead_left_s = 0.0
	is_playing = true
	print("[cine] start ", "victory" if did_win else "defeat")
	GameState.set_cine(true)  # Oculta el HUD y suelta la cámara de juego.
	# T-294 (D-039, BUG-008): el crepitar suena en t = 0 de la derrota (game_lost), antes del plano de la losa y del
	# fogonazo en flash_at_s. Una vez por derrota. Sin garganta.
	if not did_win and _has_delayed_flash(b):
		Audio.play_orox_eye_crackle()
	var rig := get_node_or_null(camera_rig_path) as CameraRig
	if not did_win and lost_cell.x >= 0 and rig != null and defeat_lead_in_s > 0.0:
		# T-137: la cámara de juego (plano de la losa) sigue activa; la cine espera en _process.
		_lead_left_s = clampf(defeat_lead_in_s, 1.5, 1.8)
		rig.begin_defeat_shot_now(lost_cell)
		set_process(true)
		return
	_start_block()


## true si algún plano de la tabla tiene fogonazo retrasado (flash_at_s > 0): el crepitar lo precede.
func _has_delayed_flash(b: CineEndBlock) -> bool:
	for shot: Dictionary in b.shots:
		if int(shot.get("flash_frames", 0)) > 0 and float(shot.get("flash_at_s", 0.0)) > 0.0:
			return true
	return false


## Arranque de la tabla (inmediato o al acabar el plano de la losa).
func _start_block() -> void:
	if _mole != null:
		_mole.set_cine_control(true)
	set_process(true)
	_advance(0.0)


func _process(delta: float) -> void:
	if not is_playing:
		return
	if _lead_left_s > 0.0:
		_lead_left_s -= delta
		if _lead_left_s <= 0.0:
			_lead_left_s = 0.0
			_prev_camera = get_viewport().get_camera_3d()  # La del jugador, ya en el plano de la losa.
			_start_block()
		return
	if _flash_frames > 0:
		_flash_frames -= 1
		_flash.visible = _flash_frames > 0
	_advance(delta)


func _advance(delta: float) -> void:
	_t += delta
	var i: int = block.shot_at(_t)
	if i < 0:
		i = block.shots.size()  # Pasado el bloque.
	while _shot < mini(i, block.shots.size() - 1):
		_enter_shot(_shot + 1)
	_fire_flash()
	_fire_due(_t)
	if _card_at >= 0.0 and _t >= _card_at:
		_card_at = -1.0
		if _card != null:
			_card.show_for(won, false)
	_update_dolly()
	if _t >= block.total_s and (_card == null or not _card.is_showing):
		_finish()


func _input(event: InputEvent) -> void:
	if not is_playing:
		return
	if event.is_action_pressed("restart"):
		abort()  # No se consume: Main lo ve en este frame y reinicia (round over + just_pressed).
		return
	if _lead_left_s > 0.0:
		get_viewport().set_input_as_handled()  # Plano de la losa: solo R actúa (arriba).
		return
	var pressed: bool = (event is InputEventKey or event is InputEventMouseButton or event is InputEventJoypadButton) \
			and event.is_pressed() and not event.is_echo()
	if pressed and skip_to_stamp_on_key:
		_skip_to_last()
	get_viewport().set_input_as_handled()


## T-284: dispara el fogonazo cuando el reloj del plano llega a flash_at_s (dura sus flash_frames frames).
func _fire_flash() -> void:
	if _flash_at_s < 0.0 or _shot < 0 or _t - block.starts[_shot] < _flash_at_s:
		return
	_flash_frames = int(block.shots[_shot].get("flash_frames", 0))
	_flash.visible = _flash_frames > 0
	_flash_at_s = -1.0


## Salta al tampón: se descartan los sonidos pendientes de los planos saltados (los cortes, no).
func _skip_to_last() -> void:
	var last: int = block.shots.size() - 1
	if _shot >= last:
		return
	var from_t: float = block.starts[last] - 0.001
	var keep: Array[Dictionary] = []
	for e: Dictionary in _events:
		var kind: String = String(e["kind"])
		if float(e["t"]) >= from_t or kind == "stop" or kind == "loop_stop":
			keep.append(e)
	_events = keep
	_t = block.starts[last]
	_enter_shot(last)
	_fire_due(_t)


func _enter_shot(i: int) -> void:
	_shot = i
	var shot: Dictionary = block.shots[i]
	_dolly = {}
	var cam_name: String = String(shot.get("camera", ""))
	if cam_name.is_empty():
		_black.visible = true  # Plano negro (tampón, negro de la derrota).
	else:
		_black.visible = false
		_frame(shot, cam_name)
	_flash_frames = 0
	_flash.visible = false
	# T-284: flash_at_s retrasa el fogonazo (reloj del plano, como sfx_at_s); sin la clave sale al entrar (0 s).
	_flash_at_s = float(shot.get("flash_at_s", 0.0)) if int(shot.get("flash_frames", 0)) > 0 else -1.0
	_apply_crt(shot.get("crt", {}))
	_apply_mole(shot.get("mole"))
	if i == block.shots.size() - 1:
		_card_at = block.starts[i] + CineEndBlock.stamp_at(shot)


## Encuadre: marcador (o su respaldo) con el fov de la tabla; dolly de camera a camera_to.
func _frame(shot: Dictionary, cam_name: String) -> void:
	var used: String = CineEndBlock.resolve_marker(cam_name, func(n: String) -> bool: return _marker(n) != null, marker_fallbacks)
	if used.is_empty():
		if _prev_camera != null and is_instance_valid(_prev_camera):
			_prev_camera.make_current()  # Respaldo final: cámara de juego.
		return
	if used != cam_name:
		push_warning("CineEndDirector: falta el marcador %s; uso %s" % [cam_name, used])
	var m: Node3D = _marker(used)
	_camera.global_transform = m.global_transform
	var fov: float = float(shot.get("fov", 0.0))
	# El fov de la tabla es para su marcador; un respaldo conserva el de la cámara de juego.
	_camera.fov = fov if fov > 0.0 and used == cam_name else (_prev_camera.fov if _prev_camera != null and is_instance_valid(_prev_camera) else 75.0)
	_camera.make_current()
	if String(shot.get("move", "fixed")).begins_with("dolly") and used == cam_name:
		var to_name: String = String(shot.get("camera_to", ""))
		var b_used: String = CineEndBlock.resolve_marker(to_name, func(n: String) -> bool: return _marker(n) != null, {})
		var b: Transform3D
		if b_used.is_empty():  # Sin B: dolly lateral a lo largo del eje X del marcador A.
			b = m.global_transform.translated(m.global_transform.basis.x.normalized() * float(shot.get("dolly_len_m", 0.0)))
		else:
			b = _marker(b_used).global_transform
		_dolly = {"a": m.global_transform, "b": b, "t0": _t, "len_s": CineEndBlock.dolly_s(shot)}


func _update_dolly() -> void:
	if _dolly.is_empty():
		return
	var u: float = (_t - float(_dolly["t0"])) / maxf(float(_dolly["len_s"]), 0.001)
	_camera.global_transform = CineEndBlock.dolly(_dolly["a"], _dolly["b"], u)


func _apply_crt(crt: Dictionary) -> void:
	if _crt == null or not _crt.has_method("show_cine_state"):
		return
	for screen: String in crt:
		_crt.call("show_cine_state", StringName(screen), String(crt[screen]))


func _apply_mole(spec: Variant) -> void:
	if _mole == null or not spec is Dictionary:
		return
	var clip: StringName = CineDirector.resolve_mole_clip(spec as Dictionary, _mole)
	var at: Node3D = _marker(String((spec as Dictionary).get("marker", "")) + mole_marker_suffix)
	_mole.cine_pose(clip, at, StringName(String((spec as Dictionary).get("freeze_frame", ""))))


func _fire_due(t: float) -> void:
	while not _events.is_empty() and float(_events[0]["t"]) <= t:
		var e: Dictionary = _events.pop_front()
		match String(e["kind"]):
			"play":
				_play(String(e["name"]), float(e.get("tail_window_s", -1.0)))
			"stop":
				_pool.stop(String(e["name"]))
			"alternate":
				var files: Array = e["files"]
				var key: String = "|".join(PackedStringArray(files))
				var k: int = CineEndBlock.pick_alternate(files.size(), int(_alt_last.get(key, -1)), _rng, bool(e.get("no_repeat", true)))
				_alt_last[key] = k
				if not files.is_empty():
					_play(String(files[k]))
			"loop":
				_pool.loop(String(e["name"]), float(e["db"]), float(e["fade_s"]))
			"loop_stop":
				_pool.stop_loop(String(e["name"]), float(e["fade_s"]))


## El acúfeno de derrota ya lo da Audio (T-056i): aquí no se dobla (igual que RoundEndCard).
func _play(sfx_name: String, tail_window_s: float = -1.0) -> void:
	if sfx_name.begins_with("tinnitus") and not won and Audio.plays_defeat_tinnitus():
		return
	_pool.play(sfx_name, tail_window_s)


## R o board_reset: fuera en el mismo frame. La tarjeta la quita su propio board_reset.
func abort() -> void:
	if not is_playing:
		return
	if _card != null and _card.is_showing:
		_card.cancel()
	_release()


func _finish() -> void:
	_release()


func _release() -> void:
	if is_playing:
		print("[cine] end ", "victory" if won else "defeat")
	is_playing = false
	set_process(false)
	_events.clear()
	_card_at = -1.0
	_flash_at_s = -1.0
	_flash_frames = 0
	_dolly = {}
	_black.visible = false
	_flash.visible = false
	_pool.stop_all(loop_cut_s)
	if _crt != null and _crt.has_method("restore"):
		_crt.call("restore")
	if _mole != null and is_instance_valid(_mole):
		_mole.set_cine_control(false)
	if _prev_camera != null and is_instance_valid(_prev_camera):
		_prev_camera.make_current()
	GameState.set_cine(false)


func _marker(marker_name: String) -> Node3D:
	if marker_name.is_empty():
		return null
	var shots := get_node_or_null(shots_path)
	return shots.get_node_or_null(marker_name) as Node3D if shots != null else null


func _build_overlay() -> void:
	_overlay = CanvasLayer.new()
	_overlay.name = "EndOverlay"
	_overlay.layer = overlay_layer
	add_child(_overlay)
	_black = ColorRect.new()
	_black.name = "Black"
	_black.color = Color.BLACK
	_flash = ColorRect.new()
	_flash.name = "Flash"
	_flash.color = Color.WHITE
	for r: ColorRect in [_black, _flash]:
		r.set_anchors_preset(Control.PRESET_FULL_RECT)
		r.mouse_filter = Control.MOUSE_FILTER_IGNORE
		r.visible = false
		_overlay.add_child(r)
