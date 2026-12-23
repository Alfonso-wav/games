@tool
extends McpTestSuite
## T-281: halo (iris y light) con techo 1,29, aliento por canal y compensación de distancia solo en el núcleo.
## Criterios 1-5 de design/specs/T-270-orox-eyes-halo.md § 5.

const DT: float = 1.0 / 60.0
const CEILING: float = 1.29

var _ctl: OroxEyeController


func suite_name() -> String:
	return "orox_eye_halo"


## T-380: sin autoloads ni scripts no @tool reales (Orox, GameState.orox_active) el editor no puede montar la suite.
func suite_setup(_ctx: Dictionary) -> void:
	if Engine.is_editor_hint():
		skip_suite("Necesita Orox y autoloads reales: se prueba con run_tests_headless.ps1.")


func _make(d: Dictionary = {}) -> OroxEyeController:
	if _ctl != null:
		_ctl.free()
	_ctl = OroxEyeController.new()
	_ctl.warn_no_eyes = false  # sin tic a proposito (T-354)
	_ctl.distance_override_m = 2.4
	_ctl.enabled = false
	_ctl.pressure_source = func() -> float: return 0.0
	if d.is_empty():
		d = JsonFile.load_dictionary("res://data/orox/orox_eyes.json", "test_orox_eye_halo")
	_ctl.load_data(d)
	(Engine.get_main_loop() as SceneTree).root.add_child(_ctl)
	return _ctl


func _done() -> void:
	if _ctl != null:
		_ctl.free()
	_ctl = null


## Criterio 1: el halo nunca pasa de 1,29 en ningun estado, distancia ni pico.
func test_halo_never_above_ceiling() -> void:
	if Engine.is_editor_hint():
		return
	var ctl: OroxEyeController = _make()
	var states: Dictionary = (JsonFile.load_dictionary("res://data/orox/orox_eyes.json", "t") as Dictionary)["states"]
	var spikes: Array = ["probe_impact", "flag_plant", "mine_surge", ""]
	for s: String in states:
		for dist: float in [2.4, 4.5]:
			for sp: String in spikes:
				ctl.distance_override_m = dist
				ctl.on_board_reset()
				ctl.set_state(StringName(s))
				if sp != "":
					ctl.start_spike(sp)
				for i: int in 240:
					ctl.step(DT)
					assert_true(ctl.channel_mult(&"iris") <= CEILING + 1e-5, "iris %s %s %.1f" % [s, sp, dist])
					assert_true(ctl.channel_mult(&"light") <= CEILING + 1e-5, "light %s %s %.1f" % [s, sp, dist])
	_done()


## Criterio 2: en los estados vivos el valle del iris es >= 0,77.
func test_live_valley_at_least_077() -> void:
	if Engine.is_editor_hint():
		return
	var ctl: OroxEyeController = _make()
	var states: Dictionary = (JsonFile.load_dictionary("res://data/orox/orox_eyes.json", "t") as Dictionary)["states"]
	for s: String in states:
		if s.begins_with("defeat"):
			continue
		ctl.on_board_reset()
		ctl.set_state(StringName(s))
		var lo: float = 10.0
		for i: int in 600:
			ctl.step(DT)
			if i > 120:
				lo = minf(lo, ctl.channel_mult(&"iris"))
		assert_true(lo >= 0.77 - 1e-3, "valle iris %s = %.3f" % [s, lo])
	_done()


## Criterio 3: el iris no cambia con la distancia; el nucleo si (x1,6).
func test_distance_only_core() -> void:
	if Engine.is_editor_hint():
		return
	var ctl: OroxEyeController = _make()
	for i: int in 120:
		ctl.step(DT)
	ctl.distance_override_m = 2.4
	var iris_near: float = ctl.channel_mult(&"iris")
	var core_near: float = ctl.channel_mult(&"core")
	ctl.distance_override_m = 4.5
	assert_true(absf(ctl.channel_mult(&"iris") - iris_near) < 1e-6, "iris igual a 2,4 y 4,5 m")
	assert_true(absf(ctl.channel_mult(&"core") / core_near - 1.6) < 1e-4, "nucleo x1,6")
	_done()


## Criterio 4: aliento idle del halo 0,78-1,22 y del nucleo 0,97-1,03.
func test_idle_breath_ranges() -> void:
	if Engine.is_editor_hint():
		return
	var ctl: OroxEyeController = _make()
	var hmin: float = 10.0
	var hmax: float = -10.0
	var cmin: float = 10.0
	var cmax: float = -10.0
	for i: int in 60 * 8:
		ctl.step(DT)
		var h: float = ctl.breath_factor(&"iris")
		var c: float = ctl.breath_factor(&"core")
		hmin = minf(hmin, h)
		hmax = maxf(hmax, h)
		cmin = minf(cmin, c)
		cmax = maxf(cmax, c)
	assert_true(absf(hmin - 0.78) < 0.01 and absf(hmax - 1.22) < 0.01, "halo %.3f-%.3f" % [hmin, hmax])
	assert_true(absf(cmin - 0.97) < 0.01 and absf(cmax - 1.03) < 0.01, "nucleo %.3f-%.3f" % [cmin, cmax])
	_done()


## Criterio 5: un JSON sin las claves nuevas funciona con el respaldo (breath_amp y applies_to antiguo).
func test_legacy_json_fallback() -> void:
	if Engine.is_editor_hint():
		return
	var d: Dictionary = JsonFile.load_dictionary("res://data/orox/orox_eyes.json", "t").duplicate(true)
	for s: String in d["states"]:
		(d["states"][s] as Dictionary).erase("breath_amp_halo")
		(d["states"][s] as Dictionary).erase("breath_amp_core")
	(d["distance_comp"] as Dictionary).erase("applies_to")
	var ctl: OroxEyeController = _make(d)
	for i: int in 120:
		ctl.step(DT)
	var amp: float = float(d["states"]["idle"]["breath_amp"])
	var lo: float = 10.0
	var hi: float = -10.0
	for i: int in 60 * 8:
		ctl.step(DT)
		var b: float = ctl.breath_factor(&"core")
		lo = minf(lo, b)
		hi = maxf(hi, b)
	assert_true(absf(hi - (1.0 + amp)) < 0.01 and absf(lo - (1.0 - amp)) < 0.01, "respaldo con breath_amp")
	ctl.distance_override_m = 4.5
	assert_true(ctl.channel_mult(&"light") > 0.0, "sin applies_to no revienta")
	_done()
