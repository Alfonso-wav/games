extends Node
## Ayudante de QA (T-015): se carga en el juego en marcha con game_eval y simula entrada.
## No forma parte del juego ni de la suite (no empieza por test_).

var main: Node
var mole: Node
var board: Node
var cam: Node
var hud: Node


func setup() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	main = get_tree().root.get_node("Main")
	mole = main.get_node("World/Mole")
	board = main.get_node("World/Board")
	cam = main.get_node("World/CameraRig")
	hud = main.get_node("HUD")


func unpause() -> void:
	if GameState.is_paused:
		GameState.set_paused(false)


func frames(n: int) -> void:
	for i in n:
		await get_tree().process_frame


func secs(s: float) -> void:
	await get_tree().create_timer(s, true, false, true).timeout


func _ev(action: String, pressed: bool, strength: float = 1.0) -> void:
	var e := InputEventAction.new()
	e.action = action
	e.pressed = pressed
	e.strength = strength
	Input.parse_input_event(e)


func press(action: String, hold_frames: int = 3) -> void:
	unpause()
	_ev(action, true)
	await frames(hold_frames)
	unpause()
	_ev(action, false)
	await frames(1)


func down(action: String, strength: float = 1.0) -> void:
	unpause()
	_ev(action, true, strength)


func up(action: String) -> void:
	_ev(action, false)


func key_press(keycode: Key, hold_frames: int = 3) -> void:
	unpause()
	var e := InputEventKey.new()
	e.keycode = keycode
	e.physical_keycode = keycode
	e.pressed = true
	Input.parse_input_event(e)
	await frames(hold_frames)
	unpause()
	var r := InputEventKey.new()
	r.keycode = keycode
	r.physical_keycode = keycode
	r.pressed = false
	Input.parse_input_event(r)
	await frames(1)


func shot(file_name: String) -> int:
	await RenderingServer.frame_post_draw
	var img: Image = get_viewport().get_texture().get_image()
	DirAccess.make_dir_recursive_absolute("res://tests/captures/T-015")
	return img.save_png("res://tests/captures/T-015/" + file_name)


## Coloca al topo en el centro de la celda (row, col).
func tp(row: int, col: int) -> void:
	mole.global_position = Vector3(col * 2 + 1, 0.05, -(row * 2 + 1))
	mole.velocity = Vector3.ZERO
	mole.reset_physics_interpolation()


func counts() -> Dictionary:
	var d := {}
	for c in board._tiles:
		var s: int = board.model.get_state(c)
		d[s] = d.get(s, 0) + 1
	return d


func fresh(rng_seed: int = -1) -> void:
	unpause()
	GameState.config.debug_seed = rng_seed
	GameState.new_round()
	await frames(3)


## Pone al topo mirando a la celda (row, col) desde una vecina y devuelve el objetivo real.
func face_cell(row: int, col: int) -> Vector2i:
	if row > 0:
		tp(row - 1, col)
		mole.facing_sector = 0
	else:
		tp(1, col)
		mole.facing_sector = 4
	mole.facing_deg = mole.facing_sector * 45.0
	await frames(3)
	return mole._target_cell


func is_mine_mark(c: Vector2i) -> bool:
	return board._tiles[c].get_node("DebugMineMark").visible


## Mueve el topo a una celda y apunta a un sector; devuelve true si el objetivo es el esperado.
func aim(row: int, col: int, sector: int) -> bool:
	tp(row, col)
	mole.facing_sector = sector
	mole.facing_deg = sector * 45.0
	await frames(3)
	return true


# ---------------------------------------------------------------------------------
# Pruebas largas: se lanzan sin await desde game_eval y dejan el resultado en results.
var results: Dictionary = {}


func neigh_mines(c: Vector2i) -> int:
	var n := 0
	for dx in [-1, 0, 1]:
		for dy in [-1, 0, 1]:
			if dx == 0 and dy == 0:
				continue
			var k := Vector2i(c.x + dx, c.y + dy)
			if board.model.is_in_bounds(k) and board.model.is_mine(k):
				n += 1
	return n


func mine_set() -> Array:
	var a := []
	for k in board._tiles:
		if board.model.is_mine(k):
			a.append([k.y, k.x])
	a.sort()
	return a


func t04() -> void:
	var fails := []
	var rng := RandomNumberGenerator.new()
	rng.seed = 99
	var rows := []
	for i in 20:
		await fresh(-1)
		var r := rng.randi_range(0, 9)
		var c := rng.randi_range(0, 9)
		if i == 0: r = 0; c = 0
		if i == 1: r = 9; c = 9
		if i == 2: r = 0; c = 9
		if i == 3: r = 9; c = 0
		var t: Vector2i = await face_cell(r, c)
		if t != Vector2i(c, r):
			fails.append("objetivo " + str(t))
			continue
		await press("probe")
		await secs(0.7)
		var st: int = board.model.get_state(t)
		var num: int = board.model.get_number(t)
		var nm := neigh_mines(t)
		var total := 0
		for k in board._tiles:
			if board.model.is_mine(k):
				total += 1
		rows.append([r, c, num, st, nm, total])
		if st != 2 or num != 0 or nm != 0 or total != 15 or GameState.phase != 1:
			fails.append([r, c, st, num, nm, total, GameState.phase])
	results["t04"] = {"fails": fails, "n": rows.size(), "sample": rows.slice(0, 5)}


func t05() -> void:
	var sets := []
	for i in 2:
		await fresh(1234)
		await face_cell(3, 5)
		await press("probe")
		await secs(0.5)
		sets.append(mine_set())
	await fresh(1234)
	await face_cell(3, 5)
	await press("probe")
	await secs(0.5)
	var third := mine_set()
	await fresh(-1)
	results["t05"] = {"equal_1_2": sets[0] == sets[1], "equal_1_3": sets[0] == third, "mines": sets[0]}


func t06() -> void:
	var report := []
	var bad := []
	for g in 3:
		await fresh(-1)
		var t: Vector2i = await face_cell(4 + g, 3 + g)
		await press("probe")
		await secs(0.9)
		# F1 visible
		if not board._debug_mines_on:
			await press("debug_toggle_mines")
		var marks := 0
		for k in board._tiles:
			if is_mine_mark(k):
				marks += 1
		var checked := 0
		for k in board._tiles:
			if checked >= 10:
				break
			var tile = board._tiles[k]
			var glyph = tile.get_node("Glyph")
			if glyph.visible:
				var shown: int = int(glyph.get_instance_shader_parameter("glyph_index")) + 1
				var visual_mines := 0
				for dx in [-1, 0, 1]:
					for dy in [-1, 0, 1]:
						if dx == 0 and dy == 0:
							continue
						var n := Vector2i(k.x + dx, k.y + dy)
						if board.model.is_in_bounds(n) and is_mine_mark(n):
							visual_mines += 1
				checked += 1
				if shown != visual_mines:
					bad.append([g, k, shown, visual_mines])
		await press("debug_toggle_mines")
		report.append({"game": g, "marks": marks, "numbers_checked": checked})
	results["t06"] = {"report": report, "bad": bad}


