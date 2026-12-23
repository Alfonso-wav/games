extends RefCounted
## T-626.2: pelo v2 de Tento. 3 vistas (camara por defecto, yaw 40, primer plano) y coste de GPU del pelo
## a camara de juego (media de 120 frames: pelo v2, pelo v1 y sin pelo). Reentrante: deja la camara y el pelo como estaban.


func _gpu_ms(runner: SceneTree, frames: int) -> float:
	var vp := runner.root.get_viewport_rid()
	var acc := 0.0
	for i in frames:
		await runner.process_frame
		acc += RenderingServer.viewport_get_measured_render_time_gpu(vp)
	return acc / float(frames)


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
	# Coste a camara de juego: pelo v2, pelo v1 (mismo numero de capas) y sin pelo.
	RenderingServer.viewport_set_measure_render_time(runner.root.get_viewport_rid(), true)
	var lt: GDScript = load("res://scripts/vfx/lookdev_tento.gd")
	await runner.seconds(0.3)
	var ms_v2: float = await _gpu_ms(runner, 120)
	var inst: Array = lt.get("_instances")
	var ms_v1 := -1.0
	if not inst.is_empty() and inst[0]._mat_back != null:
		var m: ShaderMaterial = inst[0]._mat_back
		var sh2: Shader = m.shader
		m.shader = lt.FUR_SHADER
		await runner.seconds(0.3)
		ms_v1 = await _gpu_ms(runner, 120)
		m.shader = sh2
	lt.set_fur_enabled(false)
	await runner.seconds(0.3)
	var ms_none: float = await _gpu_ms(runner, 120)
	lt.set_fur_enabled(true)
	print("T626_2_COST_GAME layers=%d gpu_ms_v2=%.3f gpu_ms_v1=%.3f gpu_ms_nofur=%.3f" % [inst[0].fur_layers if not inst.is_empty() else -1, ms_v2, ms_v1, ms_none])
	var rigs: Array = main.find_children("*", "", true, false).filter(func(n): return "yaw_deg" in n and "pitch_deg" in n)
	if rigs.is_empty():
		return
	var r: Node = rigs[0]
	var yaw0: float = r.yaw_deg
	var pitch0: float = r.pitch_deg
	r.yaw_deg = 40.0
	r.pitch_deg = 50.0
	await runner.seconds(1.0)
	await runner.shot("v2_yaw40", 20)
	# Primer plano: camara a 1,3 m, de lado (yaw 60, el lado que mira al foco) y baja (la luz rasante del foco dibuja las puntas).
	var dmin: float = r._distance_min
	var dist0: float = r._target_distance_m
	var pmin: float = r._pitch_min
	r._distance_min = 1.0
	r._pitch_min = 10.0
	r._target_distance_m = 1.3
	r.distance_m = 1.3
	r.yaw_deg = 60.0
	r.pitch_deg = 24.0
	await runner.seconds(1.5)
	await runner.shot("v3_close", 20)
	r._distance_min = dmin
	r._pitch_min = pmin
	r._target_distance_m = dist0
	r.yaw_deg = yaw0
	r.pitch_deg = pitch0
