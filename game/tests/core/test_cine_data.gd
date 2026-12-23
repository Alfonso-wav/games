@tool
extends McpTestSuite
## T-049i (plan §6.1 y §6.4): tabla de planos y datos de capítulo. Cifras sacadas de los datos.

const B10_MIN_CARD_S: float = 3.0


func suite_name() -> String:
	return "cine_data"


func _config() -> GameConfig:
	var cfg: GameConfig = GameConfig.load_from_file(GameConfig.DEFAULT_PATH)
	assert_true(cfg != null, "board.json carga")
	return cfg


func test_timeline_sums_to_opening_total() -> void:
	var tl: CineTimeline = CineTimeline.load_from_file()
	var cfg := _config()
	assert_true(tl != null, "cine_shots.json carga")
	if tl == null or cfg == null:
		return
	var total: float = cfg.get_float("cine", "opening_total_s", -1.0)
	assert_true(is_equal_approx(tl.total_s, total), "sum(dur_s) %.1f == cine.opening_total_s %.1f" % [tl.total_s, total])
	assert_true(is_equal_approx(tl.declared_total_s, total), "total_s del JSON == board.json")
	for i in range(1, tl.starts.size()):
		assert_gt(tl.starts[i], tl.starts[i - 1], "Los inicios crecen estrictamente")
	assert_eq(tl.shot_at(0.0), 0, "t=0: plano 1")
	assert_eq(tl.shot_at(tl.total_s - 0.1), tl.shots.size() - 1, "Último instante: último plano")
	assert_eq(tl.shot_at(tl.total_s), -1, "Fuera del total: -1")


func test_cards_and_assets() -> void:
	var tl: CineTimeline = CineTimeline.load_from_file()
	var text: UiText = UiText.load_from_file()
	if tl == null or text == null:
		return
	for shot: Dictionary in tl.shots:
		var card: String = shot.get("card", "")
		assert_true(card in ["", "T1", "T2", "T3"], "Tarjeta válida en %s" % shot.get("id"))
		if card == "T2":
			assert_true(float(shot["dur_s"]) >= B10_MIN_CARD_S, "B10.3: T2 a negro dura 3 s o más")
		for key: Variant in shot.get("text", []):
			assert_true(text.has_key(String(key)), "Clave de texto %s existe" % key)
		for sfx: Variant in shot.get("sfx", []):
			var p: String = "res://assets/audio/sfx/%s.ogg" % sfx
			if not ResourceLoader.exists(p):
				push_warning("cine_shots: falta %s (no bloquea, plan R6)" % p)
	assert_gt(tl.find_card("T1"), tl.find_card("T2"), "T2 va antes que T1")


func test_house_chapter_data() -> void:
	var cfg := _config()
	if cfg == null:
		return
	var house: Dictionary = cfg.get_section("house")
	assert_true(house.has("chapter_number_offset"), "house.chapter_number_offset existe")
	assert_true(int(house.get("interest_win", 0)) > int(house.get("payout_win", 0)), "Ganar sube la deuda")
	assert_true(bool(house.get("debt_never_decreases", false)), "La deuda nunca baja")


func test_card_texts_fit_max_chars() -> void:
	var cfg := _config()
	if cfg == null:
		return
	var raw: Variant = JsonFile.load_dictionary(UiText.DEFAULT_PATH, "test")
	if raw == null:
		return
	var strings: Dictionary = (raw as Dictionary)["strings"]
	var n: int = 99 + int(cfg.get_section("house").get("chapter_number_offset", 0))  # capítulo de dos cifras
	for key: String in strings:
		if not (key.begins_with("cine_") or key.begins_with("round_title_") or key == "round_end_chapter" or key == "defeat_final"):
			continue
		var entry: Dictionary = strings[key]
		var limit: int = int(entry.get("max_chars", 0))
		for loc: String in ["es", "en"]:
			assert_true(entry.has(loc), "%s tiene %s" % [key, loc])
			if limit > 0 and key != "round_title_line":
				var filled: String = String(entry.get(loc, "")).replace("{n}", str(n))
				assert_true(filled.length() <= limit, "%s/%s cabe en %d: «%s»" % [key, loc, limit, filled])