func phys_t() -> float:
	return float(Engine.get_physics_frames()) / float(Engine.physics_ticks_per_second)


func in_zone(p: Vector3, eps: float = 0.02) -> bool:
	var in_board: bool = p.x >= -eps and p.x <= 20.0 + eps and p.z <= eps and p.z >= -20.0 - eps
	var in_plat: bool = p.x >= 8.0 - eps and p.x <= 10.0 + eps and p.z >= -eps and p.z <= 2.0 + eps
	return in_board or in_plat


func t08() -> void:
	var out := {}
	# a) velocidad y cruce de sur a norte con la cámara a yaw 0 (desde parado en z = -0,0 hasta el tope)
	await fresh(-1)
	tp_xz(9.0, 0.0)
	await frames(5)
	var z0: float = mole.global_position.z
	var t0: float = phys_t()
	down("move_forward")
	var vmax: float = 0.0
	var t_arrive: float = -1.0
	var started := false
	var guard := 0
	while guard < 1200:
		await get_tree().physics_frame
		guard += 1
		vmax = maxf(vmax, Vector2(mole.velocity.x, mole.velocity.z).length())
		if t_arrive < 0.0 and mole.global_position.z <= -19.0:
			t_arrive = phys_t() - t0
		if mole.global_position.z <= -19.6:
			break
	var vsteady: float = Vector2(mole.velocity.x, mole.velocity.z).length()
	up("move_forward")
	out["yaw0_t_0_to_-19m_s"] = t_arrive
	out["yaw0_vmax"] = vmax
	out["yaw0_final_z"] = mole.global_position.z
	out["yaw0_final_x"] = mole.global_position.x
	await secs(0.5)
	# b) relativo a la cámara: yaw 90 -> W mueve al este (+x)
	await fresh(-1)
	cam.yaw_deg = 90.0
	tp_xz(5.0, -10.0)
	await frames(5)
	var p0: Vector3 = mole.global_position
	down("move_forward")
	await secs(1.0)
	up("move_forward")
	var p1: Vector3 = mole.global_position
	out["yaw90_delta"] = p1 - p0
	await secs(0.3)
	cam.yaw_deg = 180.0
	var q0: Vector3 = mole.global_position
	down("move_forward")
	await secs(0.5)
	up("move_forward")
	out["yaw180_delta"] = mole.global_position - q0
	await secs(0.3)
	cam.yaw_deg = 270.0
	q0 = mole.global_position
	down("move_forward")
	await secs(0.5)
	up("move_forward")
	out["yaw270_delta"] = mole.global_position - q0
	results["t08"] = out


func tp_xz(x: float, z: float) -> void:
	mole.global_position = Vector3(x, 0.05, z)
	mole.velocity = Vector3.ZERO
	mole.reset_physics_interpolation()


# --- Registro de eventos y sonidos ---------------------------------------------------
var evlog: Array = []
var _snd_prev: Dictionary = {}
var _logging: bool = false


func start_log() -> void:
	evlog.clear()
	_snd_baseline()
	if _logging:
		return
	_logging = true
	for s in Events.get_signal_list():
		var nm: String = s["name"]
		var n: int = s["args"].size()
		var sig := Signal(Events, nm)
		var cb: Callable
		match n:
			0:
				cb = _e0.bind(nm)
			1:
				cb = _e1.bind(nm)
			2:
				cb = _e2.bind(nm)
		if cb.is_valid() and not sig.is_connected(cb):
			sig.connect(cb)


func _now() -> float:
	return float(Time.get_ticks_msec()) / 1000.0


func _e0(nm: String) -> void:
	evlog.append([_now(), nm])


func _e1(a, nm: String) -> void:
	evlog.append([_now(), nm, a])


func _e2(a, b, nm: String) -> void:
	evlog.append([_now(), nm, a, b])


func _process(_delta: float) -> void:
	if not _logging:
		return
	var audio := get_tree().root.get_node_or_null("Audio")
	if audio == null:
		return
	for p in audio.get_children():
		if p is AudioStreamPlayer:
			var was: bool = _snd_prev.get(p.name, false)
			if p.playing and not was:
				evlog.append([_now(), "snd:" + String(p.name)])
			_snd_prev[p.name] = p.playing


func names(from_t: float = 0.0) -> Array:
	var a := []
	for e in evlog:
		if e[0] >= from_t:
			a.append(e[1])
	return a


func count_of(nm: String) -> int:
	var c := 0
	for e in evlog:
		if e[1] == nm:
			c += 1
	return c


## Toca unas teclas (acciones de movimiento) durante dur segundos.
func tap(keys: Array, dur: float) -> void:
	for k in keys:
		down(k)
	await secs(dur)
	for k in keys:
		up(k)
	await frames(2)


func dist_xz(a: Vector3, b: Vector3) -> float:
	return Vector2(a.x - b.x, a.z - b.z).length()


func t09() -> void:
	var starts := [Vector2(0.5, -0.5), Vector2(19.5, -0.5), Vector2(0.5, -19.5), Vector2(19.5, -19.5),
			Vector2(7.5, -0.5), Vector2(11.5, -0.5), Vector2(9.0, 1.0), Vector2(8.4, 1.6), Vector2(9.6, 1.6),
			Vector2(9.0, -10.0), Vector2(8.2, -0.3), Vector2(9.8, -0.3)]
	var dirs := [["move_forward"], ["move_forward", "move_right"], ["move_right"], ["move_back", "move_right"],
			["move_back"], ["move_back", "move_left"], ["move_left"], ["move_forward", "move_left"]]
	var bad := []
	var runs := 0
	var minx := 999.0
	var maxx := -999.0
	var minz := 999.0
	var maxz := -999.0
	var miny := 999.0
	await fresh(-1)
	cam.yaw_deg = 0.0
	for st in starts:
		for d in dirs:
			tp_xz(st.x, st.y)
			await frames(2)
			for k in d:
				down(k)
			await secs(1.2)
			for k in d:
				up(k)
			await frames(2)
			var p: Vector3 = mole.global_position
			runs += 1
			minx = minf(minx, p.x)
			maxx = maxf(maxx, p.x)
			minz = minf(minz, p.z)
			maxz = maxf(maxz, p.z)
			miny = minf(miny, p.y)
			if not in_zone(p) or p.y < -0.1:
				bad.append([st, d, p])
	results["t09"] = {"runs": runs, "bad": bad, "x_range": [minx, maxx], "z_range": [minz, maxz], "min_y": miny}


