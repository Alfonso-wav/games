@tool
extends McpTestSuite
## T-078h: trucos de luz de LookdevTento tras derrota + reset (riesgo de T-078g).
## Los dos eventos reactivan los trucos: el estado final no depende del orden.


func suite_name() -> String:
	return "lookdev_tento_tricks"


func _make_tento() -> LookdevTento:
	var root: Window = (Engine.get_main_loop() as SceneTree).root
	var t := LookdevTento.new()
	var model := Node3D.new()
	model.name = "Model"
	t.add_child(model)
	t.model_root = ^"Model"
	root.add_child(t)
	# _setup_tricks va diferido en _ready; se llama a mano (es idempotente).
	t._setup_tricks()
	return t


func _state(t: LookdevTento) -> Array:
	return [t._tricks_on, t._rim.visible, t._eye.visible, t._fill.visible]


func _count_rims(t: LookdevTento) -> int:
	var n := 0
	for c: Node in t.get_children():
		if str(c.name).begins_with("T1_HeroRim"):
			n += 1
	return n


func test_defeat_then_reset_restores_once() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads reales: se prueba con run_tests_headless.ps1.")
		return
	var t := _make_tento()
	assert_eq(_count_rims(t), 1, "un solo T1 al crear")
	Events.defeat_blackout_changed.emit(true)
	assert_eq(_state(t), [false, false, false, false], "blackout apaga los tres trucos")
	Events.board_reset.emit()
	assert_eq(_state(t), [true, true, true, true], "reset los enciende")
	Events.defeat_blackout_changed.emit(false)
	assert_eq(_state(t), [true, true, true, true], "blackout false tras reset no cambia nada")
	assert_eq(_count_rims(t), 1, "T1 no se duplica")
	assert_eq(t.get_child_count(), 4, "Model + T1 + T3 + T2, sin luces extra")
	t.free()


func test_both_orders_same_final_state() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads reales: se prueba con run_tests_headless.ps1.")
		return
	var a := _make_tento()
	Events.defeat_blackout_changed.emit(true)
	Events.board_reset.emit()
	Events.defeat_blackout_changed.emit(false)
	var state_a := _state(a)
	a.free()
	var b := _make_tento()
	Events.defeat_blackout_changed.emit(true)
	Events.defeat_blackout_changed.emit(false)
	Events.board_reset.emit()
	var state_b := _state(b)
	b.free()
	assert_eq(state_a, state_b, "mismo estado final en ambos órdenes")
	assert_eq(state_a, [true, true, true, true], "estado final: activos")


func test_repeated_resets_idempotent() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads reales: se prueba con run_tests_headless.ps1.")
		return
	var t := _make_tento()
	Events.mine_exploded.emit(Vector2i.ZERO)
	assert_eq(t._tricks_on, false, "mina apaga")
	for i in 3:
		Events.board_reset.emit()
	assert_eq(_state(t), [true, true, true, true], "reset repetido, activo")
	assert_eq(_count_rims(t), 1, "T1 único")
	t.free()


func test_cine_keeps_rim_off() -> void:
	if Engine.is_editor_hint():
		skip("Necesita autoloads reales: se prueba con run_tests_headless.ps1.")
		return
	var t := _make_tento()
	assert_eq(t.rim_in_cine, 0.0, "rim_in_cine por defecto 0")
	for cam_name: StringName in [&"CineCamera", &"EndCamera"]:
		var cam := Camera3D.new()
		cam.name = cam_name
		t.add_child(cam)
		cam.position = Vector3(0, 1, 3)
		var k: float = t.rim_view_factor(cam, Vector3.ZERO, Vector3(0, 1, -3))
		assert_eq(k, 0.0, "cine %s: rim apagado" % cam_name)
		cam.free()
	# Tras derrota + reset el cine sigue sin rim.
	Events.defeat_blackout_changed.emit(true)
	Events.board_reset.emit()
	var cam2 := Camera3D.new()
	cam2.name = &"CineCamera"
	t.add_child(cam2)
	assert_eq(t.rim_view_factor(cam2, Vector3.ZERO, Vector3(0, 1, -3)), 0.0, "cine tras reset: rim 0")
	cam2.free()
	t.free()
