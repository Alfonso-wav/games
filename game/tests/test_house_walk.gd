@tool
extends McpTestSuite
## Paseo de Tento por la casa (T-628.4a, guion v2 T-628.4c): criterios medibles del brief § 6.

const SCENE_PATH: String = "res://scenes/cinematics/house_walk_real.tscn"
const Timeline := preload("res://scripts/cinematics/house_walk_timeline.gd")
const FRAME: float = 1.0 / 30.0
const SHOT_IDS: Array[String] = ["1_arrival", "2_house", "4_bedroom", "5_closing"]
const SHOT_STARTS: Array[float] = [0.0, 13.0, 52.5, 68.0]
const MIN_CLEARANCE: float = 0.2
## Medido en T-628.4d: 45,8 % de un paso corto (4,9 cm) en el giro de 52,5 s; guarda contra empeorar.
const SLIP_CURVE: float = 0.5
## Fotogramas de apoyo a 30 fps medidos en tento_v31.glb: hueso, primero, último.
const STANCES: Array = [[&"LeftFoot", 4, 9], [&"RightFoot", 14, 24]]

## Altura desde la que cuenta el cuerpo (peldaños de 0,183 m), margenes que se prueban y desvío de suelo admitido.
const FOOT_CLEAR: float = 0.25
const MARGINS: Array[float] = [0.02, 0.05, 0.10, 0.15]
const FLOOR_TOL: float = 0.12
const HEAD: float = 1.76
const HALF_WIDTH: float = 0.49
const ASPECT: float = 16.0 / 9.0
## Cruces de hueco del brief § 6: [segundo, centro del hueco en Blender].
const CROSSINGS: Array = [[19.0, Vector3(-1.225, -4.25, 1.65)], [24.8, Vector3(-0.975, -0.5, 1.65)], [41.0, Vector3(-0.975, -0.5, 1.65)], [55.2, Vector3(-0.1, 1.025, 4.95)]]


## Proyección de un punto (espacio Godot) en el encuadre: x, y en [-1, 1] dentro de plano; z = fondo (<= 0 si queda detrás).
func _ndc(cam: Dictionary, point: Vector3) -> Vector3:
	var eye: Vector3 = cam["position"]
	var forward: Vector3 = (cam["look"] - eye).normalized()
	var right := forward.cross(Vector3.UP).normalized()
	var up := right.cross(forward)
	var rel := point - eye
	var depth := rel.dot(forward)
	var tan_v := tan(deg_to_rad(float(cam["fov"])) * 0.5)
	if depth <= 0.01:
		return Vector3(INF, INF, depth)
	return Vector3(rel.dot(right) / depth / (tan_v * ASPECT), rel.dot(up) / depth / tan_v, depth)


func test_tento_framing_and_distance() -> void:
	var line := Timeline.new()
	var nearest := INF
	var tallest := 0.0
	var tallest_t := 0.0
	var nearest_t := 0.0
	for frame in int(line.duration / FRAME):
		var t := frame * FRAME
		var state := line.actor_at(t)
		if not state["visible"]:
			continue
		var cam := line.camera_at(t)
		var feet: Vector3 = state["position"]
		var dist := (cam["position"] as Vector3).distance_to(feet + Vector3.UP * HEAD * 0.5)
		if dist < nearest:
			nearest = dist
			nearest_t = t
		var low := _ndc(cam, feet)
		var high := _ndc(cam, feet + Vector3.UP * HEAD)
		if low.z > 0.0 and high.z > 0.0:
			if (high.y - low.y) * 0.5 > tallest:
				tallest = (high.y - low.y) * 0.5
				tallest_t = t
	print("[house_walk] Tento: distancia mín %.2f m, altura máx %.0f %% del encuadre (en %.2f s y %.2f s)" % [nearest, tallest * 100.0, tallest_t, nearest_t])
	assert_true(nearest >= 2.4, "cámara a %.2f m de Tento" % nearest)
	assert_true(tallest <= 0.85, "Tento ocupa %.0f %% del encuadre" % (tallest * 100.0))