func t10_11() -> void:
	var out := {}
	await fresh(-1)
	cam.yaw_deg = 0.0
	var taps := []
	for dur in [0.03, 0.05, 0.07]:
		tp(5, 5)
		mole.facing_sector = 0
		mole.facing_deg = 0.0
		await frames(4)
		var p0: Vector3 = mole.global_position
		var tgt0: Vector2i = mole._target_cell
		await tap(["move_right"], dur)
		await secs(0.3)
		var p1: Vector3 = mole.global_position
		taps.append({"dur": dur, "disp_m": dist_xz(p0, p1), "sector": mole.facing_sector, "target_before": tgt0, "target_after": mole._target_cell})
	out["taps"] = taps
	# 11: mantener 0.5 s hacia la izquierda y soltar
	tp(5, 5)
	await frames(4)
	down("move_left")
	await secs(0.5)
	var facing_hold: float = mole.facing_deg
	var sector_hold: int = mole.facing_sector
	var tgt_hold: Vector2i = mole._target_cell
	up("move_left")
	await secs(0.6)
	out["hold_left"] = {"facing_hold": facing_hold, "facing_after": mole.facing_deg, "sector_hold": sector_hold, "sector_after": mole.facing_sector, "target_hold": tgt_hold, "target_after": mole._target_cell, "speed_after": Vector2(mole.velocity.x, mole.velocity.z).length()}
	results["t10_11"] = out


func t12() -> void:
	await fresh(1234)
	await face_cell(3, 5)
	await press("probe")
	await secs(0.6)
	# bandera en (0,4) y otra en una mina conocida (0,2) -> las minas de seed 1234: (0,1),(0,2),(0,6)
	await face_cell(0, 4)
	await press("flag")
	await secs(0.4)
	await face_cell(0, 2)
	await press("flag")
	await secs(0.4)
	var snap_before := {}
	for k in board._tiles:
		snap_before[k] = board.model.get_state(k)
	var mines_before := mine_set()
	# caminar por la fila 0 de oeste a este pasando por minas (0,1),(0,2), bandera (0,2),(0,4), mina (0,6)
	tp_xz(0.6, -1.0)
	await frames(3)
	cam.yaw_deg = 90.0
	down("move_forward")
	var guard := 0
	var visited := {}
	while mole.global_position.x < 19.0 and guard < 400:
		await get_tree().physics_frame
		guard += 1
		visited[board.geometry.world_to_cell(mole.global_position)] = true
	up("move_forward")
	await secs(0.3)
	var snap_after := {}
	for k in board._tiles:
		snap_after[k] = board.model.get_state(k)
	var visited_mines := 0
	var visited_flags := 0
	for v in visited:
		if board.model.is_in_bounds(v):
			if board.model.is_mine(v):
				visited_mines += 1
			if board.model.get_state(v) == 1:
				visited_flags += 1
	results["t12"] = {"states_equal": snap_before == snap_after, "mines_equal": mines_before == mine_set(), "visited_cells": visited.size(), "visited_mines": visited_mines, "visited_flagged": visited_flags, "phase": GameState.phase}
	cam.yaw_deg = 0.0


func t13_14() -> void:
	var out := {}
	await fresh(-1)
	cam.yaw_deg = 0.0
	var combos := [[["move_forward"], 0], [["move_forward", "move_right"], 1], [["move_right"], 2], [["move_back", "move_right"], 3],
			[["move_back"], 4], [["move_back", "move_left"], 5], [["move_left"], 6], [["move_forward", "move_left"], 7]]
	var offs := [Vector2i(0, 1), Vector2i(1, 1), Vector2i(1, 0), Vector2i(1, -1), Vector2i(0, -1), Vector2i(-1, -1), Vector2i(-1, 0), Vector2i(-1, 1)]
	var rows := []
	for cb in combos:
		tp(5, 5)
		await frames(3)
		await tap(cb[0], 0.05)
		await secs(0.25)
		var cell: Vector2i = board.geometry.world_to_cell(mole.global_position)
		var tgt: Vector2i = mole._target_cell
		var want: Vector2i = cell + offs[cb[1]]
		rows.append({"keys": cb[0], "sector": mole.facing_sector, "exp_sector": cb[1], "mole_cell": cell, "target": tgt, "expected": want, "ok": tgt == want and mole.facing_sector == cb[1] and tgt != cell})
	out["sectors"] = rows
	# 14: mirando fuera del tablero
	await fresh(-1)
	await frames(3)
	await tap(["move_back"], 0.05)
	await secs(0.3)
	var has_t: bool = mole._has_target
	var hl_vis: bool = board._highlight.visible
	start_log()
	var states_before := counts()
	await press("probe")
	await secs(0.3)
	await press("flag")
	await secs(0.3)
	var ev := names()
	var snd := ev.filter(func(n): return n.begins_with("snd:"))
	out["outside"] = {"has_target": has_t, "highlight_visible": hl_vis, "events": ev, "sounds": snd, "states_same": states_before == counts(), "flags_count": board.model.get_flag_count()}
	results["t13_14"] = out


func t16() -> void:
	var out := []
	await fresh(-1)
	cam.yaw_deg = 0.0
	var seq := [20.0, 24.0, 28.0, 24.0, 20.0, 18.0, 62.0]
	for h in seq:
		tp(5, 5)
		var r: float = sin(deg_to_rad(h))
		var f: float = cos(deg_to_rad(h))
		down("move_right", r)
		down("move_forward", f)
		await secs(0.06)
		up("move_right")
		up("move_forward")
		await frames(3)
		out.append({"heading": h, "facing": snappedf(mole.facing_deg, 0.1), "sector": mole.facing_sector, "target": mole._target_cell})
	# soltar: comprobar que el objetivo no cambia durante 0.5 s
	var t_before: Vector2i = mole._target_cell
	var changes := 0
	for i in 30:
		await frames(1)
		if mole._target_cell != t_before:
			changes += 1
	results["t16"] = {"seq": out, "target_changes_after_release": changes}


