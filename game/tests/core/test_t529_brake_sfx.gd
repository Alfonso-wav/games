@tool
extends McpTestSuite
## T-530 (plan T-529): SFX de frenazo de Tento. Disparo por deceleracion cruda en _step_accel_lean,
## una vez por parada (cooldown), sin sonar en reposo ni tras reset (reentrada).

const MAIN_SCENE: String = "res://scenes/main/main.tscn"
const DT: float = 1.0 / 60.0

var _main: Main
var _mole: Mole
var _base_plays: int = 0


func suite_name() -> String:
	return "t529_brake_sfx"


func suite_setup(_ctx: Dictionary) -> void:
	if Engine.is_editor_hint():
		skip_suite("Necesita autoloads reales (GameState/Audio): se prueba con run_tests_headless.ps1.")


func setup() -> void:
	if Engine.is_editor_hint():
		return
	var packed := load(MAIN_SCENE) as PackedScene
	_main = packed.instantiate() as Main
	(Engine.get_main_loop() as SceneTree).root.add_child(_main)
	_mole = _main.get_node("%Mole") as Mole
	_mole.animator = null
	GameState.new_round(false)
	_mole._reset_accel_lean()
	Audio.tento_brake_plays = 0
	_base_plays = 0


func teardown() -> void:
	if is_instance_valid(_main):
		_main.free()
	GameState.phase = GameState.Phase.READY


func _fwd() -> Vector3:
	var f: Vector3 = -_mole._visual.global_basis.z
	f.y = 0.0
	return f.normalized()


func _plays() -> int:
	return Audio.tento_brake_plays - _base_plays


## Avanza n frames: velocidad hacia delante v0 + step*i (se corta en 0 si es negativa y clamp_zero).
func _run(v0: float, step_per_frame: float, frames: int, clamp_zero: bool = true) -> float:
	var v: float = v0
	for i: int in frames:
		v += step_per_frame
		if clamp_zero and v < 0.0:
			v = 0.0
		_mole.velocity = _fwd() * v
		_mole._step_accel_lean(DT)
	return v


func _cruise(v: float, frames: int = 4) -> void:
	for i: int in frames:
		_mole.velocity = _fwd() * v
		_mole._step_accel_lean(DT)


func test_full_stop_fires_once_with_full_magnitude() -> void:
	if Engine.is_editor_hint():
		return
	_cruise(1.25)
	_run(1.25, -30.0 * DT, 6)
	_run(0.0, 0.0, 10)
	assert_eq(_plays(), 1, "parada desde 1,25: exactamente 1 disparo")
	assert_true(absf(Audio.tento_brake_last_m - minf(1.25 / _mole._max_speed, 1.0)) < 0.01, "m = v_previa / vmax")


func test_slow_stop_does_not_fire() -> void:
	if Engine.is_editor_hint():
		return
	_cruise(0.3)
	_run(0.3, -30.0 * DT, 4)
	_run(0.0, 0.0, 10)
	assert_eq(_plays(), 0, "parada desde 0,3 (< min_speed): 0 disparos")


func test_cooldown_blocks_second_stop_but_not_later_one() -> void:
	if Engine.is_editor_hint():
		return
	_cruise(1.25)
	_run(1.25, -30.0 * DT, 6)
	_run(0.0, 0.0, 6)  # 0,1 s
	_cruise(1.25, 1)
	_run(1.25, -30.0 * DT, 6)
	_run(0.0, 0.0, 10)
	assert_eq(_plays(), 1, "dos paradas < cooldown: 1 disparo")
	_run(0.0, 0.0, 40)  # > 0,35 s
	_cruise(1.25, 3)
	_run(1.25, -30.0 * DT, 6)
	_run(0.0, 0.0, 10)
	assert_eq(_plays(), 2, "tras el cooldown: otro disparo")


