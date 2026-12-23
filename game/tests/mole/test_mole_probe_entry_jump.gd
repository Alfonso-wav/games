@tool
extends McpTestSuite
## T-622 (BUG-001): al encadenar probe desde la marcha ningun hueso salta mas de MAX_JUMP_DEG por frame a 60 fps.
## mole.tscn real (tento_v31.glb), AnimationTree avanzado a mano. Reentrante: cada test monta su propio topo.

const MOLE_SCENE := "res://scenes/mole/mole.tscn"
const STEP_S := 1.0 / 60.0
## Techo por hueso y frame. El propio clip probe mueve LeftUpperArm hasta 46 deg/frame (f18-19) y 60 deg/frame en su
## arranque; con fade 0,1 s el tramo de entrada queda en ~49. Antes (fade 0,05 + parar en seco): 99 deg en RightHand.
const MAX_JUMP_DEG := 50.0
const WALK_SPEED_MPS := 0.65

var _holder: Node3D
var _animator: MoleAnimatorTree
var _skeleton: Skeleton3D


func suite_name() -> String:
	return "mole_probe_entry_jump"


func setup() -> void:
	if Engine.is_editor_hint():
		return
	var mole: Node = (load(MOLE_SCENE) as PackedScene).instantiate()
	((mole.get_node_or_null("OroxEyeController")) as OroxEyeController).warn_no_eyes = false
	mole.set("use_orox", false)
	_holder = Node3D.new()
	(Engine.get_main_loop() as SceneTree).root.add_child(_holder)
	_holder.add_child(mole)
	_animator = mole.get_node("Visual/Animator") as MoleAnimatorTree
	_skeleton = _find_skeleton(mole)


func teardown() -> void:
	if Engine.is_editor_hint():
		return
	if is_instance_valid(_holder):
		_holder.free()
	Events.mole_anim_state.emit(&"")


static func _find_skeleton(node: Node) -> Skeleton3D:
	if node is Skeleton3D:
		return node as Skeleton3D
	for child: Node in node.get_children():
		var found: Skeleton3D = _find_skeleton(child)
		if found != null:
			return found
	return null


func _poses() -> Array[Quaternion]:
	var out: Array[Quaternion] = []
	for i: int in _skeleton.get_bone_count():
		out.append(_skeleton.get_bone_pose_rotation(i))
	return out


## Avanza `frames` pasos y devuelve el salto maximo por frame: {deg, bone, frame}.
func _max_jump(frames: int) -> Dictionary:
	var prev: Array[Quaternion] = _poses()
	var best := {"deg": 0.0, "bone": "", "frame": -1}
	for f: int in frames:
		_animator.advance(STEP_S)
		var cur: Array[Quaternion] = _poses()
		for i: int in cur.size():
			var deg: float = rad_to_deg(prev[i].angle_to(cur[i]))
			if deg > float(best["deg"]):
				best = {"deg": deg, "bone": _skeleton.get_bone_name(i), "frame": f}
		prev = cur
	return best


func _walk_for(seconds: float) -> void:
	_animator.play(MoleAnimator.ANIM_WALK)
	_animator.set_locomotion_speed(WALK_SPEED_MPS)
	for i: int in int(round(seconds / STEP_S)):
		_animator.advance(STEP_S)


func test_probe_from_walk_no_pose_jump() -> void:
	if Engine.is_editor_hint():
		return
	assert_true(_skeleton != null, "hay esqueleto")
	# Varias fases del ciclo de marcha: el salto dependia de donde cogia la marcha.
	for walk_s: float in [0.6, 0.77, 0.9, 1.05]:
		_walk_for(walk_s)
		_animator.play(MoleAnimator.ANIM_PROBE)
		_animator.set_locomotion_speed(0.0)
		var best: Dictionary = _max_jump(30)
		assert_true(float(best["deg"]) <= MAX_JUMP_DEG,
			"probe desde walk (%.2f s): salto %.1f deg en %s, frame %d (max %.0f)" % [walk_s, best["deg"], best["bone"], best["frame"], MAX_JUMP_DEG])
		_animator.snap_to_rest()


func test_probe_keeping_speed_no_pose_jump() -> void:
	if Engine.is_editor_hint():
		return
	_walk_for(0.8)
	_animator.play(MoleAnimator.ANIM_PROBE)
	var best: Dictionary = _max_jump(30)
	assert_true(float(best["deg"]) <= MAX_JUMP_DEG,
		"probe sin frenar: salto %.1f deg en %s, frame %d" % [best["deg"], best["bone"], best["frame"]])