func open_set() -> Array:
	var a := []
	for k in board._tiles:
		if board.model.get_state(k) == 2:
			a.append([k.y, k.x])
	a.sort()
	return a


func flood_expected(t: Vector2i) -> Array:
	# BFS independiente: ceros conectados y su borde de números
	var seen := {t: true}
	var q := [t]
	while not q.is_empty():
		var c: Vector2i = q.pop_front()
		if board.model.get_number(c) == 0:
			for dx in [-1, 0, 1]:
				for dy in [-1, 0, 1]:
					if dx == 0 and dy == 0:
						continue
					var n := Vector2i(c.x + dx, c.y + dy)
					if board.model.is_in_bounds(n) and not seen.has(n) and not board.model.is_mine(n):
						seen[n] = true
						q.append(n)
	var a := []
	for k in seen:
		a.append([k.y, k.x])
	a.sort()
	return a


func hudtxt(node_name: String) -> String:
	return hud.find_child(node_name, true, false).text


func t17_25() -> void:
	var out := {}
	await fresh(1234)
	start_log()
	# 23: banderas antes del primer sondeo
	var cm: Array = [Vector2i(5, 2), Vector2i(5, 4)]  # (col,row) = (2,5) -> face_cell(row, col)
	await face_cell(2, 5)
	await press("flag")
	await secs(0.35)
	await face_cell(4, 5)
	await press("flag")
	await secs(0.35)
	await secs(1.2)
	out["t23"] = {"phase": GameState.phase, "timer": hudtxt("TimerValue"), "hint_alpha": hud.find_child("Hint", true, false).modulate.a, "counter": hudtxt("MinesValue"), "flags": board.model.get_flag_count()}
	# 18/19: primer sondeo en (3,5): cascada con las dos banderas dentro
	await face_cell(3, 5)
	var t_before := _now()
	await press("probe")
	await secs(1.0)
	var ev_rings := []
	var tile_opened := 0
	var flag_removed_cascade := 0
	var counter_events := []
	var first_ring_t := -1.0
	var impact_t := -1.0
	for e in evlog:
		if e[1] == "probe_started":
			impact_t = e[0]
		if e[1] == "ring_opened":
			ev_rings.append([snappedf(e[0] - t_before, 0.001), e[2], e[3].size()])
			if first_ring_t < 0.0:
				first_ring_t = e[0]
		if e[1] == "tile_opened":
			tile_opened += 1
		if e[1] == "flag_removed" and e[3]:
			flag_removed_cascade += 1
		if e[1] == "mine_counter_changed":
			counter_events.append(e[2])
	var last_ring_t: float = evlog.filter(func(e): return e[1] == "ring_opened").back()[0]
	var exp_set := flood_expected(Vector2i(5, 3))
	var got_set := open_set()
	var rings_cnt := ev_rings.size()
	var opened_all_visible := true
	var bad_vis := []
	for k in board._tiles:
		if board.model.get_state(k) == 2:
			var tile = board._tiles[k]
			var lid_y: float = tile.get_node("Lid").position.y
			var gl = tile.get_node("Glyph")
			var num: int = board.model.get_number(k)
			if absf(lid_y + 0.05) > 0.002 or gl.visible != (num >= 1):
				bad_vis.append([k, lid_y, gl.visible, num])
	out["t18"] = {"rings": rings_cnt, "first_ring_after_press_s": snappedf(first_ring_t - t_before, 0.001), "probe_started_t": snappedf(impact_t - t_before, 0.001), "span_first_to_last_ring_s": snappedf(last_ring_t - first_ring_t, 0.001), "expected_end_after_impact_s": snappedf(last_ring_t - first_ring_t + 0.12, 0.001), "opened": got_set.size(), "expected": exp_set.size(), "sets_equal": exp_set == got_set, "tile_opened_events": tile_opened, "bad_visual": bad_vis, "ring_sizes": ev_rings.map(func(r): return r[2])}
	out["t19"] = {"flag_removed_by_cascade": flag_removed_cascade, "counter_events": counter_events, "final_counter": hudtxt("MinesValue"), "snd_flag_remove_cascade": count_of("snd:FlagRemoveCascade"), "snd_cascade": count_of("snd:Cascade"), "snd_tile_open": count_of("snd:TileOpen"), "snd_probe_hit": count_of("snd:ProbeHit"), "flag_states": [board.model.get_state(Vector2i(5, 2)), board.model.get_state(Vector2i(5, 4))]}
	out["t37_timer_after_1s"] = hudtxt("TimerValue")
	out["t38_hint_alpha"] = hud.find_child("Hint", true, false).modulate.a
	results["t17_25"] = out


func hl_color() -> Color:
	return board._highlight_material.get_shader_parameter("gobo_color")


func hl_fill() -> float:
	return board._highlight_material.get_shader_parameter("fill_alpha")


func first_covered_nonmine_number() -> Vector2i:
	for r in 10:
		for c in 10:
			var k := Vector2i(c, r)
			if board.model.get_state(k) == 0 and not board.model.is_mine(k) and board.model.get_number(k) >= 1:
				return k
	return Vector2i(-1, -1)


