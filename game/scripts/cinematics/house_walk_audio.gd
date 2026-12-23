extends Node
## Sonido del paseo de Tento (T-628.4d). Sigue audio/T-628_paseo.md.
## Los pasos y los eventos salen de los `cues` del guion (`cue_reached`), sin tiempos copiados.
## Los ambientes son una función pura del tiempo: mismo `t`, mismo volumen (se pueden repetir).

signal sound_started(id: StringName, cue_time: float)

const DIR := "res://assets/audio/sfx/"
const OFF := -80.0
const STEP_IDS: Array[StringName] = [&"footstep_bad", &"footstep_good", &"footstep_drag", &"cane_strike"]
## Sin pasos en estos tramos (Tento parado), por si el guion trajese algún cue.
const QUIET: Array = [[31.87, 36.40], [57.29, 68.0]]
## Volumen de pasos: [exterior, interior]; la vara va 2 dB por debajo.
const STEP_DB := [-6.0, -8.0]
const INDOORS_FROM := 13.0
const FAR_UNIT_SIZE := 8.0

## Capas de ambiente: [t, dB] con rampa lineal en dB entre claves. Salto = dos claves casi iguales.
const LAYERS := {
	"house_wind_night_loop": [[0.0, -80.0], [0.5, -12.0], [13.0, -12.0], [13.001, -20.0], [14.04, -20.0], [14.1, OFF],
		[15.099, OFF], [15.1, -24.0], [17.1, -16.0], [68.0, -16.0], [68.3, -12.0], [75.0, -12.0], [75.001, OFF]],
	"room_ambience": [[0.0, OFF], [15.1, OFF], [15.6, -24.0], [55.2, -24.0], [55.8, -26.0], [63.0, -26.0], [63.3, OFF]],
	"house_steam_pipe_loop": [[0.0, OFF], [15.099, OFF], [15.1, -26.0], [24.8, -26.0], [26.0, -22.0], [41.0, -22.0],
		[41.001, -26.0], [61.5, -26.0], [63.0, OFF]],
	"house_clock_tick_loop": [[0.0, OFF], [18.999, OFF], [19.0, -30.0], [24.8, -24.0], [26.0, -16.0], [41.0, -16.0],
		[44.0, OFF]],
}
const LAYER_BUS := "Ambience"

var started: Array[StringName] = []

var _layers: Dictionary = {}
var _steps: Array[AudioStreamPlayer] = []
var _step_next: int = 0
var _counts: Dictionary = {}
var _cycles: int = 0
var _creaks: Dictionary = {}
var _events: Node
var _hinge_end: float = -1.0
var _hinge: AudioStreamPlayer3D
var _streams: Dictionary = {}


func _ready() -> void:
	for id: String in LAYERS:
		var player := AudioStreamPlayer.new()
		player.stream = _load(id)
		player.bus = LAYER_BUS
		player.volume_db = OFF
		add_child(player)
		_layers[id] = player
	for i in 4:
		var step := AudioStreamPlayer.new()
		step.bus = "SFX"
		add_child(step)
		_steps.append(step)
	for id: String in ["house_floor_creak_01", "house_floor_creak_02", "house_floor_creak_03"]:
		var creak := AudioStreamPlayer.new()
		creak.stream = _load(id)
		creak.bus = "SFX"
		add_child(creak)
		_creaks[id] = creak
	_events = Node.new()
	add_child(_events)


## Vuelve al principio: nada suena, los bucles arrancan de cero.
func reset() -> void:
	started.clear()
	_counts.clear()
	_cycles = 0
	_step_next = 0
	_hinge_end = -1.0
	_hinge = null
	for child in _events.get_children():
		child.queue_free()
	for step in _steps:
		step.stop()
	for creak: AudioStreamPlayer in _creaks.values():
		creak.stop()
	for player: AudioStreamPlayer in _layers.values():
		player.volume_db = OFF
		player.play()


## Pone los volúmenes del segundo `t`. Pura salvo el fundido del gozne.
func update(t: float) -> void:
	for id: String in _layers:
		var db := layer_db(id, t)
		var player: AudioStreamPlayer = _layers[id]
		player.volume_db = db
		if db <= OFF + 0.5:
			player.stream_paused = true
		else:
			player.stream_paused = false
	if _hinge != null and is_instance_valid(_hinge) and _hinge_end > 0.0:
		var left := _hinge_end - t
		if left <= 0.0:
			_hinge.stop()
			_hinge.queue_free()
			_hinge = null
		elif left < 0.2:
			_hinge.volume_db = -6.0 + linear_to_db(maxf(left / 0.2, 0.0001))