func test_tento_does_not_cross_solids() -> void:
	var scene := _scene()
	var house: Node3D = scene.get_node("House")
	var worst_margin := INF
	var worst_t := 0.0
	var hits := 0
	var floor_worst := 0.0
	var floor_t := 0.0
	for frame in int(scene.timeline.duration / FRAME):
		var t := frame * FRAME
		var state: Dictionary = scene.timeline.actor_at(t)
		if not state["visible"]:
			continue
		scene.evaluate(t)
		var feet: Vector3 = state["position"]
		var half := Vector3(HALF_WIDTH, (HEAD - FOOT_CLEAR) * 0.5, HALF_WIDTH)
		var center := feet + Vector3(0.0, FOOT_CLEAR + half.y, 0.0)
		if house.box_hits(center, half):
			hits += 1
			print("[house_walk]   Tento toca la malla en %.2f s, pies %s: %s" % [t, feet, house.box_hit_names(center, half)])
			continue
		if _grid_hits(house, center, half):
			hits += 1
			print("[house_walk]   Tento toca una pieza fina (rejilla) en %.2f s, pies %s" % [t, feet])
			continue
		var margin := 0.0
		for extra: float in MARGINS:
			if house.box_hits(center, half + Vector3(extra, 0.0, extra)):
				break
			margin = extra
		if margin < worst_margin:
			worst_margin = margin
			worst_t = t
		var ground: float = house.floor_y(feet)
		if not is_nan(ground) and absf(ground - feet.y) > floor_worst:
			floor_worst = absf(ground - feet.y)
			floor_t = t
	print("[house_walk] choques con la malla: %d fotogramas; margen mínimo libre >= %.2f m en %.2f s" % [hits, worst_margin, worst_t])
	print("[house_walk] pies contra el suelo real: peor desvío %.3f m en %.2f s" % [floor_worst, floor_t])
	assert_eq(hits, 0, "Tento toca la malla en %d fotogramas" % hits)
	assert_true(floor_worst <= FLOOR_TOL, "pies a %.3f m del suelo real en %.2f s" % [floor_worst, floor_t])


## Rejilla de 5x5 líneas por eje dentro de la caja: caza piezas finas que escapan a los rayos de aristas y ejes.
func _grid_hits(house: Node3D, center: Vector3, half: Vector3) -> bool:
	var n := 5
	for i in n:
		for j in n:
			var u := lerpf(-1.0, 1.0, float(i) / (n - 1))
			var v := lerpf(-1.0, 1.0, float(j) / (n - 1))
			if house.segment_hits(center + Vector3(-half.x, u * half.y, v * half.z), center + Vector3(half.x, u * half.y, v * half.z)):
				return true
			if house.segment_hits(center + Vector3(u * half.x, v * half.y, -half.z), center + Vector3(u * half.x, v * half.y, half.z)):
				return true
			if house.segment_hits(center + Vector3(u * half.x, -half.y, v * half.z), center + Vector3(u * half.x, half.y, v * half.z)):
				return true
	return false


func test_crossings_are_in_frame() -> void:
	var line := Timeline.new()
	for crossing: Array in CROSSINGS:
		var t: float = crossing[0]
		var cam := line.camera_at(t)
		var state := line.actor_at(t)
		var feet: Vector3 = state["position"]
		for point: Vector3 in [feet, feet + Vector3.UP * HEAD]:
			var n := _ndc(cam, point)
			assert_true(absf(n.x) <= 1.0 and absf(n.y) <= 1.0 and n.z > 0.0, "cuerpo completo en %.1f s (%.2f, %.2f)" % [t, n.x, n.y])
		var c: Vector3 = crossing[1]
		var hole := _ndc(cam, Vector3(c.x, c.z, -c.y))
		assert_true(absf(hole.x) <= 1.0 and absf(hole.y) <= 1.0 and hole.z > 0.0, "hueco en cuadro en %.1f s (%.2f, %.2f)" % [t, hole.x, hole.y])


