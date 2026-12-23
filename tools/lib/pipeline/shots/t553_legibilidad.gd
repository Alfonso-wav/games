extends RefCounted
## T-553: mide la legibilidad de la sala a camara de juego. Solo captura y mide: no cambia luz ni escenas (corre sobre la copia de godot_shoot).
## 3 encuadres: A = camara real del rig (rumbo, 45 grados, ~10 m), B = cerca (6 m, 30 grados), C = lejos (14 m, 70 grados).
## Por encuadre mide L* (CIELAB sobre el pixel sRGB de la captura final, con postproceso) de:
##   - losas jugables (rejilla de puntos sobre la cara superior, centro 70 %): media y percentiles p5/p50/p95; y subconjunto a <= 6 m de Tento;
##   - bordes de casilla: banda de junta (95-100 % del semilado) frente al borde interior (70-85 %): dL* y razon de contraste WCAG;
##   - silueta de Tento: rectangulo de pantalla de su AABB (media/p95) frente al anillo de fondo inmediato (dL*, contraste);
##   - lata 0417 (solo A, en el cobro con la tapa abierta): media/p95 frente al anillo de fondo.
## Reentrante. Un comando (raiz del repo), JSON en $T553_JSON o junto a las capturas:
##   T553_JSON=./game/tests/captures/T-553/metrics.json CONTACT_SHEET_IMPORT=1 python tools/lib/pipeline/contact_sheet.py game/tests/captures/T-553_contact "v=@tools/lib/pipeline/shots/t553_legibilidad.gd" --cols 2

const JSON_DEFAULT: String = "./game/tests/captures/T-553/metrics.json"
const FRAMES: Array = [["A_game", 0.0, 0.0], ["B_close", 6.0, 30.0], ["C_far", 14.0, 70.0]]
const COVERED_TOP_Y: float = 0.05


func _lstar(c: Color) -> float:
	var r: float = _lin(c.r)
	var g: float = _lin(c.g)
	var b: float = _lin(c.b)
	var y: float = 0.2126 * r + 0.7152 * g + 0.0722 * b
	return 116.0 * pow(y, 1.0 / 3.0) - 16.0 if y > 0.008856 else 903.3 * y


func _lin(v: float) -> float:
	return v / 12.92 if v <= 0.04045 else pow((v + 0.055) / 1.055, 2.4)


func _stats(vals: Array) -> Dictionary:
	if vals.is_empty():
		return {"n": 0}
	var a: PackedFloat32Array = PackedFloat32Array(vals)
	a.sort()
	var s: float = 0.0
	for v: float in a:
		s += v
	var n: int = a.size()
	return {"n": n, "mean": snappedf(s / n, 0.01), "p5": snappedf(a[int(floor(0.05 * (n - 1)))], 0.01),
		"p50": snappedf(a[int(floor(0.5 * (n - 1)))], 0.01), "p95": snappedf(a[int(floor(0.95 * (n - 1)))], 0.01),
		"max": snappedf(a[n - 1], 0.01), "frac_L_lt_12": snappedf(float(a.bsearch(12.0)) / n, 0.003)}


## Razon de contraste WCAG entre dos L* medios (via luminancia Y de CIELAB).
func _wcag(l1: float, l2: float) -> float:
	var y1: float = pow((l1 + 16.0) / 116.0, 3.0) if l1 > 8.0 else l1 / 903.3
	var y2: float = pow((l2 + 16.0) / 116.0, 3.0) if l2 > 8.0 else l2 / 903.3
	return snappedf((maxf(y1, y2) + 0.05) / (minf(y1, y2) + 0.05), 0.01)


## T-556: rayo camara->punto; true si algo (muro, tapa) lo tapa antes. Sin espacio fisico (null) no filtra.
var _space: PhysicsDirectSpaceState3D = null


func _occluded(cam: Camera3D, p: Vector3) -> bool:
	if _space == null:
		return false
	var q := PhysicsRayQueryParameters3D.create(cam.global_position, p)
	var hit: Dictionary = _space.intersect_ray(q)
	return not hit.is_empty() and (hit["position"] as Vector3).distance_to(p) > 0.12


