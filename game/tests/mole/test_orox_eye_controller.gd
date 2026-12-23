@tool
extends McpTestSuite
## T-240: controlador de estados de los ojos de Orox v3 (OroxEyeController). Criterios 1–8 y 10 de
## design/specs/orox_v3_eyes.md §12 con un rig simulado (ojos L/R ShaderMaterial, luz L y luz R).

const DATA_PATH: String = "res://data/orox/orox_eyes.json"
const DT: float = 1.0 / 60.0
const IRIS_REST: float = 3.5
const CORE_REST: float = 7.0
const LIGHT_REST: float = 0.6
const SHADER_CODE: String = "shader_type spatial;\nuniform float iris_energy = 3.5;\nuniform float core_energy = 7.0;\nuniform float core_scale = 1.0;\nvoid fragment() { EMISSION = vec3(iris_energy + core_energy) * core_scale; }\n"

var _holder: Node3D
var _pressure: float = 0.0


func suite_name() -> String:
	return "orox_eye_controller"


## T-380: sin autoloads ni scripts no @tool reales (Orox, GameState.orox_active) el editor no puede montar la suite.
func suite_setup(_ctx: Dictionary) -> void:
	if Engine.is_editor_hint():
		skip_suite("Necesita Orox y autoloads reales: se prueba con run_tests_headless.ps1.")


func _free() -> void:
	if _holder != null:
		_holder.free()
	_holder = null


func _tri_mesh() -> ArrayMesh:
	var mesh := ArrayMesh.new()
	mesh.add_blend_shape(&"eye_tic")
	var arrays: Array = []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = PackedVector3Array([Vector3(0, 0, 0), Vector3(1, 0, 0), Vector3(0, 1, 0)])
	var sh: Array = []
	sh.resize(Mesh.ARRAY_MAX)
	sh[Mesh.ARRAY_VERTEX] = PackedVector3Array([Vector3(0, 0, 0), Vector3(1, 0, 0), Vector3(0, 0.8, 0)])
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [sh])
	return mesh


func _v3_eye(node_name: String) -> MeshInstance3D:
	var shader := Shader.new()
	shader.code = SHADER_CODE
	var mat := ShaderMaterial.new()
	mat.shader = shader
	mat.resource_name = node_name
	mat.set_shader_parameter(&"iris_energy", IRIS_REST)
	mat.set_shader_parameter(&"core_energy", CORE_REST)
	var eye := MeshInstance3D.new()
	eye.name = node_name
	eye.mesh = _tri_mesh()
	eye.set_surface_override_material(0, mat)
	return eye


## Rig v3: ojos L/R, luz en socket del L, luz bajo el R, tic (apagado salvo C6) y controlador a 2 m sin presión.
func _make_rig(tic_enabled: bool = false) -> Dictionary:
	_free()
	_pressure = 0.0
	_holder = Node3D.new()
	var l: MeshInstance3D = _v3_eye("orox_eye_L")
	var r: MeshInstance3D = _v3_eye("orox_eye_R")
	_holder.add_child(l)
	_holder.add_child(r)
	var socket := Node3D.new()
	socket.name = "socket_eye_L"
	l.add_child(socket)
	var light_l := OmniLight3D.new()
	light_l.light_energy = LIGHT_REST
	socket.add_child(light_l)
	var light_r := OmniLight3D.new()
	light_r.light_energy = LIGHT_REST
	r.add_child(light_r)
	var tic := OroxEyeTic.new()
	tic.eye_mesh = l
	tic.rng_seed = 7
	tic.enabled = tic_enabled
	_holder.add_child(tic)
	(Engine.get_main_loop() as SceneTree).root.add_child(_holder)
	var ctl := OroxEyeController.new()
	ctl.tic = tic
	ctl.distance_override_m = 2.0
	ctl.enabled = false
	ctl.pressure_source = func() -> float: return _pressure
	_holder.add_child(ctl)
	return {"ctl": ctl, "tic": tic, "l": l, "r": r, "light_l": light_l, "light_r": light_r}


func _p(tic: OroxEyeTic, idx: int, uname: StringName) -> float:
	return float((tic.get_eye_material(idx) as ShaderMaterial).get_shader_parameter(uname))