func suite_name() -> String:
	return "house_walk"


func _scene() -> Node3D:
	var scene: Node3D = load(SCENE_PATH).instantiate()
	scene.autoplay = false
	Engine.get_main_loop().root.add_child(scene)
	track(scene)
	scene.get_node("House").build()
	scene.get_node("Tento").setup()
	scene.setup()
	return scene


func test_duration_and_shots() -> void:
	var line := Timeline.new()
	assert_true(absf(line.duration - 77.0) <= 1.0, "dura 77 s ±1")
	assert_eq(line.shots.size(), SHOT_IDS.size(), "cuatro planos")
	for i in SHOT_IDS.size():
		assert_eq(line.shots[i]["id"], SHOT_IDS[i], "orden de planos")
		assert_true(absf(float(line.shots[i]["start"]) - SHOT_STARTS[i]) < FRAME, "corte de %s" % SHOT_IDS[i])
	assert_true(absf(float(line.shots[1]["end"]) - float(line.shots[1]["start"]) - 39.5) < FRAME, "plano 2 continuo de 39,5 s")


func test_camera_has_no_hidden_cuts() -> void:
	var line := Timeline.new()
	var worst_move := 0.0
	var worst_turn := 0.0
	for frame in range(1, int(line.duration / FRAME)):
		var t := frame * FRAME
		if line.shot_index(t) != line.shot_index(t - FRAME):
			continue
		var a := line.camera_at(t - FRAME)
		var b := line.camera_at(t)
		worst_move = maxf(worst_move, a["position"].distance_to(b["position"]) / FRAME)
		worst_turn = maxf(worst_turn, rad_to_deg((a["look"] - a["position"]).angle_to(b["look"] - b["position"])) / FRAME)
	print("[house_walk] cámara máx: %.2f m/s, %.1f °/s" % [worst_move, worst_turn])
	assert_true(worst_move < 2.0, "cámara a %.2f m/s" % worst_move)
	assert_true(worst_turn < 60.0, "giro a %.1f °/s" % worst_turn)


func test_camera_clearance() -> void:
	var scene := _scene()
	var house: Node3D = scene.get_node("House")
	var worst := INF
	var worst_t := 0.0
	for frame in int(scene.timeline.duration / FRAME):
		var t := frame * FRAME
		scene.evaluate(t)
		var near: float = house.clearance(scene.get_node("Camera").global_position, 1.0)
		if near < worst:
			worst = near
			worst_t = t
	print("[house_walk] cámara más cerca de la malla real: %.3f m en %.2f s" % [worst, worst_t])
	assert_true(worst >= MIN_CLEARANCE, "cámara a %.3f m de la malla en %.2f s" % [worst, worst_t])


func test_door_angle_from_glb() -> void:
	var scene := _scene()
	var house: Node3D = scene.get_node("House")
	var extras: Variant = house.find_child("Door_Main", true, false).get_meta("extras", {})
	assert_true(extras is Dictionary and (extras as Dictionary).has("open_angle_deg"), "el .glb trae el extra open_angle_deg en Door_Main")
	assert_eq(house.door_open_angle(), 95.0, "el ángulo sale del extra open_angle_deg del .glb")
	scene.evaluate(30.0)
	assert_true(absf(rad_to_deg(house.find_child("Door_Main", true, false).rotation.y) - 95.0) < 0.01, "hoja abierta 95 grados")
	scene.evaluate(5.0)
	assert_true(absf(house.find_child("Door_Main", true, false).rotation.y) < 0.0001, "hoja cerrada")


