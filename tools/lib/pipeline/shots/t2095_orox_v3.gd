extends RefCounted
## T-209.5: Orox v3 (glb integrado + materiales externos) en dark_room a 3,2 m, camara de juego (fov 50).
## Vistas: front, back, side (34). Imprime los nombres de superficie y material de cada malla.
func run(runner: SceneTree, main: Node, _out_dir: String) -> void:
	main.queue_free()
	await runner.frames(2)
	var we := WorldEnvironment.new(); var env := Environment.new()
	env.background_mode = Environment.BG_COLOR; env.background_color = Color(0.004, 0.005, 0.008)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color(0.05, 0.06, 0.08); env.ambient_light_energy = 2.0
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC; env.glow_enabled = true
	we.environment = env; runner.root.add_child(we)
	var o: Node3D = (load("res://assets/models/characters/orox_block_rig.glb") as PackedScene).instantiate()
	runner.root.add_child(o)
	o.global_position = Vector3(0, 0, 0)
	for m: Node in o.find_children("*", "MeshInstance3D", true, false):
		var mi := m as MeshInstance3D
		for i in mi.mesh.get_surface_count():
			var mat := mi.get_active_material(i)
			print("T2095 aabb ", mi.global_transform * mi.get_aabb(), " vis ", mi.is_visible_in_tree())
			print("T2095 ", mi.name, " s", i, " ", mat.resource_name if mat else "null", " ", mat.get_class() if mat else "")
	var ap := o.find_children("*", "AnimationPlayer", true, false)
	print("T2095 anims ", ap.size(), " ", (ap[0] as AnimationPlayer).get_animation_list() if ap.size() else [])
	if ap.size(): (ap[0] as AnimationPlayer).play("idle")
	var sk := o.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
	print("T2095 skel ", sk.get_bone_count(), " hips ", sk.get_bone_global_pose(0).origin, " scale ", sk.global_transform.basis.get_scale())
	var l := SpotLight3D.new(); l.light_energy = 3.0; l.spot_range = 12.0; l.spot_angle = 40.0; l.shadow_enabled = true
	runner.root.add_child(l); l.global_position = Vector3(2.0, 3.2, 2.2); l.look_at(Vector3(0, 0.9, 0))
	var cam := Camera3D.new(); cam.fov = 50.0; runner.root.add_child(cam); cam.make_current()
	var views := {"front": Vector3(0.0, 0.25, 1.0), "back": Vector3(0.0, 0.25, -1.0), "side34": Vector3(0.8, 0.25, 0.6)}
	var t := Vector3(0, 0.9, 0)
	await runner.seconds(1.0)
	for k: String in views:
		cam.global_position = t + (views[k] as Vector3).normalized() * 3.2
		cam.look_at(t, Vector3.UP)
		await runner.seconds(0.4)
		print("T2095 cam ", k, cam.global_position, " fwd ", -cam.global_transform.basis.z, " cur ", cam.current, " root_vis ", o.visible, " scale ", o.global_transform.basis.get_scale())
		await runner.shot("orox_" + k, 4)
