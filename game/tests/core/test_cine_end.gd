@tool
extends McpTestSuite
## T-049y: finales con cámara (cine_shots.json > defeat, victory, t5_insert). Cifras sacadas de los datos.

const CRT := preload("res://scripts/vfx/crt_screens.gd")
const END_S: float = 12.0  # T-049-cine.md §4b: derrota 12 s, victoria 12 s.


func suite_name() -> String:
	return "cine_end"


func _blocks() -> Dictionary:
	var tl: CineTimeline = CineTimeline.load_from_file()
	assert_true(tl != null, "cine_shots.json carga")
	var out: Dictionary = {}
	if tl == null:
		return out
	for key: String in ["defeat", "victory"]:
		var b: CineEndBlock = CineEndBlock.from_dict(key, tl.end_blocks.get(key))
		assert_true(b != null, "Bloque «%s» presente" % key)
		if b != null:
			out[key] = b
	return out


func _find(events: Array[Dictionary], kind: String, sfx_name: String) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for e in events:
		if String(e["kind"]) == kind and String(e.get("name", "")) == sfx_name:
			out.append(e)
	return out


func test_blocks_sum_12_s() -> void:
	var blocks := _blocks()
	assert_eq(blocks.size(), 2, "Derrota y victoria")
	for key: String in blocks:
		var b: CineEndBlock = blocks[key]
		assert_true(is_equal_approx(b.total_s, END_S), "%s: sum(dur_s) %.2f == 12" % [key, b.total_s])
		assert_true(is_equal_approx(b.declared_total_s, END_S), "%s: total_s del JSON == 12" % key)
		for i in range(1, b.starts.size()):
			assert_gt(b.starts[i], b.starts[i - 1], "%s: inicios crecientes" % key)
		assert_eq(b.shot_at(0.0), 0, "%s: t=0 plano 1" % key)
		assert_eq(b.shot_at(END_S), -1, "%s: fuera del bloque, -1" % key)


func test_defeat_black_has_no_breath() -> void:
	var blocks := _blocks()
	if not blocks.has("defeat"):
		return
	var b: CineEndBlock = blocks["defeat"]
	var d02: Dictionary = b.shots[1]
	assert_eq(CineEndBlock.alternate_files(d02).size(), 0, "d02: sin sonidos alternos (sin respiración)")
	assert_false("crowd_murmur_loop" in CineEndBlock.plain_sfx(d02), "El murmullo es ambiente, no sfx suelto")
	for e in b.schedule():
		assert_ne(String(e["kind"]), "alternate", "La derrota no dispara sonidos alternos")


func test_pick_alternate_never_repeats() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 49
	var last: int = -1
	var seen: Dictionary = {}
	for i in 40:
		var k: int = CineEndBlock.pick_alternate(2, last, rng)
		assert_ne(k, last, "Nunca repite el anterior")
		assert_true(k >= 0 and k < 2, "Índice válido")
		seen[k] = true
		last = k
	assert_eq(seen.size(), 2, "Salen los dos")
	assert_eq(CineEndBlock.pick_alternate(1, 0, rng), 0, "Con un fichero, ese")


