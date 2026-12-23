# Y minima de los vertices skinneados (CPU) por animacion. godot --headless --path <proy> -s skinned_min.gd -- res://x.(glb|tscn)
extends SceneTree

func _init() -> void:
	var inst: Node = (load(OS.get_cmdline_user_args()[0]) as PackedScene).instantiate()
	root.add_child(inst)
	await process_frame
	var ap: AnimationPlayer = inst.find_child("AnimationPlayer", true, false)
	var sk: Skeleton3D = inst.find_child("Skeleton3D", true, false)
	var meshes := []
	_walk(inst, meshes)
	for a in ap.get_animation_list():
		ap.play(a)
		ap.seek(0.0, true)
		await process_frame
		var gmin := 1e9
		var gmax := -1e9
		var who := ""
		for mi: MeshInstance3D in meshes:
			if mi.skin == null: continue
			var lo := 1e9
			for s in mi.mesh.get_surface_count():
				var arr := mi.mesh.surface_get_arrays(s)
				var vs: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
				var bn: PackedInt32Array = arr[Mesh.ARRAY_BONES]
				var wt: PackedFloat32Array = arr[Mesh.ARRAY_WEIGHTS]
				var per := bn.size() / vs.size()
				var xf := []
				for i in mi.skin.get_bind_count():
					var bi := mi.skin.get_bind_bone(i)
					if bi < 0: bi = sk.find_bone(mi.skin.get_bind_name(i))
					xf.append(sk.get_bone_global_pose(bi) * mi.skin.get_bind_pose(i))
				for v in vs.size():
					var p := Vector3.ZERO
					for k in per:
						var w := wt[v * per + k]
						if w > 0.0: p += (xf[bn[v * per + k]] * vs[v]) * w
					var y := (sk.global_transform * p).y
					lo = minf(lo, y)
					gmax = maxf(gmax, y)
			if str(mi.name).contains("sole") or str(mi.name).contains("boot"):
				print("  ", a, " ", mi.name, " y_min=", snappedf(lo * 1000.0, 0.001), " mm")
			if lo < gmin: gmin = lo; who = mi.name
		print(a, " LOWEST y=", snappedf(gmin * 1000.0, 0.001), " mm (", who, ") TOP y=", snappedf(gmax * 1000.0, 0.001), " mm")
	quit()

func _walk(n: Node, out: Array) -> void:
	if n is MeshInstance3D: out.append(n)
	for c in n.get_children(): _walk(c, out)
