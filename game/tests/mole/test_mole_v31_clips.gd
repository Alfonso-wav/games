@tool
extends McpTestSuite
## T-037.A14s: mole.tscn (tento_v31.glb) usa los 6 gestos reales, sin suplentes; marcas y bucles en su frame.

const MOLE_SCENE := "res://scenes/mole/mole.tscn"
const FPS := 30.0


func suite_name() -> String:
	return "mole_v31_clips"


func _animator(mole: Node) -> MoleAnimatorTree:
	return mole.get_node("Visual/Animator") as MoleAnimatorTree


func test_v31_has_real_gesture_clips_without_stubs() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	var mole: Node = (load(MOLE_SCENE) as PackedScene).instantiate()
	((mole.get_node_or_null("OroxEyeController")) as OroxEyeController).warn_no_eyes = false  # v2 real en mole.tscn (T-354)
	mole.set("use_orox", false)  # T-164: este test es del topo
	var holder := Node3D.new()
	(Engine.get_main_loop() as SceneTree).root.add_child(holder)
	holder.add_child(mole)
	var animator: MoleAnimatorTree = _animator(mole)
	var stubbed: Array[StringName] = animator.get_stubbed_clips()
	assert_true(stubbed.is_empty(), "v31 trae los 6 gestos: sin suplentes (%s)" % [stubbed])
	var player: AnimationPlayer = animator.find_animation_player(mole)
	for clip: StringName in [&"probe", &"flag", &"victory", &"victory_loop", &"defeat", &"defeat_loop", &"cine_lying"]:
		assert_true(player.has_animation(clip), "el glb v31 trae %s" % clip)
	for clip: StringName in [&"victory_loop", &"defeat_loop"]:
		assert_eq(player.get_animation(clip).loop_mode, Animation.LOOP_LINEAR, "%s hace bucle" % clip)
	holder.free()
