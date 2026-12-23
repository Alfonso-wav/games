extends Node
## Autoload «GameState»: máquina de estados de la partida (spec T-003 §3), cronómetro,
## contador de minas, generación de ronda y datos cargados de board.json.
##
## Es la única autoridad sobre la fase. Board le comunica los resultados del modelo y
## GameState emite los hechos de partida en Events. Las reglas del buscaminas están en
## BoardModel (scripts/core/), no aquí.

enum Phase {
	READY,    ## Tablero tapado, sin minas, cronómetro a 0. Se puede mover y poner banderas.
	PLAYING,  ## Minas colocadas. Cronómetro en marcha.
	WON,
	LOST,
}

var config: GameConfig
var phase: Phase = Phase.READY
var is_paused: bool = false
## Vista «Mirar» activa (GDD v2 §7.3): Tento no se mueve ni actúa; el cronómetro sigue.
var is_looking: bool = false
## Spec 2.0 V.8: negro de la derrota (0,1–0,5 s). «Mirar» no entra mientras dura.
var is_blackout: bool = false
## T-274: fogonazo de la derrota activo.
var is_defeat_flash: bool = false
## Spec 2.0 V.5: temblor de cámara al hombro. Se recuerda en la sesión; no se guarda.
var camera_shake_enabled: bool = true
## T-341 (D-034 a): pulso de los ojos de Orox. Encendido por defecto; apagado = brillo fijo. Se guarda en prefs.
var eye_pulse_enabled: bool = true
## T-375: espejo de Mole.use_orox (lo escribe Mole al instanciarse). Con false (Tento) nadie aplica orox.json > defeat_eyes.
var orox_active: bool = false
var elapsed_s: float = 0.0
var mines_remaining: int = 0
## Sube en cada board_reset. Lo retrasado guarda la suya y se descarta si no coincide (spec §2).
var generation: int = 0
## De sesión: true tras el primer sondeo válido. No se reinicia con R (spec §11).
var hint_seen_probe: bool = false
## T-049i: rondas jugadas en la sesión (1 = la primera). El capítulo visible es round_index + offset.
var round_index: int = 0
## T-049i: secuencia de cine en curso (apertura, T3). Bloquea la entrada del jugador.
var is_cine: bool = false


func _ready() -> void:
	config = GameConfig.load_from_file(GameConfig.DEFAULT_PATH)
	if config == null:
		push_error("GameState: no se pudo cargar board.json; se usan los valores por defecto de GameConfig.")
		config = GameConfig.new()
	mines_remaining = config.mine_count
	camera_shake_enabled = config.get_bool("camera", "handheld_shake_default_on", true)
	eye_pulse_enabled = UserPrefs.eye_pulse_enabled()


## T-629.5: cambia los datos del nivel; sin argumentos vuelve a board.json. Llámalo ANTES de que la escena
## haga _ready (en _enter_tree de su raíz): Board, Mole, cámara y HUD leen config una sola vez.
## Si el fichero no vale devuelve false y todo sigue como estaba. No toca round_index ni las preferencias.
func load_level(path: String = GameConfig.DEFAULT_PATH, quiet: bool = false) -> bool:
	var loaded: GameConfig = null
	if path == GameConfig.DEFAULT_PATH:
		loaded = GameConfig.load_from_file(path)
	else:
		loaded = GameConfig.load_level(path, quiet)
	if loaded == null:
		return false
	config = loaded
	generation += 1  # Descarta los call_later del nivel anterior.
	phase = Phase.READY
	elapsed_s = 0.0
	mines_remaining = config.mine_count
	set_looking(false)
	set_cine(false)
	set_blackout(false)
	set_defeat_flash(false)
	set_paused(false)
	return true


## Vista «Mirar» (T-037.15, M1): única vía para cambiarla. Solo emite si cambia de valor.
func set_looking(active: bool) -> void:
	if active == is_looking:
		return
	is_looking = active
	Events.look_view_changed.emit(active)


## Negro de la derrota (T-037.15, M1): única vía para cambiarlo. Solo emite si cambia.
func set_blackout(active: bool) -> void:
	if active == is_blackout:
		return
	is_blackout = active
	Events.defeat_blackout_changed.emit(active)


## T-274: fogonazo blanco de la derrota: única vía para cambiarlo. Solo emite si cambia.
func set_defeat_flash(active: bool) -> void:
	if active == is_defeat_flash:
		return
	is_defeat_flash = active
	Events.defeat_flash_changed.emit(active)


