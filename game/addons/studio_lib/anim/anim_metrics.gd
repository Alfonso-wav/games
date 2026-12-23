class_name AnimMetrics
extends RefCounted
## Métricas de calidad de animación esquelética (criterios Q1, Q2, Q4, Q5 y Q8 de T-019 §5).
## Genérica: no conoce ningún personaje. Los huesos y umbrales llegan por parámetro.
##
## Uso en juego (muestreo en vivo; para 120 Hz exactos, Engine.physics_ticks_per_second = 120):
##     var metrics := AnimMetrics.new(PackedStringArray(["foot.L", "foot.R", "hips"]))
##     # en _physics_process:  metrics.capture(skeleton, tiempo_s)
##     var json := metrics.to_json({"feet": ["foot.L", "foot.R"], "hips": "hips"})
## Uso sin escena (clip in place a una velocidad de prueba, 120 Hz deterministas):
##     metrics.sample_animation(anim, skeleton, Transform3D.IDENTITY, Vector3(0, 0, -1.2))
##
## Esquema del JSON (schema_version 1; la versión bpy, tools/lib/blender/anim_metrics.py, devuelve
## exactamente las mismas claves). Cada métrica lleva "evaluated" (bool) y "pass" (bool, o null si
## no se evaluó; en ese caso "reason" dice por qué):
##   tool, schema_version, engine, sample_rate_hz, frames, duration_s, pass (AND de las evaluadas)
##   q1_foot_skate:      threshold_m, max_skate_m, feet{<hueso>: contacts, max_skate_m, contact_ratio}
##   q2_speed_error:     threshold, real_mps, implied_mps, error
##   q4_hip_curve:       bone, cycle_s, minima, maxima, amplitude_m, min_amplitude_m,
##                       down_after_contact_s, down_phase_of_step
##   q5_loop_continuity: threshold_deg, max_deg, worst_bone, compared_times_s[2]
##   q8_timing:          tolerance_s, markers{<nombre>: bone, expected_s, measured_s, error_s, pass}
##
## Definiciones (las mismas en las dos versiones):
## - Apoyo de un pie: frames con altura ≤ mínimo + contact_height_tolerance_m y velocidad XZ en
##   mundo ≤ contact_max_speed_mps, en tramos de al menos min_contact_frames. Q1 = desplazamiento
##   XZ máximo respecto al primer frame del tramo. Un pie sin ningún apoyo es fallo.
## - Q2: en los apoyos, velocidad del pie respecto a la raíz (la que «empuja» el clip) frente a la
##   velocidad real de la raíz. error = |implícita − real| / real.
## - Q4: curva Y de la cadera en un ciclo (cycle_s o, si es 0, la media entre inicios de apoyo del
##   primer pie). Mínimos y máximos por cruces de la media con histéresis. Amplitud = máx − mín.
## - Q5: ángulo entre la rotación local de cada hueso en el primer frame y en el último (o en el
##   frame a loop_length_s del primero).
## - Q8: instante del pico de velocidad (respecto a la raíz) de un punto del hueso
##   (hueso * offset), medido desde el primer frame, frente al esperado ± marker_tolerance_s.

const SCHEMA_VERSION := 1
const DEFAULT_SAMPLE_RATE_HZ := 120.0
const DEFAULT_CONFIG := {
	"feet": [],
	"contact_height_tolerance_m": 0.02,
	"contact_max_speed_mps": 0.5,
	"min_contact_frames": 3,
	"skate_max_m": 0.02,
	"speed_error_max": 0.05,
	"min_moving_speed_mps": 0.05,
	"hips": "",
	"cycle_s": 0.0,
	"hip_extrema_per_cycle": 2,
	"hip_min_amplitude_m": 0.03,
	"hip_hysteresis_ratio": 0.1,
	"loop_bones": [],
	"loop_length_s": 0.0,
	"loop_max_deg": 0.5,
	"markers": [],
	"marker_tolerance_s": 1.0 / 30.0,
}
const _ROUND := 0.0001