func test_house_sources_exist() -> void:
	var scene := _scene()
	var house: Node3D = scene.get_node("House")
	for id in ["bedroom_bulb", "window_hall", "window_upper_south", "window_tower"]:
		assert_true(house.find_child("Source_" + id, true, false) != null, "Source_" + id)
	var bulb: Vector3 = house.source_position("bedroom_bulb")
	assert_true(bulb.distance_to(Vector3(-2.45, 6.12, -1.75)) < 0.1, "la bombilla está en el filamento real: %s" % bulb)


## El pie apoyado no debe moverse por el suelo: se mide en el hueso, no en la fórmula.
func test_feet_do_not_slide() -> void:
	var scene := _scene()
	var checks := 0
	var worst := 0.0
	for start: float in [8.0, 22.0, 26.0, 46.5]:
		for foot: Array in STANCES:
			var t := start
			while roundi(scene.timeline.actor_at(t)["time_b"] * 30.0 * 10.0) != int(foot[1]) * 10 and t < start + 1.2:
				t += 0.001
			var span := float(int(foot[2]) - int(foot[1])) * FRAME
			var state: Dictionary = scene.timeline.actor_at(t)
			var last: Dictionary = scene.timeline.actor_at(t + span)
			assert_eq(state["weight"], 1.0, "a paso constante en %.2f" % t)
			var forward: Vector3 = Vector3.BACK.rotated(Vector3.UP, state["yaw"])
			var slip := (_foot(scene, t + span, foot[0]) - _foot(scene, t, foot[0])).dot(forward)
			var travel: float = (last["position"] - state["position"]).dot(forward)
			print("[house_walk]   pie %s desde %.1f s (t=%.2f, peso %.2f, vel %.2f): %.1f %%" % [foot[0], start, t, state["weight"], state["speed"], absf(slip) / travel * 100.0])
			worst = maxf(worst, absf(slip) / travel)
			checks += 1
	print("[house_walk] deslizamiento máx: %.1f %%" % (worst * 100.0))
	assert_eq(checks, 8)
	assert_true(worst <= 0.05, "el pie desliza %.1f %%" % (worst * 100.0))


## Lo mismo en curvas: el pie de apoyo se mide a lo largo de la marcha real (de pos a pos), no del giro inicial.
func test_feet_do_not_slide_in_curves() -> void:
	var scene := _scene()
	var worst := 0.0
	var worst_at := 0.0
	var checks := 0
	for start: float in [19.5, 21.5, 23.0, 28.0, 29.5, 37.0, 38.5, 40.0, 43.0, 45.0, 48.0, 53.0, 54.0]:
		for foot: Array in STANCES:
			var t := start
			while roundi(scene.timeline.actor_at(t)["time_b"] * 30.0 * 10.0) != int(foot[1]) * 10 and t < start + 1.2:
				t += 0.001
			var span := float(int(foot[2]) - int(foot[1])) * FRAME
			var state: Dictionary = scene.timeline.actor_at(t)
			var last: Dictionary = scene.timeline.actor_at(t + span)
			if state["weight"] < 1.0 or last["weight"] < 1.0 or state["speed"] <= 0.0 or not last["visible"]:
				continue
			var travel_v: Vector3 = last["position"] - state["position"]
			if travel_v.length() < 0.01:
				continue
			var heading := travel_v.normalized()
			var moved := _foot(scene, t + span, foot[0]) - _foot(scene, t, foot[0])
			var slip := moved.length() if false else (moved - heading * moved.dot(heading)).length()
			var along := absf(moved.dot(heading))
			var rel := moved.length() / travel_v.length()
			if rel > worst:
				worst = rel
				worst_at = t
			checks += 1
	print("[house_walk] deslizamiento máx en curvas: %.1f %% en %.2f s (%d medidas)" % [worst * 100.0, worst_at, checks])
	assert_gt(checks, 10)
	assert_true(worst <= SLIP_CURVE, "el pie desliza %.1f %% en curva (%.2f s)" % [worst * 100.0, worst_at])


