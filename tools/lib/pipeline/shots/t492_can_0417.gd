extends RefCounted
## T-492: lata can_0417 en el cobro, con la tapa ABIERTA. Sustituye a t483 (tiempos fijos que caian fuera de la ventana de la tapa).
## La tapa actua en [pay_t + can_creak_delay_s, + can_lid_open_s] (tento_can_scene._apply_can_pose, pico en el centro),
## asi que los tiempos se miden RELATIVOS a cs._pay_t y se leen de la escena (no se fijan a mano).
## Sin luz anadida: solo la luz real. Guarda metricas en JSON: rotacion X de la tapa y luminancia media/p95
## (Rec.709 sobre el valor codificado sRGB 0-255, escala 0-100) de la lata y del gancho (rectangulo de pantalla de su AABB).
## Un solo comando (raiz del repo):
##   CONTACT_SHEET_IMPORT=1 python tools/lib/pipeline/contact_sheet.py game/tests/captures/T-492_can_0417 "v=@tools/lib/pipeline/shots/t492_can_0417.gd" --cols 3
## El JSON sale en game/tests/captures/T-492_can_0417/metrics.json (o en $T492_JSON si esta definida).

const JSON_DEFAULT: String = "./game/tests/captures/T-492_can_0417/metrics.json"
## [nombre, segundos tras el cobro, vista]. Vistas: "q" 3/4 cercana, "f" frontal cercana y alta (mira dentro de la tapa),
## "l" lee la etiqueta 0417 (Blender -Y = +Z glTF; en escena queda a contraluz, se mira desde -Z; confirmar sentido en la hoja), "s" lo mismo desde el lado +X (solapa 26-38 grados).
const SHOTS: Array = [
	["01_pre_creak_q", 0.05, "q"],
	["02_open_q", 0.2275, "q"],
	["03_peak_q", 0.315, "q"],
	["04_peak_front", 0.315, "f"],
	["05_closing_q", 0.40, "q"],
	["06_after_q", 0.46, "q"],
	["07_label_0417", 0.46, "l"],
	["08_label_seam", 0.46, "s"],
]


func run(runner: SceneTree, main: Node, out_dir: String) -> void:
	var gs: Node = runner.root.get_node("GameState")
	var mole: Node3D = main.get_node("World/Mole")
	var rig: Node = main.get_node("World/CameraRig")
	var dirs: Array = main.find_children("*", "CineDirector", true, false)
	if not dirs.is_empty() and dirs[0].state != dirs[0].State.DONE:
		dirs[0]._end_opening()
		dirs[0]._finish()
	await runner.seconds(0.5)
	if gs.is_paused:
		gs.set_paused(false)
	gs.config.debug_seed = 11
	gs.new_round()
	await runner.frames(10)
	var cs: Node = mole.can_scene
	UserPrefs.set_bool(UserPrefs.SECTION_PROGRESS, UserPrefs.KEY_CHIP_SHOWN, false)
	var dir: Vector3 = BoardGeometry.heading_to_direction(0.0)
	var ok: bool = cs.start(mole.global_position, dir)
	print("T492 start=", ok)
	var right: Vector3 = dir.cross(Vector3.UP)
	var cam := Camera3D.new()
	main.add_child(cam)
	cam.fov = 35.0
	var rows: Array = []
	var meta: Dictionary = {"start": ok, "can_lid_open_deg": cs.can_lid_open_deg, "can_creak_delay_s": cs.can_creak_delay_s,
		"can_lid_open_s": cs.can_lid_open_s}
	# esperar al cobro
	var guard: int = 0
	while cs._pay_t < 0.0 and guard < 3000:
		await runner.frames(1)
		guard += 1
	meta["pay_t"] = cs._pay_t
	meta["lid_found"] = cs._lid_node != null
	print("T492 pay_t=", cs._pay_t, " lid=", cs._lid_node != null, " lid_open_deg=", cs.can_lid_open_deg)
	for sh: Array in SHOTS:
		var target_t: float = cs._pay_t + float(sh[1])
		# reloj congelado: se avanza a mano en pasos de 1/60 s para clavar el tiempo (el reloj real va a saltos)
		cs.set_physics_process(false)
		guard = 0
		while cs._t < target_t - 0.0001 and guard < 1500:
			cs.step(1.0 / 60.0)
			guard += 1
		var h: Node3D = cs.hook
		var can: Node3D = h.get_node_or_null("Can0417") if h != null else null
		if can == null:
			print("T492 sin lata en ", sh[0])
			continue
		var c: Vector3 = can.global_position + Vector3.UP * 0.09
		if String(sh[2]) == "f":
			cam.global_position = c + dir * 0.32 + Vector3.UP * 0.22
		elif String(sh[2]) == "l" or String(sh[2]) == "s":
			var zb: Vector3 = can.global_transform.basis.z.normalized()  # T-498: etiqueta en +Z local (mira a Tento); antes -Z (dorso)
			#  # T-492: +Z queda a contraluz (silueta); la lata se ve legible desde -Z
			var xb: Vector3 = can.global_transform.basis.x.normalized()
			var ang: float = deg_to_rad(32.0)
			var v: Vector3 = zb if String(sh[2]) == "l" else (zb * cos(ang) + xb * sin(ang))
			cam.global_position = c + v * 0.34 - Vector3.UP * 0.02
		else:
			cam.global_position = c + right * -0.18 + dir * 0.50 + Vector3.UP * 0.10
		cam.look_at(c, Vector3.UP)
		cam.make_current()
		var lid_before: float = rad_to_deg(cs._lid_node.rotation.x) if cs._lid_node != null else NAN
		await runner.shot(String(sh[0]), 2)
		var lid_after: float = rad_to_deg(cs._lid_node.rotation.x) if cs._lid_node != null else NAN
		var img: Image = runner.root.get_texture().get_image()
		var row: Dictionary = {"name": sh[0], "view": sh[2], "t_after_pay_target": sh[1], "t_real": cs._t, "t_after_pay_real": cs._t - cs._pay_t,
			"lid_rot_x_deg_before_shot": lid_before, "lid_rot_x_deg_after_shot": lid_after}
		row["can"] = _lum(img, cam, _aabb(can, null))
		var hook_aabb: AABB = _aabb(h, can)
		row["hook"] = _lum(img, cam, hook_aabb) if hook_aabb.size != Vector3.ZERO else {}
		rows.append(row)
		print("T492 ", sh[0], " lid_x=", snappedf(lid_after, 0.01), " can_lum=", row["can"], " hook_lum=", row["hook"])
	meta["shots"] = rows
	var path: String = OS.get_environment("T492_JSON")  # T-498: usar T492_JSON=ruta para fijar la salida
	if path == "":
		path = "./game/tests/captures/T-498_can_0417/metrics.json"  # T-498: ya no pisa T-492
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
	print("T492 json=", path)
	cs.reset()
	await runner.frames(3)
	cam.current = false
	rig._camera.make_current()
	cam.queue_free()