func _px(img: Image, cam: Camera3D, p: Vector3) -> float:
	if cam.is_position_behind(p):
		return NAN
	if _occluded(cam, p):
		return NAN
	var s: Vector2 = cam.unproject_position(p)
	if s.x < 0 or s.y < 0 or s.x >= img.get_width() or s.y >= img.get_height():
		return NAN
	return _lstar(img.get_pixel(int(s.x), int(s.y)))


func _rect(cam: Camera3D, a: AABB, img: Image, grow: float) -> Rect2i:
	var mn := Vector2(1e9, 1e9)
	var mx := Vector2(-1e9, -1e9)
	for i: int in 8:
		var p: Vector3 = a.position + a.size * Vector3(i & 1, (i >> 1) & 1, (i >> 2) & 1)
		if cam.is_position_behind(p):
			continue
		var s: Vector2 = cam.unproject_position(p)
		mn = mn.min(s)
		mx = mx.max(s)
	var w: float = mx.x - mn.x
	var h: float = mx.y - mn.y
	mn -= Vector2(w, h) * grow
	mx += Vector2(w, h) * grow
	var x0: int = clampi(int(mn.x), 0, img.get_width() - 1)
	var y0: int = clampi(int(mn.y), 0, img.get_height() - 1)
	var x1: int = clampi(int(mx.x), 0, img.get_width())
	var y1: int = clampi(int(mx.y), 0, img.get_height())
	return Rect2i(x0, y0, maxi(x1 - x0, 0), maxi(y1 - y0, 0))


func _aabb(n: Node3D) -> AABB:
	var out := AABB()
	var first := true
	for m in n.find_children("*", "MeshInstance3D", true, false):
		var mi: MeshInstance3D = m
		if not mi.is_visible_in_tree():
			continue
		var a: AABB = mi.global_transform * mi.get_aabb()
		out = a if first else out.merge(a)
		first = false
	return out


## Silueta (rect interior) frente al anillo de fondo (rect ampliado un 35 % menos el interior).
func _silhouette(img: Image, cam: Camera3D, a: AABB) -> Dictionary:
	var inner: Rect2i = _rect(cam, a, img, 0.0)
	var outer: Rect2i = _rect(cam, a, img, 0.35)
	var vin: Array = []
	var vout: Array = []
	for y: int in range(outer.position.y, outer.end.y):
		for x: int in range(outer.position.x, outer.end.x):
			var l: float = _lstar(img.get_pixel(x, y))
			if inner.has_point(Vector2i(x, y)):
				vin.append(l)
			else:
				vout.append(l)
	var si: Dictionary = _stats(vin)
	var so: Dictionary = _stats(vout)
	if si.get("n", 0) == 0 or so.get("n", 0) == 0:
		return {"inner": si, "ring": so}
	return {"rect": [inner.position.x, inner.position.y, inner.end.x, inner.end.y], "inner": si, "ring": so,
		"dL_mean": snappedf(float(si["mean"]) - float(so["mean"]), 0.01), "dL_p95_vs_ring_mean": snappedf(float(si["p95"]) - float(so["mean"]), 0.01),
		"wcag_mean": _wcag(float(si["mean"]), float(so["mean"])), "wcag_p95": _wcag(float(si["p95"]), float(so["mean"]))}


