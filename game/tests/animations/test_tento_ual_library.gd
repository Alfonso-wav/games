@tool
extends McpTestSuite
## Biblioteca compartida de animaciones (T-021.E4b): nombres de la spec §14, bucles y pistas válidas.

const LIB_PATH := "res://assets/animations/tento_ual_library.tres"
const GLB := "res://assets/animations/quaternius_ual/UAL1_Standard.glb"
const LOOPED: Array[String] = ["idle", "walk", "run", "victory_loop", "defeat_loop"]
const ONE_SHOT: Array[String] = ["probe", "flag", "victory", "defeat"]


func suite_name() -> String:
	return "tento_ual_library"


func test_names_and_loop_modes() -> void:
	var lib: AnimationLibrary = load(LIB_PATH)
	assert_true(lib != null)
	assert_eq(lib.get_animation_list().size(), LOOPED.size() + ONE_SHOT.size())
	for n: String in LOOPED:
		assert_true(lib.has_animation(n), n)
		assert_eq(lib.get_animation(n).loop_mode, Animation.LOOP_LINEAR, n)
	for n: String in ONE_SHOT:
		assert_true(lib.has_animation(n), n)
		assert_eq(lib.get_animation(n).loop_mode, Animation.LOOP_NONE, n)


func test_plays_on_humanoid_rig_and_tracks_resolve() -> void:
	var lib: AnimationLibrary = load(LIB_PATH)
	var root: Node = (load(GLB) as PackedScene).instantiate()
	var skeleton: Skeleton3D = root.find_children("*", "Skeleton3D", true, false)[0]
	var player: AnimationPlayer = root.find_children("*", "AnimationPlayer", true, false)[0]
	player.add_animation_library(&"tento", lib)
	for n: StringName in lib.get_animation_list():
		var anim: Animation = lib.get_animation(n)
		assert_true(anim.length > 0.0, "%s longitud" % n)
		for t: int in anim.get_track_count():
			var bone: String = anim.track_get_path(t).get_concatenated_subnames()
			if bone != "":
				assert_true(skeleton.find_bone(bone) >= 0, "%s: hueso %s" % [n, bone])
		player.play("tento/" + n)
		player.seek(anim.length * 0.5, true)
		assert_true(player.is_playing() or anim.loop_mode == Animation.LOOP_NONE)
		player.stop()
	root.free()