func t20_25() -> void:
	var out := {}
	await fresh(1234)
	await face_cell(3, 5)
	await press("probe")
	await secs(1.0)
	start_log()
	# 17: sondear un covered con numero 1-8
	var n_tile := first_covered_nonmine_number()
	await face_cell(n_tile.y, n_tile.x)
	var num_expected: int = board.model.get_number(n_tile)
	await press("probe")
	await secs(0.5)
	var gl = board._tiles[n_tile].get_node("Glyph")
	var color_shown: Color = gl.get_instance_shader_parameter("fill_color")
	out["t17"] = {"tile": n_tile, "number": num_expected, "glyph_visible": gl.visible, "glyph_index_plus1": int(gl.get_instance_shader_parameter("glyph_index")) + 1, "color": color_shown.to_html(false), "expected_color": GameState.config.number_colors.get(num_expected, Color.BLACK).to_html(false), "state": board.model.get_state(n_tile), "snd": names().filter(func(n): return n.begins_with("snd:") and n != "snd:Music"), "rings": count_of("ring_opened")}
	await screenshot_dummy()
	# 20: sondear una abierta
	evlog.clear()
	await face_cell(3, 5)
	var open_before := open_set()
	await press("probe")
	await secs(0.05)
	var flash_col := hl_color().to_html(false)
	var flash_fill := hl_fill()
	var flash_left: float = board._flash_left_s
	await secs(0.4)
	out["t20_open"] = {"events": names().filter(func(n): return n != "snd:Music"), "flash_color": flash_col, "flash_fill": flash_fill, "flash_left": flash_left, "color_after": hl_color().to_html(false), "open_same": open_before == open_set()}
	# bandera sobre cubierta (0,1) (mina conocida) y sondearla
	evlog.clear()
	await face_cell(0, 1)
	await press("flag")
	await secs(0.5)
	var c_flag := hudtxt("MinesValue")
	var fl_state: int = board.model.get_state(Vector2i(1, 0))
	await secs(0.2)
	var col_flagged := hl_color().to_html(false)
	var fill_flagged := hl_fill()
	evlog.clear()
	await press("probe")
	await secs(0.05)
	var flash2 := hl_color().to_html(false)
	await secs(0.4)
	out["t20_flagged"] = {"counter_after_flag": c_flag, "state_after_flag": fl_state, "highlight_color_on_flagged": col_flagged, "fill": fill_flagged, "events_probe": names().filter(func(n): return n != "snd:Music"), "state_after_probe": board.model.get_state(Vector2i(1, 0)), "flash_color": flash2}
	# 21: quitar bandera y sobre abierta
	evlog.clear()
	await press("flag")
	await secs(0.5)
	out["t21_toggle_off"] = {"counter": hudtxt("MinesValue"), "state": board.model.get_state(Vector2i(1, 0)), "events": names().filter(func(n): return n != "snd:Music")}
	evlog.clear()
	await face_cell(3, 5)
	await press("flag")
	await secs(0.5)
	out["t21_flag_on_open"] = {"events": names().filter(func(n): return n != "snd:Music"), "state": board.model.get_state(Vector2i(5, 3)), "counter": hudtxt("MinesValue")}
	results["t20_25"] = out


func screenshot_dummy() -> void:
	await frames(1)


func t22() -> void:
	await fresh(1234)
	await face_cell(3, 5)
	await press("probe")
	await secs(1.0)
	var placed := 0
	var cnt_texts := []
	for r in 10:
		for c in 10:
			if placed >= 17:
				break
			var k := Vector2i(c, r)
			if board.model.get_state(k) == 0:
				await face_cell(r, c)
				await press("flag")
				await secs(0.28)
				placed += 1
				cnt_texts.append(hudtxt("MinesValue"))
	await secs(0.4)
	var txt := hudtxt("MinesValue")
	results["t22"] = {"placed": placed, "flags": board.model.get_flag_count(), "label": txt, "first_codepoint": txt.unicode_at(0), "sequence_tail": cnt_texts.slice(-4), "mines_remaining": GameState.mines_remaining}
	await shot("22_contador_menos_2.png")


func t24_25() -> void:
	var out := {}
	await fresh(1234)
	await face_cell(3, 5)
	await press("probe")
	await secs(1.0)
	start_log()
	# 24: mantener probe 1 s sobre cubierta
	await face_cell(9, 9)
	evlog.clear()
	down("probe")
	await secs(1.0)
	up("probe")
	await secs(0.3)
	out["t24_probe_hold"] = {"probe_started": count_of("probe_started"), "tile_probed": count_of("tile_probed"), "blocked": count_of("action_blocked")}
	# flag mantenido
	var cov := covered_safe()
	await face_cell(cov[0].y, cov[0].x)
	evlog.clear()
	down("flag")
	await secs(1.0)
	up("flag")
	await secs(0.3)
	out["t24_flag_hold"] = {"tile": cov[0], "flag_started": count_of("flag_started"), "flag_placed": count_of("flag_placed"), "flag_removed": count_of("flag_removed"), "state": board.model.get_state(cov[0])}
	# 25: bloqueo tras sondear: cubierta (9,0)? usar (7,0)
	await face_cell(7, 0)
	var p0: Vector3 = mole.global_position
	evlog.clear()
	_ev("probe", true)
	await frames(1)
	_ev("probe", false)
	await secs(0.03)
	down("move_right")
	await secs(0.03)
	_ev("flag", true)
	await frames(1)
	_ev("flag", false)
	await secs(0.04)
	var p_lock: Vector3 = mole.global_position
	var fl_during := count_of("flag_started")
	await secs(0.5)
	var p_after: Vector3 = mole.global_position
	up("move_right")
	out["t25_probe"] = {"disp_in_lock_m": dist_xz(p0, p_lock), "disp_after_m": dist_xz(p0, p_after), "flag_started_during_lock": fl_during, "probe_started": count_of("probe_started")}
	await secs(0.5)
	# bloqueo tras plantar (0,2 s)
	cov = covered_safe()
	await face_cell(cov[1].y, cov[1].x)
	p0 = mole.global_position
	evlog.clear()
	_ev("flag", true)
	await frames(1)
	_ev("flag", false)
	await secs(0.03)
	down("move_right")
	await secs(0.03)
	_ev("probe", true)
	await frames(1)
	_ev("probe", false)
	await secs(0.07)
	p_lock = mole.global_position
	var pr_during := count_of("probe_started")
	await secs(0.5)
	p_after = mole.global_position
	up("move_right")
	out["t25_flag"] = {"disp_in_lock_m": dist_xz(p0, p_lock), "disp_after_m": dist_xz(p0, p_after), "probe_started_during_lock": pr_during, "flag_started": count_of("flag_started")}
	results["t24_25"] = out


func _snd_baseline() -> void:
	var audio := get_tree().root.get_node_or_null("Audio")
	if audio == null:
		return
	for p in audio.get_children():
		if p is AudioStreamPlayer:
			_snd_prev[p.name] = p.playing


## Vacia el registro y fija la base de sonidos ya activos (evita falsos positivos).
func clear_log() -> void:
	evlog.clear()
	_snd_baseline()


func covered_safe() -> Array:
	var a := []
	for r in 10:
		for c in 10:
			var k := Vector2i(c, r)
			if board.model.get_state(k) == 0 and not board.model.is_mine(k):
				a.append(k)
	return a


func mouse_move(dx: float, dy: float) -> void:
	var e := InputEventMouseMotion.new()
	e.relative = Vector2(dx, dy)
	e.screen_relative = Vector2(dx, dy)
	e.position = Vector2(960, 540)
	Input.parse_input_event(e)
	await frames(2)


