class_name Main
extends Node3D
## Raíz de composición: inyecta referencias, conecta las señales locales entre hermanos y
## arranca la ronda. También es el dueño del flujo global de entrada (ARCHITECTURE.md §6.5):
## pausa, salir, reinicio con R mantenido o instantáneo, pausa al perder el foco y ratón
## capturado. process_mode = ALWAYS: sigue leyendo la entrada con el árbol en pausa.
## Emite en Events: restart_hold_progress, restart_hold_cancelled.

var _hold_s: float = 0.0
## Tras reiniciar o al acabar la partida con R pulsada, hay que soltar R antes de volver a usarla.
var _hold_needs_release: bool = false
var _restart_hold_s: float = 0.6
## Derrota (spec 2.0 V.8): fogonazo defeat.flash_s y después negro defeat.black_cut_s.
var _defeat_flash_s: float = 0.1
var _defeat_black_s: float = 0.4

## T-274: derrota de Orox de pie (null = ruta antigua: fogonazo/negro por call_later y cine D1).
var _orox_defeat: OroxDefeatSequence

## T-392.1: polvo de clavado (T-405), instanciado una vez como hijo de Main.
const PLANT_DUST_SCENE: String = "res://scenes/vfx/flag_plant_dust.tscn"
var _plant_dust: FlagPlantDust

@onready var _board: Board = %Board
@onready var _mole: Mole = %Mole
@onready var _camera_rig: CameraRig = %CameraRig


func _ready() -> void:
	_restart_hold_s = GameState.config.get_float("input", "restart_hold_s", _restart_hold_s)
	_defeat_flash_s = GameState.config.get_float("defeat", "flash_s", _defeat_flash_s)
	_defeat_black_s = GameState.config.get_float("defeat", "black_cut_s", _defeat_black_s)
	Events.board_reset.connect(_set_blackout.bind(false))
	Events.board_reset.connect(_clear_defeat_flash)  # T-611: R apaga el fogonazo
	_setup_orox_defeat()
	_mole.board = _board
	_board.avoid_target = _mole  # T-037.15 (M3): los números 3D cercanos encogen bajo el topo.
	_mole.camera_rig = _camera_rig
	_camera_rig.target = _mole
	_mole.probe_impacted.connect(_board.resolve_probe)
	_mole.flag_impacted.connect(_board.resolve_flag)
	if _board.flag_masts != null:
		_board.flag_masts.mast_positions = _mole.mast_world
		_mole.flag_masts = _board.flag_masts
		_mole.mast_gated.connect(_board.flag_masts.gate_to_marker)
	_setup_plant_dust()
	Events.game_paused.connect(_on_game_paused)
	Events.game_resumed.connect(_on_game_resumed)
	Events.game_lost.connect(_on_game_lost)
	Events.game_won.connect(_on_game_won)
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	# Después de conectar todo: el arranque usa el mismo camino que el reinicio.
	GameState.new_round()
	# T-049i: apertura en frío. El tablero ya está repuesto detrás; la tarjeta tapa la imagen.
	var cine := get_node_or_null("CineDirector") as CineDirector
	if cine == null:
		cine = CineDirector.new()
		cine.name = "CineDirector"
		add_child(cine)
	if _wants_opening() and cine.should_play_opening():  # Falso en headless y con --no-cine (tests, QA).
		cine.play_opening()
	# T-049i.5: tarjeta de fin de ronda; con --no-cine o en headless no se crea.
	RoundEndCard.attach_to(self, get_node_or_null("HUD"), OS.get_cmdline_user_args(), DisplayServer.get_name())
	# T-049y: finales con cámara; después de la tarjeta, que es su último plano.
	if get_node_or_null("CineEndDirector") == null:
		CineEndDirector.attach_to(self, OS.get_cmdline_user_args(), DisplayServer.get_name())


## La apertura es de la sala grande: un nivel con otro arranque lo sobrescribe a false (T-629.17a).
func _wants_opening() -> bool:
	return true


func _process(delta: float) -> void:
	if not Input.is_action_pressed("restart"):
		_hold_needs_release = false
	if GameState.is_paused or GameState.is_cine:
		return
	if GameState.is_round_over():
		if Input.is_action_just_pressed("restart") and not _hold_needs_release:
			_restart()
		return
	_update_restart_hold(delta)


func _input(event: InputEvent) -> void:
	if GameState.is_cine:
		return  # T-049i: durante el cine ni pausa ni R (CineDirector consume la entrada antes).
	if event.is_action_pressed("pause"):
		GameState.set_paused(not GameState.is_paused)
		get_viewport().set_input_as_handled()
	elif event.is_action_pressed("toggle_camera_shake") and GameState.is_paused:
		GameState.set_camera_shake(not GameState.camera_shake_enabled)  # spec 2.0 V.5
		get_viewport().set_input_as_handled()
	elif event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_O 			and GameState.is_paused and GameState.orox_active:
		GameState.set_eye_pulse(not GameState.eye_pulse_enabled)  # T-341 (D-034 a)
		get_viewport().set_input_as_handled()
	elif event.is_action_pressed("quit") and GameState.is_paused:
		get_tree().quit()
	elif event is InputEventMouseButton and event.is_pressed() and not GameState.is_paused \
			and Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
		# Spec §9.3: este clic solo recaptura el cursor; no sondea ni planta.
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
		get_viewport().set_input_as_handled()


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT and is_inside_tree() and not GameState.is_cine:  # T-546.4: sin pausa durante el cine
		GameState.set_paused(true)


