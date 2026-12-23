@tool
extends McpTestSuite
## T-049i.5 (plan §9.2): tarjeta de fin de ronda, máquina de escribir, bolsa barajada y clip_fallback.


func suite_name() -> String:
	return "round_end_card"


func test_no_cine_creates_nothing() -> void:
	var parent := Node.new()
	var card: RoundEndCard = RoundEndCard.attach_to(parent, null, PackedStringArray(["--no-cine"]), "Windows")
	assert_true(card == null, "--no-cine: attach_to devuelve null")
	assert_eq(parent.get_child_count(), 0, "--no-cine: no añade ningún nodo")
	card = RoundEndCard.attach_to(parent, null, PackedStringArray(), "headless")
	assert_true(card == null, "headless: no se crea")
	assert_eq(parent.get_child_count(), 0, "headless: no añade ningún nodo")
	parent.free()


func test_should_create_flags() -> void:
	assert_true(RoundEndCard.should_create(PackedStringArray(), "Windows"), "Con ventana y sin flags: sí")
	assert_true(RoundEndCard.should_create(PackedStringArray(["--cine-force"]), "headless"), "--cine-force manda")
	assert_false(RoundEndCard.should_create(PackedStringArray(["--no-cine"]), "Windows"), "--no-cine: no")


func test_defeat_card_fits_b10_3() -> void:
	var text: UiText = UiText.load_from_file(UiText.DEFAULT_PATH)
	assert_true(text != null, "ui_text carga")
	if text == null:
		return
	var card := RoundEndCard.new()
	var tw := TypewriterLabel.new()
	var sig: int = text.get_text("cine_signature").length()
	var fin: int = text.get_text("defeat_final").length()
	var end_s: float = card.signature_delay_s + sig * tw.char_s + card.final_gap_s + fin * tw.char_s
	assert_true(end_s <= card.total_s, "Firma + remate acaban en %.2f s ≤ %.1f s (B10.3)" % [end_s, card.total_s])
	assert_true(card.total_s <= 3.5, "La tarjeta nunca pasa de 3,5 s")
	assert_true(text.has_key("round_end_chapter"), "round_end_chapter en ui_text")
	card.free()
	tw.free()


func test_shuffle_bag_no_repeat_across_refills() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 56
	var bag := ShuffleBag.new(4, rng)
	var last: int = -1
	for round_i in 50:
		var seen: Dictionary = {}
		for i in 4:
			var v: int = bag.next()
			assert_ne(v, last, "Nunca repite la tecla anterior")
			last = v
			seen[v] = true
		assert_eq(seen.size(), 4, "Las 4 teclas salen antes de repetir")


func test_shuffle_bag_static_matches_crt() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	var bag: Array[int] = []
	var seen: Dictionary = {}
	for i in 12:
		seen[ShuffleBag.next_from(bag, 12, rng)] = true
	assert_eq(seen.size(), 12, "La forma estática cubre la bolsa entera")


func test_cine_clip_fallback() -> void:
	var known: Array = MoleAnimator.REQUIRED_CLIPS
	var lying: Dictionary = {"marker": "Shot02_Floor", "clip": "cine_lying", "clip_fallback": "defeat_loop"}
	var want: StringName = &"cine_lying" if &"cine_lying" in known else &"defeat_loop"
	assert_eq(CineDirector.resolve_clip(lying, known), want, "Sin cine_lying en el modelo, plano 2 usa defeat_loop")
	assert_eq(CineDirector.resolve_clip({"clip": "walk"}, known), &"walk", "Un clip existente se respeta")
	CineDirector.warn_unresolved_clip = false  # clip inexistente a proposito: sin traza en la salida
	assert_eq(CineDirector.resolve_clip({"clip": "nada", "clip_fallback": "tampoco"}, known), MoleAnimator.ANIM_IDLE, "Sin ninguno: idle, nunca T-pose")
	CineDirector.warn_unresolved_clip = true
	assert_eq(CineDirector.last_unresolved_clip, &"nada", "el fallo queda como dato")
	var timeline := CineTimeline.load_from_file()
	if timeline != null:
		for shot: Dictionary in timeline.shots:
			if shot.get("mole") is Dictionary:
				assert_true(CineDirector.resolve_clip(shot["mole"], known) in known, "Plano %s: clip resoluble" % shot.get("id"))
