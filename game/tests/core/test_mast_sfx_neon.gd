@tool
extends McpTestSuite
## T-083g: interruptor audio.mast_sfx_neon (board.json): clips neon por defecto, originales con false.


func suite_name() -> String:
	return "mast_sfx_neon"


func test_switch_both_values() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads reales: se prueba con run_tests_headless.ps1.")
		return
	var original: bool = Audio.mast_sfx_neon
	var cfg := GameConfig.load_from_file(GameConfig.DEFAULT_PATH)
	assert_true(cfg.get_bool("audio", "mast_sfx_neon", false), "board.json: neon por defecto")
	Audio.set_mast_sfx_neon(true)
	Audio._on_mole_marker(&"plant")
	var neon_ok: bool = ResourceLoader.exists("res://assets/audio/sfx/mast_plant_neon.ogg")
	assert_eq(Audio.last_mast_sfx, &"mast_plant", "clave base estable")
	# Sin import del .ogg neon, cae al original sin error: ambos casos son validos.
	assert_eq(Audio.last_mast_clip, &"mast_plant_neon" if neon_ok else &"mast_plant", "clip con neon")
	Audio.set_mast_sfx_neon(false)
	Audio._on_mole_marker(&"plant")
	assert_eq(Audio.last_mast_clip, &"mast_plant", "clip original con false")
	Audio._on_mole_marker(&"grab")
	assert_eq(Audio.last_mast_clip, &"mast_unflag", "unflag original")
	assert_eq(float(Audio._mast_players[&"mast_unflag"].volume_db), 0.0, "dB unflag original")
	Audio.set_mast_sfx_neon(true)
	Audio._on_mole_marker(&"grab")
	assert_eq(Audio.last_mast_clip, &"mast_unflag_neon" if ResourceLoader.exists("res://assets/audio/sfx/mast_unflag_neon.ogg") else &"mast_unflag", "unflag neon")
	assert_eq(float(Audio.mast_sfx_db[&"mast_unflag_neon"]), 2.1, "dB unflag_neon")
	assert_eq(float(Audio.mast_sfx_db[&"mast_plant_neon"]), 1.8, "dB plant_neon")
	Audio.set_mast_sfx_neon(original)
