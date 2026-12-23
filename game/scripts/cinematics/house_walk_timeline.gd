@tool
extends RefCounted
## Línea de tiempo pura del paseo (T-628.4a): dado un segundo, dice dónde está cada cosa.
## No guarda estado de reproducción; por eso el vídeo se repite o rebobina sin romperse.
## Los datos van en coordenadas de Blender; todo lo que sale de aquí ya está en las de Godot.

const DATA_PATH := "res://data/cinematics/house_walk.json"
const IDLE_CLIP := &"idle_limp"
## Fase del paso en la que la vara está apoyada donde la deja `idle_limp` (medido en el GLB).
const STOP_PHASE := 0.25
const HEADING_WINDOW := 0.18

var data: Dictionary
var duration: float
var shots: Array
## [{t, id, position, shot}] ordenados por tiempo.
var cues: Array[Dictionary] = []

var _segments: Array[Dictionary] = []
var _oneshots: Array[Dictionary] = []


func _init(path: String = DATA_PATH) -> void:
	data = JSON.parse_string(FileAccess.get_file_as_string(path))
	duration = data["duration"]
	shots = data["shots"]
	for raw: Dictionary in data["actor"]:
		if raw.has("oneshot"):
			_oneshots.append(raw)
		elif raw.has("path"):
			_segments.append(_build_walk(raw))
		else:
			_segments.append(raw)
	_build_cues()


func shot_index(t: float) -> int:
	for i in range(shots.size() - 1, -1, -1):
		if t >= shots[i]["start"]:
			return i
	return 0


# --- Tento ---------------------------------------------------------------------------------

## {visible, position, yaw, clip_a, time_a, clip_b, time_b, weight, speed, walking}
func actor_at(t: float) -> Dictionary:
	var seg := _segment_at(t)
	var state := {
		"visible": seg.get("visible", true), "position": Vector3.ZERO, "yaw": 0.0, "speed": 0.0,
		"clip_a": IDLE_CLIP, "time_a": t, "clip_b": &"", "time_b": 0.0, "weight": 0.0,
	}
	if not state["visible"]:
		return state
	if not seg.has("path"):
		state["position"] = _ground(Vector2(seg["place"][0], seg["place"][1]), seg["z"])
		state["yaw"] = _yaw(Vector2(seg["heading"][0], seg["heading"][1]))
	else:
		var tau := clampf(t - float(seg["t0"]), 0.0, seg["time"])
		var d := _distance(seg, tau)
		var ahead := _point(seg, d + HEADING_WINDOW) - _point(seg, d - HEADING_WINDOW)
		state["position"] = _ground(_point(seg, d), seg["z"])
		state["yaw"] = _yaw(ahead)
		var clip: Dictionary = data["clips"][seg["clip"]]
		state["clip_b"] = StringName(seg["clip"])
		state["time_b"] = fposmod(_phase(seg, d), 1.0)  # el director lo pasa a segundos
		state["weight"] = _walk_weight(seg, tau)
		state["speed"] = _speed(seg, tau) if t < float(seg["t0"]) + float(seg["time"]) else 0.0
		state["stride"] = clip["stride"]
	for shot: Dictionary in _oneshots:
		var local := t - float(shot["t0"])
		var length: float = data["clips"][shot["oneshot"]]["length"]
		if local >= 0.0 and local < length:
			state["clip_b"] = StringName(shot["oneshot"])
			state["time_b"] = local / length
			state["weight"] = minf(smoothstep(0.0, shot["blend_in"], local), smoothstep(0.0, shot["blend_out"], length - local))
	return state


func _segment_at(t: float) -> Dictionary:
	for i in range(_segments.size() - 1, -1, -1):
		if t >= _segments[i]["t0"]:
			return _segments[i]
	return _segments[0]


func _build_walk(raw: Dictionary) -> Dictionary:
	var seg := raw.duplicate()
	var points := PackedVector2Array()
	for p: Array in raw["path"]:
		points.append(Vector2(p[0], p[1]))
	for pass_index in 4:
		points = _chaikin(points)
	var lengths := PackedFloat32Array([0.0])
	for i in range(1, points.size()):
		lengths.append(lengths[i - 1] + points[i].distance_to(points[i - 1]))
	seg["points"] = points
	seg["lengths"] = lengths
	seg["length"] = lengths[lengths.size() - 1]
	seg["ramp_in"] = raw.get("ramp_in", 0.25)
	seg["ramp_out"] = raw.get("ramp_out", 0.25)
	seg["time"] = seg["length"] / float(raw["speed"]) + (seg["ramp_in"] + seg["ramp_out"]) * 0.5
	return seg


