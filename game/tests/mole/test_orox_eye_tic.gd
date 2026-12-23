@tool
extends McpTestSuite
## T-181: tic del ojo izquierdo de Orox (OroxEyeTic). Cubre con y sin blend shape `eye_tic`, la bajada a la
## mitad de la emisión, que el .tres compartido no se toca y que el intervalo es aleatorio dentro de rango.

const EYE_MAT_PATH: String = "res://materials/characters/orox_eye_L.tres"
const DT: float = 1.0 / 60.0

var _holder: Node3D


func suite_name() -> String:
	return "orox_eye_tic"


## T-380: sin autoloads ni scripts no @tool reales (Orox, GameState.orox_active) el editor no puede montar la suite.
func suite_setup(_ctx: Dictionary) -> void:
	if Engine.is_editor_hint():
		skip_suite("Necesita Orox y autoloads reales: se prueba con run_tests_headless.ps1.")


func _free() -> void:
	if _holder != null:
		_holder.free()
	_holder = null


## Ojo mínimo: un triángulo con el material real asignado como override; con o sin blend shape.
func _make_eye(with_shape: bool) -> MeshInstance3D:
	var mesh := ArrayMesh.new()
	if with_shape:
		mesh.add_blend_shape(&"eye_tic")
	var arrays: Array = []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = PackedVector3Array([Vector3(0, 0, 0), Vector3(1, 0, 0), Vector3(0, 1, 0)])
	var shapes: Array = []
	if with_shape:
		var sh: Array = []
		sh.resize(Mesh.ARRAY_MAX)
		sh[Mesh.ARRAY_VERTEX] = PackedVector3Array([Vector3(0, 0, 0), Vector3(1, 0, 0), Vector3(0, 0.8, 0)])
		shapes.append(sh)
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, shapes)
	var eye := MeshInstance3D.new()
	eye.mesh = mesh
	eye.set_surface_override_material(0, load(EYE_MAT_PATH))
	return eye


func _make_tic(with_shape: bool, seed_value: int = 1234) -> OroxEyeTic:
	if Engine.is_editor_hint():
		return null
	_free()
	_holder = Node3D.new()
	var eye: MeshInstance3D = _make_eye(with_shape)
	_holder.add_child(eye)
	var tic := OroxEyeTic.new()
	tic.eye_mesh = eye
	tic.rng_seed = seed_value
	_holder.add_child(tic)
	(Engine.get_main_loop() as SceneTree).root.add_child(_holder)
	return tic


func _tic_now(tic: OroxEyeTic) -> void:
	tic.trigger()
	tic.advance(tic.duration_s * 0.5)


func test_pure_pulse() -> void:
	var tic: OroxEyeTic = _make_tic(false)
	assert_eq(tic.pulse_at(-0.1), 0.0)
	assert_eq(tic.pulse_at(tic.duration_s + 0.1), 0.0)
	assert_true(absf(tic.pulse_at(tic.duration_s * 0.5) - 1.0) < 0.001, "pico 1 en mitad del tic")
	assert_true(absf(tic.energy_for_pulse(1.0) - tic.base_energy * tic.energy_factor) < 0.001)
	assert_true(absf(tic.energy_for_pulse(0.0) - tic.base_energy) < 0.001)


func test_without_blend_shape_only_emission() -> void:
	var tic: OroxEyeTic = _make_tic(false)
	assert_false(tic.has_blend_shape(), "sin eye_tic")
	var mat: StandardMaterial3D = tic.get_material()
	assert_true(mat != null, "material local resuelto")
	var rest: float = (load(EYE_MAT_PATH) as StandardMaterial3D).emission_energy_multiplier # L-228: sin constantes
	assert_true(absf(tic.base_energy - rest) < 0.001, "base leída del material")
	_tic_now(tic)
	assert_true(tic.is_ticking())
	assert_true(absf(mat.emission_energy_multiplier - rest * 0.5) < 0.01, "en el pico baja a la mitad: %f" % mat.emission_energy_multiplier)
	tic.advance(tic.duration_s)
	assert_false(tic.is_ticking())
	assert_true(absf(mat.emission_energy_multiplier - rest) < 0.001, "vuelve al reposo")


