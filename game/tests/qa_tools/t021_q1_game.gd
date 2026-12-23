extends "res://tests/qa_tools/qa_driver.gd"
## T-021.Q1 (Chema): partida completa por script (victoria, derrota, reinicio) con los clips
## provisionales. Se lanza sin await desde game_eval (L-026) y deja el resultado en `results`.

func _safe_covered() -> Array:
	var a := []
	for k in board._tiles:
		if not board.model.is_mine(k) and board.model.get_state(k) != 2:
			a.append(k)
	return a


func _anim_info() -> Dictionary:
	return {"phase": GameState.phase, "anim": str(mole._current_anim), "gen": GameState.generation}


func play() -> void:
	var out := {}
	results["out"] = out
	# --- victoria
	await fresh(1234)
	out["start"] = _anim_info()
	# andar y correr un poco antes (clips reales walk/run) y luego sondear
	tp(1, 4)
	await down("move_right", 1.0)
	await secs(0.5)
	out["run_anim"] = str(mole._current_anim)
	await up("move_right")
	await secs(0.4)
	await face_cell(3, 5)
	await press("probe")
	await secs(1.0)
	out["after_first_probe"] = _anim_info()
	var guard := 0
	while GameState.phase == GameState.Phase.PLAYING and guard < 120:
		var todo := _safe_covered()
		if todo.is_empty():
			break
		var c: Vector2i = todo[0]
		# Vector2i del tablero: x = col, y = row (como mine_set()).
		await face_cell(c.y, c.x)
		await press("probe")
		await secs(0.4)
		guard += 1
	await secs(0.8)
	out["win_probes"] = guard
	out["won"] = _anim_info()
	out["won_covered_safe"] = _safe_covered().size()
	await secs(1.0)
	out["won_after_1s"] = _anim_info()
	var g0: int = GameState.generation
	await press("restart", 2)
	await frames(3)
	out["after_restart_win"] = _anim_info()
	out["restart_win_reset"] = GameState.generation != g0
	# --- derrota
	await fresh(1234)
	await face_cell(3, 5)
	await press("probe")
	await secs(1.0)
	var mines := mine_set()
	var m: Array = mines[0]  # [row, col]
	out["mine_target"] = m
	await face_cell(m[0], m[1])
	_ev("probe", true)
	await frames(1)
	_ev("probe", false)
	guard = 0
	while GameState.phase != GameState.Phase.LOST and guard < 240:
		await frames(1)
		guard += 1
	await secs(1.2)
	out["lost"] = _anim_info()
	await secs(0.5)
	out["lost_after_2s"] = _anim_info()
	g0 = GameState.generation
	await press("restart", 2)
	await frames(3)
	out["after_restart_lost"] = _anim_info()
	out["restart_lost_reset"] = GameState.generation != g0
	# --- partida nueva tras reinicios: sondeo normal
	await face_cell(3, 5)
	await press("probe")
	await secs(1.0)
	out["third_game"] = _anim_info()
	out["done"] = true
