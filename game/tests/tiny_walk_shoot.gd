extends SceneTree
## T-630.8 — 3 capturas a cámara de juego + FPS. Con ventana (no headless):
##   Godot --path . --resolution 1280x720 --script res://tests/tiny_walk_shoot.gd

const OUT := "res://tests/captures/T-630.8/"
var tw: Node3D


func _init() -> void:
	tw = (load("res://scenes/tests/tiny_walk.tscn") as PackedScene).instantiate() as Node3D
	root.add_child(tw)
	_run()


func _shot(name: String) -> void:
	await process_frame
	await process_frame
	var img := root.get_texture().get_image()
	img.save_png(ProjectSettings.globalize_path(OUT + name))
	print("captura ", name, " ", img.get_size())


func _walk(dir: Vector3, frames: int, run := false) -> void:
	tw.ai_active = true
	tw.ai_dir = dir
	tw.ai_run = run
	for i in frames:
		await physics_frame
	tw.ai_dir = Vector3.ZERO


func _run() -> void:
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	for i in 90:
		await process_frame
	tw.yaw = PI   # cámara delante del humano, mirando hacia +z (Tento queda detrás del humano)
	tw.pitch = 0.25
	for i in 30:
		await process_frame
	await _shot("a_recibidor.png")
	# andando de lado (camara de perfil)
	tw.teleport(0)
	tw.yaw = PI * 0.5
	tw.pitch = 0.12
	tw.arm.spring_length = 0.3
	for i in 20:
		await process_frame
	await _walk(Vector3(-1, 0, 0), 55)
	var t0 := Time.get_ticks_msec()
	var f0 := Engine.get_process_frames()
	await _shot("b_andando.png")
	tw.teleport(1)
	tw.yaw = 0.6
	tw.pitch = 0.3
	for i in 60:
		await process_frame
	await _walk(Vector3(-0.3, 0, 0.7).normalized(), 40)
	await _shot("c_estudio.png")
	# FPS medidos sobre 240 frames andando
	tw.teleport(0)
	tw.yaw = 0.0
	tw.ai_active = true
	tw.ai_dir = Vector3(0, 0, -1)
	var a := Time.get_ticks_msec()
	var fa := Engine.get_process_frames()
	for i in 240:
		await process_frame
	var secs := (Time.get_ticks_msec() - a) / 1000.0
	print("FPS medidos: %.1f" % ((Engine.get_process_frames() - fa) / secs))
	quit(0)
