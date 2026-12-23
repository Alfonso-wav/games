@tool
extends McpTestSuite
## T-602: prueba minima para el nodo `settle` de T-599. Responde (con un clip sintetico y un hueso):
## 1) AnimationNodeOneShot en MIX_MODE_ADD no expone peso: el clip aditivo entra siempre a 1,0.
## 2) AnimationNodeAdd2.add_amount SI escala el aditivo (1,0 -> 1,5) y se puede cambiar en ejecucion.
## 3) Cadena recomendada: Move -> Add2(add_amount = peso) <- OneShot(MIX_MODE_BLEND, neutro -> clip). El disparo
##    se cancela con FADE_OUT (nunca ABORT) y el hueso vuelve a la pose base sin salto.

const DELTA_Y: float = -0.02
const FADE_OUT_S: float = 0.05


func suite_name() -> String:
	return "t602_settle_weight"


func _make_rig(root_node: AnimationNodeBlendTree) -> Dictionary:
	var root := Node3D.new()
	root.name = "T602Rig"
	var sk := Skeleton3D.new()
	sk.name = "Skeleton3D"
	sk.add_bone("b")
	sk.set_bone_rest(0, Transform3D.IDENTITY)
	root.add_child(sk)
	var lib := AnimationLibrary.new()
	for pair: Array in [["base", 0.0], ["settle", DELTA_Y]]:
		var a := Animation.new()
		a.length = 1.0
		a.loop_mode = Animation.LOOP_LINEAR
		var t: int = a.add_track(Animation.TYPE_POSITION_3D)
		a.track_set_path(t, NodePath("Skeleton3D:b"))
		a.position_track_insert_key(t, 0.0, Vector3(0.0, pair[1], 0.0))
		a.position_track_insert_key(t, 1.0, Vector3(0.0, pair[1], 0.0))
		lib.add_animation(StringName(pair[0]), a)
	var player := AnimationPlayer.new()
	player.name = "Player"
	root.add_child(player)
	player.add_animation_library(&"", lib)
	var tree := AnimationTree.new()
	tree.name = "Tree"
	root.add_child(tree)
	tree.anim_player = NodePath("../Player")
	tree.tree_root = root_node
	tree.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	(Engine.get_main_loop() as SceneTree).root.add_child(root)
	tree.active = true
	return {"root": root, "sk": sk, "tree": tree}


func _anim(clip: StringName) -> AnimationNodeAnimation:
	var n := AnimationNodeAnimation.new()
	n.animation = clip
	return n


## Libera el rig al instante (no diferido): evita rigs huerfanos con el mismo nombre de nodo en la suite completa.
func _free_rig(rig: Dictionary) -> void:
	var r: Node = rig["root"]
	if is_instance_valid(r):
		if r.get_parent() != null:
			r.get_parent().remove_child(r)
		r.free()


func _y(rig: Dictionary) -> float:
	return (rig["sk"] as Skeleton3D).get_bone_pose_position(0).y


func _fire(rig: Dictionary, node: String) -> void:
	(rig["tree"] as AnimationTree).set("parameters/%s/request" % node, AnimationNodeOneShot.ONE_SHOT_REQUEST_FIRE)


## Variante A: OneShot ADD directo.
func test_oneshot_add_has_no_weight() -> void:
	var bt := AnimationNodeBlendTree.new()
	bt.add_node(&"base", _anim(&"base"))
	bt.add_node(&"clip", _anim(&"settle"))
	var os := AnimationNodeOneShot.new()
	os.mix_mode = AnimationNodeOneShot.MIX_MODE_ADD
	os.fadein_time = 0.0
	os.fadeout_time = FADE_OUT_S
	bt.add_node(&"os", os)
	bt.connect_node(&"os", 0, &"base")
	bt.connect_node(&"os", 1, &"clip")
	bt.connect_node(&"output", 0, &"os")
	var rig: Dictionary = _make_rig(bt)
	var tree: AnimationTree = rig["tree"]
	var weight_params: Array[String] = []
	for p: Dictionary in tree.get_property_list():
		var n: String = p["name"]
		if n.begins_with("parameters/os/") and (n.contains("amount") or n.contains("weight") or n.contains("blend")):
			weight_params.append(n)
	assert_eq(weight_params.size(), 0, "OneShot no expone parametro de peso/amount (%s)" % str(weight_params))
	_fire(rig, "os")
	tree.advance(0.1)
	var y: float = _y(rig)
	print("[T-602] A OneShot ADD: y=%.5f (clip=%.3f, siempre peso 1,0)" % [y, DELTA_Y])
	assert_true(absf(y - DELTA_Y) < 0.0005, "OneShot ADD aplica el clip a peso 1,0")
	_free_rig(rig)


