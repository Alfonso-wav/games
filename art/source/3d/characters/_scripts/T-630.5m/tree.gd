# Arbol y materiales de pelo. godot --headless --path <proy> -s tree.gd -- res://x.glb
extends SceneTree
func _init() -> void:
	var inst: Node = (load(OS.get_cmdline_user_args()[0]) as PackedScene).instantiate()
	root.add_child(inst)
	for n in inst.find_children("*", "", true, false):
		if n is MeshInstance3D or n is AnimationPlayer or n is Skeleton3D:
			print(inst.get_path_to(n), " [", n.get_class(), "]")
		if n is MeshInstance3D and (str(n.name).contains("hair") or str(n.name).contains("strands")):
			var m: BaseMaterial3D = n.get_active_material(0)
			print("   hairmat ", m.resource_name, " transp=", m.transparency, " cull=", m.cull_mode, " depth_prepass? ", m.depth_draw_mode, " albedo_tex=", m.albedo_texture, " spec=", m.metallic_specular, " rough=", m.roughness, " shadow_to_opacity=", m.shadow_to_opacity)
			print("   extras visible_shadow? ", n.get_meta_list())
	print("ROOT meta ", inst.get_meta_list())
	quit()
