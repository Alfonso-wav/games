@tool
extends McpTestSuite
## T-340 / T-341: pulso del halo de los ojos de Orox (regla de canal B, spec orox_v3_eyes § 3.5 y § 4)
## y ajuste «Pulso de los ojos» (D-034 a): apagado, el brillo queda fijo; la reentrada no deja estado roto.

const DT: float = 1.0 / 60.0
const DATA: String = "res://data/orox/orox_eyes.json"

var _ctl: OroxEyeController


func suite_name() -> String:
	return "orox_eye_pulse"


## T-380: sin autoloads ni scripts no @tool reales (Orox, GameState.orox_active) el editor no puede montar la suite.
func suite_setup(_ctx: Dictionary) -> void:
	if Engine.is_editor_hint():
		skip_suite("Necesita Orox y autoloads reales: se prueba con run_tests_headless.ps1.")


func _make(on: bool = true) -> OroxEyeController:
	if _ctl != null:
		_ctl.free()
	_ctl = OroxEyeController.new()
	_ctl.warn_no_eyes = false  # sin tic a proposito (T-354)
	_ctl.distance_override_m = 2.4
	_ctl.enabled = false
	_ctl.pressure_source = func() -> float: return 0.0
	_ctl.load_data(JsonFile.load_dictionary(DATA, "test_orox_eye_pulse"))
	(Engine.get_main_loop() as SceneTree).root.add_child(_ctl)
	_ctl.set_pulse_enabled(on, true)  # Independiente de lo que traiga GameState.
	return _ctl


func _done() -> void:
	if _ctl != null:
		_ctl.free()
	_ctl = null


func _run(ctl: OroxEyeController, ch: StringName, seconds: float) -> PackedFloat32Array:
	var out := PackedFloat32Array()
	for i: int in int(seconds / DT):
		ctl.step(DT)
		out.append(ctl.channel_mult(ch))
	return out


## Regla B: el halo (iris y light) late en idle, y el valor sube y baja en un ciclo de 4 s (0,25 Hz).
func test_halo_pulses_in_idle_at_quarter_hz() -> void:
	if Engine.is_editor_hint():
		return
	var ctl: OroxEyeController = _make()
	for ch: StringName in [&"iris", &"light"]:
		var v: PackedFloat32Array = _run(ctl, ch, 12.0)
		var lo: float = 10.0
		var hi: float = 0.0
		for x: float in v:
			lo = minf(lo, x)
			hi = maxf(hi, x)
		assert_true(hi - lo > 0.05, "%s late en idle (p-p %.3f)" % [ch, hi - lo])
		var peaks: int = 0
		for i: int in range(1, v.size() - 1):
			if v[i] > v[i - 1] and v[i] >= v[i + 1] and v[i] > (hi + lo) * 0.5:
				peaks += 1
		assert_eq(peaks, 3, "%s: 3 picos en 12 s = 0,25 Hz" % ch)
	_done()


## Regla B: como mucho 3 subidas por segundo en cualquier estado vivo (una subida = tramo creciente que sale de un valle).
func test_at_most_three_rises_per_second() -> void:
	if Engine.is_editor_hint():
		return
	var ctl: OroxEyeController = _make()
	var states: Dictionary = (JsonFile.load_dictionary(DATA, "t") as Dictionary)["states"]
	for s: String in states:
		if s.begins_with("defeat"):
			continue
		ctl.on_board_reset()
		ctl.set_state(StringName(s))
		var v: PackedFloat32Array = _run(ctl, &"iris", 10.0)
		var onsets: Array[int] = []
		for i: int in range(2, v.size()):
			if v[i - 2] > v[i - 1] and v[i - 1] <= v[i]:
				onsets.append(i)
		for a: int in onsets.size():
			var n: int = 0
			for b: int in onsets.size():
				if onsets[b] >= onsets[a] and onsets[b] < onsets[a] + 60:
					n += 1
			assert_true(n <= 3, "%s: %d subidas en 1 s" % [s, n])
	_done()