func _run(ctl: OroxEyeController, seconds: float) -> void:
	var n: int = int(round(seconds / DT))
	for i: int in n:
		ctl.step(DT)


func _data() -> Dictionary:
	return JsonFile.load_dictionary(DATA_PATH, "test_orox_eye_controller")


## Criterio 1: cada estado de la tabla se aplica al entrar (iris, núcleo, tamaño y luz sobre el reposo).
func test_states_apply_table() -> void:
	if Engine.is_editor_hint():
		return
	var rig: Dictionary = _make_rig()
	var ctl: OroxEyeController = rig["ctl"]
	var tic: OroxEyeTic = rig["tic"]
	assert_true(ctl.is_driving(), "controla el v3")
	var states: Dictionary = _data()["states"]
	for s: String in states:
		var row: Dictionary = states[s]
		ctl.on_board_reset()
		ctl.set_state(StringName(s))
		_run(ctl, 1.0)
		assert_eq(ctl.get_state(), StringName(s), "estado %s" % s)
		var b: float = ctl.breath_factor()
		assert_true(absf(_p(tic, 0, &"iris_energy") / b - IRIS_REST * float(row["iris_mult"])) < 1e-3, "iris %s" % s)
		assert_true(absf(_p(tic, 0, &"core_energy") / ctl.breath_factor(&"core") - CORE_REST * float(row["core_mult"])) < 1e-3, "núcleo %s" % s)
		assert_true(absf(_p(tic, 1, &"core_scale") - float(row["core_scale"])) < 1e-4, "core_scale %s" % s)
		assert_true(absf((rig["light_r"] as OmniLight3D).light_energy / b - LIGHT_REST * float(row["light_mult"])) < 1e-3, "luz %s" % s)
	ctl.set_state(&"no_existe")
	assert_eq(ctl.get_state(), &"defeat_loop", "un estado desconocido se ignora")
	_free()


## Criterio 2: reentrada. 200 ciclos idle→run→probe→idle + 1 s idle: canal/respiración vuelve al reposo (≤1e-4).
func test_reentry_200_cycles() -> void:
	if Engine.is_editor_hint():
		return
	var rig: Dictionary = _make_rig()
	var ctl: OroxEyeController = rig["ctl"]
	var tic: OroxEyeTic = rig["tic"]
	for i: int in 200:
		ctl.set_state(&"idle")
		_run(ctl, 0.1)
		ctl.set_state(&"run")
		_run(ctl, 0.2)
		ctl.set_state(&"probe")
		ctl.on_marker(&"impact")
		_run(ctl, 0.1)
		ctl.set_state(&"idle")
		_run(ctl, 0.05)
	_run(ctl, 1.0)
	var b: float = ctl.breath_factor()
	for idx: int in 2:
		assert_true(absf(_p(tic, idx, &"iris_energy") / b - IRIS_REST) <= 1e-4, "iris %d en reposo" % idx)
		assert_true(absf(_p(tic, idx, &"core_energy") / ctl.breath_factor(&"core") - CORE_REST) <= 1e-4, "núcleo %d en reposo" % idx)
		assert_true(absf(_p(tic, idx, &"core_scale") - 1.0) <= 1e-4, "core_scale %d en reposo" % idx)
	for key: String in ["light_l", "light_r"]:
		assert_true(absf((rig[key] as OmniLight3D).light_energy / b - LIGHT_REST) <= 1e-4, "%s en reposo" % key)
	_free()