static func _chaikin(points: PackedVector2Array) -> PackedVector2Array:
	var out := PackedVector2Array([points[0]])
	for i in points.size() - 1:
		out.append(points[i].lerp(points[i + 1], 0.25))
		out.append(points[i].lerp(points[i + 1], 0.75))
	out.append(points[points.size() - 1])
	return out


static func _point(seg: Dictionary, d: float) -> Vector2:
	var lengths: PackedFloat32Array = seg["lengths"]
	var points: PackedVector2Array = seg["points"]
	var dd := clampf(d, 0.0, seg["length"])
	var i := clampi(lengths.bsearch(dd), 1, lengths.size() - 1)
	return points[i - 1].lerp(points[i], inverse_lerp(lengths[i - 1], lengths[i], dd))


static func _distance(seg: Dictionary, tau: float) -> float:
	var v: float = seg["speed"]
	var ramp_in: float = seg["ramp_in"]
	var ramp_out: float = seg["ramp_out"]
	var left: float = seg["time"] - tau
	if tau < ramp_in:
		return v * tau * tau / (2.0 * ramp_in)
	if left < ramp_out:
		return seg["length"] - v * left * left / (2.0 * ramp_out)
	return v * (tau - ramp_in * 0.5)


static func _speed(seg: Dictionary, tau: float) -> float:
	var up := 1.0 if seg["ramp_in"] <= 0.0 else clampf(tau / seg["ramp_in"], 0.0, 1.0)
	var down := 1.0 if seg["ramp_out"] <= 0.0 else clampf((seg["time"] - tau) / seg["ramp_out"], 0.0, 1.0)
	return seg["speed"] * minf(up, down)


static func _walk_weight(seg: Dictionary, tau: float) -> float:
	return smoothstep(0.0, 1.0, _speed(seg, tau) / float(seg["speed"]))


func _phase(seg: Dictionary, d: float) -> float:
	return STOP_PHASE - (seg["length"] - d) / float(data["clips"][seg["clip"]]["stride"])


static func _ground(p: Vector2, z: float) -> Vector3:
	return Vector3(p.x, z, -p.y)


## El modelo mira a +Z; dirección en planta de Blender.
static func _yaw(dir: Vector2) -> float:
	return atan2(dir.x, -dir.y)


# --- Cámara --------------------------------------------------------------------------------

## {position, look, fov}
func camera_at(t: float) -> Dictionary:
	var shot: Dictionary = shots[shot_index(t)]
	var anchor := _smooth_anchor(t, shot)
	var times := PackedFloat32Array()
	var positions := PackedVector3Array()
	var looks := PackedVector3Array()
	for key: Dictionary in shot["camera"]:
		times.append(key["t"])
		positions.append(_resolve(key, "pos", anchor))
		looks.append(_resolve(key, "look", anchor))
	return {
		"position": _pchip(times, positions, t),
		"look": _pchip(times, looks, t),
		"fov": rad_to_deg(2.0 * atan(10.125 / float(shot["lens"]))),  # negativo de 36 x 20,25 mm
	}


func exposure_at(t: float) -> float:
	var keys: Array = shots[shot_index(t)]["exposure"]
	for i in range(1, keys.size()):
		if t < keys[i][0]:
			return lerpf(keys[i - 1][1], keys[i][1], smoothstep(keys[i - 1][0], keys[i][0], t))
	return keys[keys.size() - 1][1]


## Posición de Tento promediada, sin salirse del plano: el seguimiento arranca y frena blando.
func _smooth_anchor(t: float, shot: Dictionary) -> Vector3:
	var sum := Vector3.ZERO
	for i in 17:
		var sample_t := clampf(t - 0.6 + 0.05 * i, shot["start"], float(shot["end"]) - 0.001)
		sum += actor_at(sample_t)["position"]
	return sum / 17.0


static func _resolve(key: Dictionary, field: String, anchor: Vector3) -> Vector3:
	var relative := key.has(field + "_rel")
	var v: Array = key[field + "_rel"] if relative else key[field]
	var p := Vector3(v[0], v[2], -float(v[1]))
	return p + anchor if relative else p


## Interpolación cúbica monótona por componente: continua en velocidad y sin rebotes.
static func _pchip(times: PackedFloat32Array, values: PackedVector3Array, t: float) -> Vector3:
	var last := times.size() - 1
	if last == 0 or t <= times[0]:
		return values[0]
	if t >= times[last]:
		return values[last]
	var i := 0
	while t >= times[i + 1]:
		i += 1
	var h := times[i + 1] - times[i]
	return _hermite(values[i], values[i + 1], _tangent(times, values, i) * h, _tangent(times, values, i + 1) * h, (t - times[i]) / h)