## breath.applies_to manda: un canal fuera de la lista no late.
func test_breath_applies_to_is_respected() -> void:
	if Engine.is_editor_hint():
		return
	var d: Dictionary = (JsonFile.load_dictionary(DATA, "t") as Dictionary).duplicate(true)
	(d["breath"] as Dictionary)["applies_to"] = ["core"]
	if _ctl != null:
		_ctl.free()
	_ctl = OroxEyeController.new()
	_ctl.warn_no_eyes = false  # sin tic a proposito (T-354)
	_ctl.enabled = false
	_ctl.pressure_source = func() -> float: return 0.0
	_ctl.load_data(d)
	(Engine.get_main_loop() as SceneTree).root.add_child(_ctl)
	_ctl.set_pulse_enabled(true, true)
	for i: int in 120:
		_ctl.step(DT)
		assert_eq(_ctl.breath_factor(&"iris"), 1.0, "iris fuera de applies_to no late")
		assert_eq(_ctl.breath_factor(&"light"), 1.0, "light fuera de applies_to no late")
	var lo: float = 10.0
	var hi: float = 0.0
	for i: int in 300:
		_ctl.step(DT)
		lo = minf(lo, _ctl.breath_factor(&"core"))
		hi = maxf(hi, _ctl.breath_factor(&"core"))
	assert_true(hi - lo > 0.02, "core sigue latiendo")
	_done()


## Datos: el halo late (iris y light en breath.applies_to) y el núcleo conserva su compensación de distancia.
func test_data_halo_pulses_core_keeps_distance_comp() -> void:
	var d: Dictionary = JsonFile.load_dictionary(DATA, "t")
	var br: Array = d["breath"]["applies_to"]
	assert_true(br.has("iris") and br.has("light") and br.has("core"), "breath.applies_to incluye halo y núcleo")
	assert_eq(d["distance_comp"]["applies_to"], ["core"], "distance_comp sigue solo en el núcleo")
	assert_eq(float(d["states"]["idle"]["breath_hz"]), 0.25, "idle a 0,25 Hz")


## Ajuste apagado: respiración y tic valen 1; el brillo queda fijo.
func test_pulse_off_is_flat() -> void:
	if Engine.is_editor_hint():
		return
	var ctl: OroxEyeController = _make(false)
	for ch: StringName in [&"iris", &"light", &"core"]:
		var v: PackedFloat32Array = _run(ctl, ch, 8.0)
		var lo: float = 10.0
		var hi: float = 0.0
		for x: float in v:
			lo = minf(lo, x)
			hi = maxf(hi, x)
		assert_true(hi - lo < 1e-4, "%s fijo con el pulso apagado (p-p %.5f)" % [ch, hi - lo])
	assert_false(ctl.is_pulse_enabled(), "is_pulse_enabled false")
	_done()


## Fundido: al apagar y encender la ganancia pasa por valores intermedios sin saltos.
func test_toggle_fades_without_jump() -> void:
	if Engine.is_editor_hint():
		return
	var ctl: OroxEyeController = _make(true)
	ctl.set_pulse_enabled(false)
	var prev: float = ctl.pulse_gain()
	var max_step: float = 0.0
	for i: int in 60:
		ctl.step(DT)
		max_step = maxf(max_step, absf(ctl.pulse_gain() - prev))
		prev = ctl.pulse_gain()
	assert_eq(ctl.pulse_gain(), 0.0, "termina en 0")
	assert_true(max_step < 0.1, "sin salto brusco (%.3f)" % max_step)
	ctl.set_pulse_enabled(true)
	for i: int in 60:
		ctl.step(DT)
	assert_eq(ctl.pulse_gain(), 1.0, "vuelve a 1")
	_done()


## Reentrada: R (on_board_reset) no cambia el ajuste, y alternar varias veces deja el latido sano.
func test_reentry_reset_and_toggle() -> void:
	if Engine.is_editor_hint():
		return
	var ctl: OroxEyeController = _make(false)
	ctl.on_board_reset()
	assert_false(ctl.is_pulse_enabled(), "R no vuelve a encender el pulso")
	assert_eq(ctl.pulse_gain(), 0.0, "R no toca la ganancia")
	for i: int in 5:
		ctl.set_pulse_enabled(true, true)
		ctl.set_pulse_enabled(false, true)
	ctl.set_pulse_enabled(true, true)
	ctl.on_board_reset()
	var v: PackedFloat32Array = _run(ctl, &"iris", 8.0)
	var lo: float = 10.0
	var hi: float = 0.0
	for x: float in v:
		assert_true(is_finite(x), "valor finito")
		lo = minf(lo, x)
		hi = maxf(hi, x)
	assert_true(hi - lo > 0.05, "tras alternar y R el halo late")
	_done()
