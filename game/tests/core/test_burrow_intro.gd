@tool
extends McpTestSuite
## T-629.17a: plano de la boca del túnel. Visto entero, saltado, segunda vez, reintentos y mezcla de 10.
## La suite es síncrona: el tiempo se avanza con advance() y las teclas entran por el viewport real.

const SCENE: String = "res://scenes/levels/house_hall/house_hall.tscn"
const STEP: float = 1.0 / 60.0

var _root: HouseHall
var _intro: BurrowIntro
var _lamp: OmniLight3D
var _game_camera: Camera3D


func suite_name() -> String:
	return "burrow_intro"


func suite_setup(_ctx: Dictionary) -> void:
	if Engine.is_editor_hint():
		skip_suite("necesita el árbol de juego")


func setup() -> void:
	BurrowIntro.seen_this_session = false
	_open()


func teardown() -> void:
	_close()
	BurrowIntro.seen_this_session = false
	GameState.set_cine(false)
	GameState.load_level()
	GameState.phase = GameState.Phase.READY


func _open() -> void:
	_root = (load(SCENE) as PackedScene).instantiate() as HouseHall
	(Engine.get_main_loop() as SceneTree).root.add_child(_root)
	_intro = _root.get_node("BurrowIntro") as BurrowIntro
	_lamp = _root._lamp
	_game_camera = _root.get_viewport().get_camera_3d()


func _close() -> void:
	if _root != null and is_instance_valid(_root):
		_root.get_parent().remove_child(_root)
		_root.free()
	_root = null


func _play() -> bool:
	return _intro.play(_root.get_node("%Mole") as Mole, [_lamp])


func _run(seconds: float) -> void:
	var t: float = 0.0
	while t < seconds and _intro.is_playing:
		_intro.advance(STEP)
		t += STEP


func _press(event: InputEvent) -> void:
	_root.get_viewport().push_input(event)


func _key(code: Key, pressed: bool = true, echo: bool = false) -> InputEventKey:
	var ev := InputEventKey.new()
	ev.keycode = code
	ev.physical_keycode = code
	ev.pressed = pressed
	ev.echo = echo
	return ev


## Todo lo que el plano toca. Si dos finales dan el mismo diccionario, son el mismo estado.
func _state() -> Dictionary:
	var mole := _root.get_node("%Mole") as Mole
	var helmet := _intro.get_node("BurrowMouth/HelmetLight") as OmniLight3D
	return {
		"camara_de_juego": _root.get_viewport().get_camera_3d() == _game_camera,
		"cine": GameState.is_cine,
		"fase": GameState.phase,
		"acepta_entrada": GameState.accepts_mole_input(),
		"reloj": GameState.elapsed_s,
		"tento_fisica": mole.is_physics_processing(),
		"tento_entrada": mole.is_processing_unhandled_input(),
		"casco": helmet.visible or helmet.light_energy > 0.0,
		"luna": (_intro.get_node("Moon") as Light3D).visible,
		"lampara": _lamp.visible,
		"rascado": (_intro.get_node("Scratch") as AudioStreamPlayer).playing,
		"proceso": _intro.is_processing() or _intro.is_processing_input() or _intro.is_playing,
		"hijos": _intro.get_child_count(),
		"hud": (_root.get_node("%HUD") as Node).get("_root").visible,
	}


func _assert_ready_to_play(context: String) -> void:
	var s: Dictionary = _state()
	assert_true(s["camara_de_juego"], context + ": manda la cámara de juego")
	assert_true(s["acepta_entrada"] and s["tento_fisica"] and s["tento_entrada"], context + ": Tento responde")
	assert_true(s["lampara"] and s["hud"], context + ": lámpara y HUD vuelven")
	for off: String in ["cine", "casco", "luna", "rascado", "proceso"]:
		assert_true(not s[off], context + ": apagado " + off)
	assert_eq(s["reloj"], 0.0, context + ": reloj a cero")
	assert_eq(s["fase"], GameState.Phase.READY, context + ": partida sin empezar")


func test_no_opening_and_no_autoplay_headless() -> void:
	assert_true(not _root._wants_opening(), "el recibidor no pide la apertura de la sala grande")
	assert_true(not _intro.is_playing, "en headless el plano no sale solo")
	assert_true(_game_camera != _intro.get_node("Camera"), "la cámara del plano no manda al abrir")
	_assert_ready_to_play("al abrir")


func test_full_view_ends_ready_to_play() -> void:
	var fresh: Dictionary = _state()
	assert_true(_play(), "la primera vez sale")
	assert_true(_root.get_viewport().get_camera_3d() == _intro.get_node("Camera"), "cámara del plano")
	assert_true(not GameState.accepts_mole_input() and not _lamp.visible, "tablero bloqueado y lámpara apagada")
	_run(1.0)
	assert_true((_intro.get_node("Scratch") as AudioStreamPlayer).playing, "a 1 s se oye el rascado")
	assert_gt((_intro.get_node("BurrowMouth/HelmetLight") as Light3D).light_energy, 0.0, "a 1 s hay luz")
	assert_eq(GameState.elapsed_s, 0.0, "el reloj no corre")
	_run(10.0)
	_assert_ready_to_play("entero")
	assert_eq(_state(), fresh, "igual que sin plano")