var sample_rate_hz: float

var _requested_bones: PackedStringArray
var _bone_index: Dictionary = {}  # String -> int (índice en el Skeleton3D capturado)
var _times := PackedFloat64Array()
var _root := PackedVector3Array()
var _world: Dictionary = {}  # String -> Array[Transform3D] (pose global del hueso en mundo)
var _local_rot: Dictionary = {}  # String -> Array[Quaternion] (rotación local de la pose)


## bone_names vacío = todos los huesos del esqueleto en la primera captura.
## Una instancia mide un solo Skeleton3D; para otro, crear otra o llamar a clear().
func _init(bone_names: PackedStringArray = PackedStringArray(), rate_hz: float = DEFAULT_SAMPLE_RATE_HZ) -> void:
	_requested_bones = bone_names
	sample_rate_hz = rate_hz


func clear() -> void:
	_bone_index.clear()
	_times.clear()
	_root.clear()
	_world.clear()
	_local_rot.clear()


func get_frame_count() -> int:
	return _times.size()


func get_duration_s() -> float:
	return _times[_times.size() - 1] - _times[0] if _times.size() > 1 else 0.0


func get_bone_names() -> PackedStringArray:
	return PackedStringArray(_bone_index.keys())


## Captura un frame usando la transformación global del esqueleto (o la local si no está en árbol).
func capture(skeleton: Skeleton3D, time_s: float) -> void:
	var root_world: Transform3D = skeleton.global_transform if skeleton.is_inside_tree() else skeleton.transform
	capture_with_root(skeleton, time_s, root_world)


## Captura un frame con una transformación de raíz dada (la del esqueleto en el mundo).
## Dentro del árbol usa get_bone_global_pose (incluye los SkeletonModifier3D); fuera del árbol el
## motor no recalcula la pose global, así que se compone desde las poses locales.
func capture_with_root(skeleton: Skeleton3D, time_s: float, root_world: Transform3D) -> void:
	_capture_frame(skeleton, time_s, root_world, not skeleton.is_inside_tree())


## Evalúa las pistas de hueso (posición, rotación y escala 3D) de un clip sobre el esqueleto, sin
## AnimationPlayer, de 0 a anim.length (ambos incluidos) a sample_rate_hz. La raíz avanza a
## root_velocity desde root_start: así se mide un clip in place a la velocidad de juego.
## Las pistas se emparejan por nombre de hueso (subnombre de la ruta). Devuelve los frames añadidos.
func sample_animation(anim: Animation, skeleton: Skeleton3D, root_start: Transform3D, root_velocity: Vector3) -> int:
	var tracks: Array[Vector3i] = []  # x = pista, y = tipo, z = hueso
	for track: int in anim.get_track_count():
		var track_type: int = anim.track_get_type(track)
		if track_type != Animation.TYPE_POSITION_3D and track_type != Animation.TYPE_ROTATION_3D \
				and track_type != Animation.TYPE_SCALE_3D:
			continue
		var bone: int = skeleton.find_bone(anim.track_get_path(track).get_concatenated_subnames())
		if bone >= 0:
			tracks.append(Vector3i(track, track_type, bone))
	if tracks.is_empty():
		push_warning("AnimMetrics.sample_animation: '%s' no tiene pistas de hueso de este esqueleto" % anim.resource_name)
	skeleton.reset_bone_poses()
	var step: float = 1.0 / sample_rate_hz
	var times: Array[float] = []
	var frame := 0
	while frame * step < anim.length - 1e-6:
		times.append(frame * step)
		frame += 1
	times.append(anim.length)
	for t: float in times:
		for tr: Vector3i in tracks:
			match tr.y:
				Animation.TYPE_POSITION_3D:
					skeleton.set_bone_pose_position(tr.z, anim.position_track_interpolate(tr.x, t))
				Animation.TYPE_ROTATION_3D:
					skeleton.set_bone_pose_rotation(tr.z, anim.rotation_track_interpolate(tr.x, t))
				Animation.TYPE_SCALE_3D:
					skeleton.set_bone_pose_scale(tr.z, anim.scale_track_interpolate(tr.x, t))
		_capture_frame(skeleton, t, Transform3D(root_start.basis, root_start.origin + root_velocity * t), true)
	return times.size()