## T-049i: cine en curso. Única vía para cambiarlo (patrón de set_looking). Solo emite si cambia.
func set_cine(active: bool) -> void:
	if active == is_cine:
		return
	is_cine = active
	Events.cine_state_changed.emit(active)


## Spec 2.0 V.5: alterna el temblor de cámara (acción toggle_camera_shake, en la pausa).
func set_camera_shake(enabled: bool) -> void:
	camera_shake_enabled = enabled
	Events.camera_shake_toggled.emit(enabled)


## T-341 (D-034 a): enciende o apaga el pulso de los ojos y lo guarda. Idempotente (no emite si no cambia).
func set_eye_pulse(enabled: bool) -> void:
	if enabled == eye_pulse_enabled:
		return
	eye_pulse_enabled = enabled
	UserPrefs.set_eye_pulse_enabled(enabled)
	Events.eye_pulse_toggled.emit(enabled)


func _process(delta: float) -> void:
	# Con el árbol en pausa este nodo no procesa (process_mode heredado = pausable).
	# Única autoridad del tope (T-014 F9): el Hud solo da formato a un valor ya limitado.
	if phase == Phase.PLAYING:
		elapsed_s = minf(elapsed_s + delta, config.timer_cap_s)


# --- Ciclo de la ronda -----------------------------------------------------------

## board_reset (spec §3). Lo llama Main al arrancar y al reiniciar. Los nodos que
## escuchan Events.board_reset se reponen en el mismo frame.
## advance = false repone el tablero sin contar ronda nueva (p. ej. tras la apertura de cine).
func new_round(advance: bool = true) -> void:
	var was_playing: bool = round_index > 0 and not is_round_over()
	generation += 1
	if advance:
		round_index += 1
	phase = Phase.READY
	elapsed_s = 0.0
	mines_remaining = config.mine_count
	if advance:
		# T-611: R no deja flags de la ronda anterior (pausa, cine, negro, fogonazo). La apertura (advance = false) los respeta.
		set_cine(false)
		set_blackout(false)
		set_defeat_flash(false)
		set_paused(false)
	Events.board_reset.emit()
	Events.mine_counter_changed.emit(mines_remaining)
	if advance and round_index > 1:
		# board.json round_title.on_restart = false: R a media ronda no saca T4 (el índice sí sube).
		if not was_playing or config.get_bool("round_title", "on_restart", true):
			Events.round_card_requested.emit(round_index)


## Primer sondeo válido (lo llama Board justo después de emitir mines_placed).
func start_round() -> void:
	if phase != Phase.READY:
		return
	phase = Phase.PLAYING
	hint_seen_probe = true
	Events.timer_started.emit()


func set_mines_remaining(value: int) -> void:
	if value == mines_remaining:
		return
	mines_remaining = value
	Events.mine_counter_changed.emit(mines_remaining)


## Lo llama Board justo después de emitir mine_exploded.
func lose(cell: Vector2i) -> void:
	if is_round_over():
		return
	phase = Phase.LOST
	Events.game_lost.emit(cell)


func win() -> void:
	if is_round_over():
		return
	phase = Phase.WON
	Events.game_won.emit(elapsed_s)


func set_paused(paused: bool) -> void:
	if paused == is_paused:
		return
	is_paused = paused
	get_tree().paused = paused
	if paused:
		Events.game_paused.emit()
	else:
		Events.game_resumed.emit()


# --- Consultas ---------------------------------------------------------------------

func is_round_over() -> bool:
	return phase == Phase.WON or phase == Phase.LOST


## El topo se mueve y actúa solo en READY o PLAYING y sin pausa (spec §8).
func accepts_mole_input() -> bool:
	return not is_paused and not is_round_over() and not is_looking and not is_cine


# --- Utilidades ----------------------------------------------------------------------

## Llama a callback tras delay_s de juego (se congela en pausa). Se descarta si entretanto
## hubo un board_reset. Úsalo para TODO lo retrasado de la spec (impactos, anillos, paneles).
func call_later(delay_s: float, callback: Callable) -> void:
	var scheduled_generation: int = generation
	if delay_s > 0.0:
		await get_tree().create_timer(delay_s, false).timeout
	if scheduled_generation == generation and callback.is_valid():
		callback.call()