func test_marker_fallback() -> void:
	var d := CineEndDirector.new()
	d.keep_defeat_block = true
	var fallbacks: Dictionary = d.marker_fallbacks
	d.free()
	var have: Array[String] = ["Shot03_Ledger", "End_V1_Gutter_A"]
	var exists := func(n: String) -> bool: return n in have
	assert_eq(CineEndBlock.resolve_marker("End_D4_Crt", exists, fallbacks), "Shot03_Ledger", "CRT de derrota cae al plano del libro")
	assert_eq(CineEndBlock.resolve_marker("End_V1_Gutter_B", exists, fallbacks), "End_V1_Gutter_A", "Dolly sin B: se queda en A")
	assert_eq(CineEndBlock.resolve_marker("End_D1_Room", exists, fallbacks), "", "Sin marcador ni respaldo: cámara de juego")
	assert_eq(CineEndBlock.resolve_marker("End_V1_Gutter_A", exists, fallbacks), "End_V1_Gutter_A", "Con marcador, el suyo")
	assert_eq(CineEndBlock.resolve_marker("", exists, fallbacks), "", "Plano negro: sin marcador")
	assert_eq(CineEndBlock.resolve_marker("A", exists, {"A": "B", "B": "A"}), "", "Un ciclo de respaldos no cuelga")
	# Todos los marcadores de cámara de la tabla están en new_markers o en la apertura.
	var tl: CineTimeline = CineTimeline.load_from_file()
	var blocks := _blocks()
	for key: String in blocks:
		for shot: Dictionary in (blocks[key] as CineEndBlock).shots:
			for k: String in ["camera", "camera_to"]:
				var m: String = String(shot.get(k, ""))
				if not m.is_empty():
					assert_true(m.begins_with("End_") or tl.find_shot(m) >= 0 or m.begins_with("Shot"), "%s: marcador %s con nombre previsto" % [shot["id"], m])


func test_clip_fallback() -> void:
	var blocks := _blocks()
	var known: Array = MoleAnimator.REQUIRED_CLIPS
	for key: String in blocks:
		for shot: Dictionary in (blocks[key] as CineEndBlock).shots:
			if shot.get("mole") is Dictionary:
				assert_true(CineDirector.resolve_clip(shot["mole"], known) in known, "%s: clip resoluble" % shot["id"])
	if blocks.has("defeat"):
		var d03: Dictionary = (blocks["defeat"] as CineEndBlock).shots[2]["mole"]
		# T-283: Orox no cae; d03 usa probe + freeze_frame y cae a defeat_loop (pie) si falta el clip. Si algun dia
		# vuelve cine_lying, vale lo de siempre: sin el clip, clip_fallback.
		var main_clip: StringName = StringName(String(d03.get("clip", "")))
		var without: Array = known.filter(func(c: Variant) -> bool: return c != main_clip)
		if d03.has("clip_fallback"):
			assert_eq(CineDirector.resolve_clip(d03, without), StringName(String(d03["clip_fallback"])), "d03 sin %s: clip_fallback" % main_clip)
		else:
			# T-381/T-383: con Tento d03 es mole {marker, clip} sin clip_fallback.
			assert_eq(CineDirector.resolve_clip(d03, known), main_clip, "d03 (Tento): su clip, sin clip_fallback")
			var warn_prev: bool = CineDirector.warn_unresolved_clip
			CineDirector.warn_unresolved_clip = false
			assert_eq(CineDirector.resolve_clip(d03, without), MoleAnimator.ANIM_IDLE, "d03 sin su clip y sin fallback: idle, nunca T-pose")
			CineDirector.warn_unresolved_clip = warn_prev