## Calcula las métricas. config sobrescribe DEFAULT_CONFIG (ver claves arriba). Las métricas sin
## los datos necesarios (por ejemplo sin "hips") salen con evaluated = false.
func analyze(config: Dictionary = {}) -> Dictionary:
	var c: Dictionary = DEFAULT_CONFIG.duplicate(true)
	c.merge(config, true)
	var result := {
		"tool": "anim_metrics",
		"schema_version": SCHEMA_VERSION,
		"engine": "godot",
		"sample_rate_hz": sample_rate_hz,
		"frames": get_frame_count(),
		"duration_s": _r(get_duration_s()),
		"q1_foot_skate": _q1_foot_skate(c),
		"q2_speed_error": _q2_speed_error(c),
		"q4_hip_curve": _q4_hip_curve(c),
		"q5_loop_continuity": _q5_loop_continuity(c),
		"q8_timing": _q8_timing(c),
	}
	var overall: Variant = null
	for key: String in ["q1_foot_skate", "q2_speed_error", "q4_hip_curve", "q5_loop_continuity", "q8_timing"]:
		var metric: Dictionary = result[key]
		if metric["evaluated"]:
			overall = bool(metric["pass"]) and (overall == null or bool(overall))
	result["pass"] = overall
	return result


func to_json(config: Dictionary = {}) -> String:
	return JSON.stringify(analyze(config), "\t", false)


## Escribe el JSON (por ejemplo en res://tests/out/…). Crea la carpeta si no existe.
func save_json(path: String, config: Dictionary = {}) -> Error:
	DirAccess.make_dir_recursive_absolute(path.get_base_dir())
	var file := FileAccess.open(path, FileAccess.WRITE)
	if file == null:
		return FileAccess.get_open_error()
	file.store_string(to_json(config))
	return OK


# --- Métricas ---------------------------------------------------------------------------------

func _q1_foot_skate(c: Dictionary) -> Dictionary:
	var feet: Array = c["feet"]
	var threshold: float = c["skate_max_m"]
	if feet.is_empty():
		return _skipped("no_feet")
	var per_foot := {}
	var worst := 0.0
	var ok := true
	for foot: String in feet:
		if not _world.has(foot):
			per_foot[foot] = {"contacts": 0, "max_skate_m": null, "contact_ratio": 0.0, "reason": "unknown_bone"}
			ok = false
			continue
		var xs: Array = _world[foot]
		var phases := _contact_phases(foot, c)
		var foot_max := 0.0
		var contact_frames := 0
		for phase: Vector2i in phases:
			var start: Vector3 = (xs[phase.x] as Transform3D).origin
			contact_frames += phase.y - phase.x + 1
			for i: int in range(phase.x, phase.y + 1):
				foot_max = maxf(foot_max, _xz((xs[i] as Transform3D).origin - start).length())
		per_foot[foot] = {
			"contacts": phases.size(),
			"max_skate_m": _r(foot_max),
			"contact_ratio": _r(float(contact_frames) / maxf(1.0, xs.size())),
		}
		worst = maxf(worst, foot_max)
		ok = ok and not phases.is_empty() and foot_max <= threshold
	return {"evaluated": true, "pass": ok, "threshold_m": threshold, "max_skate_m": _r(worst), "feet": per_foot}


