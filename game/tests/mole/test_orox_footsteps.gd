@tool
extends McpTestSuite
## T-173: pasos de Orox. OroxPoser.footstep(foot, gait) -> Mole._on_orox_footstep -> Audio.play_orox_step(gait).
## Un sonido por evento y el grupo correcto (walk/run), sin pasos en idle, sin respaldo por distancia en Orox
## y Tento con su comportamiento previo. Niveles de T-176b: walk +1,2 dB, run -1,3 dB.

const MODEL_PATH: String = "res://assets/models/characters/orox_block_rig.glb"
const AudioScript: GDScript = preload("res://scripts/autoload/audio.gd")
const DT: float = 1.0 / 60.0

var _holder: Node3D
var _poser: OroxPoser
var _audio: Node
var _mole: Mole


func suite_name() -> String:
	return "orox_footsteps"


## T-380: sin autoloads ni scripts no @tool reales (Orox, GameState.orox_active) el editor no puede montar la suite.
func suite_setup(_ctx: Dictionary) -> void:
	if Engine.is_editor_hint():
		skip_suite("Necesita Orox y autoloads reales: se prueba con run_tests_headless.ps1.")


func _build() -> bool:
	if Engine.is_editor_hint():
		return false
	var scene: PackedScene = load(MODEL_PATH)
	_holder = Node3D.new()
	var pivot: Node3D = Node3D.new()
	pivot.add_child(scene.instantiate())
	_poser = OroxPoser.new()
	_poser.target = pivot
	_holder.add_child(pivot)
	_holder.add_child(_poser)
	(Engine.get_main_loop() as SceneTree).root.add_child(_holder)
	_audio = AudioScript.new() as Node
	_holder.add_child(_audio)
	_audio.call("_build_orox_steps", GameConfig.load_from_file(GameConfig.DEFAULT_PATH))
	_poser.footstep.connect(func(_foot: StringName, gait: StringName) -> void: _audio.call("play_orox_step", gait))
	return true


func _free() -> void:
	if _holder != null:
		_holder.queue_free()
	_holder = null
	_mole = null


func _drive(speed: float, frames: int) -> void:
	for i: int in frames:
		_poser.set_locomotion_speed(speed)
		_poser.advance(DT)


func _plays() -> Dictionary:
	return (_audio.get("orox_step_plays") as Dictionary).duplicate()


func test_levels_and_groups_from_one_place() -> void:
	if not _build():
		return
	var players: Dictionary = _audio.get("_orox_step_players")
	assert_true(players.has(&"walk") and players.has(&"run"), "dos grupos, walk y run")
	assert_true(absf((players[&"walk"] as AudioStreamPlayer).volume_db - 1.2) < 0.001, "walk +1,2 dB")
	assert_true(absf((players[&"run"] as AudioStreamPlayer).volume_db + 1.3) < 0.001, "run -1,3 dB")
	for gait: StringName in [&"walk", &"run"]:
		var p: AudioStreamPlayer = players[gait]
		assert_eq(p.bus, &"SFX", "%s en el bus SFX" % gait)
		var r: AudioStreamRandomizer = p.stream as AudioStreamRandomizer
		assert_eq(r.streams_count, 4, "%s: 4 clips" % gait)
		assert_eq(r.playback_mode, AudioStreamRandomizer.PLAYBACK_RANDOM_NO_REPEATS, "%s: sin repetir el anterior" % gait)
		assert_true(absf(r.random_pitch - 1.04) < 0.001, "%s: tono +-4 %%" % gait)
	_free()


func test_one_sound_per_event_right_group() -> void:
	if not _build():
		return
	for case: Array in [[0.97, &"walk", 0.5333333], [2.25, &"run", 0.4]]:
		_poser.snap_to_rest()
		_drive(case[0], 40)
		var before: Dictionary = _plays()
		var events: Array = []
		var conn: Callable = func(_f: StringName, g: StringName) -> void: events.append(g)
		_poser.footstep.connect(conn)
		_drive(case[0], roundi(4 * float(case[2]) / DT))
		_poser.footstep.disconnect(conn)
		var after: Dictionary = _plays()
		assert_eq(events.size(), 8, "v=%.2f: 8 eventos en 4 ciclos" % case[0])
		var gait: StringName = case[1]
		var other: StringName = &"run" if gait == &"walk" else &"walk"
		assert_eq(int(after[gait]) - int(before[gait]), events.size(), "v=%.2f: un sonido por evento (%s)" % [case[0], gait])
		assert_eq(int(after[other]) - int(before[other]), 0, "v=%.2f: nada del otro grupo" % case[0])
	_free()


func test_no_steps_in_idle() -> void:
	if not _build():
		return
	_poser.snap_to_rest()
	var before: Dictionary = _plays()
	_drive(0.0, 180)
	assert_eq(_plays(), before, "idle: sin pasos")
	_free()


func test_orox_has_no_distance_fallback_tento_keeps_it() -> void:
	var config: GameConfig = GameConfig.load_from_file(GameConfig.DEFAULT_PATH)
	var mole: Mole = track(Mole.new()) as Mole
	mole._footstep_distance_m = config.footstep_fallback_distance_m
	mole.animator = OroxPoser.new()
	track(mole.animator)
	assert_false(mole.uses_distance_footsteps(), "Orox: sin respaldo por distancia")
	var steps: int = 0
	for i: int in 100:
		if mole._tick_footsteps(0.1):
			steps += 1
	assert_eq(steps, 0, "Orox: 10 m andados, 0 pasos por distancia (no hay pasos dobles)")
	var tento: Mole = track(Mole.new()) as Mole
	tento._footstep_distance_m = config.footstep_fallback_distance_m
	tento.animator = MolePlaceholderPoser.new()
	track(tento.animator)
	assert_true(tento.uses_distance_footsteps(), "Tento/placeholder: respaldo intacto")
	steps = 0
	for i: int in 100:
		if tento._tick_footsteps(0.1):
			steps += 1
	assert_true(absf(steps - 10.0 / config.footstep_fallback_distance_m) <= 1.0, "Tento: un paso cada %.2f m" % config.footstep_fallback_distance_m)
