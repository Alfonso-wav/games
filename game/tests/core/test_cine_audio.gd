@tool
extends McpTestSuite
## T-049i.5: sonido y pose de la apertura leídos de cine_shots.json (sfx_at_s, loop, audio_t056c,
## mole) y el rótulo de CAM 2. Las cifras salen del JSON, no de la spec (lección T-037.9).

const SFX_DIR: String = "res://assets/audio/sfx/"


func suite_name() -> String:
	return "cine_audio"


func test_sfx_at_s_inside_shot() -> void:
	var tl: CineTimeline = CineTimeline.load_from_file()
	assert_true(tl != null, "cine_shots.json carga")
	if tl == null:
		return
	for shot: Dictionary in tl.shots:
		for item: Array in CineTimeline.sfx_schedule(shot):
			var t: float = item[0]
			assert_true(t >= 0.0 and t <= float(shot["dur_s"]), "%s: %s en %.2f s dentro del plano" % [shot["id"], item[1], t])
			assert_true(ResourceLoader.exists(SFX_DIR + String(item[1]) + ".ogg"), "%s: existe %s.ogg" % [shot["id"], item[1]])


func test_sfx_schedule_expands_lists_in_order() -> void:
	var sched: Array = CineTimeline.sfx_schedule({"sfx": ["b", "a"], "sfx_at_s": {"a": [0.0, 2.0], "b": 1.0}})
	assert_eq(sched.size(), 3, "una entrada por disparo")
	assert_eq(sched[0][1], "a")
	assert_eq(sched[1][1], "b")
	assert_eq(float(sched[2][0]), 2.0)


func test_loops_follow_audio_block() -> void:
	var tl: CineTimeline = CineTimeline.load_from_file()
	if tl == null:
		return
	for loop_name: String in tl.audio:
		var cfg: Variant = tl.audio[loop_name]
		if not cfg is Dictionary or not (cfg as Dictionary).has("shots"):
			continue
		assert_true(ResourceLoader.exists(SFX_DIR + loop_name + ".ogg"), "existe el bucle %s" % loop_name)
		for i in tl.shots.size():
			var n: int = int(tl.shots[i]["n"])
			var on: bool = tl.loops_at(i).has(loop_name)
			assert_eq(on, n in (cfg["shots"] as Array).map(func(x: Variant) -> int: return int(x)), "%s en plano %d" % [loop_name, n])
			if n in (cfg.get("silent_shots", []) as Array).map(func(x: Variant) -> int: return int(x)):
				assert_false(on, "%s mudo en plano %d" % [loop_name, n])


func test_loop_imports_are_looped() -> void:
	for f: String in ["crowd_murmur_loop", "amb_pressure_l0_room", "amb_pressure_l1_drone", "amb_pressure_l2_pulse", "amb_pressure_l3_strain"]:
		var cfg := ConfigFile.new()
		assert_eq(cfg.load(SFX_DIR + f + ".ogg.import"), OK, "%s tiene .import" % f)
		assert_true(bool(cfg.get_value("params", "loop", false)), "%s importado con loop=true" % f)


func test_mole_clips_exist() -> void:
	var tl: CineTimeline = CineTimeline.load_from_file()
	if tl == null:
		return
	for shot: Dictionary in tl.shots:
		var spec: Variant = shot.get("mole")
		if spec is Dictionary:
			var known: bool = StringName(String(spec.get("clip", ""))) in MoleAnimator.REQUIRED_CLIPS or StringName(String(spec.get("clip_fallback", ""))) in MoleAnimator.REQUIRED_CLIPS
			assert_true(known, "%s: clip de Tento (o su clip_fallback, T-049v) conocido" % shot["id"])


func test_cam_timecode() -> void:
	assert_eq(CineCamOverlay.timecode(72003.0), "20:00:03")
	assert_eq(CineCamOverlay.timecode(72003.0 + 61.5), "20:01:04")