## Criterio 3: board_reset deja idle en el mismo fotograma, también a mitad de la secuencia de derrota.
func test_board_reset_same_frame() -> void:
	if Engine.is_editor_hint():
		return
	var rig: Dictionary = _make_rig()
	var ctl: OroxEyeController = rig["ctl"]
	var tic: OroxEyeTic = rig["tic"]
	ctl.set_state(&"probe")
	ctl.on_mine_exploded()
	ctl.set_state(&"defeat")
	ctl.on_blackout_changed(true)
	_run(ctl, 0.2)
	ctl.on_blackout_changed(false)
	_run(ctl, 0.5)
	assert_true(ctl.defeat_factor() >= 0.0, "secuencia en marcha")
	ctl.on_board_reset()
	assert_eq(ctl.get_state(), &"idle", "idle al instante")
	assert_eq(ctl.defeat_factor(), -1.0, "secuencia abortada")
	assert_eq(ctl.spike_factor(), 1.0, "pico limpio")
	var b: float = ctl.breath_factor()
	assert_true(absf(_p(tic, 0, &"iris_energy") / b - IRIS_REST) < 1e-4, "iris en reposo en el mismo fotograma")
	assert_true(absf(_p(tic, 0, &"core_scale") - 1.0) < 1e-4, "core_scale en reposo en el mismo fotograma")
	assert_false(tic.suppressed, "el tic vuelve en idle")
	# Arreglo de reserva cancelado: explosión y reset antes de 0.70 s → nunca arranca la secuencia.
	ctl.on_mine_exploded()
	_run(ctl, 0.3)
	ctl.on_board_reset()
	_run(ctl, 1.0)
	assert_eq(ctl.defeat_factor(), -1.0, "board_reset cancela el arranque de reserva")
	_free()


## Criterio 4: ningún canal sale de sus límites; el iris nunca llega a 0 (presión 1, lejos, picos y derrota).
func test_limits_never_exceeded() -> void:
	if Engine.is_editor_hint():
		return
	var rig: Dictionary = _make_rig()
	var ctl: OroxEyeController = rig["ctl"]
	var tic: OroxEyeTic = rig["tic"]
	_pressure = 1.0
	ctl.distance_override_m = 20.0
	var ok: bool = true
	var seq: Array[StringName] = [&"victory", &"probe", &"run", &"flag", &"defeat", &"idle"]
	for s: StringName in seq:
		ctl.set_state(s)
		ctl.on_marker(&"impact")
		if s == &"defeat":
			ctl.on_mine_exploded()
			ctl.on_blackout_changed(true)
			_run(ctl, 0.1)
			ctl.on_blackout_changed(false)
		for i: int in 150:
			ctl.step(DT)
			if i % 20 == 0:
				ctl.start_spike("mine_surge")
			for idx: int in 2:
				var iris: float = _p(tic, idx, &"iris_energy")
				var core: float = _p(tic, idx, &"core_energy")
				var sc: float = _p(tic, idx, &"core_scale")
				ok = ok and iris >= IRIS_REST * 0.25 - 1e-4 and iris <= IRIS_REST * 1.9 + 1e-4 and iris > 0.0
				ok = ok and core >= CORE_REST * 0.25 - 1e-4 and core <= CORE_REST * 1.9 + 1e-4
				ok = ok and sc >= 0.7 - 1e-6 and sc <= 1.3 + 1e-6
			for key: String in ["light_l", "light_r"]:
				var e: float = (rig[key] as OmniLight3D).light_energy
				ok = ok and e >= LIGHT_REST * 0.2 - 1e-4 and e <= LIGHT_REST * 1.8 + 1e-4
	assert_true(ok, "todos los canales dentro de límites")
	_free()


## Criterio 5: secuencia de derrota 0.90 a t=0.10 y 0.40 a t=2.40, con ≤3 subidas por segundo.
func test_defeat_sequence_keys() -> void:
	if Engine.is_editor_hint():
		return
	var rig: Dictionary = _make_rig()
	var ctl: OroxEyeController = rig["ctl"]
	ctl.on_mine_exploded()
	ctl.set_state(&"defeat")
	ctl.on_blackout_changed(true)
	assert_true(absf(ctl.defeat_factor() - 0.25) < 1e-6, "apagón: keys[0] sin transición")
	ctl.on_blackout_changed(false)
	ctl.step(0.10)
	assert_true(absf(ctl.defeat_factor() - 0.90) < 1e-3, "0.90 a t=0.10")
	ctl.step(2.30)
	assert_true(absf(ctl.defeat_factor() - 0.40) < 1e-3, "0.40 a t=2.40")
	ctl.step(3.0)
	assert_true(absf(ctl.defeat_factor() - 0.40) < 1e-3, "mantiene 0.40 hasta board_reset")
	# Subidas: inicios de tramo ascendente en cualquier ventana de 1 s.
	var keys: Array = _data()["defeat_sequence"]["keys"]
	var onsets: Array[float] = []
	var rising: bool = false
	var prev: float = OroxEyeController.sample_keys(keys, 0.0)
	var t: float = DT
	while t <= 2.4 + 1e-6:
		var v: float = OroxEyeController.sample_keys(keys, t)
		var up: bool = v > prev + 1e-6
		if up and not rising:
			onsets.append(t)
		rising = up
		prev = v
		t += DT
	var worst: int = 0
	for a: float in onsets:
		var n: int = 0
		for b: float in onsets:
			if b >= a and b < a + 1.0:
				n += 1
		worst = maxi(worst, n)
	assert_true(worst <= 3, "≤3 subidas por segundo (máx %d)" % worst)
	# Arranque de reserva: sin apagón, la secuencia empieza 0.70 s después de la explosión.
	ctl.on_board_reset()
	ctl.on_mine_exploded()
	_run(ctl, 0.65)
	assert_eq(ctl.defeat_factor(), -1.0, "aún no a 0.65 s")
	_run(ctl, 0.1)
	assert_true(ctl.defeat_factor() >= 0.0, "arranca a 0.70 s sin apagón")
	_free()