static func layer_db(id: String, t: float) -> float:
	var keys: Array = LAYERS[id]
	if t <= keys[0][0]:
		return keys[0][1]
	for i in range(1, keys.size()):
		if t <= keys[i][0]:
			var a: Array = keys[i - 1]
			var b: Array = keys[i]
			return lerpf(a[1], b[1], (t - a[0]) / (b[0] - a[0]))
	return keys[-1][1]


func on_cue(cue: StringName, cue_time: float, where: Vector3) -> void:
	if STEP_IDS.has(cue):
		_step(cue, cue_time, where)
		return
	match cue:
		&"probe_tap":
			_event("probe_tap", -6.0, where, cue, cue_time)
		&"door_open_started":
			_hinge = _event("hinge_rust", -6.0, where, cue, cue_time)
			_hinge_end = -1.0
		&"door_close_started":
			_hinge = _event("hinge_rust", -6.0, where, cue, cue_time)
			_hinge_end = cue_time + 1.6
		&"door_closed":
			_event("house_door_slam_heavy", -4.0, where, cue, cue_time)
		&"bulb_flicker_started":
			_event("neon_flicker", -8.0, where, cue, cue_time)
		&"bulb_died":
			_event("relay_click", -6.0, where, cue, cue_time)


func _step(cue: StringName, cue_time: float, where: Vector3) -> void:
	for span: Array in QUIET:
		if cue_time >= span[0] and cue_time < span[1]:
			return
	var count: int = _counts.get(cue, 0)
	_counts[cue] = count + 1
	var base := STEP_DB[0] if cue_time < INDOORS_FROM else STEP_DB[1]
	if cue == &"cane_strike":
		base -= 2.0
	var name := "cane_strike_%02d" % (count % 3 + 1) if cue == &"cane_strike" else "%s_%02d" % [cue, count % 3 + 1]
	if cue_time < INDOORS_FROM:
		# Plano 1: Tento llega desde lejos; el paso nace en su sitio y se atenúa con la distancia.
		_far_step(name, base, where, cue, cue_time)
		return
	var player := _steps[_step_next]
	_step_next = (_step_next + 1) % _steps.size()
	player.stream = _load(name)
	player.volume_db = base
	player.play()
	started.append(cue)
	sound_started.emit(cue, cue_time)
	if cue == &"footstep_bad" and cue_time >= INDOORS_FROM:
		_cycles += 1
		if _cycles % 2 == 0:
			_creak(cue_time)


## Paso con atenuación 3D (solo exterior, plano 1). Con `unit_size` 8 m, a 22 m baja ~9 dB.
func _far_step(id: String, db: float, where: Vector3, cue: StringName, cue_time: float) -> void:
	var player := AudioStreamPlayer3D.new()
	player.stream = _load(id)
	player.volume_db = db
	player.bus = "SFX"
	player.attenuation_model = AudioStreamPlayer3D.ATTENUATION_INVERSE_DISTANCE
	player.unit_size = FAR_UNIT_SIZE
	player.max_distance = 80.0
	player.finished.connect(player.queue_free)
	_events.add_child(player)
	player.global_position = where
	player.play()
	started.append(cue)
	sound_started.emit(cue, cue_time)


## Crujido del suelo cada dos ciclos, según el cuarto.
func _creak(t: float) -> void:
	var id := "house_floor_creak_03"
	var db := -9.0
	if t >= 24.8 and t < 41.0:
		id = "house_floor_creak_02"
		db = -10.0
	elif t < 24.8:
		id = "house_floor_creak_01"
		db = -10.0
	var player: AudioStreamPlayer = _creaks[id]
	player.volume_db = db
	player.play()


## Evento con atenuación apagada: el plano 1 está a ~28 m y con atenuación no se oiría.
func _event(id: String, db: float, where: Vector3, cue: StringName, cue_time: float) -> AudioStreamPlayer3D:
	var player := AudioStreamPlayer3D.new()
	player.stream = _load(id)
	player.volume_db = db
	player.bus = "SFX"
	player.attenuation_model = AudioStreamPlayer3D.ATTENUATION_DISABLED
	player.finished.connect(player.queue_free)
	_events.add_child(player)
	player.global_position = where
	player.play()
	started.append(cue)
	sound_started.emit(cue, cue_time)
	return player


func _load(id: String) -> AudioStream:
	if not _streams.has(id):
		_streams[id] = load(DIR + id + ".ogg")
	return _streams[id]
