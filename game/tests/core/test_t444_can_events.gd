@tool
extends McpTestSuite
## T-444 (spec T-442): eventos de la lata 0417. Criterios A1-A10, headless.


func suite_name() -> String:
	return "t444_can_events"


func _skip_in_editor() -> bool:
	if Engine.is_editor_hint():
		skip("Necesita Audio/Events/UserPrefs reales: se prueba con run_tests_headless.ps1.")
		return true
	return false


func _counts() -> Array[int]:
	return [Audio.tento_can_drop_plays, Audio.tento_can_rattle_plays, Audio.tento_can_set_down_plays, Audio.tento_can_lid_creak_plays]


func _delta(a: Array[int], b: Array[int]) -> Array[int]:
	return [b[0] - a[0], b[1] - a[1], b[2] - a[2], b[3] - a[3]]


func _make() -> TentoCanScene:
	UserPrefs.set_bool(UserPrefs.SECTION_PROGRESS, UserPrefs.KEY_CHIP_SHOWN, false)
	var scene := TentoCanScene.new()
	(Engine.get_main_loop() as SceneTree).root.add_child(scene)
	return scene


func test_a1_a2_a5_a6_timeline() -> void:
	if _skip_in_editor():
		return
	var scene: TentoCanScene = _make()
	var hooks: Array[float] = []
	var lifts: Array[float] = []
	var paids: Array[float] = []
	var clock: Array[float] = [0.0]
	scene.can_hook_spawned.connect(func() -> void: hooks.append(clock[0]))
	scene.can_lift_started.connect(func() -> void: lifts.append(clock[0]))
	scene.can_paid.connect(func() -> void: paids.append(clock[0]))
	var c0: Array[int] = _counts()
	assert_true(scene.start(Vector3.ZERO, Vector3(0, 0, -1)), "arranca")
	var dt: float = 1.0 / 60.0
	var max_deg: float = 0.0
	var bad_y: bool = false
	var creak_at: float = -1.0
	var cr0: int = c0[3]
	while clock[0] < 4.3:
		clock[0] += dt
		scene.step(dt)
		if creak_at < 0.0 and Audio.tento_can_lid_creak_plays > cr0:
			creak_at = clock[0]
		var can: Node = scene.hook.get_node_or_null("Can0417") if scene.hook != null else null
		if can is Node3D and clock[0] < 3.0:
			max_deg = maxf(max_deg, absf(rad_to_deg((can as Node3D).rotation.x)))
			if absf((can as Node3D).rotation.y) > 0.0001:
				bad_y = true
	var d: Array[int] = _delta(c0, _counts())
	assert_eq(d, [1, 2, 1, 1] as Array[int], "A1/A2: drop 1, rattle 2, set_down 1, creak 1")
	assert_eq(hooks.size(), 1, "can_hook_spawned una vez")
	assert_true(absf(hooks[0] - 1.2) <= 2.0 * dt, "E1 a 1,2 s (%.3f)" % hooks[0])
	assert_true(absf(paids[0] - 2.6) <= 2.0 * dt, "A2: pago a 2,6 (%.3f)" % paids[0])
	assert_true(absf(creak_at - 2.74) <= 3.0 * dt, "E5 a 2,74 (%.3f)" % creak_at)
	assert_true(absf(lifts[0] - 3.1) <= 2.0 * dt, "E6 a 3,1 (%.3f)" % lifts[0])
	assert_true(max_deg <= 3.01, "A5: balanceo <= 3 grados (%.2f)" % max_deg)
	assert_false(bad_y, "A6: rotation.y == 0")
	scene.queue_free()


func test_a7_second_win_silent() -> void:
	if _skip_in_editor():
		return
	var scene: TentoCanScene = _make()
	UserPrefs.set_bool(UserPrefs.SECTION_PROGRESS, UserPrefs.KEY_CHIP_SHOWN, true)
	var c0: Array[int] = _counts()
	assert_false(scene.start(Vector3.ZERO, Vector3(0, 0, -1)), "no arranca")
	for i: int in 300:
		scene.step(1.0 / 60.0)
	assert_eq(_counts(), c0, "A7: contadores sin cambio")
	scene.queue_free()


func test_a8_reset_mid_sequence() -> void:
	if _skip_in_editor():
		return
	for r: float in [0.5, 2.0, 2.7, 3.3]:
		var scene: TentoCanScene = _make()
		scene.start(Vector3.ZERO, Vector3(0, 0, -1))
		var t: float = 0.0
		while t < r:
			scene.step(1.0 / 60.0)
			t += 1.0 / 60.0
		scene.reset()
		var c0: Array[int] = _counts()
		for i: int in 360:
			scene.step(1.0 / 60.0)
		assert_eq(_counts(), c0, "A8: nada tras R a %.1f" % r)
		assert_true(scene.hook == null, "A8: sin gancho a %.1f" % r)
		scene.queue_free()


