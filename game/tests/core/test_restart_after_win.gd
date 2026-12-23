@tool
extends McpTestSuite
## T-616 (bloque 1, T-613): R tras una victoria, por la ruta real (Main._process + CineEndDirector._input),
## sin llamar a new_round directo. Cubre tambien que R baja is_looking (CameraRig, board_reset).
## La suite es sincrona: _process se llama a mano, igual que lo haria el bucle de frames.

const MAIN_SCENE: String = "res://scenes/main/main.tscn"

var _main: Main
var _rig: CameraRig


func suite_name() -> String:
	return "restart_after_win"


func suite_setup(_ctx: Dictionary) -> void:
	if Engine.is_editor_hint():
		skip_suite("Necesita autoloads reales (GameState/Events): se prueba con run_tests_headless.ps1.")


func setup() -> void:
	var packed := load(MAIN_SCENE) as PackedScene
	_main = packed.instantiate() as Main
	(Engine.get_main_loop() as SceneTree).root.add_child(_main)
	_rig = _main.get_node("%CameraRig") as CameraRig
	Input.action_release("restart")
	GameState.new_round(false)


func teardown() -> void:
	Input.action_release("restart")
	GameState.set_cine(false)
	if is_instance_valid(_main):
		_main.free()
	GameState.phase = GameState.Phase.READY


func _press_restart_event() -> InputEventAction:
	var ev := InputEventAction.new()
	ev.action = &"restart"
	ev.pressed = true
	return ev


## Victoria sin cine en curso: R en Main._process devuelve la fase a READY.
func test_r_after_win_without_cine() -> void:
	GameState.win()
	assert_eq(GameState.phase, GameState.Phase.WON, "precondicion: ganada")
	Input.action_press("restart")
	_main._process(1.0 / 60.0)
	assert_eq(GameState.phase, GameState.Phase.READY, "R tras victoria sin cine reinicia")
	Input.action_release("restart")
	_main._process(1.0 / 60.0)


## Victoria con el cine de final sonando: el InputEvent llega a CineEndDirector._input, que aborta el cine
## sin consumir; en el mismo frame Main._process ve R y reinicia (ruta real de R, T-049y).
func test_r_after_win_with_end_cine() -> void:
	var d := CineEndDirector.new()
	d.keep_defeat_block = true
	(Engine.get_main_loop() as SceneTree).root.add_child(d)
	GameState.win()
	d.play(true)
	assert_true(GameState.is_cine, "precondicion: cine de victoria en marcha")
	# Con cine activo Main no reinicia aunque R este pulsada: espera al abort del director.
	Input.action_press("restart")
	_main._process(1.0 / 60.0)
	assert_eq(GameState.phase, GameState.Phase.WON, "sin evento de entrada el cine retiene el reinicio")
	d._input(_press_restart_event())
	assert_false(GameState.is_cine, "el evento de R aborta el cine")
	_main._process(1.0 / 60.0)
	assert_eq(GameState.phase, GameState.Phase.READY, "R tras victoria con cine reinicia")
	Input.action_release("restart")
	d.free()


## Reentrada: ganar y reiniciar dos veces seguidas con R mantenida entre medias.
func test_r_after_win_is_repeatable() -> void:
	for n: int in 2:
		GameState.win()
		Input.action_release("restart")
		_main._process(1.0 / 60.0)  # suelta R: baja _hold_needs_release
		Input.action_press("restart")
		_main._process(1.0 / 60.0)
		assert_eq(GameState.phase, GameState.Phase.READY, "vuelta %d: R reinicia tras ganar" % n)
	Input.action_release("restart")


## T-616 bloque 3: R baja is_looking (CameraRig._on_board_reset con board_reset).
func test_r_clears_is_looking() -> void:
	if _rig == null or _rig.get("_look_camera") == null:
		skip("CameraRig sin camara de vigilancia en este montaje.")
		return
	_rig._set_looking(true)
	assert_true(GameState.is_looking, "precondicion: mirando")
	GameState.new_round()
	assert_false(GameState.is_looking, "R apaga la vista Mirar")