## Variante B/C: Add2 con add_amount tras un OneShot BLEND neutro -> clip.
func _build_add2_chain() -> AnimationNodeBlendTree:
	var bt := AnimationNodeBlendTree.new()
	bt.add_node(&"base", _anim(&"base"))
	bt.add_node(&"neutral", _anim(&"base"))
	bt.add_node(&"clip", _anim(&"settle"))
	var os := AnimationNodeOneShot.new()
	os.mix_mode = AnimationNodeOneShot.MIX_MODE_BLEND
	os.fadein_time = 0.0
	os.fadeout_time = FADE_OUT_S
	bt.add_node(&"os", os)
	bt.add_node(&"settle", AnimationNodeAdd2.new())
	bt.connect_node(&"os", 0, &"neutral")
	bt.connect_node(&"os", 1, &"clip")
	bt.connect_node(&"settle", 0, &"base")
	bt.connect_node(&"settle", 1, &"os")
	bt.connect_node(&"output", 0, &"settle")
	return bt


func test_add2_scales_weight_at_runtime() -> void:
	var rig: Dictionary = _make_rig(_build_add2_chain())
	var tree: AnimationTree = rig["tree"]
	var res: Array[float] = []
	for w: float in [1.0, 1.5, 1.0]:
		tree.set("parameters/settle/add_amount", w)
		_fire(rig, "os")
		tree.advance(0.1)
		res.append(_y(rig))
		# cancelar con FADE_OUT; el fundido empieza en el avance siguiente (5 f > 3 f + 1)
		tree.set("parameters/os/request", AnimationNodeOneShot.ONE_SHOT_REQUEST_FADE_OUT)
		for i: int in 5:
			tree.advance(1.0 / 60.0)
		assert_false(tree.get("parameters/os/active"), "tras FADE_OUT el shot no esta activo")
		assert_true(absf(_y(rig)) < 0.0005, "tras cancelar el hueso vuelve a la base")
	print("[T-602] B Add2: w=1,0 -> y=%.5f | w=1,5 -> y=%.5f | w=1,0 otra vez -> y=%.5f" % [res[0], res[1], res[2]])
	assert_true(absf(res[0] - DELTA_Y) < 0.0005, "w=1,0 desplaza el clip entero")
	assert_true(absf(res[1] - DELTA_Y * 1.5) < 0.0005, "w=1,5 desplaza x1,5")
	assert_true(absf(res[2] - res[0]) < 0.0005, "reentrada: sin estado residual del peso")
	_free_rig(rig)


func test_fade_out_has_no_pose_jump() -> void:
	var rig: Dictionary = _make_rig(_build_add2_chain())
	var tree: AnimationTree = rig["tree"]
	tree.set("parameters/settle/add_amount", 1.5)
	_fire(rig, "os")
	tree.advance(0.1)
	var prev: float = _y(rig)
	tree.set("parameters/os/request", AnimationNodeOneShot.ONE_SHOT_REQUEST_FADE_OUT)
	var max_step: float = 0.0
	for i: int in 4:
		tree.advance(1.0 / 60.0)
		var cur: float = _y(rig)
		max_step = maxf(max_step, absf(cur - prev))
		prev = cur
	print("[T-602] C FADE_OUT 3 f: salto max por frame=%.5f m" % max_step)
	assert_true(max_step < 0.015, "FADE_OUT sin salto de pose (<1,5 cm por frame)")
	assert_false(tree.get("parameters/os/active"), "shot inactivo en <=4 frames")
	_free_rig(rig)
