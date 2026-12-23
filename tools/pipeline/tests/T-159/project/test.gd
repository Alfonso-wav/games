extends SceneTree
# T-159: AttachModule sobre rig de prueba con los sockets T-153. godot --headless --path project -s test.gd
var fails := 0
func ck(c: bool, m: String) -> void:
	if not c:
		fails += 1
		print("FAIL ", m)
func find_sk(n: Node) -> Skeleton3D:
	if n is Skeleton3D: return n
	for c in n.get_children():
		var r := find_sk(c)
		if r: return r
	return null
func _init() -> void:
	var exp: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://glb/expected.json"))
	var root: Node = (load("res://glb/orox_rig_T159.glb") as PackedScene).instantiate()
	get_root().add_child(root)
	var sk := find_sk(root)
	ck(sk != null, "Skeleton3D")
	var mod: PackedScene = load("res://glb/module_axes.glb")
	var AM = load("res://attach_module.gd")
	var vizn := 0
	for n in root.find_children("*", "", true, false):
		if "_viz" in String(n.name): vizn += 1
	ck(vizn == 0, "nodos _viz en Godot: %d" % vizn)
	for s in exp.keys():
		ck(sk.find_bone(s) >= 0, "hueso " + s)
		var par := sk.get_bone_parent(sk.find_bone(s))
		ck(par >= 0 and sk.get_bone_name(par) == exp[s]["parent"], "padre de " + s)
		var att: BoneAttachment3D = AM.attach(sk, s, mod)
		ck(att != null and att.name == "Att_" + s and att.get_parent() == sk, "Att_" + s)
	await process_frame
	await process_frame
	for s in exp.keys():
		var att := sk.get_node("Att_" + s) as BoneAttachment3D
		var m := att.get_child(0) as Node3D
		var o := att.global_transform.origin
		var e: Dictionary = exp[s]
		var eo := Vector3(e["origin"][0], e["origin"][1], e["origin"][2])
		ck(o.distance_to(eo) < 0.005, "%s origen %s vs %s" % [s, o, eo])
		for ax in ["x", "y", "z"]:
			var mk := m.find_child("mk_" + ax, true, false) as Node3D
			var d := (mk.global_transform.origin - o)
			ck(absf(d.length() - 0.1) < 0.005, "%s mk_%s dist %f" % [s, ax, d.length()])
			var ev := Vector3(e[ax][0], e[ax][1], e[ax][2])
			ck(d.normalized().dot(ev) > 0.999, "%s eje %s: obtenido %s esperado %s" % [s, ax, d.normalized(), ev])
		ck(absf(m.global_transform.basis.get_scale().x - 1.0) < 1e-3, s + " escala")
	print("T159_RESULT sockets=%d fails=%d" % [exp.size(), fails])
	quit(1 if fails > 0 else 0)
