extends Node
## Grabador de QA (T-155d): muestrea por frame de física. No es un test (no empieza por test_).
var rows: Array = []
var label: String = ""
var steps: Array = []
var m
var an
var sk
var rec_bones: bool = false
var bonerows: Array = []
var bus_idx: int = 0
var t0: float = 0.0


func setup(mole, skel, bus: String) -> void:
	m = mole
	an = mole.animator
	sk = skel
	bus_idx = AudioServer.get_bus_index(bus)
	an.footstep.connect(_on_step)
	t0 = Time.get_ticks_msec() / 1000.0


func _on_step(foot, gait) -> void:
	steps.append([Time.get_ticks_msec() / 1000.0 - t0, foot, gait, label, Audio.orox_step_plays.duplicate()])


func _physics_process(_delta: float) -> void:
	var v: float = Vector2(m.velocity.x, m.velocity.z).length()
	var t: float = Time.get_ticks_msec() / 1000.0 - t0
	rows.append([t, v, an.get_run_weight(), an.get_move_phase(), an.is_moving(), label,
		AudioServer.get_bus_peak_volume_left_db(bus_idx, 0), AudioServer.get_bus_peak_volume_right_db(bus_idx, 0)])
	if rec_bones:
		var q: Array = []
		for i in sk.get_bone_count():
			q.append(sk.get_bone_pose_rotation(i))
		bonerows.append([t, q])


## Mediana de la velocidad de las filas con la etiqueta, descartando los primeros skip_s s.
func stat(lbl: String, skip_s: float) -> Dictionary:
	var vs: Array = []
	var rw: Array = []
	var first: float = -1.0
	for r in rows:
		if r[5] != lbl:
			continue
		if first < 0.0:
			first = r[0]
		if r[0] - first < skip_s:
			continue
		vs.append(r[1])
		rw.append(r[2])
	vs.sort()
	rw.sort()
	if vs.is_empty():
		return {}
	return {"n": vs.size(), "med": vs[vs.size() / 2], "min": vs[0], "max": vs[vs.size() - 1], "rw_med": rw[rw.size() / 2]}


func peaks(lbl: String) -> Dictionary:
	var mx: float = -200.0
	var vals: Array = []
	for r in rows:
		if r[5] == lbl:
			mx = maxf(mx, maxf(r[6], r[7]))
			vals.append(maxf(r[6], r[7]))
	vals.sort()
	return {"n": vals.size(), "max": mx, "p90": vals[int(vals.size() * 0.9)] if vals.size() > 0 else -200.0}