## Criterio 6: el tic cambia solo el ojo L y su luz; el R y su luz siguen el estado. En derrota no hay tic.
func test_tic_left_only() -> void:
	if Engine.is_editor_hint():
		return
	var rig: Dictionary = _make_rig(true)
	var ctl: OroxEyeController = rig["ctl"]
	var tic: OroxEyeTic = rig["tic"]
	assert_true(tic.external_driver, "el controlador manda en la energía")
	tic.trigger()
	tic.advance(tic.duration_s * 0.5)
	ctl.step(0.0)
	var f: float = tic.current_factor()
	assert_true(f < 0.99, "tic en marcha")
	assert_true(absf(_p(tic, 0, &"iris_energy") / _p(tic, 1, &"iris_energy") - f) < 1e-4, "iris L × tic, R no")
	assert_true(absf(_p(tic, 0, &"core_energy") / _p(tic, 1, &"core_energy") - f) < 1e-4, "núcleo L × tic, R no")
	assert_true(absf(_p(tic, 0, &"core_scale") - _p(tic, 1, &"core_scale")) < 1e-6, "core_scale sin tic")
	var ll: float = (rig["light_l"] as OmniLight3D).light_energy
	var lr: float = (rig["light_r"] as OmniLight3D).light_energy
	assert_true(absf(ll / lr - f) < 1e-4, "luz L × tic, luz R no")
	assert_eq((rig["r"] as MeshInstance3D).get_blend_shape_value(0), 0.0, "blend shape R quieto")
	ctl.set_state(&"defeat")
	assert_true(tic.suppressed, "sin tic en derrota")
	assert_false(tic.is_ticking(), "tic cortado al entrar en derrota")
	ctl.on_board_reset()
	assert_false(tic.suppressed, "tic de vuelta en idle")
	_free()


## Criterio 7: el zumbido baja a ≤ −80 dB en ≤ 0.02 s tras el apagón y vuelve en 0.6 s.
func test_hum_blackout_cut() -> void:
	if Engine.is_editor_hint():
		return
	var rig: Dictionary = _make_rig()
	var ctl: OroxEyeController = rig["ctl"]
	var before: float = ctl.hum_volume_db()
	assert_true(absf(before - (-6.0)) < 1e-4, "volumen base en idle")
	ctl.on_blackout_changed(true)
	ctl.step(0.02)
	assert_true(ctl.hum_volume_db() <= -80.0, "zumbido ≤ −80 dB a 0.02 s")
	assert_true(ctl.hum_layer_db() <= -80.0, "capa ≤ −80 dB a 0.02 s")
	ctl.on_blackout_changed(false)
	_run(ctl, 0.6)
	assert_true(absf(ctl.hum_volume_db() - before) < 1e-3, "vuelve en 0.6 s")
	_free()


