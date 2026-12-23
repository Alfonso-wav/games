extends RefCounted
## Escenario de godot_shot_runner: tablero y HUD en partida, a la resolucion con la que se lance (T-007e, T-388).
## T-388: cierra la intro (L-192: CineDirector._end_opening(); _finish()) y deja la camara de juego.
## Reentrante: si no hay CineDirector o ya esta en DONE, no toca nada.


func run(runner: SceneTree, main: Node, out_dir: String) -> void:
	var dirs: Array = main.find_children("*", "CineDirector", true, false)
	if not dirs.is_empty():
		var d: Node = dirs[0]
		if d.state != d.State.DONE:
			d._end_opening()
			d._finish()
	await runner.seconds(0.5)
	var gs: Node = runner.root.get_node("GameState")
	if gs.is_paused:
		gs.set_paused(false)
	await runner.seconds(1.0)
	await runner.shot("hud_ready", 20)