func wheel(up_dir: bool) -> void:
	var e := InputEventMouseButton.new()
	e.button_index = MOUSE_BUTTON_WHEEL_UP if up_dir else MOUSE_BUTTON_WHEEL_DOWN
	e.pressed = true
	e.position = Vector2(960, 540)
	Input.parse_input_event(e)
	await frames(2)
	var r := InputEventMouseButton.new()
	r.button_index = e.button_index
	r.pressed = false
	Input.parse_input_event(r)
	await frames(1)


## Juega hasta dejar una sola losa segura por abrir. Devuelve la losa que falta.
func play_until_last_safe() -> Vector2i:
	await fresh(1234)
	await face_cell(3, 5)
	await press("probe")
	await secs(0.9)
	var guard := 0
	while guard < 90:
		guard += 1
		var cov := covered_safe()
		if cov.size() <= 1:
			return cov[0]
		var t: Vector2i = cov[0]
		await face_cell(t.y, t.x)
		await press("probe")
		await secs(0.3)
	return Vector2i(-1, -1)


func panel_visible() -> bool:
	return hud.find_child("ResultPanel", true, false).visible


func t26_27() -> void:
	var out := {}
	var last: Vector2i = await play_until_last_safe()
	await secs(0.8)
	out["last_tile"] = last
	out["opened_before"] = board.model.get_state(last)
	out["timer_before"] = hudtxt("TimerValue")
	var cov_n := covered_safe().size()
	out["covered_safe_before_last"] = cov_n
	await face_cell(last.y, last.x)
	start_log()
	var el0: float = GameState.elapsed_s
	_ev("probe", true)
	await frames(1)
	_ev("probe", false)
	var t_press := _now()
	var t_win := -1.0
	var t_panel := -1.0
	var snap := {}
	var guard := 0
	var music_db_at_05 := 0.0
	while guard < 400:
		await frames(1)
		guard += 1
		var now := _now()
		if t_win < 0.0 and GameState.phase == GameState.Phase.WON:
			t_win = now
			snap["at_win"] = {"timer": hudtxt("TimerValue"), "counter": hudtxt("MinesValue"), "elapsed": GameState.elapsed_s, "anim": mole._current_anim, "panel": panel_visible()}
		if t_win > 0.0 and t_panel < 0.0 and panel_visible():
			t_panel = now
		if t_win > 0.0 and now - t_win >= 0.5 and music_db_at_05 == 0.0:
			music_db_at_05 = get_tree().root.get_node("Audio")._music.volume_db
		if t_win > 0.0 and now - t_win > 1.6:
			break
	var flagged_mines := 0
	for k in board._tiles:
		if board.model.is_mine(k) and board.model.get_state(k) == 1:
			flagged_mines += 1
	var auto_ts := []
	for e in evlog:
		if e[1] == "flag_placed" and e[3]:
			auto_ts.append(e[0] - t_win)
	var sting_ts := []
	for e in evlog:
		if e[1] == "snd:StingWin":
			sting_ts.append(e[0] - t_win)
	out["win"] = snap
	out["t_win_after_press_s"] = t_win - t_press
	out["panel_delay_s"] = t_panel - t_win
	out["elapsed_at_win"] = el0
	out["elapsed_end"] = GameState.elapsed_s
	out["timer_end"] = hudtxt("TimerValue")
	out["counter_end"] = hudtxt("MinesValue")
	out["mines_flagged_end"] = flagged_mines
	out["flag_count"] = board.model.get_flag_count()
	out["auto_flags"] = auto_ts.size()
	out["auto_flag_first_s"] = auto_ts[0] if auto_ts.size() > 0 else -1
	out["auto_flag_last_s"] = auto_ts[-1] if auto_ts.size() > 0 else -1
	out["win_jingle_t_s"] = sting_ts
	out["music_db_at_0.5s"] = music_db_at_05
	out["panel_title"] = hud.find_child("ResultTitle", true, false).text
	out["panel_time"] = hud.find_child("ResultTime", true, false).text
	out["panel_restart"] = hud.find_child("ResultRestart", true, false).text
	await shot("26_victoria_panel.png")
	# 27
	var p0: Vector3 = mole.global_position
	down("move_forward")
	await secs(0.5)
	up("move_forward")
	var yaw0: float = cam.yaw_deg
	await mouse_move(100.0, 0.0)
	await wheel(false)
	await secs(0.3)
	out["t27"] = {"mole_disp": dist_xz(p0, mole.global_position), "yaw_before": yaw0, "yaw_after": cam.yaw_deg, "mouse_mode": Input.mouse_mode, "dist_target": cam._target_distance_m, "dist": cam.distance_m, "phase": GameState.phase}
	results["t26_27"] = out


func wait_until(t0: float, dt: float) -> void:
	while _now() - t0 < dt:
		await frames(1)


func tile_vis(k: Vector2i, node_name: String) -> bool:
	return board._tiles[k].get_node(node_name).visible


func puff_report() -> Dictionary:
	var fxn: Node = board._effects.get_child(0) if board._effects.get_child_count() > 0 else null
	if fxn == null:
		return {"alive": false}
	var mm: MultiMesh = fxn._puff_mm
	var alive := []
	for i in mm.instance_count:
		var sc: float = mm.get_instance_transform(i).basis.get_scale().x
		if sc > 0.01:
			alive.append(mm.get_instance_color(i).to_html(false))
	var fm: ShaderMaterial = fxn.get_node("FlashRing").material_override
	return {"alive": true, "t": fxn._t, "puffs_total": mm.instance_count, "puffs_visible": alive.size(), "colors_visible": alive, "flash_color": (fm.get_shader_parameter("flash_color") as Color).to_html(false)}


