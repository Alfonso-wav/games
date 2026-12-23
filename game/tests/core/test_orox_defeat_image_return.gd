@tool
extends McpTestSuite
## T-343 (D-036 a, spec T-003 O.4.2): tras el negro de la derrota vuelve la imagen con fundido,
## el mensaje entra a 1,35 s, los ojos y su zumbido siguen apagados y R reinicia en cualquier momento.

const DT: float = 1.0 / 60.0


func suite_name() -> String:
	return "orox_defeat_image_return"


## T-380: sin autoloads ni scripts no @tool reales (Orox, GameState.orox_active) el editor no puede montar la suite.
func suite_setup(_ctx: Dictionary) -> void:
	if Engine.is_editor_hint():
		skip_suite("Necesita Orox y autoloads reales: se prueba con run_tests_headless.ps1.")


func _cfg() -> Dictionary:
	return OroxDefeatSequence.load_config()


func _skip_in_editor() -> bool:
	if Engine.is_editor_hint():
		skip("Necesita GameState/Events/Audio reales: se prueba con run_tests_headless.ps1.")
		return true
	return false


func _make_hud() -> Hud:
	GameState.orox_active = true  # T-375: estos tests son de la derrota de Orox; Tento usa el reloj de antes.
	var root: Window = (Engine.get_main_loop() as SceneTree).root
	var hud := (load("res://scenes/ui/hud.tscn") as PackedScene).instantiate() as Hud
	root.add_child(hud)
	return hud


func _blackout_rect(hud: Hud) -> ColorRect:
	return hud.find_child("DefeatBlackout", true, false) as ColorRect


# --- Tiempos ---------------------------------------------------------------------------

func test_timing_data_matches_spec() -> void:
	var cfg: Dictionary = _cfg()
	assert_eq(float(cfg.get("black_at_s", -1.0)), 0.45, "negro a 0,45")
	assert_eq(float(cfg.get("black_fade_in_s", -1.0)), 0.0, "negro seco")
	assert_eq(float(cfg.get("mines_reveal_at_s", -1.0)), 0.65, "minas dentro del negro")
	assert_eq(float(cfg.get("image_return_s", -1.0)), 0.85, "imagen a 0,85")
	assert_eq(float(cfg.get("message_at_s", -1.0)), 1.35, "mensaje a 1,35")
	assert_eq(float(cfg.get("message_fade_in_s", -1.0)), 0.0, "mensaje de golpe")
	assert_true(float(cfg["image_return_s"]) + float(cfg["image_fade_in_s"]) <= float(cfg["message_at_s"]), "imagen plena antes del mensaje")
	assert_true(float(cfg["mines_reveal_at_s"]) > float(cfg["black_at_s"]) and float(cfg["mines_reveal_at_s"]) < float(cfg["image_return_s"]), "minas dentro del negro")


func test_curve_opacity_half_is_quarter() -> void:
	var f := DefeatBlackoutFade.from_config(_cfg())
	f.start_black()
	assert_eq(f.alpha(), 1.0, "negro seco: opacidad 1 en el mismo frame")
	f.start_image()
	f.step(f.out_s * 0.5)
	assert_true(absf(f.alpha() - 0.25) < 1e-5, "x = 0,5: opacidad 0,25 (%f)" % f.alpha())
	f.step(f.out_s)
	assert_eq(f.alpha(), 0.0, "fin del fundido: imagen plena")
	assert_false(f.is_visible(), "el negro se oculta")


func test_unknown_curve_is_linear_and_missing_keys_are_hard_cuts() -> void:
	var f := DefeatBlackoutFade.from_config({"image_fade_in_s": 0.25, "image_fade_curve": "banana"})
	f.start_black()
	f.start_image()
	f.step(0.125)
	assert_true(absf(f.alpha() - 0.5) < 1e-5, "curva desconocida = lineal")
	var hard := DefeatBlackoutFade.from_config({})
	hard.start_black()
	assert_eq(hard.alpha(), 1.0, "sin claves: negro seco")
	hard.start_image()
	assert_eq(hard.alpha(), 0.0, "sin claves: vuelta seca, como hoy")
	assert_false(hard.is_fading(), "sin fundido")


func test_message_delay_within_one_frame() -> void:
	if _skip_in_editor():
		return
	var hud := _make_hud()
	assert_true(absf(hud._loss_panel_delay_s - 1.35) <= DT, "mensaje a 1,35 s (%f)" % hud._loss_panel_delay_s)
	assert_eq(hud._loss_panel_fade_s, 0.0, "el mensaje entra de golpe")
	hud._show_result_panel(false, 0.0)
	assert_eq(hud._result_panel.modulate.a, 1.0, "panel a opacidad plena en el mismo frame")
	hud.free()


func test_hud_fade_follows_curve_and_ends() -> void:
	if _skip_in_editor():
		return
	GameState.set_blackout(false)
	var hud := _make_hud()
	var rect: ColorRect = _blackout_rect(hud)
	hud._on_defeat_blackout_changed(true)
	assert_true(rect.visible and rect.color.a == 1.0, "negro seco")
	hud._on_defeat_blackout_changed(false)
	hud._step_blackout(0.125)
	assert_true(rect.visible and absf(rect.color.a - 0.25) < 1e-4, "x = 0,5: 0,25 (%f)" % rect.color.a)
	hud._step_blackout(0.2)
	assert_false(rect.visible, "tras el fundido el negro se quita")
	hud.free()


