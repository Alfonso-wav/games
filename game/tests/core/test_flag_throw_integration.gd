@tool
extends McpTestSuite
## T-415: integración headless del lanzamiento de bandera (T-392.1) sobre main.tscn real.
## La suite es síncrona: no hay bucle de frames, así que el tiempo se mueve a mano (_frame replica
## _physics_process sin movimiento) y la suelta (que va por call_later) se llama directa, igual que
## haría el temporizador. Los temporizadores de call_later no se pueden esperar aquí: el polvo tras el
## hitstop se comprueba por estado (diferido, no inmediato, y con generation distinta tras reiniciar).

const MAIN_SCENE: String = "res://scenes/main/main.tscn"
const CELL: Vector2i = Vector2i(2, 2)
const DT: float = 1.0 / 60.0

var _main: Main
var _mole: Mole
var _board: Board
var _dust: FlagPlantDust
var _blocked: Array = []
var _impacted: Array[Vector2i] = []
var _counter_events: int = 0


func suite_name() -> String:
	return "flag_throw_integration"


func suite_setup(_ctx: Dictionary) -> void:
	if Engine.is_editor_hint():
		skip_suite("Necesita autoloads reales (GameState/Events): se prueba con run_tests_headless.ps1.")


func setup() -> void:
	var packed := load(MAIN_SCENE) as PackedScene
	_main = packed.instantiate() as Main
	(Engine.get_main_loop() as SceneTree).root.add_child(_main)
	_mole = _main.get_node("%Mole") as Mole
	_board = _main.get_node("%Board") as Board
	_dust = _main.get_node_or_null("FlagPlantDust") as FlagPlantDust
	_blocked.clear()
	_impacted.clear()
	_counter_events = 0
	Events.action_blocked.connect(_on_blocked)
	Events.mine_counter_changed.connect(_on_counter)
	_mole.flag_impacted.connect(_on_impacted)
	GameState.new_round(false)
	_aim(CELL)


func teardown() -> void:
	if Events.action_blocked.is_connected(_on_blocked):
		Events.action_blocked.disconnect(_on_blocked)
	if Events.mine_counter_changed.is_connected(_on_counter):
		Events.mine_counter_changed.disconnect(_on_counter)
	if is_instance_valid(_main):
		_main.free()
	GameState.phase = GameState.Phase.READY


func _on_blocked(cell: Vector2i, kind: StringName) -> void:
	_blocked.append([cell, kind])


func _on_counter(_remaining: int) -> void:
	_counter_events += 1


func _on_impacted(cell: Vector2i) -> void:
	_impacted.append(cell)


## Fija la losa objetivo sin pasar por la posición del topo.
func _aim(cell: Vector2i) -> void:
	_mole._target_cell = cell
	_mole._has_target = true


## Un tic de física sin movimiento: mismo orden que Mole._physics_process.
func _frame(delta: float = DT) -> void:
	_mole._lock_left_s = maxf(_mole._lock_left_s - delta, 0.0)
	_mole._step_throw(delta)
	if GameState.accepts_mole_input():
		_mole._handle_actions()
	_mole._pending_probe = false
	_mole._pending_flag = false


func _press_flag() -> void:
	var ev := InputEventAction.new()
	ev.action = &"flag"
	ev.pressed = true
	_mole._unhandled_input(ev)


## Pulsa y lanza: deja la bandera en el aire (suelta hecha, sin impactar).
func _throw_in_flight() -> void:
	_press_flag()
	_frame()
	_mole._throw_release(CELL)  # lo que haría call_later al acabar la anticipación


func _fly_to_impact() -> void:
	var guard: int = 0
	while _mole.is_throwing() and guard < 200:
		_frame(0.05)
		guard += 1


func _flags() -> int:
	return _blocked.size()


# --- 1. La casilla cambia solo en el impacto ----------------------------------------------

func test_flag_and_counter_change_only_at_impact() -> void:
	assert_true(_mole.flag_masts != null, "Main cablea flag_masts en el topo")
	var before: int = GameState.mines_remaining
	var events_before: int = _counter_events
	_press_flag()
	assert_eq(_board.get_tile_state(CELL), BoardModel.CellState.COVERED, "pulsar no marca")
	_frame()
	assert_true(_mole.is_throwing(), "la pulsación arranca el lanzamiento")
	assert_eq(_mole.throws_started, 1, "un lanzamiento empezado")
	assert_eq(_board.get_tile_state(CELL), BoardModel.CellState.COVERED, "anticipación: aún tapada")
	_mole._throw_release(CELL)
	assert_true(_mole.has_projectile(), "tras la suelta hay proyectil")
	_frame(0.1)
	assert_eq(_board.get_tile_state(CELL), BoardModel.CellState.COVERED, "en vuelo: aún tapada")
	assert_eq(GameState.mines_remaining, before, "en vuelo: contador sin tocar")
	assert_eq(_counter_events, events_before, "en vuelo: sin mine_counter_changed")
	assert_true(_impacted.is_empty(), "en vuelo: sin flag_impacted")
	_fly_to_impact()
	assert_eq(_impacted, [CELL] as Array[Vector2i], "un solo impacto")
	assert_eq(_board.get_tile_state(CELL), BoardModel.CellState.FLAGGED, "impacto: FLAGGED")
	assert_eq(GameState.mines_remaining, before - 1, "impacto: contador -1")
	assert_eq(_mole.throws_landed, 1, "throws_landed 1")
	assert_false(_mole.has_projectile(), "proyectil liberado")
	assert_true(_mole.mast_world.has(CELL), "mástil registrado")


