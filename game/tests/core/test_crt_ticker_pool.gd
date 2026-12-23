@tool
extends McpTestSuite
## T-049i (plan §6.2): pools de las CRT con ui_text v2.2 y elección sin repetir.

const CrtScreens := preload("res://scripts/vfx/crt_screens.gd")


func suite_name() -> String:
	return "crt_pool"


func _text() -> UiText:
	var text: UiText = UiText.load_from_file(UiText.DEFAULT_PATH)
	assert_true(text != null, "No se pudo cargar ui_text.json")
	return text


func test_pool_sizes_v22() -> void:
	var text := _text()
	if text == null:
		return
	assert_eq(text.get_variant_keys("crt_ticker_").size(), 19, "ticker: 19 mensajes (v2.2)")
	assert_eq(text.get_variant_keys("crt_cam_").size(), 4, "crt_cam_1..4 (crt_cam_shot7_sub no rota)")
	assert_eq(text.get_variant_keys("crt_fail_").size(), 4, "crt_fail_01..04")
	assert_eq(text.get_variant_keys("round_title_sub_").size(), 12, "subtítulos T4 01..12")


func test_pick_variant_never_repeats_last() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 49
	var last: int = 3
	for i in 500:
		assert_ne(UiText.pick_variant(19, last, rng), last, "El ticker no repite el anterior")


func test_bag_covers_all_before_repeating() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	var bag: Array[int] = []
	var seen: Dictionary = {}
	for i in 12:
		seen[CrtScreens.next_from_bag(bag, 12, rng)] = true
	assert_eq(seen.size(), 12, "12 subtítulos sin repetir hasta agotar la bolsa")
	assert_true(bag.is_empty(), "La bolsa queda vacía tras 12")


func test_chapter_card_scene_loads() -> void:
	var packed: PackedScene = load("res://scenes/ui/chapter_card.tscn") as PackedScene
	assert_true(packed != null, "chapter_card.tscn carga")
	if packed == null:
		return
	var card: Node = track(packed.instantiate()) as Node
	assert_true(card is ChapterCard, "La raíz es ChapterCard")
	assert_eq((card as CanvasLayer).layer, 30, "Capa 30: encima del HUD")
	for path: String in ["Root/Bg", "Root/Box/Line1", "Root/Box/Line2", "Root/Box/Rule"]:
		assert_true(card.has_node(path), "Falta %s" % path)
