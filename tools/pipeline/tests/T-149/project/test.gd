extends SceneTree
func dump(n: Node, d := 0) -> void:
	print("  ".repeat(d), n.name, " [", n.get_class(), "]")
	for c in n.get_children(): dump(c, d + 1)
func find_sk(n: Node) -> Skeleton3D:
	if n is Skeleton3D: return n
	for c in n.get_children():
		var r := find_sk(c)
		if r: return r
	return null
func _init() -> void:
	for v in ["A", "B"]:
		var ps: PackedScene = load("res://glb/orox_sockets_%s.glb" % v)
		var root := ps.instantiate()
		get_root().add_child(root)
		print("=== VARIANT ", v)
		dump(root)
		var sk := find_sk(root)
		var bones := []
		for i in sk.get_bone_count(): bones.append(sk.get_bone_name(i))
		print("BONES ", bones)
		if v == "A":
			var mod: PackedScene = load("res://glb/module_test.glb")
			var AM = load("res://attach_module.gd")
			var att: BoneAttachment3D = AM.attach(sk, "socket_back", mod)
			await process_frame
			await process_frame
			var bi := sk.find_bone("socket_back")
			print("rest socket_back (skeleton space) origin=", sk.get_bone_global_rest(bi).origin, " basis=", sk.get_bone_global_rest(bi).basis)
			var g0 := att.global_transform
			var m0: Node3D = att.get_child(0)
			print("BEFORE att.global=", g0.origin, " module.global=", m0.global_transform.origin)
			var sp := sk.find_bone("spine")
			sk.set_bone_pose_position(sp, sk.get_bone_pose_position(sp) + Vector3(0, 0.5, 0))
			sk.set_bone_pose_rotation(sp, Quaternion(Vector3.RIGHT, deg_to_rad(30)))
			await process_frame
			await process_frame
			print("AFTER  att.global=", att.global_transform.origin, " module.global=", m0.global_transform.origin)
			var expect := sk.global_transform * sk.get_bone_global_pose(bi)
			print("EXPECT bone global=", expect.origin, " delta=", (expect.origin - m0.global_transform.origin).length())
			print("moved=", (m0.global_transform.origin - g0.origin).length())
			print("module basis axes: x=", m0.global_transform.basis.x, " y=", m0.global_transform.basis.y, " z=", m0.global_transform.basis.z)
			var mi: MeshInstance3D = m0.get_child(0)
			var ab := mi.global_transform * mi.get_aabb()
			print("module AABB center=", ab.get_center(), " size=", ab.size, " expect socket + boneY*0.1 where boneY=", (sk.global_transform * sk.get_bone_global_pose(bi)).basis.y * 0.1 + expect.origin)
			print("module scale=", m0.global_transform.basis.get_scale())
		if v == "B":
			for n in ["socket_back","socket_temple_R","socket_forearm_L"]:
				var nd := find_n(root, n)
				print("B ", n, " global=", nd.global_transform.origin, " parent=", nd.get_parent().name)
		root.queue_free()
	quit()
func find_n(n: Node, nm: String) -> Node:
	if n.name == nm: return n
	for c in n.get_children():
		var r := find_n(c, nm)
		if r: return r
	return null
