extends RefCounted
## Escenario de godot_shot_runner (tools/lib/pipeline/godot_shoot.py) para A5 (T-021.E6): Tento con
## mole_v2_rig por el diorama real a cámara de juego, movido con la entrada del jugador por
## scenes/tests/a5_walk.gd. Capturas a resolución real (L-023):
##   01_idle, 02_walk_a, 03_walk_b (media zancada después), 04_run_a, 05_run_b, 06_walk_close,
##   07_run_close (zoom mínimo), 08_probe (gesto del respaldo), 09_victory_placeholder.
## Imprime «A5 REPORT …» con pasos (frame del clip) y patinaje por tramo.
## python tools/lib/pipeline/godot_shoot.py game/tests/a5/a5_shots.gd production/capturas/t021_e6 --res 1920x1080

var _runner: SceneTree


func run(runner: SceneTree, main: Node, _out_dir: String) -> void:
	_runner = runner
	var gs: Node = runner.root.get_node("GameState")
	var driver: Node = (load("res://scenes/tests/a5_walk.gd") as GDScript).new()
	driver.autostart = false
	main.add_child(driver)
	driver.attach(main)
	var cam: Node = main.get_node("World/CameraRig")
	var walk: float = gs.config.walk_anim_speed_mps
	var run_speed: float = gs.config.run_anim_speed_mps
	var walk_half_cycle: float = float(gs.config.get_int("animation", "walk_cycle_frames", 18)) / 60.0
	var run_half_cycle: float = float(gs.config.get_int("animation", "run_cycle_frames", 10)) / 60.0
	await runner.seconds(1.0)
	await runner.shot("01_idle")
	driver.set_move(Vector2(0, 1), walk, "walk")
	await runner.seconds(1.2)
	await runner.shot("02_walk_a", 1)
	await runner.seconds(walk_half_cycle * 0.5)
	await runner.shot("03_walk_b", 1)
	driver.set_move(Vector2(1, 0), run_speed, "run")
	await runner.seconds(0.8)
	await runner.shot("04_run_a", 1)
	await runner.seconds(run_half_cycle * 0.5)
	await runner.shot("05_run_b", 1)
	# Zoom mínimo del juego (cámara más cerca): la lectura de las piernas.
	cam.set_distance_now(gs.config.get_float("camera", "distance_min_m", 6.0))
	driver.set_move(Vector2(-1, 0), walk, "walk_close")
	await runner.seconds(1.2)
	await runner.shot("06_walk_close", 1)
	driver.set_move(Vector2(0, 1), run_speed, "run_close")
	await runner.seconds(0.7)
	await runner.shot("07_run_close", 1)
	driver.set_move(Vector2.ZERO, 0.0, "stop")
	await runner.seconds(0.6)
	# L-038: Input.action_press no llega a _unhandled_input (Mole lee ahí probe); un evento sí.
	_send_action(&"probe", true)
	await runner.frames(2)
	_send_action(&"probe", false)
	await runner.seconds(0.12)
	await runner.shot("08_probe", 1)
	await runner.seconds(1.0)
	gs.win()
	await runner.seconds(0.5)
	await runner.shot("09_victory_placeholder", 1)
	driver.finish()


## Acción como evento de entrada (pasa por _input/_unhandled_input, como un jugador real).
func _send_action(action: StringName, pressed: bool) -> void:
	var event := InputEventAction.new()
	event.action = action
	event.pressed = pressed
	Input.parse_input_event(event)