## Criterio 8: en pausa ningún valor de los ojos cambia entre fotogramas (el zumbido sí baja 10 dB).
func test_pause_freezes_eyes() -> void:
	if Engine.is_editor_hint():
		return
	var rig: Dictionary = _make_rig()
	var ctl: OroxEyeController = rig["ctl"]
	var tic: OroxEyeTic = rig["tic"]
	ctl.set_state(&"run")
	ctl.on_marker(&"impact")
	_run(ctl, 0.1)
	ctl.on_game_paused()
	var snap: Array[float] = [_p(tic, 0, &"iris_energy"), _p(tic, 1, &"core_energy"), _p(tic, 0, &"core_scale"),
			(rig["light_l"] as OmniLight3D).light_energy]
	var same: bool = true
	for i: int in 60:
		ctl.step(DT)
		same = same and _p(tic, 0, &"iris_energy") == snap[0] and _p(tic, 1, &"core_energy") == snap[1]
		same = same and _p(tic, 0, &"core_scale") == snap[2] and (rig["light_l"] as OmniLight3D).light_energy == snap[3]
	assert_true(same, "ojos congelados en pausa")
	assert_true(absf(ctl.hum_volume_db() - (-6.0 + 1.0 - 10.0)) < 1e-3, "zumbido −10 dB en pausa")
	ctl.on_game_resumed()
	ctl.step(DT)
	assert_true(_p(tic, 0, &"iris_energy") != snap[0], "vuelve a moverse al reanudar")
	_free()


## Criterio 10: material v2 (StandardMaterial3D) y sin luces: no aplica nada y no da error.
func test_v2_material_no_lights() -> void:
	if Engine.is_editor_hint():
		return
	_free()
	_holder = Node3D.new()
	var eye := MeshInstance3D.new()
	eye.name = "orox_eye_L"
	eye.mesh = _tri_mesh()
	var mat := StandardMaterial3D.new()
	mat.emission_enabled = true
	mat.emission_energy_multiplier = 2.0
	mat.resource_name = "orox_eye_L"
	eye.set_surface_override_material(0, mat)
	_holder.add_child(eye)
	var tic := OroxEyeTic.new()
	tic.eye_mesh = eye
	tic.enabled = false
	_holder.add_child(tic)
	(Engine.get_main_loop() as SceneTree).root.add_child(_holder)
	var ctl := OroxEyeController.new()
	ctl.tic = tic
	ctl.enabled = false
	ctl.distance_override_m = 2.0
	ctl.pressure_source = func() -> float: return 0.0
	assert_true(ctl.warn_no_eyes, "T-354: el aviso va activo por defecto")
	ctl.warn_no_eyes = false  # v2 a proposito: sin traza en la salida (L-294)
	_holder.add_child(ctl)
	assert_false(ctl.is_driving(), "v2: no conduce")
	assert_true(ctl.last_bind_empty, "T-354: v2 deja constancia de que bind() quedo vacio")
	assert_false(tic.external_driver, "v2: el tic sigue a su aire")
	ctl.set_state(&"victory")
	_run(ctl, 1.0)
	ctl.on_board_reset()
	var used: Material = tic.get_eye_material(0)
	assert_true(used is StandardMaterial3D, "material v2")
	assert_true(absf((used as StandardMaterial3D).emission_energy_multiplier - 2.0) < 1e-4, "emisión intacta")
	_free()


## T-354 (positivo): con ojos v3 bind() encuentra material conducible y no marca vacio.
func test_bind_v3_not_empty() -> void:
	if Engine.is_editor_hint():
		return
	var rig: Dictionary = _make_rig()
	var ctl: OroxEyeController = rig["ctl"]
	assert_true(ctl.is_driving(), "v3: conduce")
	assert_false(ctl.last_bind_empty, "T-354: v3 no deja bind() vacio")
	_free()


## Transición desde el valor visible: un cambio a mitad de rampa no salta (sin discontinuidad).
func test_transition_from_displayed() -> void:
	if Engine.is_editor_hint():
		return
	var rig: Dictionary = _make_rig()
	var ctl: OroxEyeController = rig["ctl"]
	ctl.set_state(&"victory")
	_run(ctl, 0.2)
	var b: float = ctl.breath_factor()
	var before: float = ctl.channel_mult(&"iris") / b
	ctl.set_state(&"probe")
	var after: float = ctl.channel_mult(&"iris") / ctl.breath_factor()
	assert_true(absf(after - before) < 1e-5, "la rampa nueva sale del valor visible")
	_free()
