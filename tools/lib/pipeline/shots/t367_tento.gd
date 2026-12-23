extends RefCounted
## T-367: Tento en la camara de juego. 4 vistas: inicio de ronda (nicho), andando, sondeando y giro de camara.
## Cierra la intro esperando al CineDirector (L-192), arranca ronda y mueve a Tento con las acciones reales.
func _act(action: StringName, pressed: bool) -> void:
	var ev := InputEventAction.new()
	ev.action = action
	ev.pressed = pressed
	ev.strength = 1.0 if pressed else 0.0
	Input.parse_input_event(ev)
func run(runner: SceneTree, main: Node, out_dir: String) -> void:
	var gs: Node = runner.root.get_node("GameState")
	var dirs: Array = main.find_children("*", "CineDirector", true, false)
	var waited: float = 0.0
	while not dirs.is_empty() and dirs[0].state != dirs[0].State.DONE and waited < 90.0:
		await runner.seconds(1.0)
		waited += 1.0
	if gs.is_paused:
		gs.set_paused(false)
	gs.new_round()
	await runner.seconds(2.0)
	await runner.shot("01_inicio", 4)
	_act(&"move_forward", true)
	await runner.seconds(2.2)
	await runner.shot("02_andando", 4)
	_act(&"move_forward", false)
	await runner.seconds(0.5)
	_act(&"probe", true)
	await runner.seconds(0.35)
	await runner.shot("03_sondeando", 4)
	_act(&"probe", false)
	await runner.seconds(1.0)
	var rig: Node = main.get_node("%CameraRig")
	rig._rotate_by(55.0, 0.0)
	await runner.seconds(1.2)
	await runner.shot("04_giro_camara", 4)