func test_jl_schedule() -> void:
	var blocks := _blocks()
	if blocks.size() < 2:
		return
	var d: CineEndBlock = blocks["defeat"]
	var ev := d.schedule()
	var hum_play := _find(ev, "play", "crt_hum_loop")
	assert_eq(hum_play.size(), 1, "El zumbido se dispara una vez (d05 lo hereda, L)")
	var hum_stop := _find(ev, "stop", "crt_hum_loop")
	assert_eq(hum_stop.size(), 1, "Y se corta una vez")
	if hum_stop.size() == 1:
		var want: float = d.starts[4] + float((d.shots[4]["tail_s"] as Dictionary)["crt_hum_loop"])
		assert_true(is_equal_approx(float(hum_stop[0]["t"]), want), "L: zumbido 0,5 s sobre el negro (%.1f s)" % want)
	var stops := _find(ev, "loop_stop", "crowd_murmur_loop")
	assert_true(not stops.is_empty() and is_equal_approx(float(stops[0]["t"]), d.starts[3]), "Murmullo cortado al entrar en la CRT")
	var v: CineEndBlock = blocks["victory"]
	var vev := v.schedule()
	var hinge := _find(vev, "play", "hinge_rust")
	assert_eq(hinge.size(), 1, "Bisagra: J en v01")
	if hinge.size() == 1:
		assert_true(float(hinge[0]["t"]) < v.starts[1], "J: la bisagra entra antes del plano de la puerta")
	var slam := _find(vev, "play", "hatch_slam")
	assert_eq(slam.size(), 1, "Portazo v04 = hatch_slam (T-045d)")
	if slam.size() == 1:
		assert_true(is_equal_approx(float(slam[0]["t"]), v.starts[3]), "Golpe seco en el inicio del plano 4 (8,5 s)")
	var slam_stop := _find(vev, "stop", "hatch_slam")
	if not slam_stop.is_empty():
		var want_v: float = v.starts[3] + float(v.shots[3]["dur_s"]) + float((v.shots[3]["tail_s"] as Dictionary)["hatch_slam"])
		assert_true(is_equal_approx(float(slam_stop[0]["t"]), want_v), "L: portazo 0,4 s sobre el negro")
	# J negativo: suena antes del inicio del plano.
	var j := CineEndBlock.from_dict("j", {"shots": [{"dur_s": 2.0}, {"dur_s": 1.0, "camera": "X", "sfx": ["a"], "sfx_at_s": {"a": -0.5}}]})
	var jev := j.schedule()
	assert_true(not jev.is_empty() and is_equal_approx(float(jev[0]["t"]), 1.5), "sfx_at_s -0,5 = J 0,5 s antes")
	assert_eq(CineEndBlock.stamp_at(d.shots[4]), float(d.shots[4]["sfx_at_s"]["stamp_house_01"]), "El tampón sale con su sello")
	var a := Transform3D.IDENTITY
	var b := Transform3D(Basis.IDENTITY, Vector3(0.9, 0, 0))
	assert_true(CineEndBlock.dolly(a, b, 0.5).origin.is_equal_approx(Vector3(0.45, 0, 0)), "Dolly lineal, sin zoom")
	assert_true(is_equal_approx(CineEndBlock.dolly_s(v.shots[0]), 3.0), "Dolly 0,9 m a 0,3 m/s = 3 s")


func test_crt_states_aligned() -> void:
	var blocks := _blocks()
	for key: String in blocks:
		for shot: Dictionary in (blocks[key] as CineEndBlock).shots:
			for screen: String in (shot.get("crt", {}) as Dictionary):
				assert_true(CRT.CINE_STATES.has(String(shot["crt"][screen])), "%s: estado %s conocido" % [shot["id"], shot["crt"][screen]])
	var cfg: GameConfig = GameConfig.load_from_file(GameConfig.DEFAULT_PATH)
	if cfg == null:
		return
	var house: Dictionary = cfg.get_section("house")
	var start: int = int(house["debt_start"])
	assert_eq(CRT.ledger_debt("ledger_loss", house), start + int(house["reload_fee_loss"]), "Derrota: DEBE + reposición")
	assert_eq(CRT.ledger_debt("ledger_win", house), start + int(house["interest_win"]) - int(house["payout_win"]), "Victoria: + intereses - pago")
	assert_true(CRT.ledger_debt("ledger_win", house) >= start, "La deuda nunca baja")


func test_t5_insert_rules() -> void:
	var tl: CineTimeline = CineTimeline.load_from_file()
	if tl == null:
		return
	var ins: Dictionary = tl.t5_insert
	assert_false(ins.is_empty(), "t5_insert en los datos")
	assert_true(CRT.t5_insert_allowed(ins, true, true, false), "M5 dinámica + marcador + ronda en curso: sí")
	assert_false(CRT.t5_insert_allowed(ins, false, true, false), "M5 fija: T5 como estaba")
	assert_false(CRT.t5_insert_allowed(ins, true, false, false), "Sin marcador T5_TopDown: T5 como estaba")
	assert_false(CRT.t5_insert_allowed(ins, true, true, true), "Nunca en derrota ni victoria")
	assert_false(bool(ins.get("blocks_input", true)), "No bloquea la entrada")


