@tool
extends McpTestSuite
## T-309: ganchos del gesto del chip de Orox (toma f8, encaje f12, clic f13) y datos del ancla.

const DT: float = 1.0 / 30.0


func suite_name() -> String:
	return "orox_chip_gesture"


func _player_with(clips: Array[StringName]) -> AnimationPlayer:
	var p: AnimationPlayer = AnimationPlayer.new()
	var lib: AnimationLibrary = AnimationLibrary.new()
	for c: StringName in clips:
		var a: Animation = Animation.new()
		a.length = 0.5
		lib.add_animation(c, a)
	p.add_animation_library(&"", lib)
	return p


func _run(g: OroxChipGesture, seconds: float, log: Array) -> void:
	var n: int = int(round(seconds / DT))
	for i in n:
		g.step(DT)


func test_data_loaded() -> void:
	var g: OroxChipGesture = OroxChipGesture.load_from_file()
	assert_eq(g.take_frame, 8, "toma f8")
	assert_eq(g.mount_frame, 12, "encaje f12")
	assert_eq(g.click_frame, 13, "clic f13")
	assert_eq(g.anchor, &"anchor_chip_01", "ancla")
	assert_eq(g.port_bone, &"socket_belt_L", "puerto")
	assert_true(g.hook_slot_m.is_equal_approx(Vector3(0.20, -0.33, 0.75)), "slot del gancho")
	assert_eq(g.take_clip_frames, 15, "chip_take 15 f")
	assert_eq(g.mount_clip_frames, 18, "chip_mount 18 f")


func test_missing_clip_omitted() -> void:
	var g: OroxChipGesture = OroxChipGesture.new()
	var p: AnimationPlayer = _player_with([&"idle"])
	assert_false(g.begin(OroxChipGesture.KIND_TAKE, p), "sin clip: omitido")
	assert_false(g.begin(OroxChipGesture.KIND_MOUNT, null), "sin player: omitido")
	assert_false(g.is_active(), "sin estado")
	p.free()


func test_take_event_at_frame_8() -> void:
	var g: OroxChipGesture = OroxChipGesture.new()
	var hits: Array = []
	g.chip_taken.connect(func(f: int) -> void: hits.append(f))
	g.start_clock(OroxChipGesture.KIND_TAKE)
	_run(g, 20.0 / 30.0, hits)
	assert_eq(hits.size(), 1, "una toma")
	assert_eq(hits[0], 8, "en f8")
	assert_false(g.is_active(), "acaba a los 15 f")


func test_mount_seat_f12_click_f13() -> void:
	var g: OroxChipGesture = OroxChipGesture.new()
	var ev: Array = []
	g.chip_seated.connect(func(f: int) -> void: ev.append([&"seat", f]))
	g.chip_clicked.connect(func(f: int) -> void: ev.append([&"click", f]))
	g.start_clock(OroxChipGesture.KIND_MOUNT)
	_run(g, 1.0, ev)
	assert_eq(ev.size(), 2, "encaje y clic")
	assert_eq(ev[0], [&"seat", 12], "encaje f12")
	assert_eq(ev[1], [&"click", 13], "clic f13")
	assert_false(g.is_active(), "acaba a los 18 f")


func test_reentry_repeats_cleanly() -> void:
	var g: OroxChipGesture = OroxChipGesture.new()
	var p: AnimationPlayer = _player_with([&"chip_take", &"chip_mount"])
	var count: Array = [0, 0]
	g.chip_taken.connect(func(_f: int) -> void: count[0] += 1)
	g.chip_clicked.connect(func(_f: int) -> void: count[1] += 1)
	for round_i in 3:
		assert_true(g.begin(OroxChipGesture.KIND_TAKE, p), "toma %d" % round_i)
		_run(g, 1.0, count)
		assert_true(g.begin(OroxChipGesture.KIND_MOUNT, p), "encaje %d" % round_i)
		_run(g, 1.0, count)
	assert_eq(count[0], 3, "3 tomas")
	assert_eq(count[1], 3, "3 clics")
	# Reinicio a mitad de gesto: no duplica ni deja el evento colgado.
	g.begin(OroxChipGesture.KIND_TAKE, p)
	_run(g, 5.0 / 30.0, count)
	g.begin(OroxChipGesture.KIND_TAKE, p)
	_run(g, 1.0, count)
	assert_eq(count[0], 4, "reinicio: una sola toma")
	g.cancel()
	assert_false(g.is_active(), "cancel limpia")
	p.free()


func test_poser_forwards_and_skips_without_clip() -> void:
	var poser: OroxPoser = OroxPoser.new()
	var pivot: Node3D = Node3D.new()
	poser.target = pivot
	var player: AnimationPlayer = _player_with([&"chip_take"])
	pivot.add_child(player)
	var hits: Array = []
	poser.chip_taken.connect(func(_f: int) -> void: hits.append(1))
	assert_false(poser.play_chip_gesture(OroxChipGesture.KIND_MOUNT), "chip_mount ausente: omitido")
	assert_true(poser.play_chip_gesture(OroxChipGesture.KIND_TAKE), "chip_take presente")
	for i in 20:
		poser.advance(DT)
	assert_eq(hits.size(), 1, "el poser reenvia chip_taken")
	assert_true(poser.play_chip_gesture(OroxChipGesture.KIND_TAKE), "repetible")
	for i in 20:
		poser.advance(DT)
	assert_eq(hits.size(), 2, "segunda toma")
	poser.free()
	pivot.free()


## T-332: SFX del gesto. take f8 y fit f12 suenan en su frame; click (f13) sin fichero no da error.
func test_chip_sfx_wiring() -> void:
	if Engine.is_editor_hint():
		skip("Necesita el autoload Audio real: se prueba con run_tests_headless.ps1.")
		return
	assert_true(ResourceLoader.exists(Audio.orox_chip_take_clip), "existe orox_chip_take")
	assert_true(ResourceLoader.exists(Audio.orox_chip_fit_clip), "existe orox_chip_fit")
	var take0: int = Audio.orox_chip_plays[&"take"]
	var fit0: int = Audio.orox_chip_plays[&"fit"]
	var click0: int = Audio.orox_chip_plays[&"click"]
	var g: OroxChipGesture = OroxChipGesture.new()
	g.chip_taken.connect(func(_f: int) -> void: Audio.play_orox_chip(&"take"))
	g.chip_seated.connect(func(_f: int) -> void: Audio.play_orox_chip(&"fit"))
	g.chip_clicked.connect(func(_f: int) -> void: Audio.play_orox_chip(&"click"))
	g.start_clock(OroxChipGesture.KIND_TAKE)
	for i in 7:
		g.step(1.0 / 30.0)
	assert_eq(Audio.orox_chip_plays[&"take"], take0, "take no suena antes de f8")
	g.step(1.0 / 30.0)
	assert_eq(Audio.orox_chip_plays[&"take"], take0 + 1, "take suena en f8")
	g.start_clock(OroxChipGesture.KIND_MOUNT)
	for i in 11:
		g.step(1.0 / 30.0)
	assert_eq(Audio.orox_chip_plays[&"fit"], fit0, "fit no suena antes de f12")
	g.step(1.0 / 30.0)
	assert_eq(Audio.orox_chip_plays[&"fit"], fit0 + 1, "fit suena en f12")
	g.step(1.0 / 30.0)
	assert_eq(Audio.orox_chip_plays[&"click"], click0 + 1, "click disparado en f13 (sin fichero: mudo, sin error)")
	Audio.play_orox_chip(&"desconocido")
	assert_eq(Audio.orox_chip_plays.size(), 6, "evento desconocido ignorado")
