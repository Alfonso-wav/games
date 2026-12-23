@tool
extends McpTestSuite
## T-294: AttachModule con modulo anidado. Un chip (chip_01.glb, fase 1) cuelga del hueso hook_chip_slot de un
## gancho de prueba, y el gancho cuelga del socket_belt_L de un cuerpo (entrada pawn_hook de OroxSockets).

const CHIP_PATH: String = "res://assets/models/characters/orox_modules/chip_01.glb"
const HOOK_SLOT: String = "hook_chip_slot"


func suite_name() -> String:
	return "attach_nested"


func _skeleton(bones: Array[String], rest_y: float) -> Skeleton3D:
	var sk := Skeleton3D.new()
	for i: int in bones.size():
		sk.add_bone(bones[i])
		sk.set_bone_rest(i, Transform3D(Basis.IDENTITY, Vector3(0.0, rest_y, 0.0)))
		if i > 0:
			sk.set_bone_parent(i, 0)
	sk.reset_bone_poses()
	return sk


## Gancho de prueba: Node3D > Skeleton3D (root + hook_chip_slot). Sustituye a pawn_hook.glb mientras no exista.
func _hook_scene() -> PackedScene:
	var root := Node3D.new()
	root.name = "TestHook"
	var sk: Skeleton3D = _skeleton(["hook_root", HOOK_SLOT], 0.2)
	sk.name = "Skeleton3D"
	root.add_child(sk)
	sk.owner = root
	var ps := PackedScene.new()
	assert_eq(ps.pack(root), OK, "el gancho de prueba se empaqueta")
	root.free()
	return ps


func _find_skeleton(n: Node) -> Skeleton3D:
	if n is Skeleton3D:
		return n
	for c: Node in n.get_children():
		var r: Skeleton3D = _find_skeleton(c)
		if r != null:
			return r
	return null


func test_pawn_hook_prop_socket() -> void:
	assert_eq(OroxSockets.socket_for_prop(&"pawn_hook"), "socket_belt_L", "pawn_hook -> socket_belt_L")
	OroxSockets.warn_unknown = false  # prop inexistente a proposito: sin traza en la salida
	assert_eq(OroxSockets.socket_for_prop(&"nope"), "", "prop desconocido")
	OroxSockets.warn_unknown = true
	assert_eq(OroxSockets.last_unknown, "nope", "el fallo queda como dato")
	assert_false(OroxSockets.SOCKET_BY_CHIP.has("pawn_hook"), "pawn_hook no es un chip (chips.json no lo lista)")


func test_chip_on_hook_on_body() -> void:
	var chip_scene := load(CHIP_PATH) as PackedScene
	assert_true(chip_scene != null, "chip_01.glb importado")
	if chip_scene == null:
		return
	var root := Node3D.new()
	var body: Skeleton3D = _skeleton(["root", OroxSockets.socket_for_prop(&"pawn_hook")], 1.0)
	root.add_child(body)
	(Engine.get_main_loop() as SceneTree).root.add_child(root)

	var hook_att: BoneAttachment3D = AttachModule.attach(body, OroxSockets.socket_for_prop(&"pawn_hook"), _hook_scene())
	assert_true(hook_att != null, "el gancho se engancha al socket_belt_L")
	if hook_att == null:
		root.free()
		return
	var hook_sk: Skeleton3D = _find_skeleton(hook_att)
	assert_true(hook_sk != null, "el gancho trae su Skeleton3D")
	var chip_att: BoneAttachment3D = AttachModule.attach(hook_sk, HOOK_SLOT, chip_scene)
	assert_true(chip_att != null, "el chip se engancha a hook_chip_slot")
	if chip_att != null:
		assert_eq(chip_att.bone_name, HOOK_SLOT, "bone_name del chip")
		assert_true(hook_att.is_ancestor_of(chip_att), "cadena cuerpo > socket_belt_L > gancho > chip")
		assert_true(body.is_ancestor_of(chip_att), "el chip cuelga del cuerpo")
		assert_true(chip_att.get_child_count() == 1, "un solo modulo en el slot")
		# Reentrada: volver a enganchar sustituye, no duplica.
		var again: BoneAttachment3D = AttachModule.attach(hook_sk, HOOK_SLOT, chip_scene)
		assert_true(again != null, "reenganchar el chip")
		assert_eq(_count_named(hook_sk, "Att_" + HOOK_SLOT), 1, "tras reenganchar queda un solo Att_hook_chip_slot")
	# Desenganchar el gancho se lleva al chip.
	AttachModule.detach(body, OroxSockets.socket_for_prop(&"pawn_hook"))
	assert_true(body.get_node_or_null("Att_socket_belt_L") == null, "detach quita el gancho")
	root.free()


func _count_named(parent: Node, node_name: String) -> int:
	var n: int = 0
	for c: Node in parent.get_children():
		if String(c.name) == node_name:
			n += 1
	return n
