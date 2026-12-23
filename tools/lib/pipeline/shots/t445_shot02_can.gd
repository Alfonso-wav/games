extends RefCounted
## T-445: plano 2 de la apertura (s02_floor) a t = 2,5 s del plano, a camara de juego. Reentrante: no toca
## estado persistente. Con ventana real la apertura arranca sola; espera a _shot == 1 y _t >= 4,0 + 2,5.
## python tools/lib/pipeline/godot_shoot.py tools/lib/pipeline/shots/t445_shot02_can.gd <salida> --res 1920x1080


func run(runner: SceneTree, main: Node, _out_dir: String) -> void:
	var dirs: Array = main.find_children("*", "CineDirector", true, false)
	if dirs.is_empty():
		printerr("sin CineDirector")
		return
	var d: Node = dirs[0]
	var guard: int = 0
	while guard < 1200 and not (d._shot == 1 and d._t >= 6.5):
		await runner.process_frame
		guard += 1
	print("T445 shot=", d._shot, " t=", d._t, " guard=", guard)
	await runner.shot("s02_t2_5", 1)