func _q2_speed_error(c: Dictionary) -> Dictionary:
	var feet: Array = c["feet"]
	if feet.is_empty():
		return _skipped("no_feet")
	var implied := 0.0
	var real := 0.0
	var elapsed := 0.0
	for foot: String in feet:
		if not _world.has(foot):
			continue
		var xs: Array = _world[foot]
		for phase: Vector2i in _contact_phases(foot, c):
			for i: int in range(phase.x + 1, phase.y + 1):
				var rel: Vector3 = (xs[i] as Transform3D).origin - _root[i]
				var rel_prev: Vector3 = (xs[i - 1] as Transform3D).origin - _root[i - 1]
				implied += _xz(rel - rel_prev).length()
				real += _xz(_root[i] - _root[i - 1]).length()
				elapsed += _times[i] - _times[i - 1]
	if elapsed <= 0.0:
		return _skipped("no_contacts")
	var real_mps := real / elapsed
	var implied_mps := implied / elapsed
	if real_mps < float(c["min_moving_speed_mps"]):
		return _skipped("not_moving")
	var error := absf(implied_mps - real_mps) / real_mps
	var threshold: float = c["speed_error_max"]
	return {
		"evaluated": true, "pass": error <= threshold, "threshold": threshold,
		"real_mps": _r(real_mps), "implied_mps": _r(implied_mps), "error": _r(error),
	}


func _q4_hip_curve(c: Dictionary) -> Dictionary:
	var hips: String = c["hips"]
	if hips.is_empty():
		return _skipped("no_hips")
	if not _world.has(hips):
		return _skipped("unknown_bone")
	var cycle: float = c["cycle_s"]
	var start_t: float = _times[0] if not _times.is_empty() else 0.0
	var feet: Array = c["feet"]
	if not feet.is_empty() and _world.has(feet[0]):
		var phases := _contact_phases(feet[0], c)
		if not phases.is_empty():
			start_t = _times[phases[0].x]
		if cycle <= 0.0 and phases.size() >= 2:
			cycle = (_times[phases[phases.size() - 1].x] - _times[phases[0].x]) / float(phases.size() - 1)
	if cycle <= 0.0:
		return _skipped("cycle_unknown")
	var tol: float = 0.5 / sample_rate_hz
	if _times[_times.size() - 1] < start_t + cycle - tol:
		start_t = _times[0]
		if _times[_times.size() - 1] < start_t + cycle - tol:
			return _skipped("capture_shorter_than_cycle")
	var ys := PackedFloat64Array()
	var ts := PackedFloat64Array()
	var xs: Array = _world[hips]
	for i: int in _times.size():
		if _times[i] >= start_t - tol and _times[i] < start_t + cycle - tol:
			ys.append((xs[i] as Transform3D).origin.y)
			ts.append(_times[i] - start_t)
	var y_min := INF
	var y_max := -INF
	for y: float in ys:
		y_min = minf(y_min, y)
		y_max = maxf(y_max, y)
	var amplitude := y_max - y_min
	var extrema := _count_extrema(ys, (y_max + y_min) * 0.5, amplitude * 0.5 * float(c["hip_hysteresis_ratio"]))
	var down_t := 0.0
	var lowest := INF
	for i: int in ys.size():
		if ts[i] <= cycle * 0.5 and ys[i] < lowest:
			lowest = ys[i]
			down_t = ts[i]
	var wanted: int = c["hip_extrema_per_cycle"]
	var min_amp: float = c["hip_min_amplitude_m"]
	return {
		"evaluated": true,
		"pass": extrema.x == wanted and extrema.y == wanted and amplitude >= min_amp,
		"bone": hips, "cycle_s": _r(cycle), "minima": extrema.x, "maxima": extrema.y,
		"amplitude_m": _r(amplitude), "min_amplitude_m": min_amp,
		"down_after_contact_s": _r(down_t), "down_phase_of_step": _r(down_t / (cycle * 0.5)),
	}