func test_with_blend_shape_animates_both() -> void:
	var tic: OroxEyeTic = _make_tic(true)
	assert_true(tic.has_blend_shape(), "eye_tic detectada")
	var eye: MeshInstance3D = tic.eye_mesh
	var idx: int = eye.find_blend_shape_by_name(&"eye_tic")
	assert_eq(eye.get_blend_shape_value(idx), 0.0)
	_tic_now(tic)
	assert_true(eye.get_blend_shape_value(idx) > 0.95, "blend shape al pico")
	assert_true(tic.get_material().emission_energy_multiplier < 2.0, "emisión baja a la vez")
	tic.advance(tic.duration_s)
	assert_true(absf(eye.get_blend_shape_value(idx)) < 0.001, "blend shape vuelve a 0")


func test_shared_tres_untouched() -> void:
	var shared: StandardMaterial3D = load(EYE_MAT_PATH)
	var before: float = shared.emission_energy_multiplier
	var tic: OroxEyeTic = _make_tic(false)
	_tic_now(tic)
	assert_true(tic.get_material() != shared, "instancia local, no el recurso compartido")
	assert_eq(shared.emission_energy_multiplier, before)


func test_random_interval_in_range_and_reproducible() -> void:
	var tic: OroxEyeTic = _make_tic(false, 99)
	tic.interval_min_s = 2.0
	tic.interval_max_s = 3.0
	# Cuenta tics en 60 s simulados: hay varios, y separados al menos duration + intervalo mínimo.
	var starts: Array[float] = []
	var t: float = 0.0
	var was: bool = false
	while t < 60.0:
		tic.advance(DT)
		t += DT
		if tic.is_ticking() and not was:
			starts.append(t)
		was = tic.is_ticking()
	assert_true(starts.size() >= 10, "varios tics en 60 s: %d" % starts.size())
	for i: int in range(1, starts.size()):
		var gap: float = starts[i] - starts[i - 1]
		assert_true(gap >= tic.duration_s + 2.0 - 0.05 and gap <= tic.duration_s + 3.0 + 0.05, "hueco %f" % gap)
	# Misma semilla, misma secuencia.
	var tic2: OroxEyeTic = _make_tic(false, 99)
	tic2.interval_min_s = 2.0
	tic2.interval_max_s = 3.0
	var first: float = -1.0
	t = 0.0
	while t < 20.0 and first < 0.0:
		tic2.advance(DT)
		t += DT
		if tic2.is_ticking():
			first = t
	assert_true(first > 0.0 and absf(first - starts[0]) < 0.001, "reproducible")


func test_disabled_and_no_mesh_safe() -> void:
	var tic := OroxEyeTic.new()
	tic.advance(1.0)
	tic.trigger()
	tic.advance(0.1)
	tic.free()
	var t2: OroxEyeTic = _make_tic(false)
	t2.enabled = false
	t2.trigger()
	t2.advance(0.1)
	var rest: float = (load(EYE_MAT_PATH) as StandardMaterial3D).emission_energy_multiplier
	assert_true(absf(t2.get_material().emission_energy_multiplier - rest) < 0.001, "enabled=false no escribe")


## T-199: dos superficies (0 = borde, 1 = ojo); el ojo se halla por material aunque surface_index apunte mal.
func _make_two_surface_eye(eye_surface: int) -> MeshInstance3D:
	var mesh := ArrayMesh.new()
	var arrays: Array = []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = PackedVector3Array([Vector3(0, 0, 0), Vector3(1, 0, 0), Vector3(0, 1, 0)])
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var eye := MeshInstance3D.new()
	eye.mesh = mesh
	var other := StandardMaterial3D.new()
	other.resource_name = "orox_rim"
	eye.set_surface_override_material(1 - eye_surface, other)
	eye.set_surface_override_material(eye_surface, load(EYE_MAT_PATH))
	return eye


