@tool
extends McpTestSuite
## T-274 (spec T-003 §O.4): derrota de Orox de pie. O-2 (cadera quieta, fogonazo y negro a tiempo),
## O-3 (10 derrotas seguidas dan la misma secuencia) y un solo crepitar por derrota.

const DT: float = 1.0 / 60.0
const FRAME_TOL: float = DT + 1e-4


func suite_name() -> String:
	return "orox_defeat"


func _cfg() -> Dictionary:
	return OroxDefeatSequence.load_config()


func _skip_in_editor() -> bool:
	# En el editor los autoloads sin @tool son marcadores: solo headless.
	if Engine.is_editor_hint():
		skip("Necesita GameState/Events/Audio reales: se prueba con run_tests_headless.ps1.")
		return true
	return false


func _fresh_sequence() -> OroxDefeatSequence:
	var seq := OroxDefeatSequence.new()
	seq.configure(_cfg(), 0.1, 0.4)
	return seq


## Corre una derrota a pasos de DT y devuelve los instantes en que cambian fogonazo, negro y potencia.
func _run_defeat(seq: OroxDefeatSequence, seconds: float) -> Array:
	var log_: Array = []
	var flash_prev: bool = false
	var black_prev: bool = GameState.is_blackout
	var power_prev: float = seq.current_power()
	seq.begin()
	var t: float = 0.0
	var n: int = int(ceil(seconds / DT))
	for i: int in n:
		seq.step(DT)
		t += DT
		if seq.is_flash_active() != flash_prev:
			flash_prev = seq.is_flash_active()
			log_.append(["flash", flash_prev, i])
		if GameState.is_blackout != black_prev:
			black_prev = GameState.is_blackout
			log_.append(["black", black_prev, i])
		if not is_equal_approx(seq.current_power(), power_prev):
			power_prev = seq.current_power()
			log_.append(["power", snappedf(power_prev, 0.01), i])
	return log_


func test_data_is_active_and_after_black_defaults_to_image() -> void:
	var cfg: Dictionary = _cfg()
	assert_true(OroxDefeatSequence.is_active_config(cfg), "orox.json: Orox no cae")
	assert_eq(OroxDefeatSequence.after_black_of(cfg), "image", "after_black por defecto = image (D-036 a)")
	assert_eq(OroxDefeatSequence.after_black_of({"after_black": "black_until_r"}), "black_until_r", "interruptor black_until_r")
	assert_false(OroxDefeatSequence.is_active_config({"falls": true}), "falls = true: ruta antigua")
	assert_false(OroxDefeatSequence.is_active_config({}), "sin datos: ruta antigua")


func test_power_follows_crackle_windows() -> void:
	var cfg: Dictionary = _cfg()
	assert_eq(OroxDefeatSequence.power_at(cfg, 0.0), 2.0, "t = 0: pico 2.0")
	assert_eq(OroxDefeatSequence.power_at(cfg, 0.35 * 0.2), 0.0, "u = 0.2: apagón 1")
	assert_eq(OroxDefeatSequence.power_at(cfg, 0.35 * 0.5), 0.0, "u = 0.5: apagón 2")
	assert_eq(OroxDefeatSequence.power_at(cfg, 0.35 * 0.74), 0.0, "u = 0.74: apagón 3")
	assert_eq(OroxDefeatSequence.power_at(cfg, 0.35 * 0.4), 2.0, "u = 0.4: entre apagones, pico")
	assert_eq(OroxDefeatSequence.power_at(cfg, 0.36), 0.0, "tras el fogonazo: ojos apagados")