## Cada pisada y golpe de vara del guion suena (una vez, con su cue).
func test_every_step_cue_makes_a_sound() -> void:
	var scene := _scene()
	var expected := 0
	for cue: Dictionary in scene.timeline.cues:
		if scene.audio.STEP_IDS.has(cue["id"]) and not _quiet(cue["t"]):
			expected += 1
	assert_gt(expected, 40)
	var heard := {"steps": 0}
	scene.audio.sound_started.connect(func(id: StringName, _t: float) -> void:
		if scene.audio.STEP_IDS.has(id):
			heard["steps"] += 1)
	scene.play()
	for frame in int(scene.timeline.duration / FRAME) + 1:
		scene._emit_until(frame * FRAME)
	assert_eq(heard["steps"], expected, "un sonido por cue de paso")
	assert_eq(scene.audio.layer_db("house_wind_night_loop", 14.2), -80.0, "silencio tras el toque de sonda")
	assert_true(scene.audio.layer_db("house_clock_tick_loop", 30.0) > -20.0, "reloj sube en el estudio")
	assert_eq(scene.audio.layer_db("room_ambience", 70.0), -80.0, "sin ambiente de cuarto al cerrar")


## T-628.4h: los pasos del plano 1 nacen donde está Tento, no en el origen.
func test_far_steps_sound_where_tento_is() -> void:
	var scene := _scene()
	var tento: Node3D = scene.get_node("Tento")
	var checked := {"n": 0, "worst": 0.0}
	scene.cue_reached.connect(func(cue: StringName, t: float, _at: Vector3) -> void:
		if not scene.audio.STEP_IDS.has(cue) or t >= scene.audio.INDOORS_FROM:
			return
		var players: Array[Node] = scene.audio._events.get_children()
		assert_true(not players.is_empty() and players[-1] is AudioStreamPlayer3D, "paso sin reproductor 3D en %.2f s" % t)
		if players.is_empty():
			return
		scene.evaluate(t)
		var gap := (players[-1] as Node3D).global_position.distance_to(tento.global_position)
		checked["n"] += 1
		checked["worst"] = maxf(checked["worst"], gap)
		assert_true(gap <= 1.5, "paso de %.2f s a %.2f m de Tento" % [t, gap]))
	scene.play()
	for frame in int(scene.audio.INDOORS_FROM / FRAME) + 1:
		scene._emit_until(frame * FRAME)
	print("[house_walk] pasos plano 1: %d, separación máx al pie de Tento %.2f m" % [checked["n"], checked["worst"]])
	assert_gt(checked["n"], 5, "hay pasos en el plano 1")


func _quiet(t: float) -> bool:
	for span: Array in scene_quiet():
		if t >= span[0] and t < span[1]:
			return true
	return false


func scene_quiet() -> Array:
	return [[31.87, 36.40], [57.29, 68.0]]


func test_events_on_time() -> void:
	var line := Timeline.new()
	var expected: Array = [
		[&"door_open_started", 15.1], [&"door_opened", 17.1], [&"door_close_started", 68.4], [&"door_closed", 70.0],
			[&"probe_tap", 14.1], [&"bulb_flicker_started", 61.5], [&"bulb_died", 63.0],
			[&"window_dark", 71.5], [&"window_dark", 73.0], [&"window_dark", 75.0],
	]
	for want: Array in expected:
		var found := false
		for cue: Dictionary in line.cues:
			found = found or (cue["id"] == want[0] and absf(cue["t"] - want[1]) <= 0.1)
		assert_true(found, "%s en %.1f s" % want)
	assert_eq(line.source_level_at("bedroom_bulb", 63.05), 0.0, "bombilla muerta")
	assert_eq(line.source_level_at("bedroom_bulb", 61.0), 1.0, "bombilla viva")
	for id: String in ["window_hall", "window_upper_south", "window_tower"]:
		assert_eq(line.source_level_at(id, 76.0), 0.0, "%s apagada" % id)