func test_finds_surface_by_material() -> void:
	for eye_surface: int in [0, 1]:
		var holder := Node3D.new()
		var eye: MeshInstance3D = _make_two_surface_eye(eye_surface)
		holder.add_child(eye)
		var tic := OroxEyeTic.new()
		tic.eye_mesh = eye
		tic.surface_index = 1 - eye_surface # respaldo equivocado a propósito
		assert_eq(tic.find_eye_surface(), eye_surface, "halla el ojo por material")
		tic.resolve()
		assert_true(tic.get_material() != null)
		assert_true(eye.get_surface_override_material(eye_surface) == tic.get_material(), "copia local en la superficie del ojo")
		assert_eq(eye.get_surface_override_material(1 - eye_surface).resource_name, "orox_rim", "el borde no se toca")
		tic.free()
		holder.free()


func test_surface_index_fallback() -> void:
	var holder := Node3D.new()
	var eye: MeshInstance3D = _make_two_surface_eye(1)
	var plain := StandardMaterial3D.new()
	eye.set_surface_override_material(1, plain) # ya nadie se llama orox_eye_L
	holder.add_child(eye)
	var tic := OroxEyeTic.new()
	tic.eye_mesh = eye
	assert_eq(tic.surface_index, 1, "defecto 1 (orox_v2)")
	assert_eq(tic.find_eye_surface(), 1, "respaldo = surface_index")
	tic.surface_index = 7
	assert_eq(tic.find_eye_surface(), -1, "respaldo fuera de rango")
	tic.free()
	holder.free()


## T-202: trigger() dispara el SFX en el mismo instante (Audio.play_orox_eye_tic), un reproductor SFX a 0 dB sin solape.
func test_trigger_plays_sfx() -> void:
	var tic: OroxEyeTic = _make_tic(false)
	var root: Window = (Engine.get_main_loop() as SceneTree).root
	var audio: Node = root.get_node_or_null("Audio")
	var made: bool = false
	if audio == null:
		audio = (preload("res://scripts/autoload/audio.gd") as GDScript).new() as Node
		audio.name = "Audio"
		root.add_child(audio)
		made = true
	if audio.get("_orox_eye_tic_player") == null:
		audio.call("_build_orox_eye_tic", GameConfig.load_from_file(GameConfig.DEFAULT_PATH))
	var before: int = audio.get("orox_eye_tic_plays")
	tic.trigger()
	assert_eq(int(audio.get("orox_eye_tic_plays")), before + 1, "trigger() suena una vez")
	assert_true(tic.is_ticking(), "el pulso arranca a la vez")
	var player: AudioStreamPlayer = audio.get("_orox_eye_tic_player")
	# Sin .import (clips aún no importados por el editor) no hay reproductor: solo se comprueba el disparo.
	var imported: bool = ResourceLoader.exists("res://assets/audio/sfx/orox_eye_tic_01.ogg")
	if imported:
		assert_true(player != null, "reproductor creado")
	if player != null:
		assert_eq(String(player.bus), "SFX", "bus SFX")
		assert_eq(player.volume_db, 0.0, "0 dB")
		assert_eq(player.max_polyphony, 1, "una voz: sin solape")
		assert_true(player.stream is AudioStreamRandomizer, "randomizer")
		assert_eq((player.stream as AudioStreamRandomizer).streams_count, 3, "3 clips")
	if made:
		audio.free()


# ---------------------------------------------------------------------------------------------
# T-209.6a: Orox v3 (ShaderMaterial, ojo R, córneas, luces) con nodos simulados; v2 sin ellos; reentrada.
# ---------------------------------------------------------------------------------------------

const IRIS_REST: float = 3.5
const CORE_REST: float = 7.0
const SHADER_CODE: String = "shader_type spatial;\nuniform float iris_energy = 3.5;\nuniform float core_energy = 7.0;\nuniform float core_scale = 1.0;\nvoid fragment() { EMISSION = vec3(iris_energy + core_energy); }\n"


func _tri_mesh(with_shape: bool) -> ArrayMesh:
	var mesh := ArrayMesh.new()
	if with_shape:
		mesh.add_blend_shape(&"eye_tic")
	var arrays: Array = []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = PackedVector3Array([Vector3(0, 0, 0), Vector3(1, 0, 0), Vector3(0, 1, 0)])
	var shapes: Array = []
	if with_shape:
		var sh: Array = []
		sh.resize(Mesh.ARRAY_MAX)
		sh[Mesh.ARRAY_VERTEX] = PackedVector3Array([Vector3(0, 0, 0), Vector3(1, 0, 0), Vector3(0, 0.8, 0)])
		shapes.append(sh)
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, shapes)
	return mesh