func _q5_loop_continuity(c: Dictionary) -> Dictionary:
	if _times.size() < 2:
		return _skipped("too_few_frames")
	var last := _times.size() - 1
	var loop_length: float = c["loop_length_s"]
	if loop_length > 0.0:
		last = _nearest_frame(_times[0] + loop_length)
		if absf(_times[last] - _times[0] - loop_length) > 1.0 / sample_rate_hz:
			return _skipped("capture_shorter_than_loop")
	var bones: Array = c["loop_bones"]
	if bones.is_empty():
		bones = _local_rot.keys()
	var worst_deg := 0.0
	var worst_bone := ""
	for bone: String in bones:
		if not _local_rot.has(bone):
			continue
		var rots: Array = _local_rot[bone]
		var deg := rad_to_deg((rots[0] as Quaternion).angle_to(rots[last] as Quaternion))
		if deg > worst_deg or worst_bone.is_empty():
			worst_deg = deg
			worst_bone = bone
	if worst_bone.is_empty():
		return _skipped("no_bones")
	var threshold: float = c["loop_max_deg"]
	return {
		"evaluated": true, "pass": worst_deg <= threshold, "threshold_deg": threshold,
		"max_deg": _r(worst_deg), "worst_bone": worst_bone,
		"compared_times_s": [_r(_times[0]), _r(_times[last])],
	}


func _q8_timing(c: Dictionary) -> Dictionary:
	var markers: Array = c["markers"]
	if markers.is_empty():
		return _skipped("no_markers")
	if _times.size() < 3:
		return _skipped("too_few_frames")
	var tolerance: float = c["marker_tolerance_s"]
	var out := {}
	var ok := true
	for marker: Dictionary in markers:
		var marker_name: String = marker.get("name", "marker")
		var bone: String = marker.get("bone", "")
		var expected: float = marker.get("expected_s", 0.0)
		if not _world.has(bone):
			out[marker_name] = {"bone": bone, "expected_s": expected, "measured_s": null, "error_s": null,
					"pass": false, "reason": "unknown_bone"}
			ok = false
			continue
		var offset := _to_vector3(marker.get("offset", Vector3.ZERO))
		var window: Array = marker.get("window_s", [])
		var xs: Array = _world[bone]
		var best_speed := -1.0
		var best_t := 0.0
		for i: int in range(1, _times.size() - 1):
			var t: float = _times[i] - _times[0]
			if window.size() == 2 and (t < float(window[0]) or t > float(window[1])):
				continue
			var p_next: Vector3 = (xs[i + 1] as Transform3D) * offset - _root[i + 1]
			var p_prev: Vector3 = (xs[i - 1] as Transform3D) * offset - _root[i - 1]
			var speed := (p_next - p_prev).length() / (_times[i + 1] - _times[i - 1])
			if speed > best_speed:
				best_speed = speed
				best_t = t
		var err := best_t - expected
		var marker_ok := absf(err) <= tolerance + 1e-6
		out[marker_name] = {"bone": bone, "expected_s": expected, "measured_s": _r(best_t),
				"error_s": _r(err), "pass": marker_ok}
		ok = ok and marker_ok
	return {"evaluated": true, "pass": ok, "tolerance_s": _r(tolerance), "markers": out}


# --- Ayudas -----------------------------------------------------------------------------------

func _capture_frame(skeleton: Skeleton3D, time_s: float, root_world: Transform3D, from_local_poses: bool) -> void:
	if _bone_index.is_empty():
		_resolve_bones(skeleton)
	_times.append(time_s)
	_root.append(root_world.origin)
	var cache := {}
	for bone_name: String in _bone_index:
		var idx: int = _bone_index[bone_name]
		var global_pose: Transform3D = _compose_global(skeleton, idx, cache) if from_local_poses \
				else skeleton.get_bone_global_pose(idx)
		(_world[bone_name] as Array).append(root_world * global_pose)
		(_local_rot[bone_name] as Array).append(skeleton.get_bone_pose_rotation(idx))