## O-2: fogonazo en 0.35 s y negro en 0.45 s, con +-1 frame.
func test_o2_flash_and_black_on_time() -> void:
	if _skip_in_editor():
		return
	GameState.set_blackout(false)
	var seq := _fresh_sequence()
	var log_: Array = _run_defeat(seq, 1.0)
	var flash_on: float = -1.0
	var flash_off: float = -1.0
	var black_on: float = -1.0
	var black_off: float = -1.0
	for e: Array in log_:
		var at: float = float(int(e[2]) + 1) * DT
		if e[0] == "flash":
			if e[1]:
				flash_on = at
			else:
				flash_off = at
		elif e[0] == "black":
			if e[1]:
				black_on = at
			else:
				black_off = at
	assert_true(absf(flash_on - 0.35) <= FRAME_TOL, "fogonazo entra en 0.35 s (%.3f)" % flash_on)
	assert_true(absf(flash_off - 0.45) <= FRAME_TOL, "fogonazo dura 0.1 s (%.3f)" % flash_off)
	assert_true(absf(black_on - 0.45) <= FRAME_TOL, "negro entra en 0.45 s (%.3f)" % black_on)
	assert_true(absf(black_off - 0.85) <= FRAME_TOL, "vuelve la imagen en 0.85 s (%.3f)" % black_off)
	assert_eq(seq.current_power(), 0.0, "ojos apagados al volver la imagen")
	seq.free()
	GameState.set_blackout(false)


func test_black_until_r_keeps_black() -> void:
	if _skip_in_editor():
		return
	GameState.set_blackout(false)
	var cfg: Dictionary = _cfg().duplicate()
	cfg["after_black"] = "black_until_r"
	var seq := OroxDefeatSequence.new()
	seq.configure(cfg, 0.1, 0.4)
	seq.begin()
	for i: int in 120:
		seq.step(DT)
	assert_true(GameState.is_blackout, "black_until_r: el negro sigue hasta R")
	seq.cancel()
	GameState.set_blackout(false)
	seq.free()


func test_cancel_in_any_phase_clears_flash() -> void:
	if _skip_in_editor():
		return
	var seq := _fresh_sequence()
	seq.begin()
	for i: int in 22:  # ~0.37 s: en pleno fogonazo
		seq.step(DT)
	assert_true(seq.is_flash_active(), "fogonazo activo a 0.37 s")
	seq.cancel()
	assert_false(seq.is_flash_active(), "R corta el fogonazo")
	assert_false(GameState.is_defeat_flash, "GameState.is_defeat_flash limpio")
	assert_false(seq.is_running(), "R para la secuencia")
	seq.free()


## O-3: 10 derrotas seguidas dan la misma secuencia.
func test_o3_ten_defeats_identical() -> void:
	if _skip_in_editor():
		return
	var first: Array = []
	for n: int in 10:
		GameState.set_blackout(false)
		var seq := _fresh_sequence()
		var log_: Array = _run_defeat(seq, 1.0)
		if n == 0:
			first = log_
		else:
			assert_eq(log_, first, "derrota %d igual que la primera" % n)
		seq.cancel()
		seq.free()
	assert_true(first.size() >= 8, "la secuencia registra potencia, fogonazo y negro")
	GameState.set_blackout(false)


## El audio de crepitar suena una sola vez por derrota, con el controlador real.
func test_crackle_plays_once_per_defeat() -> void:
	if _skip_in_editor():
		return
	var ctrl := OroxEyeController.new()
	ctrl.warn_no_eyes = false  # sin tic a proposito (T-354)
	ctrl.enabled = false
	(Engine.get_main_loop() as SceneTree).root.add_child(ctrl)  # get_node("/root/Audio") necesita el árbol
	var seq := _fresh_sequence()
	seq.eyes = ctrl
	for n: int in 3:
		var before: int = Audio.orox_eye_crackle_plays
		seq.begin()
		for i: int in 80:
			seq.step(DT)
		assert_eq(Audio.orox_eye_crackle_plays - before, 1, "derrota %d: un solo crepitar" % n)
		seq.cancel()
		GameState.set_blackout(false)
	seq.free()
	ctrl.free()