func _v3_eye(node_name: String, mat_name: String) -> MeshInstance3D:
	var shader := Shader.new()
	shader.code = SHADER_CODE
	var mat := ShaderMaterial.new()
	mat.shader = shader
	mat.resource_name = mat_name
	mat.set_shader_parameter(&"iris_energy", IRIS_REST)
	mat.set_shader_parameter(&"core_energy", CORE_REST)
	var eye := MeshInstance3D.new()
	eye.name = node_name
	eye.mesh = _tri_mesh(true)
	eye.set_surface_override_material(0, mat)
	return eye


## Rig v3 simulado: orox_eye_L/R, orox_cornea_L/R y una OmniLight3D en un socket hijo del ojo L.
func _make_v3() -> Dictionary:
	_free()
	_holder = Node3D.new()
	var l: MeshInstance3D = _v3_eye("orox_eye_L", "orox_eye_L")
	var r: MeshInstance3D = _v3_eye("orox_eye_R", "orox_eye_R")
	_holder.add_child(l)
	_holder.add_child(r)
	for cn: String in ["orox_cornea_L", "orox_cornea_R"]:
		var c := MeshInstance3D.new()
		c.name = cn
		c.mesh = _tri_mesh(false)
		_holder.add_child(c)
	var socket := Node3D.new()
	socket.name = "socket_eye_L"
	l.add_child(socket)
	var light := OmniLight3D.new()
	light.light_energy = 0.6
	socket.add_child(light)
	var src_l: Material = l.get_surface_override_material(0)
	var tic := OroxEyeTic.new()
	tic.eye_mesh = l
	tic.rng_seed = 7
	_holder.add_child(tic)
	(Engine.get_main_loop() as SceneTree).root.add_child(_holder)
	return {"tic": tic, "l": l, "r": r, "light": light, "src_l": src_l}


func _param(tic: OroxEyeTic, idx: int, uname: StringName) -> float:
	return float((tic.get_eye_material(idx) as ShaderMaterial).get_shader_parameter(uname))


## T-240 (D-019, T-191): el tic solo baja el ojo L y su luz; el R sigue en reposo y sin blend shape.
func test_v3_shader_uniforms_left_eye_only() -> void:
	if Engine.is_editor_hint():
		return
	var rig: Dictionary = _make_v3()
	var tic: OroxEyeTic = rig["tic"]
	assert_eq(tic.eye_count(), 2, "ojos L y R")
	assert_eq(tic.cornea_count(), 2, "córneas L y R")
	assert_eq(tic.light_count(), 1, "luz del socket")
	assert_true(tic.get_material() == null, "v3 no usa StandardMaterial")
	_tic_now(tic)
	assert_true(absf(_param(tic, 0, &"iris_energy") - IRIS_REST * 0.5) < 0.01, "iris L a la mitad")
	assert_true(absf(_param(tic, 0, &"core_energy") - CORE_REST * 0.5) < 0.01, "núcleo L a la mitad")
	assert_true(absf(_param(tic, 1, &"iris_energy") - IRIS_REST) < 1e-6, "iris R en reposo")
	assert_true(absf(_param(tic, 1, &"core_energy") - CORE_REST) < 1e-6, "núcleo R en reposo")
	var light: OmniLight3D = rig["light"]
	assert_true(absf(light.light_energy - 0.3) < 0.01, "luz de contacto a la mitad")
	var eye_l: MeshInstance3D = rig["l"]
	assert_true(eye_l.get_blend_shape_value(0) > 0.95, "eye_tic L al pico")
	assert_eq((rig["r"] as MeshInstance3D).get_blend_shape_value(0), 0.0, "eye_tic R quieto")
	assert_true(tic.get_eye_material(0).get_shader_parameter(&"core_scale") == null, "core_scale no se toca")
	tic.advance(tic.duration_s)
	assert_true(absf(_param(tic, 0, &"iris_energy") - IRIS_REST) < 0.001, "iris vuelve")
	assert_true(absf(light.light_energy - 0.6) < 0.001, "luz vuelve")


