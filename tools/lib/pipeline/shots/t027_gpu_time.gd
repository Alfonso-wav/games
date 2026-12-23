extends RefCounted
## Escenario de godot_shoot (T-027): tiempo medio de GPU por frame (ms) de la escena de juego.
## VARIANT=v1 emula la iluminacion v1 (sol, cielo procedural, tonemap lineal, SSAO 0,5, sin GI/SSIL/DOF/MSAA,
## sombra 2048 y filtro bajo); cualquier otro valor deja la v2 tal como esta. Imprime «GPUTIME variante ms».
## Usar con --res 1920x1080.

func run(runner: SceneTree, main: Node, out_dir: String) -> void:
	var variant := OS.get_environment("VARIANT")
	var gs: Node = runner.root.get_node("GameState")
	if gs.is_paused:
		gs.set_paused(false)
	gs.config.debug_seed = 11
	gs.new_round()
	var vp: Viewport = main.get_viewport()
	if variant == "v1":
		var we: WorldEnvironment = main.get_node("World/Lighting/WorldEnvironment")
		var e: Environment = we.environment.duplicate()
		var sky_mat := ProceduralSkyMaterial.new()
		var sky := Sky.new()
		sky.sky_material = sky_mat
		e.sky = sky
		e.tonemap_mode = Environment.TONE_MAPPER_LINEAR
		e.ssil_enabled = false
		e.ssao_intensity = 0.5
		e.ssao_radius = 3.0
		e.glow_enabled = false
		e.ambient_light_energy = 0.5
		we.environment = e
		main.get_node("World/Lighting/VoxelGI").visible = false
		main.get_node("World/CameraRig/Yaw/FillLight").visible = false
		main.get_node("World/CameraRig/Yaw/RimLight").visible = false
		main.get_node("World/CameraRig/Yaw/Pitch/Camera").attributes = null
		vp.msaa_3d = Viewport.MSAA_DISABLED
		RenderingServer.directional_shadow_atlas_set_size(2048, false)
		RenderingServer.directional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_SOFT_LOW)
	RenderingServer.viewport_set_measure_render_time(vp.get_viewport_rid(), true)
	await runner.seconds(2.0)
	var total := 0.0
	var n := 0
	for i: int in 180:
		await runner.frames(1)
		total += RenderingServer.viewport_get_measured_render_time_gpu(vp.get_viewport_rid())
		n += 1
	print("GPUTIME ", variant if variant != "" else "v2", " ms=", snappedf(total / n, 0.001), " frames=", n)