## Primero calla y luego se apaga; queda un rato a oscuras antes del corte.
func test_scratch_stops_before_light() -> void:
	_play()
	_run((_intro.scratch_to_s + _intro.light_out_s) * 0.5)
	var helmet := _intro.get_node("BurrowMouth/HelmetLight") as Light3D
	assert_true(not (_intro.get_node("Scratch") as AudioStreamPlayer).playing, "ya ha callado")
	assert_gt(helmet.light_energy, 0.0, "la luz sigue")
	_run(_intro.light_out_s + _intro.light_fade_s + 0.1 - (_intro.scratch_to_s + _intro.light_out_s) * 0.5)
	assert_eq(helmet.light_energy, 0.0, "apagada")
	assert_true(_intro.is_playing, "queda oscuridad antes del corte")
	assert_true(_intro.total_s >= 4.0 and _intro.total_s <= 5.0, "dura 4-5 s")


func test_light_moves_inside_the_mouth() -> void:
	_play()
	var helmet := _intro.get_node("BurrowMouth/HelmetLight") as Node3D
	var low: Vector3 = helmet.position
	var high: Vector3 = helmet.position
	for i: int in 180:
		_intro.advance(STEP)
		low = low.min(helmet.position)
		high = high.max(helmet.position)
	assert_gt((high - low).length(), 0.05, "se mueve de verdad")
	assert_true(low.x > -0.05 and high.x < 0.05 and low.z > -0.26 and high.z < -0.05, "sin salirse del túnel")


func test_skip_at_start_and_halfway() -> void:
	_play()
	_run(10.0)
	var whole: Dictionary = _state()
	for at: float in [0.0, 2.3]:
		BurrowIntro.seen_this_session = false
		_play()
		_run(at)
		_press(_key(KEY_SPACE))
		assert_eq(_state(), whole, "saltado a %.1f s = entero" % at)
	var pad := InputEventJoypadButton.new()
	pad.pressed = true
	BurrowIntro.seen_this_session = false
	_play()
	_press(pad)
	assert_eq(_state(), whole, "saltado con mando = entero")


func test_only_a_fresh_press_skips() -> void:
	_play()
	_press(_key(KEY_W, true, true))
	_press(_key(KEY_W, false))
	_press(InputEventMouseMotion.new())
	assert_true(_intro.is_playing, "ni la repetición, ni soltar, ni mover el ratón saltan")


func test_once_per_session() -> void:
	_play()
	assert_true(not _play(), "no se relanza encima de sí mismo")
	_run(10.0)
	assert_true(not _play(), "la segunda vez no sale")
	_assert_ready_to_play("segunda vez")
	_close()
	_open()
	assert_true(not _play(), "tampoco al volver a abrir la escena")
	_assert_ready_to_play("escena reabierta")


func test_retry_after_loss_and_win() -> void:
	_play()
	_run(10.0)
	for won: bool in [false, true]:
		GameState.start_round()
		if won:
			GameState.win()
		else:
			GameState.lose(Vector2i(0, 0))
		var from_ms: int = Time.get_ticks_msec()
		GameState.new_round()
		assert_true(Time.get_ticks_msec() - from_ms < 1000, "reinicio por debajo de 1 s")
		assert_true(not _play(), "al reintentar no sale")
		_assert_ready_to_play("reintento tras " + ("ganar" if won else "perder"))


func test_restart_or_foreign_release_aborts_clean() -> void:
	_play()
	_run(1.0)
	GameState.new_round()
	_assert_ready_to_play("reinicio a mitad")
	BurrowIntro.seen_this_session = false
	_play()
	GameState.set_cine(false)
	_assert_ready_to_play("cine soltado por otro")


func test_does_not_steal_a_running_cine() -> void:
	GameState.set_cine(true)
	assert_true(not _play(), "con otro cine en marcha no entra")
	_intro.finish()
	assert_true(GameState.is_cine, "ni suelta un cine que no es suyo")


func test_leaving_midway_releases_the_game() -> void:
	_play()
	_run(1.0)
	_close()
	assert_true(not GameState.is_cine, "salir a mitad suelta el cine")


func test_ten_mixed_runs_same_state() -> void:
	var expected: Dictionary = _state()
	for i: int in 10:
		BurrowIntro.seen_this_session = i % 5 == 4
		var played: bool = _play()
		assert_eq(played, i % 5 != 4, "vuelta %d: sale solo si no se ha visto" % i)
		match i % 5:
			0:
				_run(10.0)
			1:
				_press(_key(KEY_SPACE))
			2:
				_run(2.0)
				_press(_key(KEY_ENTER))
			3:
				_run(1.0)
				GameState.new_round()
		GameState.start_round()
		if i % 2 == 0:
			GameState.lose(Vector2i(1, 1))
		else:
			GameState.win()
		GameState.new_round()
		assert_eq(_state(), expected, "vuelta %d: mismo estado" % i)


## La boca en su sitio: punto de la spec (-3,4; -7,6), a ras del barro real y con la luna apuntándola.
func test_mouth_sits_on_the_mud() -> void:
	var house := _root.get_node("World/HouseReal") as Node3D
	var local: Vector3 = house.to_local(_intro.global_position)
	assert_true(absf(local.x + 3.4) < 0.01 and absf(local.z - 7.6) < 0.01, "punto de la spec")
	var mud: float = house.call("floor_y", _intro.global_position)
	assert_true(absf(mud - _intro.global_position.y) < 0.03, "a menos de 3 cm del barro (barro %.3f)" % mud)
	var moon := _intro.get_node("Moon") as Node3D
	var to_mouth: Vector3 = (_intro.global_position - moon.global_position).normalized()
	assert_gt((-moon.global_basis.z).dot(to_mouth), 0.99, "la luna apunta a la boca")
	var cam := _intro.get_node("Camera") as Camera3D
	assert_gt(cam.global_position.y, mud, "cámara por encima del barro")
	assert_true(cam.is_position_in_frustum(_intro.to_global(Vector3(0.0, 0.06, 0.0))), "la boca entra en cuadro")
