@tool
extends McpTestSuite
## studio_lib/audio (T-078b): CineAudioPool. Niveles desde datos, turno rotatorio del pool (M-2)
## y la tabla sfx_level_db de cine_shots.json.


func suite_name() -> String:
	return "cine_audio_pool"


func test_level_table_skips_notes_and_non_numbers() -> void:
	var t: Dictionary = CineAudioPool.level_table({"_note": "x", "a": -14, "b": -10.5, "c": "alto"})
	assert_eq(t.size(), 2, "Solo los numéricos sin «_»")
	assert_eq(float(t["a"]), -14.0, "int pasa a float")


func test_level_of_falls_back_to_default() -> void:
	var pool := CineAudioPool.new()
	pool.setup(&"Master", "res://nada/", 2, -5.0, {"tinnitus_loss": -14.0})
	assert_eq(pool.level_of("tinnitus_loss"), -14.0, "Nivel propio")
	assert_eq(pool.level_of("hinge_rust"), -5.0, "Sin nivel propio: el del pool")
	pool.free()


func test_pick_player_rotates_not_always_first() -> void:
	var pool := CineAudioPool.new()
	pool.setup(&"Master", "res://nada/", 3, 0.0)
	var a: AudioStreamPlayer = pool.pick_player()
	var b: AudioStreamPlayer = pool.pick_player()
	var c: AudioStreamPlayer = pool.pick_player()
	assert_ne(a, b, "El turno avanza")
	assert_ne(b, c, "El turno avanza")
	assert_eq(pool.pick_player(), a, "Da la vuelta al pool")
	pool.free()


func test_cine_shots_has_sfx_levels() -> void:
	var timeline: CineTimeline = CineTimeline.load_from_file()
	assert_true(timeline != null, "Carga cine_shots.json")
	for k: String in ["tinnitus_loss"]:
		assert_has_key(timeline.sfx_level_db, k)
	assert_false(timeline.sfx_level_db.has("_note"), "La nota no es un nivel")
	assert_eq(float(timeline.sfx_level_db["tinnitus_loss"]), -5.0, "T-134b: -14 + 9 dB del bus SFX retirado (efectivo igual)")
	assert_false(timeline.loops_at(0).has("sfx_level_db"), "La tabla de niveles no es un bucle")