# --- Reentrada ------------------------------------------------------------------------

func test_reset_mid_fade_and_mid_black() -> void:
	if _skip_in_editor():
		return
	GameState.set_blackout(false)
	var hud := _make_hud()
	var rect: ColorRect = _blackout_rect(hud)
	# R a mitad de negro (main quita el negro después del Hud en el mismo frame).
	GameState.set_blackout(true)
	assert_true(rect.visible, "negro puesto")
	hud._on_board_reset()
	GameState.set_blackout(false)
	assert_false(rect.visible, "R a mitad de negro: negro a 0 en ese frame")
	assert_false(hud._result_panel.visible, "panel quitado")
	assert_false(hud._blackout_fade.is_fading(), "sin fundido colgando")
	# R a mitad de fundido (main antes que el Hud). El test corre en un solo frame: soltamos la guarda.
	hud._reset_frame = -1
	GameState.set_blackout(true)
	GameState.set_blackout(false)
	hud._step_blackout(0.1)
	assert_true(rect.visible, "fundiendo")
	hud._show_result_panel(false, 0.0)
	hud._on_board_reset()
	assert_false(rect.visible, "R a mitad de fundido: negro a 0 en ese frame")
	assert_false(hud._result_panel.visible, "panel quitado")
	hud._step_blackout(0.5)
	assert_false(rect.visible, "no rebrota")
	hud.free()


func test_two_defeats_in_a_row_same_sequence() -> void:
	if _skip_in_editor():
		return
	GameState.set_blackout(false)
	var hud := _make_hud()
	var rect: ColorRect = _blackout_rect(hud)
	var seq := OroxDefeatSequence.new()
	seq.configure(_cfg(), 0.1, 0.4)
	var runs: Array = []
	for n: int in 2:
		var black_on: int = -1
		var max_alpha_after: float = 0.0
		seq.begin()
		for i: int in 120:
			seq.step(DT)
			hud._step_blackout(DT)
			if GameState.is_blackout and black_on < 0:
				black_on = i
			if black_on >= 0 and i == black_on:
				assert_eq(rect.color.a, 1.0, "derrota %d: negro seco al entrar" % n)
		runs.append([black_on, GameState.is_blackout, rect.visible])
		seq.cancel()
		hud._on_board_reset()
		GameState.set_blackout(false)
		assert_false(rect.visible, "derrota %d: R deja el negro a 0" % n)
	assert_eq(runs[0], runs[1], "dos derrotas dan lo mismo")
	assert_eq(runs[0][1], false, "al final vuelve la imagen")
	assert_eq(runs[0][2], false, "negro oculto al final")
	seq.free()
	hud.free()


# --- Zumbido --------------------------------------------------------------------------

func test_hum_stays_muted_after_image_returns() -> void:
	if _skip_in_editor():
		return
	var ctrl := OroxEyeController.new()
	ctrl.warn_no_eyes = false  # sin tic a proposito (T-354)
	ctrl.enabled = false
	(Engine.get_main_loop() as SceneTree).root.add_child(ctrl)
	var seq := OroxDefeatSequence.new()
	seq.configure(_cfg(), 0.1, 0.4)
	seq.eyes = ctrl
	GameState.set_blackout(false)
	seq.begin()
	for i: int in 120:
		seq.step(DT)
		ctrl.step(DT)
	assert_false(GameState.is_blackout, "ya volvió la imagen")
	ctrl.on_blackout_changed(false)  # el controlador también cuelga de Events; reforzamos sin depender de la conexión
	for i: int in 180:
		ctrl.step(DT)
	assert_true(ctrl.hum_volume_db() <= -79.0, "zumbido apagado tras volver la imagen (%f dB)" % ctrl.hum_volume_db())
	assert_eq(ctrl.defeat_power(), 0.0, "ojos apagados")
	seq.cancel()
	ctrl.on_board_reset()
	for i: int in 60:
		ctrl.step(DT)
	assert_true(ctrl.hum_volume_db() > -79.0, "R devuelve el zumbido")
	seq.free()
	ctrl.free()


func test_hum_returns_as_before_without_key() -> void:
	if _skip_in_editor():
		return
	var ctrl := OroxEyeController.new()
	ctrl.warn_no_eyes = false  # sin tic a proposito (T-354)
	ctrl.enabled = false
	(Engine.get_main_loop() as SceneTree).root.add_child(ctrl)
	ctrl.begin_defeat_override(0.0)
	ctrl.set_defeat_hum_after_db(0.0)  # clave ausente = como hoy
	ctrl.on_blackout_changed(true)
	for i: int in 10:
		ctrl.step(DT)
	ctrl.on_blackout_changed(false)
	for i: int in 180:
		ctrl.step(DT)
	assert_true(ctrl.hum_volume_db() > -79.0, "sin clave el zumbido vuelve")
	ctrl.free()


func teardown() -> void:
	GameState.orox_active = false  # T-375: no dejar el espejo de Orox puesto para otras suites.