# --- 2. Cancelaciones ----------------------------------------------------------------------

func _assert_clean(label: String) -> void:
	assert_false(_mole.is_throwing(), "%s: sin lanzamiento" % label)
	assert_false(_mole.has_projectile(), "%s: sin proyectil" % label)
	assert_true(_mole.mast_world.is_empty() or label.begins_with("victoria") or label.begins_with("derrota"),
			"%s: sin mástiles" % label)
	assert_eq(_board.get_tile_state(CELL), BoardModel.CellState.COVERED, "%s: losa tapada" % label)


func test_cancel_by_reset_five_times_then_throw_works() -> void:
	for i: int in 5:
		_throw_in_flight()
		assert_true(_mole.has_projectile(), "ciclo %d: en vuelo" % i)
		GameState.new_round(false)
		_aim(CELL)
		_assert_clean("reset %d" % i)
		_frame(1.0)  # tic largo tras cancelar: no debe impactar ni romper nada
		assert_true(_impacted.is_empty(), "reset %d: sin impacto fantasma" % i)
	_throw_in_flight()
	_fly_to_impact()
	assert_eq(_board.get_tile_state(CELL), BoardModel.CellState.FLAGGED, "tras 5 resets el lanzamiento funciona")


func test_cancel_in_anticipation_by_reset() -> void:
	_press_flag()
	_frame()
	assert_true(_mole.is_throwing(), "en anticipación")
	GameState.new_round(false)
	_aim(CELL)
	assert_false(_mole.is_throwing(), "reset en anticipación cancela")
	_mole._throw_release(CELL)  # el call_later viejo se descarta; aunque llegara, no debe soltar
	assert_false(_mole.has_projectile(), "suelta tardía sin lanzamiento: nada")


func test_defeat_mid_flight_leaves_clean_state_and_next_round_works() -> void:
	_throw_in_flight()
	GameState.lose(Vector2i(0, 0))
	_mole._on_mine_exploded(Vector2i(0, 0))
	assert_false(_mole.is_throwing(), "derrota: sin lanzamiento")
	assert_false(_mole.has_projectile(), "derrota: sin proyectil")
	_frame(1.0)
	assert_true(_impacted.is_empty(), "derrota: no impacta")
	assert_eq(_board.get_tile_state(CELL), BoardModel.CellState.COVERED, "derrota: losa intacta")
	GameState.new_round(false)
	_aim(CELL)
	_throw_in_flight()
	_fly_to_impact()
	assert_eq(_board.get_tile_state(CELL), BoardModel.CellState.FLAGGED, "tras derrota + reinicio: funciona")


func test_victory_mid_flight_leaves_clean_state_and_next_round_works() -> void:
	_throw_in_flight()
	GameState.win()
	assert_false(_mole.is_throwing(), "victoria: sin lanzamiento")
	assert_false(_mole.has_projectile(), "victoria: sin proyectil")
	_frame(1.0)
	assert_true(_impacted.is_empty(), "victoria: no impacta")
	assert_eq(_board.get_tile_state(CELL), BoardModel.CellState.COVERED, "victoria: losa intacta")
	GameState.new_round(false)
	_aim(CELL)
	_throw_in_flight()
	_fly_to_impact()
	assert_eq(_board.get_tile_state(CELL), BoardModel.CellState.FLAGGED, "tras victoria + reinicio: funciona")


func test_round_over_before_release_cancels_throw() -> void:
	_press_flag()
	_frame()
	GameState.phase = GameState.Phase.WON  # sin señal: la suelta debe verlo por sí misma
	_mole._throw_release(CELL)
	assert_false(_mole.is_throwing(), "suelta con la ronda cerrada: cancela")
	assert_false(_mole.has_projectile(), "sin proyectil")


# --- 3. Diez pulsaciones con una bandera en el aire ------------------------------------------

func test_ten_presses_during_throw_give_one_flag_and_nine_blocked_taps() -> void:
	var before: int = GameState.mines_remaining
	_press_flag()  # pulsación 1: lanza
	_frame()
	_mole._throw_release(CELL)
	for i: int in 9:
		_press_flag()
		_frame(0.02)
	var flag_blocks: int = 0
	for b: Array in _blocked:
		if b[1] == &"flag":
			flag_blocks += 1
	assert_eq(flag_blocks, 9, "9 blocked_tap de bandera")
	assert_eq(_blocked.size(), 9, "ningún otro bloqueo")
	assert_eq(_mole.throws_started, 1, "solo un lanzamiento")
	_fly_to_impact()
	assert_eq(_impacted.size(), 1, "un impacto")
	assert_eq(GameState.mines_remaining, before - 1, "una sola bandera en el contador")
	assert_eq(_board.get_tile_state(CELL), BoardModel.CellState.FLAGGED, "FLAGGED")


