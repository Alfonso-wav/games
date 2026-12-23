@tool
extends McpTestSuite
## T-626.2: el material de pelo v2 de Tento carga sin errores y expone los parametros del encargo
## (longitud, densidad, oscuridad, rigidez, viento e inercia, mapas opcionales).


func suite_name() -> String:
	return "tento_fur_v2"


func test_material_loads_with_v2_shader() -> void:
	var m := load("res://materials/characters/tento_fur.tres") as ShaderMaterial
	assert_true(m != null, "tento_fur.tres carga como ShaderMaterial")
	if m == null:
		return
	assert_true(m.shader != null, "el material tiene shader")
	assert_eq(m.shader.resource_path, "res://shaders/characters/dy_fur_shell_v2.gdshader", "usa el shader v2")


func test_shader_exposes_fur_params() -> void:
	var sh := load("res://shaders/characters/dy_fur_shell_v2.gdshader") as Shader
	assert_true(sh != null, "el shader v2 carga")
	if sh == null:
		return
	var names: Array = []
	for u: Dictionary in sh.get_shader_uniform_list():
		names.append(String(u.name))
	for p: String in ["fur_length", "fur_darkness", "stiffness", "wind_strength", "inertia_offset",
			"use_density_map", "density_map", "use_flow_map", "flow_map", "graze_strength"]:
		assert_true(names.has(p), "uniform %s presente" % p)


func test_material_values_in_range() -> void:
	var m := load("res://materials/characters/tento_fur.tres") as ShaderMaterial
	if m == null:
		return
	var d: float = m.get_shader_parameter(&"fur_darkness")
	assert_true(d > 0.0 and d <= 1.0, "fur_darkness en (0, 1]")
	var l: float = m.get_shader_parameter(&"fur_length")
	assert_true(l > 0.0 and l < 0.1, "fur_length plausible en metros")