## Reinicio mantenido en READY/PLAYING (spec §8.4).
func _update_restart_hold(delta: float) -> void:
	if Input.is_action_pressed("restart") and not _hold_needs_release:
		_hold_s += delta
		var ratio: float = clampf(_hold_s / maxf(_restart_hold_s, 0.001), 0.0, 1.0)
		Events.restart_hold_progress.emit(ratio)
		if ratio >= 1.0:
			_restart()
	elif _hold_s > 0.0:
		_cancel_hold()


func _restart() -> void:
	_hold_s = 0.0
	_hold_needs_release = true
	# El Hud oculta el anillo con board_reset.
	GameState.new_round()


func _cancel_hold() -> void:
	_hold_s = 0.0
	Events.restart_hold_cancelled.emit()


# --- Manejadores ----------------------------------------------------------------------

func _on_game_paused() -> void:
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	if _hold_s > 0.0:
		_cancel_hold()


func _on_game_resumed() -> void:
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


## Spec §15.10: si R estaba mantenida al terminar la partida, se cancela y hay que soltarla.
@warning_ignore("unused_parameter")
func _on_game_lost(cell: Vector2i) -> void:
	_end_hold_on_round_over()
	if _orox_defeat != null:
		_orox_defeat.begin()  # T-274: mismo reloj para fogonazo, negro, minas, imagen y mensaje.
		return
	# Spec 2.0 V.8: t = flash_s → negro; t = flash_s + black_cut_s → vuelve la imagen. call_later
	# descarta las llamadas de una ronda anterior, así que R durante el negro lo quita en el mismo frame
	# (board_reset → _set_blackout(false)).
	GameState.call_later(_defeat_flash_s, _set_blackout.bind(true))
	GameState.call_later(_defeat_flash_s + _defeat_black_s, _set_blackout.bind(false))


## T-274: crea la secuencia. Orox: si orox.json dice que no cae. T-383: Tento también la usa (solo claves de tiempo,
## sin ojos ni orox/*) para la línea T.4 de la spec. Sin datos queda la ruta antigua.
func _setup_orox_defeat() -> void:
	var orox_on: bool = _mole.use_orox
	var cfg: Dictionary = OroxDefeatSequence.load_timing_config(orox_on)
	if cfg.is_empty():
		return
	_orox_defeat = OroxDefeatSequence.new()
	_orox_defeat.name = "OroxDefeatSequence"
	_orox_defeat.process_mode = Node.PROCESS_MODE_ALWAYS
	_orox_defeat.configure(cfg, _defeat_flash_s, _defeat_black_s)
	if orox_on:
		_orox_defeat.eyes = _mole.get_node_or_null("OroxEyeController") as OroxEyeController
	else:
		_orox_defeat.defeat_loop_due.connect(_mole.play_defeat_loop)
	add_child(_orox_defeat)
	Events.board_reset.connect(_orox_defeat.cancel)


func _clear_defeat_flash() -> void:
	GameState.set_defeat_flash(false)


func _set_blackout(active: bool) -> void:
	GameState.set_blackout(active)  # T-037.15 (M1): GameState emite defeat_blackout_changed.


@warning_ignore("unused_parameter")
func _on_game_won(time_s: float) -> void:
	_end_hold_on_round_over()


func _end_hold_on_round_over() -> void:
	if Input.is_action_pressed("restart"):
		_hold_needs_release = true
	if _hold_s > 0.0:
		_cancel_hold()


## T-392.1 + T-405: polvo de clavado en el impacto de la bandera lanzada. Se conecta después de
## resolve_flag, así que solo suena cuando la casilla ya quedó FLAGGED (quitar no levanta polvo).
func _setup_plant_dust() -> void:
	var scene := load(PLANT_DUST_SCENE) as PackedScene
	if scene == null:
		return
	_plant_dust = scene.instantiate() as FlagPlantDust
	if _plant_dust == null:
		return
	_plant_dust.name = "FlagPlantDust"
	add_child(_plant_dust)
	_mole.flag_impacted.connect(_on_flag_impacted_dust)


func _on_flag_impacted_dust(cell: Vector2i) -> void:
	if _plant_dust == null or _board.get_tile_state(cell) != BoardModel.CellState.FLAGGED:
		return
	if not _mole.mast_world.has(cell):
		return
	# T-408 opción (b): el polvo sale al acabar el hitstop (más peso). El hitstop no usa time_scale.
	var hitstop_s: float = GameState.config.get_float("mole", "flag_throw_hitstop_s", 0.05)
	var pos: Vector3 = _mole.mast_world[cell] as Vector3
	# T-413: FOV kick y temblor de cámara durante el hitstop (0 = desactivado).
	_camera_rig.flag_impact_kick(hitstop_s, -absf(GameState.config.get_float("mole", "flag_throw_fov_kick_deg", 0.0)),
			GameState.config.get_float("mole", "flag_throw_shake_m", 0.0))
	if hitstop_s <= 0.0:
		_plant_dust.play_at(pos)
	else:
		GameState.call_later(hitstop_s, _plant_dust.play_at.bind(pos))
