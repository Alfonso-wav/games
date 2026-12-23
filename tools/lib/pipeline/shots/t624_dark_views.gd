extends RefCounted
## T-624.1: 3 vistas de juego (camara por defecto, yaw 90, yaw -90) para medir oscuridad/contraste. Reentrante.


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
	await runner.shot("v1_default", 20)
	var rigs: Array = main.find_children("*", "", true, false).filter(func(n): return "yaw_deg" in n and "pitch_deg" in n)
	if not rigs.is_empty():
		var r: Node = rigs[0]
		r.yaw_deg = 40.0
		r.pitch_deg = 50.0
		await runner.seconds(1.0)
		await runner.shot("v2_yaw40", 20)
		r.yaw_deg = -90.0
		r.pitch_deg = 38.0
		await runner.seconds(1.0)
		await runner.shot("v3_yawm90", 20)
