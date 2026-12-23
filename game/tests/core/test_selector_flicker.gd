@tool
extends McpTestSuite
## T-079l: un sondeo dispara el parpadeo del selector una vez; los 3 clips existen.

const AudioScript: GDScript = preload("res://scripts/autoload/audio.gd")


func suite_name() -> String:
	return "selector_flicker"


func test_flicker_clips_exist() -> void:
	for i: int in range(1, 4):
		assert_true(ResourceLoader.exists("res://assets/audio/sfx/selector_flicker_0%d.ogg" % i), "existe selector_flicker_0%d.ogg" % i)


func test_probe_fires_flicker_once() -> void:
	var audio: Node = track(AudioScript.new()) as Node
	audio.call("_build_flicker")
	assert_eq(int(audio.get("flicker_plays")), 0, "sin sondeo no suena")
	audio.call("_on_tile_probed", Vector2i(1, 1))
	assert_eq(int(audio.get("flicker_plays")), 1, "un sondeo, un parpadeo")