## T-240: una luz bajo el ojo R no entra en el tic (solo la del L).
func test_v3_right_light_untouched() -> void:
	if Engine.is_editor_hint():
		return
	var rig: Dictionary = _make_v3()
	var tic: OroxEyeTic = rig["tic"]
	var r_light := OmniLight3D.new()
	r_light.light_energy = 0.6
	(rig["r"] as MeshInstance3D).add_child(r_light)
	tic._resolved = false
	tic.resolve()
	assert_eq(tic.light_count(), 1, "solo la luz del ojo L")
	_tic_now(tic)
	assert_true(absf((rig["light"] as OmniLight3D).light_energy - 0.3) < 0.01, "luz L a la mitad")
	assert_true(absf(r_light.light_energy - 0.6) < 1e-6, "luz R intacta")


func test_v3_shared_material_untouched() -> void:
	if Engine.is_editor_hint():
		return
	var rig: Dictionary = _make_v3()
	var src: ShaderMaterial = rig["src_l"] as ShaderMaterial
	var tic: OroxEyeTic = rig["tic"]
	assert_true(tic.get_eye_material(0) != null)
	_tic_now(tic)
	assert_true(src != tic.get_eye_material(0), "copia local")
	assert_true(absf(float(src.get_shader_parameter(&"iris_energy")) - IRIS_REST) < 0.001, "original intacto")


func test_v3_falls_back_without_uniform_values() -> void:
	if Engine.is_editor_hint():
		return
	var rig: Dictionary = _make_v3()
	var tic: OroxEyeTic = rig["tic"]
	(tic.eye_mesh.get_surface_override_material(0) as ShaderMaterial).set_shader_parameter(&"iris_energy", null)
	tic._resolved = false
	tic.resolve()
	assert_eq(tic.eye_count(), 2, "sin valor no rompe")
	_tic_now(tic)
	assert_true(_param(tic, 0, &"iris_energy") > 0.0, "iris con reposo de respaldo")


func test_v3_reentry_restores_rest() -> void:
	if Engine.is_editor_hint():
		return
	var rig: Dictionary = _make_v3()
	var tic: OroxEyeTic = rig["tic"]
	for i: int in 3:
		_tic_now(tic)
		tic.trigger() # tic dentro de otro tic
		tic.advance(tic.duration_s * 0.3)
		tic.restore() # corte a medias
		assert_false(tic.is_ticking(), "restore corta el tic")
		assert_true(absf(_param(tic, 0, &"iris_energy") - IRIS_REST) < 0.001, "reposo exacto, vuelta %d" % i)
		assert_true(absf(_param(tic, 1, &"core_energy") - CORE_REST) < 0.001, "reposo exacto R, vuelta %d" % i)
		assert_true(absf((rig["light"] as OmniLight3D).light_energy - 0.6) < 0.001, "luz en reposo")
		assert_eq((rig["l"] as MeshInstance3D).get_blend_shape_value(0), 0.0, "shape a 0")
	var count_before: int = tic.eye_count()
	tic.resolve() # idempotente: no duplica copias ni bases
	assert_eq(tic.eye_count(), count_before)


func test_v3_exit_tree_restores() -> void:
	if Engine.is_editor_hint():
		return
	var rig: Dictionary = _make_v3()
	var tic: OroxEyeTic = rig["tic"]
	_tic_now(tic)
	_holder.remove_child(tic)
	assert_true(absf(_param(tic, 0, &"iris_energy") - IRIS_REST) < 0.001, "al salir del árbol vuelve al reposo")
	tic.free()


func test_v2_without_v3_nodes_degrades() -> void:
	var tic: OroxEyeTic = _make_tic(true)
	assert_eq(tic.eye_count(), 1, "solo el ojo L")
	assert_eq(tic.cornea_count(), 0, "sin córneas")
	assert_eq(tic.light_count(), 0, "sin luces")
	assert_true(tic.eye_mesh_r == null, "sin ojo R")
	assert_true(tic.get_material() != null and tic.has_blend_shape(), "v2 intacto")
	_tic_now(tic)
	tic.restore()
	assert_eq(tic.get_material().emission_energy_multiplier, tic.base_energy, "restore deja la base")
