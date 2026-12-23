@tool
extends McpTestSuite
## T-045f: la capa de la férula suena con el paso malo y con ningún otro.

const AudioScript: GDScript = preload("res://scripts/autoload/audio.gd")


func suite_name() -> String:
	return "step_splint"


func test_bad_step_fires_splint_layer() -> void:
	assert_true(AudioScript.has_splint_layer(&"bad"), "bad dispara la capa")
	assert_true(AudioScript.has_splint_layer(&"step_bad"), "step_bad dispara la capa")


func test_other_steps_do_not_fire_splint_layer() -> void:
	for kind: StringName in [&"good", &"step_good", &"drag", &"cane", &"nada"]:
		assert_false(AudioScript.has_splint_layer(kind), "%s no dispara la capa" % kind)


func test_splint_clips_exist() -> void:
	for i: int in range(1, 4):
		assert_true(ResourceLoader.exists("res://assets/audio/sfx/splint_creak_0%d.ogg" % i), "existe splint_creak_0%d.ogg" % i)
