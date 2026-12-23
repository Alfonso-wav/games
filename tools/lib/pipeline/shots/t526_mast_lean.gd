extends RefCounted
## T-526: camara de juego. a) mastil plantado en reposo (2 grados hacia Tento, T-520), b) Tento acelerando (cabeceo X-, T-505/T-522), c) frenando (X+).
## Cierra la intro como hud_1280.gd (L-192). Reentrante. python tools/lib/pipeline/contact_sheet.py game/tests/captures/T-526_contact "v=@tools/lib/pipeline/shots/t526_mast_lean.gd" --cols 3


func _act(action: StringName, pressed: bool) -> void:
	var ev := InputEventAction.new()
	ev.action = action
	ev.pressed = pressed
	ev.strength = 1.0 if pressed else 0.0
	Input.parse_input_event(ev)


func run(runner: SceneTree, main: Node, _out_dir: String) -> void:
	var dirs: Array = main.find_children("*", "CineDirector", true, false)
	if not dirs.is_empty():
		var d: Node = dirs[0]
		if d.state != d.State.DONE:
			d._end_opening()
			d._finish()
	await runner.seconds(0.5)
	var gs: Node = runner.root.get_node("GameState")
	if gs.is_paused:
		gs.set_paused(false)
	gs.new_round()
	await runner.seconds(1.5)
	var mole: Node = main.get_node("World/Mole")
	_act(&"flag", true)
	await runner.seconds(0.1)
	_act(&"flag", false)
	await runner.seconds(3.0)
	await runner.shot("a_mastil_reposo", 4)
	_act(&"move_forward", true)
	var peak: float = 0.0
	for i in 150:
		await runner.seconds(0.02)
		if absf(mole.accel_lean_deg) > absf(peak):
			peak = mole.accel_lean_deg
		if absf(mole.accel_lean_deg) > 0.4:
			break
	print("T526 b lean=", mole.accel_lean_deg, " vel=", mole.velocity, " rotx=", mole._visual.rotation.x)
	await runner.shot("b_acel_lean%.1f_v%.1f_x%.1f" % [mole.accel_lean_deg, mole.velocity.length(), rad_to_deg(mole._visual.rotation.x)], 4)
	await runner.seconds(1.5)
	_act(&"move_forward", false)
	for i in 150:
		await runner.seconds(0.02)
		if mole.accel_lean_deg > 0.4:
			break
	await runner.shot("c_frenando_lean_%.1f" % mole.accel_lean_deg, 4)
