# Mide el glb/escena importados. godot --headless --path <proyecto> -s measure.gd -- res://ruta.(glb|tscn)
extends SceneTree

func _init() -> void:
	var path: String = OS.get_cmdline_user_args()[0]
	var inst: Node = (load(path) as PackedScene).instantiate()
	root.add_child(inst)
	await process_frame
	var total := 0
	var aabb := AABB()
	var first := true
	var mats := {}
	var meshes := []
	_walk(inst, meshes)
	for mi: MeshInstance3D in meshes:
		var t := 0
		for s in mi.mesh.get_surface_count():
			var arr := mi.mesh.surface_get_arrays(s)
			var n: int = (arr[Mesh.ARRAY_INDEX] as PackedInt32Array).size() / 3
			t += n
			var m: Material = mi.get_active_material(s)
			mats[m] = true
			if m is BaseMaterial3D:
				print("  mat ", m.resource_name, " transp=", m.transparency, " cull=", m.cull_mode, " alpha_sc=", m.alpha_scissor_threshold)
		total += t
		var ab := mi.global_transform * mi.get_aabb()
		aabb = ab if first else aabb.merge(ab)
		first = false
		print("MESH ", mi.name, " tris=", t, " cast=", mi.cast_shadow, " lodN=", mi.mesh.get_surface_count(), " skin=", mi.skin != null)
	print("TOTAL tris=", total, " meshes=", meshes.size(), " materials=", mats.size())
	print("AABB pos=", aabb.position, " size=", aabb.size)
	var sk: Skeleton3D = inst.find_child("Skeleton3D", true, false)
	if sk:
		print("BONES ", sk.get_bone_count())
	var ap: AnimationPlayer = inst.find_child("AnimationPlayer", true, false)
	if ap:
		for a in ap.get_animation_list():
			var an := ap.get_animation(a)
			print("ANIM ", a, " len=", an.length, " loop=", an.loop_mode, " tracks=", an.get_track_count())
		for a in ["idle_pose", "relaxed_pose", "relaxed_pose_outfit"]:
			if ap.has_animation(a):
				ap.play(a)
				ap.advance(0.0)
				await process_frame
				sk.force_update_all_bone_transforms()
				var lo := 1e9
				for i in sk.get_bone_count():
					var n := sk.get_bone_name(i)
					if n.to_lower().contains("foot") or n.to_lower().contains("toe"):
						print("  ", a, " bone ", n, " y=", (sk.global_transform * sk.get_bone_global_pose(i)).origin.y)
				# suelas: vértices skinning no disponibles; usa AABB de la malla soles
				for mi: MeshInstance3D in meshes:
					if str(mi.name).contains("sole"):
						var b := mi.global_transform * mi.get_aabb()
						print("  ", a, " ", mi.name, " aabb.y_min=", b.position.y, " (aabb de reposo)")
	quit()

func _walk(n: Node, out: Array) -> void:
	if n is MeshInstance3D:
		out.append(n)
	for c in n.get_children():
		_walk(c, out)
