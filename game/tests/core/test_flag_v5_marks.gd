@tool
extends McpTestSuite
## T-037.A14oo: marcas de flag_v5 / unflag, fallback de clip y mapeo marca -> sonido del mastil.


func suite_name() -> String:
	return "flag_v5_marks"


func test_marker_table_has_v5_marks() -> void:
	var table: Dictionary[StringName, Array] = MoleAnimatorTree.marker_table(GameConfig.load_from_file(GameConfig.DEFAULT_PATH))
	var flag: Dictionary = _by_name(table[MoleAnimator.ANIM_FLAG_V5])
	assert_eq(flag.size(), 4, "flag_v5: 4 marcas")
	assert_true(absf(float(flag[&"collar"]) - 2.0 / 30.0) < 0.0001, "collar f2")
	assert_true(absf(float(flag[&"banner"]) - 3.0 / 30.0) < 0.0001, "banner f3")
	assert_true(absf(float(flag[&"plant"]) - 4.0 / 30.0) < 0.0001, "plant f4")
	assert_true(absf(float(flag[&"release"]) - 5.0 / 30.0) < 0.0001, "release f5")
	var unflag: Dictionary = _by_name(table[MoleAnimator.ANIM_UNFLAG])
	assert_true(absf(float(unflag[&"grab"]) - 3.0 / 30.0) < 0.0001, "grab f3")
	assert_true(absf(float(unflag[&"stow"]) - 13.0 / 30.0) < 0.0001, "stow f13")


func test_v5_clips_gated_and_emit_events() -> void:
	assert_true(MoleAnimatorTree.GATED_CLIPS.has(MoleAnimator.ANIM_FLAG_V5), "flag_v5 gated")
	assert_true(MoleAnimatorTree.GATED_CLIPS.has(MoleAnimator.ANIM_UNFLAG), "unflag gated")
	assert_true(MoleAnimatorTree.EVENT_CLIPS.has(MoleAnimator.ANIM_FLAG_V5), "flag_v5 emite Events")
	assert_true(MoleAnimatorTree.EVENT_CLIPS.has(MoleAnimator.ANIM_UNFLAG), "unflag emite Events")
	assert_false(MoleAnimator.REQUIRED_CLIPS.has(MoleAnimator.ANIM_FLAG_V5), "flag_v5 no es obligatorio")


func test_clip_fallback_to_v4_without_clip() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	var anim := MoleAnimator.new()  # solo los clips de la spec: no tiene flag_v5 ni unflag
	assert_eq(Mole.v5_clip_for(true, anim), MoleAnimator.ANIM_FLAG, "sin flag_v5 -> flag")
	assert_eq(Mole.v5_clip_for(false, anim), MoleAnimator.ANIM_FLAG, "sin unflag -> flag")
	assert_eq(Mole.v5_clip_for(true, null), MoleAnimator.ANIM_FLAG, "sin animador -> flag")
	anim.free()


func test_audio_marker_to_sound_map() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	var map: Dictionary = Audio.MAST_SFX_MARKERS
	assert_eq(map[&"collar"], &"mast_extend", "collar")
	assert_eq(map[&"banner"], &"mast_banner", "banner")
	assert_eq(map[&"plant"], &"mast_plant", "plant")
	assert_eq(map[&"grab"], &"mast_unflag", "grab")
	assert_false(map.has(&"stow") or map.has(&"release"), "stow y release sin sonido")
	assert_eq(float(Audio.mast_sfx_db[&"mast_banner"]), -1.1, "dB banner")
	assert_eq(float(Audio.mast_sfx_db[&"mast_unflag"]), 0.0, "dB unflag")
	assert_eq(float(Audio.mast_sfx_db[&"mast_extend"]), -3.3, "dB extend")
	assert_eq(float(Audio.mast_sfx_db[&"mast_plant"]), 2.4, "dB plant")


func test_audio_plays_on_marker() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	var before: int = Audio.mast_sfx_plays
	Audio._on_mole_marker(&"plant")
	assert_eq(Audio.mast_sfx_plays, before + 1, "plant suena")
	assert_eq(Audio.last_mast_sfx, &"mast_plant", "mast_plant")
	Audio._on_mole_marker(&"stow")
	assert_eq(Audio.mast_sfx_plays, before + 1, "stow no suena")


func test_flag_masts_uses_world_position() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	var m := FlagMasts.new()
	m.setup(BoardGeometry.new(10, 10, 2.0), {})
	var cell := Vector2i(1, 1)
	m.mast_positions[cell] = Vector3(7.0, 0.0, 3.0)
	var b: Vector3 = m._base_of(cell)
	assert_true(absf(b.x - 7.0) < 0.01, "x del mastil")
	assert_true(absf(b.z - 3.0) < 0.01, "z del mastil")
	m.free()


func test_mast_change_bound_to_marker() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	var m := FlagMasts.new()
	m.setup(BoardGeometry.new(10, 10, 2.0), {})
	var cell := Vector2i(2, 2)
	# Plantar: impacto antes que la marca -> el mastil espera a plant.
	m.gate_to_marker(cell, true)
	m._on_flag_placed(cell, false)
	assert_false(m.has_mast(cell), "plant: sin marca no hay mastil")
	m._on_mole_marker(&"plant")
	assert_true(m.has_mast(cell), "plant: aparece en la marca")
	# Quitar: la marca grab llega ANTES del impacto logico (0.10 s < 0.12 s) -> espera al evento.
	m.gate_to_marker(cell, false)
	m._on_mole_marker(&"grab")
	assert_true(m.has_mast(cell), "grab sin evento: sigue")
	m._on_flag_removed(cell, false)
	assert_false(m.has_mast(cell), "unflag: se quita con marca y evento")
	# Sin gate (clip ausente): temporizador de impacto como siempre.
	m._on_flag_placed(cell, false)
	assert_true(m.has_mast(cell), "sin gate planta al impacto")
	m._on_flag_removed(cell, false)
	assert_false(m.has_mast(cell), "sin gate quita al impacto")
	m.free()


func test_round_over_blocks_pending_flag_impact() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	var prev: GameState.Phase = GameState.phase
	GameState.phase = GameState.Phase.PLAYING
	assert_false(Mole.flag_impact_blocked(), "en juego no bloquea")
	GameState.phase = GameState.Phase.LOST
	assert_true(Mole.flag_impact_blocked(), "derrota bloquea")
	GameState.phase = GameState.Phase.WON
	assert_true(Mole.flag_impact_blocked(), "victoria bloquea")
	GameState.phase = prev


func test_mast_replaces_v4_flag_model() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads y scripts no @tool reales: se prueba con run_tests_headless.ps1.")
		return
	var tile := (load("res://scenes/board/tile.tscn") as PackedScene).instantiate() as Tile
	(Engine.get_main_loop() as SceneTree).root.add_child(tile)
	var model_node := tile.get_node("Flag/Model") as Node3D
	assert_true(model_node.visible, "v4 visible por defecto")
	tile.set_flag_model_enabled(false)
	assert_false(model_node.visible, "con mastil el modelo v4 se oculta")
	tile.set_flag_model_enabled(true)
	assert_true(model_node.visible, "sin mastil sigue igual")
	tile.free()


func _by_name(list: Array) -> Dictionary:
	var out: Dictionary = {}
	for e: Dictionary in list:
		out[e["name"]] = e["time"]
	return out