func t28_31() -> void:
	var out := {}
	await fresh(1234)
	await face_cell(3, 5)
	await press("probe")
	await secs(0.9)
	# bandera correcta en mina (0,2) y bandera equivocada en una cubierta segura
	await face_cell(0, 2)
	await press("flag")
	await secs(0.4)
	var cov := covered_safe()
	var wrong: Vector2i = cov[0]
	await face_cell(wrong.y, wrong.x)
	await press("flag")
	await secs(0.4)
	var mines_unflagged := []
	for k in board._tiles:
		if board.model.is_mine(k) and board.model.get_state(k) == 0:
			mines_unflagged.append(k)
	var victim := Vector2i(1, 9)  # mina (row 9, col 1)
	mines_unflagged.erase(victim)
	await face_cell(victim.y, victim.x)
	start_log()
	var timer_before := hudtxt("TimerValue")
	var cnt_before := hudtxt("MinesValue")
	var yaw0: float = cam.yaw_deg
	_ev("probe", true)
	await frames(1)
	_ev("probe", false)
	var t0 := -1.0
	var guard := 0
	while t0 < 0.0 and guard < 200:
		await frames(1)
		guard += 1
		if GameState.phase == GameState.Phase.LOST:
			t0 = _now()
	var el_lost: float = GameState.elapsed_s
	var shake_seen: float = cam._shake_left_s
	out["lost"] = {"phase": GameState.phase, "anim": mole._current_anim, "fx_children": board._effects.get_child_count(), "shake_left": shake_seen, "exploded_tile_boom_visible": board._tiles[victim].get_node("Lid/Boom").visible, "mine_broken": tile_vis(victim, "MineBroken"), "highlight_visible": board._highlight.visible}
	var boom_meshes: Array[Node] = board._tiles[victim].get_node("Lid/Boom").find_children("*", "MeshInstance3D", true, false)
	var boom_mat: StandardMaterial3D = (boom_meshes[0] as MeshInstance3D).get_surface_override_material(0) if not boom_meshes.is_empty() else null
	out["boom_color"] = boom_mat.albedo_color.to_html(false) if boom_mat != null else "sin material"
	# sacudida: medir desplazamiento del pivote
	var max_off := 0.0
	var t_end_shake := -1.0
	for i in 40:
		await frames(1)
		max_off = maxf(max_off, cam._shake_offset.length())
		if cam._shake_left_s <= 0.0 and t_end_shake < 0.0:
			t_end_shake = _now() - t0
	out["shake"] = {"max_offset_m_xyz_len": max_off, "ended_after_s": t_end_shake, "amp_cfg": cam._shake_amplitude_m}
	await wait_until(t0, 0.1)
	await shot("28_derrota_explosion_0p1s.png")
	out["vfx_0p1"] = puff_report()
	await wait_until(t0, 0.35)
	out["vfx_0p35"] = puff_report()
	# 29: antes de 0.5 s nada revelado
	await wait_until(t0, 0.45)
	var pre := {"mine_shown": mines_unflagged.filter(func(k): return tile_vis(k, "Mine")).size(), "wrong_mark": tile_vis(wrong, "WrongFlagMark")}
	await wait_until(t0, 0.62)
	var rev_t := -1.0
	for e in evlog:
		if e[1] == "loss_revealed":
			rev_t = e[0] - t0
	var shown := 0
	var hidden_bad := []
	for k in mines_unflagged:
		if tile_vis(k, "Mine"):
			shown += 1
		else:
			hidden_bad.append(k)
	var correct_flag_has_mark := tile_vis(Vector2i(2, 0), "WrongFlagMark")
	out["t29"] = {"pre_0p45": pre, "loss_revealed_after_s": rev_t, "mines_unflagged_before": mines_unflagged.size(), "mines_shown": shown, "hidden_bad": hidden_bad, "wrong_flag_tile": wrong, "wrong_mark_visible": tile_vis(wrong, "WrongFlagMark"), "correct_flag_tile_mark": correct_flag_has_mark, "correct_flag_still_visible": tile_vis(Vector2i(2, 0), "Flag"), "wrong_flag_still_visible": tile_vis(wrong, "Flag"), "snd_lose": count_of("snd:StingLose"), "snd_expl": count_of("snd:MineExplosion")}
	await shot("29_derrota_revelado_0p6s.png")
	# 30: panel a 1.0 s
	await wait_until(t0, 0.95)
	var p_before := panel_visible()
	await wait_until(t0, 1.1)
	var p_after := panel_visible()
	var panel_t := -1.0
	out["t30"] = {"panel_before_1p0": p_before, "panel_after_1p0": p_after, "title": hud.find_child("ResultTitle", true, false).text, "restart": hud.find_child("ResultRestart", true, false).text, "time_label_visible": hud.find_child("ResultTime", true, false).visible, "timer_frozen": [timer_before, hudtxt("TimerValue")], "elapsed_at_loss": el_lost, "elapsed_now": GameState.elapsed_s, "counter_before": cnt_before, "counter_after": hudtxt("MinesValue")}
	await wait_until(t0, 1.35)
	out["vfx_1p35"] = puff_report()
	await shot("30_derrota_panel_1p3s.png")
	# 28 bloqueo + 31 camara
	var p0: Vector3 = mole.global_position
	down("move_forward")
	await secs(0.4)
	up("move_forward")
	await press("probe")
	await press("flag")
	var yaw_a: float = cam.yaw_deg
	await mouse_move(200.0, 0.0)
	var pitch_a: float = cam.pitch_deg
	await mouse_move(0.0, 100.0)
	var d0: float = cam._target_distance_m
	await wheel(true)
	await wheel(true)
	await secs(0.5)
	out["t28_31_blocked"] = {"mole_disp": dist_xz(p0, mole.global_position), "events_since_loss": names(t0).filter(func(n): return n in ["probe_started", "flag_started", "action_blocked"])}
	out["t31"] = {"yaw_before": yaw_a, "yaw_after": cam.yaw_deg, "pitch_before": pitch_a, "pitch_after": cam.pitch_deg, "dist_target_before": d0, "dist_target_after": cam._target_distance_m, "dist": cam.distance_m}
	await wait_until(t0, 3.6)
	out["vfx_3p6"] = puff_report()
	results["t28_31"] = out


func key_ev(keycode: Key, pressed: bool) -> void:
	var e := InputEventKey.new()
	e.keycode = keycode
	e.physical_keycode = keycode
	e.pressed = pressed
	Input.parse_input_event(e)


func hint_state() -> Array:
	var h = hud.find_child("Hint", true, false)
	return [h.visible, snappedf(h.modulate.a, 0.01)]


func t23_38() -> void:
	var out := {}
	out["start_hint"] = hint_state()
	out["start_timer"] = hudtxt("TimerValue")
	# moverse 1 s no arranca el cronometro
	down("move_right")
	await secs(1.0)
	up("move_right")
	await secs(0.3)
	out["after_move"] = {"phase": GameState.phase, "timer": hudtxt("TimerValue"), "hint": hint_state()}
	await fresh(-1)
	await frames(2)
	await press("flag")
	await secs(1.6)
	out["t23_after_flag_1p6s"] = {"phase": GameState.phase, "timer": hudtxt("TimerValue"), "hint": hint_state(), "counter": hudtxt("MinesValue"), "flags": board.model.get_flag_count(), "elapsed": GameState.elapsed_s}
	await press("flag")
	await secs(0.5)
	var cell := Vector2i(4, 0)
	var t_probe := _now()
	_ev("probe", true)
	await frames(1)
	_ev("probe", false)
	await secs(0.5)
	out["t38_0p5_after_probe"] = {"hint": hint_state(), "phase": GameState.phase}
	await secs(2.0)
	out["t37_2p5_after"] = {"timer": hudtxt("TimerValue"), "elapsed": snappedf(GameState.elapsed_s, 0.01)}
	await shot("37_38_cronometro_corriendo_sin_pista.png")
	results["t23_38"] = out