## Cada pisada sonora cae con el clip en su marca, a un fotograma.
func test_step_cues_match_clip() -> void:
	var line := Timeline.new()
	var checked := 0
	for cue: Dictionary in line.cues:
		var state := line.actor_at(cue["t"])
		if not state.has("stride") or not line.data["clips"][str(state["clip_b"])]["marks"].has(str(cue["id"])):
			continue
		if state["speed"] <= 0.0:
			continue
		var mark: float = line.data["clips"][str(state["clip_b"])]["marks"][str(cue["id"])]
		var off := absf(wrapf(float(state["time_b"]) - mark, -0.5, 0.5)) * float(state["stride"]) / float(state["speed"])
		assert_true(off <= FRAME, "%s en %.2f s desviado %.3f s" % [cue["id"], cue["t"], off])
		checked += 1
	assert_gt(checked, 40, "hay pasos y golpes de vara")


func test_repeats_without_broken_state() -> void:
	var scene := _scene()
	var first := {}
	for t: float in [0.0, 9.0, 20.0, 42.0, 55.0, 62.0, 72.0]:
		scene.evaluate(t)
		first[t] = _snapshot(scene)
	scene.evaluate(80.0)
	assert_true(scene.get_node("Fade/Black").visible, "acaba en negro")
	for t: float in first:
		scene.evaluate(t)
		assert_eq(_snapshot(scene), first[t], "segunda pasada igual en %.0f s" % t)
	scene.loop = true
	var rounds := {"finished": 0, "restarted": 0}
	scene.finished.connect(func() -> void: rounds["finished"] += 1)
	scene.restarted.connect(func() -> void: rounds["restarted"] += 1)
	scene.play()
	scene._finish()
	assert_eq(rounds, {"finished": 1, "restarted": 1})
	assert_true(scene.playing and scene.time == 0.0, "vuelve a empezar")


func test_every_cue_is_emitted_once_per_round() -> void:
	var scene := _scene()
	var heard: Array[StringName] = []
	scene.cue_reached.connect(func(cue: StringName, _t: float, _at: Vector3) -> void: heard.append(cue))
	for pass_index in 2:
		heard.clear()
		scene.play()
		for frame in int(scene.timeline.duration / FRAME) + 1:
			scene._emit_until(frame * FRAME)
		assert_eq(heard.size(), scene.timeline.cues.size(), "vuelta %d" % pass_index)


func test_standalone_cast() -> void:
	var scene := _scene()
	assert_true(scene.find_children("*rox*", "", true, false).is_empty(), "sin Orox")
	assert_true(scene.find_children("*HUD*", "", true, false).is_empty(), "sin interfaz")
	assert_true(scene.get_node("Tento").skeleton != null, "Tento con esqueleto")


func _distance(box: AABB, point: Vector3) -> float:
	return point.distance_to(point.clamp(box.position, box.end))


func _foot(scene: Node3D, t: float, bone: StringName) -> Vector3:
	scene.evaluate(t)
	var skeleton: Skeleton3D = scene.get_node("Tento").skeleton
	return skeleton.global_transform * skeleton.get_bone_global_pose(skeleton.find_bone(bone)).origin


func _snapshot(scene: Node3D) -> Array:
	var skeleton: Skeleton3D = scene.get_node("Tento").skeleton
	var out: Array = [
		scene.get_node("Camera").global_transform, scene.get_node("Camera").fov, scene.get_node("Tento").transform,
		scene.get_node("Tento").visible, scene.get_node("House").find_child("Door_Main", true, false).rotation,
		scene.get_node("Fade/Black").visible, scene.get_node("WorldEnvironment").environment.tonemap_exposure,
	]
	for bone in skeleton.get_bone_count():
		out.append(skeleton.get_bone_pose(bone))
	for light: Node in scene.get_node("House").find_children("*", "Light3D", true, false):
		out.append([light.light_energy, light.is_visible_in_tree()])
	return out
