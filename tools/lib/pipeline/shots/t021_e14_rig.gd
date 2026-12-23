extends RefCounted
## Escenario de godot_shot_runner para T-021.E14: rig de Tento andando (walk) y corriendo (run) a camara de juego.
## Capturas: e14_walk_run_game (camara de juego 10 m, 45 grados), e14_walk_run_close (4 m).


func run(runner: SceneTree, main: Node, out_dir: String) -> void:
	main.queue_free()
	await runner.process_frame
	var scene: Node3D = (load("res://scenes/tests/rig_check.tscn") as PackedScene).instantiate()
	runner.root.add_child(scene)
	await runner.frames(10)
	# avanza a mitad de zancada de walk (0,15 s) y fotografia
	for p: AnimationPlayer in [scene.player_of(scene.walker), scene.player_of(scene.runner)]:
		print("PLAY ", p.current_animation, " len=", p.current_animation_length, " loop=", p.get_animation(p.current_animation).loop_mode)
	await runner.seconds(0.13)
	await runner.shot("e14_walk_run_game")
	scene.look(4.0, 20.0, 30.0)
	await runner.seconds(0.07)
	await runner.shot("e14_walk_run_close")
	# costura: en bucle largo, la animacion sigue activa tras varios ciclos
	await runner.seconds(1.5)
	for p: AnimationPlayer in [scene.player_of(scene.walker), scene.player_of(scene.runner)]:
		print("AFTER ", p.current_animation, " playing=", p.is_playing(), " pos=", p.current_animation_position)