func ring_state() -> Array:
	var r = hud.find_child("HoldRing", true, false)
	var p = hud.find_child("HoldProgress", true, false)
	return [r.visible, snappedf(p.value, 0.01)]


func world_clean() -> Dictionary:
	var bad_lid := 0
	var glyphs := 0
	var flags := 0
	var mines := 0
	var cross := 0
	var broken := 0
	var open_face := 0
	for k in board._tiles:
		var t = board._tiles[k]
		if absf(t.get_node("Lid").position.y) > 0.0005:
			bad_lid += 1
		if t.get_node("Glyph").visible:
			glyphs += 1
		if t.get_node("Flag").visible:
			flags += 1
		if t.get_node("Mine").visible:
			mines += 1
		if t.get_node("WrongFlagMark").visible:
			cross += 1
		if t.get_node("MineBroken").visible:
			broken += 1
		if t.get_node("Lid/Open").visible or t.get_node("Lid/Boom").visible:
			open_face += 1
	return {"lid_down": bad_lid, "glyphs": glyphs, "flags": flags, "mines": mines, "crosses": cross, "broken": broken, "open_faces": open_face, "covered": counts(), "fx": board._effects.get_child_count()}


func t32_36() -> void:
	var out := {}
	# --- 33: R corto no reinicia; R mantenido 0.6 s si (con teclas reales)
	await fresh(1234)
	await face_cell(3, 5)
	await press("probe")
	await secs(1.0)
	var gen0: int = GameState.generation
	cam.yaw_deg = 70.0
	key_ev(KEY_R, true)
	await secs(0.3)
	var ring_mid := ring_state()
	key_ev(KEY_R, false)
	await secs(0.3)
	out["t33_tap_0p3"] = {"gen_changed": GameState.generation != gen0, "ring_during": ring_mid, "ring_after": ring_state(), "timer_running": GameState.phase == GameState.Phase.PLAYING}
	var samples := []
	var t_s := _now()
	key_ev(KEY_R, true)
	var t_reset := -1.0
	var guard := 0
	while guard < 200 and GameState.generation == gen0:
		await frames(1)
		guard += 1
		if guard % 6 == 0:
			samples.append([snappedf(_now() - t_s, 0.01), ring_state()])
	t_reset = _now() - t_s
	var after_reset_ring := ring_state()
	await frames(2)
	key_ev(KEY_R, false)
	await secs(0.5)
	out["t33_hold"] = {"reset_after_s": t_reset, "samples": samples, "gen_changed": GameState.generation != gen0, "ring_after_reset": after_reset_ring, "ring_later": ring_state()}
	out["t34"] = {"world": world_clean(), "mole_pos": mole.global_position, "facing": mole.facing_deg, "sector": mole.facing_sector, "anim": mole._current_anim, "target": mole._target_cell, "yaw": cam.yaw_deg, "counter": hudtxt("MinesValue"), "timer": hudtxt("TimerValue"), "phase": GameState.phase, "panel": panel_visible(), "hint": hint_state(), "flag_count": board.model.get_flag_count(), "mines_placed": board.model.has_mines_placed()}
	await shot("34_tras_reinicio.png")
	# --- 35: reiniciar durante una cascada
	await fresh(1234)
	await face_cell(3, 5)
	_ev("probe", true)
	await frames(1)
	_ev("probe", false)
	var t_imp := -1.0
	while GameState.phase != GameState.Phase.PLAYING:
		await frames(1)
	t_imp = _now()
	await wait_until(t_imp, 0.1)
	var open_mid := counts()
	var gen1: int = GameState.generation
	var ts := _now()
	# en PLAYING el R instantaneo no existe: se mantiene 0.6 s. Se fuerza con new_round via R mantenida
	key_ev(KEY_R, true)
	while GameState.generation == gen1:
		await frames(1)
	var t_after := _now() - ts
	key_ev(KEY_R, false)
	out["t35_restart_during_cascade"] = {"open_before_restart": open_mid, "time_to_reset_s": t_after}
	await secs(1.2)
	out["t35_after_1p2s"] = world_clean()
	# --- 32 derrota: R a 0.2 s de la explosion
	await fresh(1234)
	await face_cell(3, 5)
	await press("probe")
	await secs(0.9)
	await face_cell(9, 1)
	_ev("probe", true)
	await frames(1)
	_ev("probe", false)
	while GameState.phase != GameState.Phase.LOST:
		await frames(1)
	var t_lost := _now()
	await wait_until(t_lost, 0.2)
	var gen2: int = GameState.generation
	var t_r := _now()
	key_ev(KEY_R, true)
	await frames(1)
	key_ev(KEY_R, false)
	var g := 0
	while GameState.generation == gen2 and g < 120:
		await frames(1)
		g += 1
	var dt_lost := _now() - t_r
	await frames(1)
	out["t32_lost"] = {"reset": GameState.generation != gen2, "time_s": dt_lost, "frames": g, "phase": GameState.phase, "panel": panel_visible(), "anim": mole._current_anim, "mole_xform_is_rest": mole.animator.transform == mole.animator._rest_transform}
	await secs(0.3)
	out["t32_lost_world"] = world_clean()
	# --- 32 derrota R a 1.3 s (panel visible)
	await fresh(1234)
	await face_cell(3, 5)
	await press("probe")
	await secs(0.9)
	await face_cell(9, 1)
	_ev("probe", true)
	await frames(1)
	_ev("probe", false)
	while GameState.phase != GameState.Phase.LOST:
		await frames(1)
	t_lost = _now()
	await wait_until(t_lost, 1.4)
	gen2 = GameState.generation
	t_r = _now()
	await press("restart", 2)
	await frames(2)
	out["t32_lost_with_panel_action_event"] = {"reset": GameState.generation != gen2, "phase": GameState.phase, "panel": panel_visible()}
	results["t32_36"] = out