static func _hermite(a: Vector3, b: Vector3, ta: Vector3, tb: Vector3, s: float) -> Vector3:
	var s2 := s * s
	var s3 := s2 * s
	return a * (2.0 * s3 - 3.0 * s2 + 1.0) + ta * (s3 - 2.0 * s2 + s) + b * (3.0 * s2 - 2.0 * s3) + tb * (s3 - s2)


static func _tangent(times: PackedFloat32Array, values: PackedVector3Array, i: int) -> Vector3:
	if i == 0 or i == times.size() - 1:
		return Vector3.ZERO
	var before := (values[i] - values[i - 1]) / (times[i] - times[i - 1])
	var after := (values[i + 1] - values[i]) / (times[i + 1] - times[i])
	var out := Vector3.ZERO
	for axis in 3:
		if before[axis] * after[axis] > 0.0:
			out[axis] = 2.0 * before[axis] * after[axis] / (before[axis] + after[axis])
	return out


# --- Puerta, luces y avisos ----------------------------------------------------------------

func door_angle_at(t: float) -> float:
	var angle: float = data["door"][0]["from"]
	for move: Dictionary in data["door"]:
		if t >= move["t0"]:
			angle = lerpf(move["from"], move["to"], smoothstep(move["t0"], move["t1"], t))
	return angle


## Nivel 0..1 de una fuente de luz.
func source_level_at(id: String, t: float) -> float:
	if not data["sources"].has(id):
		return 1.0
	var levels: Array = data["sources"][id]["levels"]
	if t <= levels[0][0]:
		return levels[0][1]
	for i in range(1, levels.size()):
		if t < levels[i][0]:
			return lerpf(levels[i - 1][1], levels[i][1], inverse_lerp(levels[i - 1][0], levels[i][0], t))
	return levels[levels.size() - 1][1]


## Los cristales de la ventana del recibidor solo existen en los planos de fachada.
func source_visible_at(id: String, t: float) -> bool:
	var source: Dictionary = data["sources"].get(id, {})
	return not source.has("shots") or source["shots"].has(shots[shot_index(t)]["id"])


func _build_cues() -> void:
	for i in _segments.size():
		var seg := _segments[i]
		if seg.has("path"):
			var limit: float = _segments[i + 1]["t0"] if i + 1 < _segments.size() else duration
			_add_step_cues(seg, minf(limit, shots[shot_index(seg["t0"])]["end"]))
	for shot: Dictionary in _oneshots:
		var marks: Dictionary = data["clips"][shot["oneshot"]]["marks"]
		for id: String in marks:
			_add_actor_cue(float(shot["t0"]) + float(marks[id]), id)
	for move: Dictionary in data["door"]:
		_add_cue(move["t0"], move["cue_start"], "Door_Main")
		_add_cue(move["t1"], move["cue_end"], "Door_Main")
	for id: String in data["sources"]:
		for cue: Array in data["sources"][id]["cues"]:
			_add_cue(cue[0], cue[1], "Source_" + id)
	cues.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a["t"] < b["t"])


func _add_step_cues(seg: Dictionary, limit: float) -> void:
	var clip: Dictionary = data["clips"][seg["clip"]]
	for id: String in clip["marks"]:
		var d: float = seg["length"] - (STOP_PHASE - float(clip["marks"][id])) * float(clip["stride"])
		while d > seg["length"]:
			d -= clip["stride"]
		while d >= 0.0:
			var tau := _time_for(seg, d)
			if _walk_weight(seg, tau) >= 0.5 and float(seg["t0"]) + tau < limit:
				_add_actor_cue(float(seg["t0"]) + tau, id)
			d -= clip["stride"]


static func _time_for(seg: Dictionary, d: float) -> float:
	var low := 0.0
	var high: float = seg["time"]
	for i in 24:
		var mid := (low + high) * 0.5
		if _distance(seg, mid) < d:
			low = mid
		else:
			high = mid
	return high


func _add_actor_cue(t: float, id: String) -> void:
	var state := actor_at(t)
	var offset: Array = data["cue_offsets"][id]
	var local := Vector3(offset[0], 0.0, offset[1])
	cues.append({"t": t, "id": StringName(id), "node": "", "position": state["position"] + local.rotated(Vector3.UP, state["yaw"])})


func _add_cue(t: float, id: String, node: String) -> void:
	cues.append({"t": t, "id": StringName(id), "node": node, "position": Vector3.ZERO})
