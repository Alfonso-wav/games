@tool
extends McpTestSuite
## T-383: derrota de Tento (T.4), gancho con la lata 0417 en la primera victoria (T.5) y libro en dos golpes (T-384).


func suite_name() -> String:
	return "t383_tento_end"


func _skip_in_editor() -> bool:
	if Engine.is_editor_hint():
		skip("Necesita GameState/Events/Audio reales: se prueba con run_tests_headless.ps1.")
		return true
	return false


func _run_defeat(seq: OroxDefeatSequence, until_s: float, dt: float = 1.0 / 60.0) -> Array[float]:
	var clock: Array[float] = [0.0]
	var t: float = 0.0
	var loop_at: Array[float] = [-1.0]
	seq.defeat_loop_due.connect(func() -> void: loop_at[0] = clock[0])
	seq.begin()
	while t < until_s:
		t += dt
		clock[0] = t
		seq.step(dt)
	return loop_at


func test_tento_config_only_time_keys() -> void:
	if _skip_in_editor():
		return
	var cfg: Dictionary = OroxDefeatSequence.load_timing_config(false)
	assert_false(cfg.is_empty(), "Tento: hay reloj de derrota")
	for k: Variant in cfg.keys():
		assert_true(OroxDefeatSequence.TIME_KEYS.has(String(k)), "clave de tiempo: %s" % k)
	assert_false(cfg.has("crackle_s"), "sin claves de ojos")


func test_defeat_loop_fires_once_at_half_second() -> void:
	if _skip_in_editor():
		return
	var seq := OroxDefeatSequence.new()
	seq.configure(OroxDefeatSequence.load_timing_config(false), 0.1, 0.4)
	var loop_at: Array[float] = _run_defeat(seq, 2.0)
	assert_true(absf(loop_at[0] - 0.5) <= 0.04, "defeat_loop a 0,5 s (fue %.3f)" % loop_at[0])
	seq.free()


func test_defeat_reentry_ten_times() -> void:
	if _skip_in_editor():
		return
	var cfg: Dictionary = OroxDefeatSequence.load_timing_config(false)
	var first: float = -2.0
	for i: int in 10:
		var seq := OroxDefeatSequence.new()
		seq.configure(cfg, 0.1, 0.4)
		var at: Array[float] = _run_defeat(seq, 0.3)
		seq.cancel()
		seq.free()
		var seq2 := OroxDefeatSequence.new()
		seq2.configure(cfg, 0.1, 0.4)
		var full: Array[float] = _run_defeat(seq2, 2.0)
		if i == 0:
			first = full[0]
		assert_true(absf(full[0] - first) < 0.001, "derrota %d igual que la primera" % i)
		seq2.free()


func test_can_scene_timeline_and_reentry() -> void:
	if _skip_in_editor():
		return
	UserPrefs.set_bool(UserPrefs.SECTION_PROGRESS, UserPrefs.KEY_CHIP_SHOWN, false)
	var scene := TentoCanScene.new()
	(Engine.get_main_loop() as SceneTree).root.add_child(scene)

	assert_true(scene.start(Vector3.ZERO, Vector3(0, 0, -1)), "primera victoria: arranca")
	var dt: float = 1.0 / 60.0
	var clock: Array[float] = [0.0]
	var t: float = 0.0
	while t < 2.0:
		scene.step(dt)
		t += dt
		clock[0] = t
	assert_true(scene.hook != null, "gancho presente a 2 s")
	assert_false(scene.paid, "aun sin pagar a 2 s")
	while t < 2.7:
		scene.step(dt)
		t += dt
		clock[0] = t
	assert_true(scene.paid, "pagado a 2,7 s")
	assert_eq(scene.get_child_count(), 1, "solo el gancho cuelga de la escena")
	while t < 4.2:
		scene.step(dt)
		t += dt
		clock[0] = t
	assert_true(scene.hook == null, "gancho fuera a 4,2 s")
	assert_false(scene.is_active(), "secuencia terminada")
	for r: float in [0.5, 2.0, 3.3]:
		UserPrefs.set_bool(UserPrefs.SECTION_PROGRESS, UserPrefs.KEY_CHIP_SHOWN, false)
		scene.start(Vector3.ZERO, Vector3(0, 0, -1))
		var tt: float = 0.0
		while tt < r:
			scene.step(dt)
			tt += dt
		scene.reset()
		assert_true(scene.hook == null and not scene.is_active(), "R a %.1f s deja limpio" % r)
	scene.queue_free()