## O-2 (cadera): la cadera de Orox no se mueve más de 0.02 m en toda la derrota (sin caída ni tumbado).
func test_o2_hips_stay_put() -> void:
	if _skip_in_editor():
		return
	var mole := (load("res://scenes/mole/mole.tscn") as PackedScene).instantiate() as Mole
	mole.use_orox = true  # T-383: con Tento la cadera cae a proposito; la congelacion es de Orox
	((mole.get_node_or_null("OroxEyeController")) as OroxEyeController).warn_no_eyes = false  # v2 real en mole.tscn (T-354)
	var root: Window = (Engine.get_main_loop() as SceneTree).root
	root.add_child(mole)
	var skel: Skeleton3D = null
	for s: Node in mole.find_children("*", "Skeleton3D", true, false):
		skel = s as Skeleton3D
		break
	if skel == null or mole.animator == null:
		mole.free()
		skip("Sin esqueleto/animador en mole.tscn.")
		return
	var hip: int = -1
	for b: int in skel.get_bone_count():
		var bn: String = skel.get_bone_name(b).to_lower()
		if bn.contains("hip") or bn.contains("pelvis"):
			hip = b
			break
	if hip < 0:
		hip = 0
	var start: Vector3 = skel.global_transform * skel.get_bone_global_pose(hip).origin
	Events.mine_exploded.emit(Vector2i(0, 0))
	for i: int in 90:
		mole.animator.advance(DT)
	var end_pos: Vector3 = skel.global_transform * skel.get_bone_global_pose(hip).origin
	assert_true(start.distance_to(end_pos) <= 0.02, "cadera se mueve %.4f m (<= 0.02)" % start.distance_to(end_pos))
	Events.board_reset.emit()
	mole.free()


## T-294 (D-039): el crepitar suena en t = 0, antes de que el fogonazo se encienda (flash_at_s).
func test_crackle_sounds_before_flash() -> void:
	if _skip_in_editor():
		return
	var ctrl := OroxEyeController.new()
	ctrl.warn_no_eyes = false  # sin tic a proposito (T-354)
	ctrl.enabled = false
	(Engine.get_main_loop() as SceneTree).root.add_child(ctrl)
	var seq := _fresh_sequence()
	seq.eyes = ctrl
	var before: int = Audio.orox_eye_crackle_plays
	var at_flash: int = -1
	seq.begin()
	assert_eq(Audio.orox_eye_crackle_plays - before, 1, "suena al empezar, sin avanzar el reloj")
	for i: int in 80:
		seq.step(DT)
		if seq.is_flash_active() and at_flash < 0:
			at_flash = Audio.orox_eye_crackle_plays - before
	assert_eq(at_flash, 1, "cuando se enciende el fogonazo el crepitar ya sono (una vez)")
	seq.cancel()
	seq.free()
	ctrl.free()
	GameState.set_blackout(false)


## T-294: el director del cine de derrota dispara el crepitar al entrar el plano del fogonazo, una vez por derrota.
func test_end_director_crackle_on_flash_shot() -> void:
	if _skip_in_editor():
		return
	var root: Window = (Engine.get_main_loop() as SceneTree).root
	var d := CineEndDirector.new()
	d.keep_defeat_block = true
	root.add_child(d)
	for n: int in 2:
		var before: int = Audio.orox_eye_crackle_plays
		d.play(false)
		assert_eq(Audio.orox_eye_crackle_plays - before, 1, "derrota %d: un crepitar al entrar el plano D1" % n)
		assert_true(d._flash_at_s > 0.0, "derrota %d: el fogonazo va retrasado, tras el crepitar" % n)
		d.abort()
	d.play(true)
	var before_win: int = Audio.orox_eye_crackle_plays
	d.abort()
	assert_eq(Audio.orox_eye_crackle_plays, before_win, "la victoria no crepita")
	d.free()
	GameState.set_cine(false)


## T-546.4 (T-611): R en cada fase (cine, negro, fogonazo, pausa) deja el estado limpio y se puede repetir (reentrada).
func test_restart_clears_every_phase_flag_and_is_repeatable() -> void:
	if _skip_in_editor():  # T-616: GameState es un placeholder en el editor (L-377).
		return
	for n: int in 2:
		GameState.set_cine(true)
		GameState.set_blackout(true)
		GameState.set_defeat_flash(true)
		GameState.set_paused(true)
		GameState.new_round()
		assert_false(GameState.is_cine, "vuelta %d: sin cine" % n)
		assert_false(GameState.is_blackout, "vuelta %d: sin negro" % n)
		assert_false(GameState.is_defeat_flash, "vuelta %d: sin fogonazo" % n)
		assert_false(GameState.is_paused, "vuelta %d: sin pausa" % n)