func test_brake_resource_is_randomizer_with_variation() -> void:
	if Engine.is_editor_hint():
		return
	var player: AudioStreamPlayer = Audio._tento_brake
	assert_true(player != null, "existe el reproductor TentoBrake")
	if player == null:
		return
	var rnd := player.stream as AudioStreamRandomizer
	assert_true(rnd != null, "stream = AudioStreamRandomizer")
	if rnd == null:
		return
	assert_eq(rnd.playback_mode, AudioStreamRandomizer.PLAYBACK_RANDOM_NO_REPEATS, "sin repetir")
	assert_eq(rnd.streams_count, 3, "3 clips")
	assert_true(absf(rnd.random_pitch - 1.03) < 0.001, "random_pitch 1,03")
	assert_eq(rnd.random_volume_offset_db, 0.0, "sin volumen aleatorio")
	assert_eq(player.max_polyphony, 1, "max_polyphony 1")
	assert_eq(player.bus, Audio.BUS_SFX, "bus SFX")


func test_play_sets_volume_and_pitch_from_magnitude() -> void:
	if Engine.is_editor_hint():
		return
	Audio.play_tento_brake(1.0)
	assert_true(absf(Audio._tento_brake.pitch_scale - 0.92) < 0.001, "m=1 pitch 0,92")
	assert_true(absf(Audio._tento_brake.volume_db + 6.0) < 0.1, "m=1 -6 dB")
	Audio.play_tento_brake(0.0)
	assert_true(absf(Audio._tento_brake.pitch_scale - 1.10) < 0.001, "m=0 pitch 1,10")
	assert_true(absf(Audio._tento_brake.volume_db + 15.0) < 0.1, "m=0 -15 dB")
	Audio._tento_brake.stop()


func test_reset_mid_brake_cancels_sound() -> void:
	if Engine.is_editor_hint():
		return
	_cruise(1.25)
	_run(1.25, -30.0 * DT, 1)  # dispara el pendiente
	_mole._reset_accel_lean()
	assert_eq(_mole._brake_cooldown, 0.0, "reset: cooldown 0")
	_run(0.0, 0.0, 3)
	assert_eq(_plays(), 0, "reset en pleno frenazo: 0 disparos en los 3 frames siguientes")


func test_accelerating_and_soft_decel_are_silent() -> void:
	if Engine.is_editor_hint():
		return
	_run(0.0, 20.0 * DT, 120, false)
	assert_eq(_plays(), 0, "acelerar 2 s: 0 disparos")
	_mole._reset_accel_lean()
	_cruise(1.25)
	_run(1.25, -12.0 * DT, 8)
	_run(0.0, 0.0, 10)
	assert_eq(_plays(), 0, "decel 12 m/s2 (bajo umbral): 0 disparos")


func test_reverse_braking_is_silent() -> void:
	if Engine.is_editor_hint():
		return
	_cruise(-1.25)
	_run(-1.25, 30.0 * DT, 2, false)
	_run(0.0, 0.0, 10)
	assert_eq(_plays(), 0, "frenar en marcha atras: 0 disparos")


## T-584: soltar el cine (y tomarlo, y cine_pose) deja la capa a cero: sin falsa decel ni SFX espurio.
func test_cine_release_resets_accel_lean_and_secondary() -> void:
	if Engine.is_editor_hint():
		return
	_cruise(1.25)
	_run(1.25, -30.0 * DT, 3)  # frenazo en curso: lean y velocidad previa sucios
	_mole.set_cine_control(true)
	_mole.set_cine_control(false)
	assert_eq(_mole.accel_lean_deg, 0.0, "accel lean a 0 al soltar el cine")
	assert_eq(_mole._accel_prev_fwd_mps, 0.0, "velocidad previa a 0")
	assert_true(not _mole._accel_primed, "primer frame solo muestrea")
	var before: int = _plays()
	_cruise(1.25, 1)  # arrancar a 1,25 tras el cine: no es una deceleracion
	assert_eq(_mole.accel_lean_deg, 0.0, "sin salto de inclinacion en el primer frame")
	assert_eq(_plays(), before, "sin SFX de frenazo espurio")


func test_cine_pose_teleport_resets_accel_lean() -> void:
	if Engine.is_editor_hint():
		return
	_cruise(1.25)
	_run(1.25, -30.0 * DT, 3)
	var at := Node3D.new()
	_main.add_child(at)
	_mole.cine_pose(&"idle", at)
	assert_eq(_mole.accel_lean_deg, 0.0, "cine_pose resetea el lean")
	assert_true(not _mole._accel_primed, "cine_pose desprima la capa")
	at.free()