func test_probe_press_during_throw_is_also_blocked() -> void:
	_throw_in_flight()
	var ev := InputEventAction.new()
	ev.action = &"probe"
	ev.pressed = true
	_mole._unhandled_input(ev)
	_frame()
	assert_eq(_blocked.size(), 1, "una pulsación de sonda bloqueada")
	assert_eq(_blocked[0][1], &"probe", "tipo probe")
	assert_eq(_board.get_tile_state(CELL), BoardModel.CellState.COVERED, "no se sondeó")


# --- 4. Polvo tras el hitstop ---------------------------------------------------------------

func test_dust_is_deferred_by_hitstop_and_discarded_on_restart() -> void:
	assert_true(_dust != null, "Main instancia FlagPlantDust")
	var hitstop: float = GameState.config.get_float("mole", "flag_throw_hitstop_s", 0.05)
	assert_true(hitstop > 0.0, "hitstop > 0 en board.json")
	var home: Vector3 = _dust.global_position
	var gen_before: int = GameState.generation
	_throw_in_flight()
	_fly_to_impact()
	assert_eq(_board.get_tile_state(CELL), BoardModel.CellState.FLAGGED, "plantada")
	assert_eq(_dust.global_position, home, "en el impacto el polvo aún no sale (espera el hitstop)")
	assert_eq(GameState.generation, gen_before, "la llamada diferida está viva")
	GameState.new_round(false)  # reinicio dentro de la ventana: call_later queda obsoleto
	assert_true(GameState.generation != gen_before, "el reinicio invalida la llamada diferida")
	assert_eq(_dust.global_position, home, "tras reiniciar el polvo no salió")


func test_dust_plays_immediately_without_hitstop_and_only_when_flagged() -> void:
	var section: Dictionary = GameState.config.get_section("mole")
	var saved: Variant = section.get("flag_throw_hitstop_s")
	section["flag_throw_hitstop_s"] = 0.0
	var home: Vector3 = _dust.global_position
	_throw_in_flight()
	_fly_to_impact()
	var expected: Vector3 = _mole.mast_world[CELL] as Vector3
	assert_eq(_dust.global_position, expected, "sin hitstop el polvo sale en el impacto, en el mástil")
	assert_true(expected != home, "el polvo se movió")
	# Quitar la bandera (casilla ya no FLAGGED tras el toggle) no levanta polvo.
	_dust.global_position = home
	_main._on_flag_impacted_dust(CELL)  # ya FLAGGED y con mástil: suena
	assert_eq(_dust.global_position, expected, "FLAGGED + mástil: suena")
	_dust.global_position = home
	_board.resolve_flag(CELL)  # toggle: vuelve a COVERED
	_main._on_flag_impacted_dust(CELL)
	assert_eq(_dust.global_position, home, "casilla no FLAGGED: sin polvo")
	if saved == null:
		section.erase("flag_throw_hitstop_s")
	else:
		section["flag_throw_hitstop_s"] = saved


## T-418 (spec T.8.2): en reposo el carcaj muestra 3 (flag_4 oculto de forma permanente), la bandera sale en la
## pulsacion (2 visibles) y reaparece con la reposicion; un reinicio lo deja en 3 al instante.
## T-491: desde T-463 (D-064) el defecto es hide_on="release" (E-12/E-13); este test fija el modo "press".
func test_quiver_shows_three_at_rest_hides_on_press_and_resets() -> void:
	assert_eq(_mole.quiver_visible_count(), 3, "reposo: 3 visibles")
	assert_eq(_mole.quiver_hidden_count(), 0, "reposo: ninguna sacada")
	_mole._ft["flag_quiver_hide_on"] = "press"
	_mole._try_flag_throw(CELL)
	assert_eq(_mole.quiver_visible_count(), 2, "pulsacion: se oculta una al instante (antes de la suelta)")
	_mole._refill_left_s = 0.01  # el reloj de reposicion del carcaj (T-546.4: antes _refill_quiver, sin uso)
	_mole._step_throw(0.05)
	assert_eq(_mole.quiver_hidden_count(), 0, "reposicion: la bandera vuelve")
	assert_eq(_mole.quiver_visible_count(), 3, "tras reponer: 3")
	_mole._try_flag_throw(CELL)
	assert_eq(_mole.quiver_visible_count(), 2, "segundo lanzamiento: se oculta otra")
	_mole._cancel_throw()
	assert_eq(_mole.quiver_visible_count(), 3, "reinicio: 3 al instante")