func run(runner: SceneTree, main: Node, out_dir: String) -> void:
	var gs: Node = runner.root.get_node("GameState")
	var mole: Node3D = main.get_node("World/Mole")
	var rig: Node = main.get_node("World/CameraRig")
	var board: Board = main.find_children("*", "Board", true, false)[0]
	var dirs: Array = main.find_children("*", "CineDirector", true, false)
	if not dirs.is_empty() and dirs[0].state != dirs[0].State.DONE:
		dirs[0]._end_opening()
		dirs[0]._finish()
	await runner.seconds(0.5)
	if gs.is_paused:
		gs.set_paused(false)
	gs.config.debug_seed = 11
	gs.new_round()
	await runner.seconds(1.5)
	var meta: Dictionary = {"frames": []}
	# Estado de postproceso/entorno (lectura, para el informe)
	for we: Node in main.find_children("*", "WorldEnvironment", true, false):
		var env: Environment = (we as WorldEnvironment).environment
		if env != null:
			meta["env"] = {"tonemap_mode": env.tonemap_mode, "exposure": env.tonemap_exposure, "agx_contrast": env.tonemap_agx_contrast,
				"ambient_energy": env.ambient_light_energy, "ambient_color": env.ambient_light_color.to_html(), "glow": env.glow_enabled,
				"fog": env.volumetric_fog_enabled, "ssao": env.ssao_enabled, "adjustment": env.adjustment_enabled}
	var game_cam: Camera3D = rig._camera
	var target: Vector3 = mole.global_position + Vector3.UP * 0.5
	var fwd: Vector3 = -game_cam.global_transform.basis.z
	var hflat: Vector3 = Vector3(fwd.x, 0.0, fwd.z).normalized()
	var cam := Camera3D.new()
	main.add_child(cam)
	if OS.get_environment("T553_NOOCC") == "":
		_space = (main as Node3D).get_world_3d().direct_space_state if main is Node3D else null
	cam.fov = game_cam.fov
	cam.near = game_cam.near
	cam.far = game_cam.far
	meta["game_cam"] = {"fov": game_cam.fov, "dist_to_mole": snappedf(game_cam.global_position.distance_to(mole.global_position), 0.01),
		"pitch_deg": snappedf(rad_to_deg(asin(clampf(-fwd.y, -1.0, 1.0))), 0.1)}
	var half: float = board.geometry.tile_size * 0.5
	var own_cam: Camera3D = cam
	for fr: Array in FRAMES:
		var name: String = String(fr[0])
		if float(fr[1]) == 0.0:
			game_cam.make_current()
			cam.current = false
			await runner.shot(name, 3)
			cam.global_transform = game_cam.global_transform
			# T-574: en A se proyecta con la camara de juego; la camara auxiliar proyectaba mal (puntos desplazados) y medias de tapas daban ~1. T553_OWNCAM=1 vuelve al metodo anterior.
			if OS.get_environment("T553_OWNCAM") == "":
				cam = game_cam
		else:
			cam = own_cam
			var d: float = float(fr[1])
			var p: float = deg_to_rad(float(fr[2]))
			cam.global_position = target - hflat * cos(p) * d + Vector3.UP * sin(p) * d
			cam.look_at(target, Vector3.UP)
			cam.make_current()
			await runner.shot(name, 3)
		var img: Image = runner.root.get_texture().get_image()
		var all_l: Array = []
		var near_l: Array = []
		var inner_l: Array = []
		var seam_l: Array = []
		var tiles: int = 0
		for cell: Vector2i in board._tiles:
			var t: Node3D = board._tiles[cell]
			var c: Vector3 = Vector3(t.global_position.x, COVERED_TOP_Y, t.global_position.z)
			var seen: bool = false
			var near: bool = c.distance_to(mole.global_position) <= 6.0
			for ix: int in 7:
				for iz: int in 7:
					var u: float = (float(ix) / 6.0 * 2.0 - 1.0) * 0.7 * half
					var v: float = (float(iz) / 6.0 * 2.0 - 1.0) * 0.7 * half
					var l: float = _px(img, cam, c + Vector3(u, 0, v))
					if not is_nan(l):
						all_l.append(l)
						seen = true
						if near:
							near_l.append(l)
			# junta: puntos en el borde (95-100 %) frente al interior proximo (70-85 %), mismos lados
			for k: int in 8:
				var s: float = (float(k) / 7.0 * 2.0 - 1.0) * 0.8 * half
				for side: Vector2 in [Vector2(1, 0), Vector2(-1, 0), Vector2(0, 1), Vector2(0, -1)]:
					var along: Vector2 = Vector2(side.y, side.x).abs() * s
					var pe: Vector3 = c + Vector3(side.x * 0.975 * half + along.x, 0, side.y * 0.975 * half + along.y)
					var pi: Vector3 = c + Vector3(side.x * 0.775 * half + along.x, 0, side.y * 0.775 * half + along.y)
					var le: float = _px(img, cam, pe)
					var li: float = _px(img, cam, pi)
					if not is_nan(le) and not is_nan(li):
						seam_l.append(le)
						inner_l.append(li)
			if seen:
				tiles += 1
		var row: Dictionary = {"name": name, "tiles_visible": tiles, "tiles_L": _stats(all_l), "tiles_near_6m_L": _stats(near_l)}
		var sm: Dictionary = _stats(seam_l)
		var im: Dictionary = _stats(inner_l)
		if sm.get("n", 0) > 0:
			row["seam_L"] = sm
			row["edge_inner_L"] = im
			row["edge_dL_mean"] = snappedf(float(sm["mean"]) - float(im["mean"]), 0.01)
			row["edge_wcag"] = _wcag(float(sm["mean"]), float(im["mean"]))
		row["tento"] = _silhouette(img, cam, _aabb(mole))
		row["image_L"] = _stats(_whole(img))
		meta["frames"].append(row)
		print("T553 ", name, " tiles=", row["tiles_L"], " near=", row["tiles_near_6m_L"], " edge_dL=", row.get("edge_dL_mean"), " tento=", row["tento"].get("dL_mean"))
	# Lata 0417 en el cobro, camara de juego (A)
	var cs: Node = mole.can_scene
	UserPrefs.set_bool(UserPrefs.SECTION_PROGRESS, UserPrefs.KEY_CHIP_SHOWN, false)
	var dir: Vector3 = BoardGeometry.heading_to_direction(0.0)
	var ok: bool = cs.start(mole.global_position, dir)
	var guard: int = 0
	while cs._pay_t < 0.0 and guard < 3000:
		await runner.frames(1)
		guard += 1
	var can_rows: Array = []
	for tt: float in [0.315, 0.46]:
		cs.set_physics_process(false)
		guard = 0
		while cs._t < cs._pay_t + tt - 0.0001 and guard < 1500:
			cs.step(1.0 / 60.0)
			guard += 1
		var can: Node3D = cs.hook.get_node_or_null("Can0417") if cs.hook != null else null
		if can == null:
			continue
		var ctr: Vector3 = can.global_position + Vector3.UP * 0.09
		for fr2: Array in [["A_game", 0.0, 0.0], ["B_close", 6.0, 30.0]]:
			if float(fr2[1]) == 0.0:
				cam.global_transform = game_cam.global_transform
			else:
				var d2: float = float(fr2[1])
				var p2: float = deg_to_rad(float(fr2[2]))
				cam.global_position = ctr - hflat * cos(p2) * d2 + Vector3.UP * sin(p2) * d2
				cam.look_at(ctr, Vector3.UP)
			cam.make_current()
			await runner.shot("can_%s_t%d" % [fr2[0], int(tt * 1000)], 3)
			var img2: Image = runner.root.get_texture().get_image()
			var r: Dictionary = _silhouette(img2, cam, _aabb(can))
			r["frame"] = fr2[0]
			r["t_after_pay"] = tt
			r["dist_cam_m"] = snappedf(cam.global_position.distance_to(can.global_position), 0.01)
			can_rows.append(r)
			print("T553 can ", fr2[0], " t=", tt, " inner=", r.get("inner"), " dL=", r.get("dL_mean"))
	meta["can_started"] = ok
	meta["can"] = can_rows
	var path: String = OS.get_environment("T553_JSON")
	if path == "":
		path = JSON_DEFAULT
	DirAccess.make_dir_recursive_absolute(path.get_base_dir())
	var f: FileAccess = FileAccess.open(path, FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify(meta, "  ", true, true) + "\n")
		f.close()
	else:
		var f2: FileAccess = FileAccess.open(out_dir.path_join("metrics.json"), FileAccess.WRITE)
		if f2 != null:
			f2.store_string(JSON.stringify(meta, "  ", true, true) + "\n")
			f2.close()
	print("T553 json=", path)
	cs.reset()
	await runner.frames(3)
	cam.current = false
	game_cam.make_current()
	cam.queue_free()


func _whole(img: Image) -> Array:
	var out: Array = []
	for y: int in range(0, img.get_height(), 4):
		for x: int in range(0, img.get_width(), 4):
			out.append(_lstar(img.get_pixel(x, y)))
	return out