## Luminancia (Rec.709 sobre el valor codificado, 0-100) de los pixeles del rectangulo de pantalla de un AABB.
## Incluye el fondo dentro del rectangulo; mide tambien la fraccion de pixeles con L>5 para distinguir lata de fondo.
func _lum(img: Image, cam: Camera3D, a: AABB) -> Dictionary:
	var mn := Vector2(1e9, 1e9)
	var mx := Vector2(-1e9, -1e9)
	for i: int in 8:
		var p: Vector3 = a.position + a.size * Vector3(i & 1, (i >> 1) & 1, (i >> 2) & 1)
		if cam.is_position_behind(p):
			continue
		var s: Vector2 = cam.unproject_position(p)
		mn = mn.min(s)
		mx = mx.max(s)
	var x0: int = clampi(int(floor(mn.x)), 0, img.get_width() - 1)
	var y0: int = clampi(int(floor(mn.y)), 0, img.get_height() - 1)
	var x1: int = clampi(int(ceil(mx.x)), 0, img.get_width())
	var y1: int = clampi(int(ceil(mx.y)), 0, img.get_height())
	var vals: PackedFloat32Array = PackedFloat32Array()
	for y: int in range(y0, y1):
		for x: int in range(x0, x1):
			var col: Color = img.get_pixel(x, y)
			vals.append((0.2126 * col.r + 0.7152 * col.g + 0.0722 * col.b) * 100.0)
	if vals.is_empty():
		return {"rect": [x0, y0, x1, y1], "n": 0}
	vals.sort()
	var sum: float = 0.0
	var above: int = 0
	for v: float in vals:
		sum += v
		if v > 5.0:
			above += 1
	return {"rect": [x0, y0, x1, y1], "n": vals.size(), "mean": snappedf(sum / vals.size(), 0.01),
		"p95": snappedf(vals[int(floor(0.95 * (vals.size() - 1)))], 0.01), "max": snappedf(vals[vals.size() - 1], 0.01),
		"frac_over5": snappedf(float(above) / vals.size(), 0.001)}


## AABB global de los meshes de n; si skip != null se excluye ese subarbol (para medir el gancho sin la lata).
func _aabb(n: Node3D, skip: Node) -> AABB:
	var out := AABB()
	var first := true
	for m in n.find_children("*", "MeshInstance3D", true, false):
		var mi: MeshInstance3D = m
		if skip != null and (skip == mi or skip.is_ancestor_of(mi)):
			continue
		var a: AABB = mi.global_transform * mi.get_aabb()
		out = a if first else out.merge(a)
		first = false
	return out