## Pose global (espacio del esqueleto) compuesta desde las poses locales de la cadena de padres.
static func _compose_global(skeleton: Skeleton3D, idx: int, cache: Dictionary) -> Transform3D:
	if cache.has(idx):
		return cache[idx]
	var pose := skeleton.get_bone_pose(idx)
	var parent := skeleton.get_bone_parent(idx)
	if parent >= 0:
		pose = _compose_global(skeleton, parent, cache) * pose
	cache[idx] = pose
	return pose


## Huesos pedidos que el esqueleto no tiene (se ignoran). Los tests los leen en vez de provocar el aviso.
var missing_bones: PackedStringArray = PackedStringArray()
## false silencia el push_warning (los tests que ejercitan a proposito un hueso ausente).
var warn_missing: bool = true


func _resolve_bones(skeleton: Skeleton3D) -> void:
	var names := _requested_bones.duplicate()
	if names.is_empty():
		for i: int in skeleton.get_bone_count():
			names.append(skeleton.get_bone_name(i))
	for bone_name: String in names:
		var idx := skeleton.find_bone(bone_name)
		if idx < 0:
			missing_bones.append(bone_name)
			if warn_missing:
				push_warning("AnimMetrics: el esqueleto no tiene el hueso '%s'" % bone_name)
			continue
		_bone_index[bone_name] = idx
		_world[bone_name] = []
		_local_rot[bone_name] = []


## Tramos de apoyo del pie: Vector2i(frame inicial, frame final), ambos incluidos.
func _contact_phases(foot: String, c: Dictionary) -> Array[Vector2i]:
	var phases: Array[Vector2i] = []
	var xs: Array = _world[foot]
	var n := xs.size()
	if n < 2:
		return phases
	var min_y := INF
	for x: Transform3D in xs:
		min_y = minf(min_y, x.origin.y)
	var max_y: float = min_y + float(c["contact_height_tolerance_m"])
	var max_speed: float = c["contact_max_speed_mps"]
	var min_frames: int = c["min_contact_frames"]
	var run_start := -1
	for i: int in n + 1:
		var contact := false
		if i < n:
			var j := i - 1 if i > 0 else 1
			var p: Vector3 = (xs[i] as Transform3D).origin
			var dt := absf(_times[i] - _times[j])
			var speed := _xz(p - (xs[j] as Transform3D).origin).length() / dt if dt > 0.0 else 0.0
			contact = p.y <= max_y and speed <= max_speed
		if contact and run_start < 0:
			run_start = i
		elif not contact and run_start >= 0:
			if i - run_start >= min_frames:
				phases.append(Vector2i(run_start, i - 1))
			run_start = -1
	return phases


## Mínimos (x) y máximos (y) de una curva cíclica: tramos por debajo de mid − band y por encima
## de mid + band, contando el cierre del ciclo.
static func _count_extrema(ys: PackedFloat64Array, mid: float, band: float) -> Vector2i:
	var states: Array[int] = []
	for y: float in ys:
		var s := 1 if y > mid + band else (-1 if y < mid - band else 0)
		if s != 0 and (states.is_empty() or states[states.size() - 1] != s):
			states.append(s)
	if states.size() > 1 and states[0] == states[states.size() - 1]:
		states.pop_back()
	return Vector2i(states.count(-1), states.count(1))


func _nearest_frame(t: float) -> int:
	var best := 0
	for i: int in _times.size():
		if absf(_times[i] - t) < absf(_times[best] - t):
			best = i
	return best


static func _skipped(reason: String) -> Dictionary:
	return {"evaluated": false, "pass": null, "reason": reason}


static func _xz(v: Vector3) -> Vector2:
	return Vector2(v.x, v.z)


static func _r(v: float) -> float:
	return snappedf(v, _ROUND)


static func _to_vector3(v: Variant) -> Vector3:
	if v is Vector3:
		return v
	if v is Array and (v as Array).size() == 3:
		return Vector3(float(v[0]), float(v[1]), float(v[2]))
	return Vector3.ZERO