func test_a10_big_frame_jumps_in_order() -> void:
	if _skip_in_editor():
		return
	var scene: TentoCanScene = _make()
	var order: Array[String] = []
	scene.can_hook_spawned.connect(func() -> void: order.append("E1"))
	scene.can_paid.connect(func() -> void: order.append("E3"))
	scene.can_lift_started.connect(func() -> void: order.append("E6"))
	var c0: Array[int] = _counts()
	scene.start(Vector3.ZERO, Vector3(0, 0, -1))
	for i: int in 12:
		scene.step(0.5)
	assert_eq(_delta(c0, _counts()), [1, 2, 1, 1] as Array[int], "A10: una vez cada uno")
	assert_eq(order, ["E1", "E3", "E6"] as Array[String], "A10: orden")
	scene.queue_free()


func test_a9_win_lose_win_cycle() -> void:
	if _skip_in_editor():
		return
	var scene: TentoCanScene = _make()
	for round_i: int in 2:
		UserPrefs.set_bool(UserPrefs.SECTION_PROGRESS, UserPrefs.KEY_CHIP_SHOWN, false)
		var c0: Array[int] = _counts()
		assert_true(scene.start(Vector3.ZERO, Vector3(0, 0, -1)), "gana %d" % round_i)
		for i: int in 300:
			scene.step(1.0 / 60.0)
		assert_eq(_delta(c0, _counts()), [1, 2, 1, 1] as Array[int], "A9: +1 por victoria (vuelta %d)" % round_i)
		Events.board_reset.emit()
		Events.mine_exploded.emit(Vector2i.ZERO)
		assert_true(scene.hook == null and not scene.is_active(), "R y perder limpian")
	scene.queue_free()


func test_a3_no_repeat_and_offsets() -> void:
	if _skip_in_editor():
		return
	for key: String in ["TentoCanRattleLift", "TentoCanSetDown", "TentoCanLidCreak"]:
		var prev: String = ""
		for i: int in 12:
			match key:
				"TentoCanRattleLift":
					Audio.play_can_rattle(-8.0)
				"TentoCanSetDown":
					Audio.play_can_set_down()
				_:
					Audio.play_can_lid_creak()
			var cur: String = String(Audio.last_can_clip.get(key, ""))
			assert_true(cur != "" and FileAccess.file_exists(cur), "%s: clip real (%s)" % [key, cur])
			assert_true(cur != prev, "%s: no repite (%s)" % [key, cur])
			prev = cur
	var pl: AudioStreamPlayer = Audio.get_node("TentoCanLidCreak") as AudioStreamPlayer
	Audio.play_can_lid_creak()
	var played: String = String(Audio.last_can_clip.get("TentoCanLidCreak", ""))
	var expect_off: float = float(Audio.can_clip_offset_db.get(played, 0.0))
	assert_true(expect_off >= 4.7 and expect_off <= 6.6, "lid_creak offset por clip D-066 (%.1f)" % expect_off)
	assert_true(absf(pl.volume_db - (Audio.tento_can_drop_db + Audio.can_lid_creak_rel_db + expect_off)) < 0.01, "lid_creak volume = base + offset del clip")


func test_a13_hook_rattle_cut() -> void:
	if _skip_in_editor():
		return
	var scene: TentoCanScene = _make()
	var cuts0: int = Audio.can_rattle_hook_cuts
	var c0: Array[int] = _counts()
	scene.start(Vector3.ZERO, Vector3(0, 0, -1))
	var hook_player: AudioStreamPlayer = Audio.get_node("TentoCanRattleHook") as AudioStreamPlayer
	var lift_player: AudioStreamPlayer = Audio.get_node("TentoCanRattleLift") as AudioStreamPlayer
	var t: float = 0.0
	while t < 2.5:
		scene.step(1.0 / 60.0)
		t += 1.0 / 60.0
	assert_eq(Audio.can_rattle_hook_cuts, cuts0, "A13: sin corte antes de 2,55")
	while t < 2.58:
		scene.step(1.0 / 60.0)
		t += 1.0 / 60.0
	assert_eq(Audio.can_rattle_hook_cuts, cuts0 + 1, "A13: corte una vez a 2,55")
	if Audio.can_rattle_hook_fade != null and Audio.can_rattle_hook_fade.is_valid():
		Audio.can_rattle_hook_fade.custom_step(0.1)  # el fade corre en tiempo real: lo avanzamos a mano
	assert_false(hook_player.playing, "A13: E1 callado a 2,6")
	for i: int in 300:
		scene.step(1.0 / 60.0)
	assert_eq(Audio.can_rattle_hook_cuts, cuts0 + 1, "A13: no repite")
	assert_eq(_delta(c0, _counts())[1], 2, "A13: rattle_plays 2 (E6 intacto)")
	assert_true(lift_player.playing or Audio.last_can_clip.has("TentoCanRattleLift"), "A13: E6 sono")
	scene.queue_free()


func test_a13_big_jump_order_and_reset() -> void:
	if _skip_in_editor():
		return
	var scene: TentoCanScene = _make()
	var cuts0: int = Audio.can_rattle_hook_cuts
	scene.start(Vector3.ZERO, Vector3(0, 0, -1))
	scene.step(3.0)  # cruza E1, corte, E3 y E5 de golpe
	assert_eq(Audio.can_rattle_hook_cuts, cuts0 + 1, "A13: salto grande corta una vez")
	scene.reset()
	assert_true(Audio.can_rattle_hook_fade == null, "A13: reset cancela el fade")
	scene.queue_free()