func test_second_victory_has_no_hook() -> void:
	if _skip_in_editor():
		return
	UserPrefs.set_bool(UserPrefs.SECTION_PROGRESS, UserPrefs.KEY_CHIP_SHOWN, true)
	var scene := TentoCanScene.new()
	(Engine.get_main_loop() as SceneTree).root.add_child(scene)

	assert_false(scene.start(Vector3.ZERO, Vector3(0, 0, -1)), "segunda victoria: sin gancho")
	scene.queue_free()


func test_ledger_win_two_beats() -> void:
	if _skip_in_editor():
		return
	var house: Dictionary = {"debt_start": 3112, "payout_win": 40, "interest_win": 52}
	assert_eq(_crt().ledger_win_paid_debt(house), 3072, "primer golpe: DEBE 3.072")
	assert_eq(_crt().get_script_constant_map()["LEDGER_WIN_INTEREST_AT_S"], 1.4, "corte a 1,4 s por defecto")


func _crt() -> GDScript:
	return load("res://scripts/vfx/crt_screens.gd") as GDScript


func _shots_by_id() -> Dictionary:
	var f := FileAccess.open("res://data/minesweeper3d/cine_shots.json", FileAccess.READ)
	var d: Dictionary = JSON.parse_string(f.get_as_text())
	var out: Dictionary = {}
	var all: Array = []
	all.append_array(d.get("shots", []))
	for k: String in ["defeat", "victory"]:
		var blk: Variant = d.get(k, {})
		if blk is Dictionary:
			all.append_array((blk as Dictionary).get("shots", []))
	for s: Variant in all:
		if s is Dictionary and (s as Dictionary).has("id"):
			out[String((s as Dictionary)["id"])] = s
	return out


## T-383 fase 2: mole {marker, clip} sin freeze_frame (s02, d03) resuelve a su clip; sin el clip, idle.
func test_resolve_clip_mole_without_freeze_frame() -> void:
	if _skip_in_editor():
		return
	var shots: Dictionary = _shots_by_id()
	var known: Array = MoleAnimator.REQUIRED_CLIPS
	var warn_prev: bool = CineDirector.warn_unresolved_clip
	for id: String in ["s02_floor", "d03_trunk"]:
		assert_true(shots.has(id), "%s existe" % id)
		if not shots.has(id):
			continue
		var m: Dictionary = (shots[id] as Dictionary)["mole"]
		assert_false(m.has("freeze_frame"), "%s sin freeze_frame" % id)
		var clip := StringName(String(m["clip"]))
		assert_eq(CineDirector.resolve_clip(m, known), clip, "%s: su clip" % id)
		CineDirector.warn_unresolved_clip = false
		var without: Array = known.filter(func(c: Variant) -> bool: return c != clip)
		if not m.has("clip_fallback"):
			assert_eq(CineDirector.resolve_clip(m, without), MoleAnimator.ANIM_IDLE, "%s sin clip: idle" % id)
		CineDirector.warn_unresolved_clip = warn_prev


## T-5: golpes de vara del clip victory en f9 y f18 (el animador los emite; test_mole_animator_tree mide los tiempos).
func test_victory_hit_frames_9_18() -> void:
	var f := FileAccess.open("res://data/minesweeper3d/board.json", FileAccess.READ)
	var d: Dictionary = JSON.parse_string(f.get_as_text())
	var fr: Array = (d["animation"] as Dictionary)["victory_hit_frames"]
	assert_eq(fr.size(), 2, "dos golpes")
	assert_eq([int(fr[0]), int(fr[1])], [9, 18], "victory_hit_frames = [9, 18]")


## Hud solo suma linea por Events.chip_line_ready, que emite solo OroxChipScene; la lata de Tento no.
func test_tento_emits_no_chip_line() -> void:
	if _skip_in_editor():
		return
	var scene := TentoCanScene.new()
	assert_false(scene.has_signal("line_ready"), "TentoCanScene no tiene line_ready")
	scene.free()
	UserPrefs.set_bool(UserPrefs.SECTION_PROGRESS, UserPrefs.KEY_CHIP_SHOWN, false)
	var lines: Array[String] = []
	var cb := func(l: String) -> void: lines.append(l)
	Events.chip_line_ready.connect(cb)
	var can := TentoCanScene.new()
	(Engine.get_main_loop() as SceneTree).root.add_child(can)
	can.start(Vector3.ZERO, Vector3(0, 0, -1))
	for i: int in 300:
		can.step(1.0 / 60.0)
	Events.chip_line_ready.disconnect(cb)
	assert_true(lines.is_empty(), "sin linea de chip con Tento")
	can.queue_free()


