@tool
extends McpTestSuite
## T-264: mole.tscn lleva el OroxEyeController con todas sus referencias resueltas y los zumbidos en el bus SFX.

const MOLE_SCENE: String = "res://scenes/mole/mole.tscn"


func suite_name() -> String:
	return "orox_eye_wiring"


func test_controller_references_resolved() -> void:
	var mole: Node = (load(MOLE_SCENE) as PackedScene).instantiate()
	var ctl: OroxEyeController = mole.get_node_or_null("OroxEyeController") as OroxEyeController
	assert_true(ctl != null, "mole.tscn tiene OroxEyeController")
	if ctl != null:
		assert_true(ctl.tic != null, "tic resuelto")
		assert_true(ctl.animator != null, "animator resuelto")
		assert_true(ctl.head != null, "head resuelto")
		assert_true(ctl.hum_player != null, "hum_player resuelto")
		assert_true(ctl.hum_layer_player != null, "hum_layer_player resuelto")
		if ctl.hum_player != null and ctl.hum_layer_player != null:
			assert_true(ctl.hum_player != ctl.hum_layer_player, "dos reproductores distintos")
			assert_eq(ctl.hum_player.bus, &"SFX", "hum base en SFX")
			assert_eq(ctl.hum_layer_player.bus, &"SFX", "hum capa en SFX")
	mole.free()


func test_hum_streams_assigned() -> void:
	var mole: Node = (load(MOLE_SCENE) as PackedScene).instantiate()
	var ctl: OroxEyeController = mole.get_node_or_null("OroxEyeController") as OroxEyeController
	assert_true(ctl != null, "mole.tscn tiene OroxEyeController")
	if ctl != null and ctl.hum_player != null and ctl.hum_layer_player != null:
		assert_true(ctl.hum_player.stream != null, "hum base con stream")
		assert_true(ctl.hum_layer_player.stream != null, "hum capa con stream")
		if ctl.hum_player.stream != null:
			assert_eq(ctl.hum_player.stream.resource_path, "res://assets/audio/sfx/orox/orox_eye_hum_01.ogg", "hum base = hum_01")
		if ctl.hum_layer_player.stream != null:
			assert_eq(ctl.hum_layer_player.stream.resource_path, "res://assets/audio/sfx/orox/orox_eye_hum_02.ogg", "hum capa = hum_02")
	mole.free()