func test_schedule_same_t_keeps_insertion_order() -> void:
	var data := {"total_s": 2.0, "shots": [{"dur_s": 2.0, "loop": "amb_loop", "loop_stop": {"amb_loop": 0.0}}]}
	var b: CineEndBlock = CineEndBlock.from_dict("t", data)
	assert_true(b != null, "Bloque sintético")
	if b == null:
		return
	for _n in 20:  # Repetido: un sort inestable fallaría de forma intermitente.
		var ev := b.schedule({}, 0.1)
		var kinds: Array[String] = []
		for e in ev:
			if String(e.get("name", "")) == "amb_loop":
				kinds.append(String(e["kind"]))
		assert_eq(kinds, ["loop", "loop_stop"] as Array[String], "loop antes que loop_stop con el mismo t")
		assert_false(ev[0].has("_i"), "Sin clave interna de orden")


func test_director_play_abort_releases_cine() -> void:
	# En el editor los autoloads sin @tool son marcadores (sin señales ni métodos): solo headless.
	if Engine.is_editor_hint():
		skip("Necesita Events/GameState reales: se prueba con run_tests_headless.ps1.")
		return
	var root: Window = (Engine.get_main_loop() as SceneTree).root
	var d := CineEndDirector.new()
	d.keep_defeat_block = true
	root.add_child(d)
	d.play(false)
	assert_true(d.is_playing, "play activa el director")
	assert_true(GameState.is_cine, "play pone is_cine")
	d.play(true)  # Reentrada ignorada: no cambia el final en curso.
	assert_false(d.won, "play con is_playing no pisa el bloque")
	d.abort()
	assert_false(d.is_playing, "abort para el director")
	assert_false(GameState.is_cine, "abort suelta is_cine")
	d.free()
	GameState.set_cine(false)


## T-137 (D-014 a): con losa detonada la derrota espera defeat_lead_in_s (1,5 s) con el plano de la losa y solo
## luego entra la cine D1 (plano 0). Sin losa (play(false)), arranca directa.
func test_defeat_lead_in_holds_slab_shot_then_starts_d1() -> void:
	if Engine.is_editor_hint():
		skip("Necesita Events/GameState reales: se prueba con run_tests_headless.ps1.")
		return
	var root: Window = (Engine.get_main_loop() as SceneTree).root
	var rig: CameraRig = (load("res://scenes/camera/camera_rig.tscn") as PackedScene).instantiate()
	rig.name = "CameraRigT137"
	root.add_child(rig)
	var d := CineEndDirector.new()
	d.keep_defeat_block = true
	d.camera_rig_path = rig.get_path()
	root.add_child(d)
	var prev_phase: int = GameState.phase
	GameState.phase = GameState.Phase.LOST
	d.play(false, Vector2i(3, 3))
	assert_true(d.is_playing, "la derrota con losa activa el director")
	assert_true(d._lead_left_s >= 1.5 and d._lead_left_s <= 1.8, "el plano de la losa dura entre 1,5 y 1,8 s")
	assert_eq(d._shot, -1, "la cine D1 aún no ha entrado")
	assert_true(rig._defeat_shot, "el rig ya está en el plano de la losa")
	d._process(1.0)
	assert_eq(d._shot, -1, "a 1,0 s sigue el plano de la losa")
	d._process(0.9)
	assert_eq(d._shot, 0, "pasado el plano de la losa entra el plano 1 de D1")
	d.abort()
	GameState.phase = prev_phase
	Events.board_reset.emit()
	d.free()
	rig.free()
	GameState.set_cine(false)