## Ciclo win, R, lose, R, win: sin estado roto; solo la primera victoria tiene gancho.
func test_win_lose_win_cycle_reentry() -> void:
	if _skip_in_editor():
		return
	UserPrefs.set_bool(UserPrefs.SECTION_PROGRESS, UserPrefs.KEY_CHIP_SHOWN, false)
	var can := TentoCanScene.new()
	(Engine.get_main_loop() as SceneTree).root.add_child(can)
	GameState.new_round(false)
	GameState.win()
	assert_true(GameState.is_round_over(), "win: ronda terminada")
	assert_true(can.start(Vector3.ZERO, Vector3(0, 0, -1)), "primera victoria: gancho")
	GameState.new_round()
	can.reset()
	assert_false(GameState.is_round_over(), "R: ronda viva")
	assert_true(can.hook == null and not can.is_active(), "R: lata limpia")
	GameState.lose(Vector2i(0, 0))
	assert_true(GameState.is_round_over(), "lose: ronda terminada")
	GameState.new_round()
	assert_false(GameState.is_round_over(), "R tras derrota: ronda viva")
	GameState.win()
	assert_true(GameState.is_round_over(), "segunda win: ronda terminada")
	assert_false(can.start(Vector3.ZERO, Vector3(0, 0, -1)), "segunda victoria: sin gancho")
	assert_true(can.hook == null and not can.is_active(), "segunda victoria: nada activo")
	GameState.new_round(false)
	can.queue_free()


## Lee la deuda que muestra el libro (la etiqueta «DEBE n»), ignorando las etiquetas en cola de borrado.
func _ledger_shown_debt(box: VBoxContainer) -> int:
	for c: Node in box.get_children():
		if c.is_queued_for_deletion() or not (c is Label):
			continue
		var txt: String = (c as Label).text
		var digits: String = ""
		for ch: String in txt:
			if ch >= "0" and ch <= "9":
				digits += ch
		if digits.length() >= 4:
			return int(digits)
	return -1


## 9.8 (T-546): diez victorias seguidas con R; el libro muestra DEBE 3.072 y solo a 1,4 s pasa a 3.124.
func test_ten_wins_ledger() -> void:
	if _skip_in_editor():
		return
	var house: Dictionary = GameState.config.get_section("house") if GameState.config != null else {}
	assert_false(house.is_empty(), "hay board.json > house")
	var first_paid: int = _crt().ledger_win_paid_debt(house)
	var first_final: int = _crt().ledger_debt("ledger_win", house)
	assert_eq(first_paid, 3072, "primer golpe 3.072")
	assert_eq(first_final, 3124, "segundo golpe 3.124")
	var at_s: float = float(house.get("ledger_win_interest_at_s", 1.4))
	var crt: Node3D = (_crt().new() as Node3D)
	(Engine.get_main_loop() as SceneTree).root.add_child(crt)
	var box := VBoxContainer.new()
	crt.add_child(box)
	crt.set("_ledger_box", box)
	var dt: float = 1.0 / 60.0
	for i: int in 10:
		crt.call("_fill_ledger", "LOTE 0417", 3112, "")  # R
		assert_true(bool(crt.call("show_cine_state", &"M3", "ledger_win")), "victoria %d: estado aceptado" % i)
		assert_eq(_ledger_shown_debt(box), 3072, "victoria %d: DEBE 3.072 al inicio" % i)
		var t: float = 0.0
		var early_ok: bool = true
		while t < at_s - 0.05:
			crt.call("_process", dt)
			t += dt
			if _ledger_shown_debt(box) == 3124:
				early_ok = false
		assert_true(early_ok, "victoria %d: nunca 3.124 antes de 1,4 s" % i)
		while t < at_s + 0.1:
			crt.call("_process", dt)
			t += dt
		assert_eq(_ledger_shown_debt(box), 3124, "victoria %d: DEBE 3.124 tras 1,4 s" % i)
	crt.call("_fill_ledger", "LOTE 0417", 3112, "")
	assert_eq(float(crt.get("_ledger_win_left")), -1.0, "R cancela el corte pendiente")
	crt.queue_free()
