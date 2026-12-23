@tool
extends Node3D
## Director del paseo de Tento por la casa (T-628.4a). Aplica la línea de tiempo a la escena.
## Los datos están en data/cinematics/house_walk.json; aquí no hay tiempos ni posiciones.
## Argumentos tras `--`: `--once` (sale al acabar), `--preroll=N` (N fotogramas quietos en t=0),
## `--from=S` (empieza en el segundo S), `--shells=N` (capas de pelo).

signal shot_changed(shot_id: StringName)
## Gancho del sonido (T-628.4b). `position` está en el mundo.
signal cue_reached(cue: StringName, time: float, position: Vector3)
signal finished
signal restarted

const Timeline := preload("res://scripts/cinematics/house_walk_timeline.gd")
const Sound := preload("res://scripts/cinematics/house_walk_audio.gd")

@export var autoplay: bool = true
@export var loop: bool = true

var timeline: Timeline
var time: float = 0.0
var playing: bool = false

var _shot: int = -1
var _next_cue: int = 0
var _preroll: int = 0
var _from: float = 0.0
var _frame: int = 0
var _sources: Dictionary = {}
var _door: Node3D
## Ángulo real de la hoja (extra del .glb) entre el del guion; 1 con las cajas.
var _door_scale: float = 1.0
## Sonido: pasos, eventos y ambientes (T-628.4d). Nace con `setup()`.
var audio: Sound

@onready var _house: Node3D = $House
@onready var _tento: Node3D = $Tento
@onready var _camera: Camera3D = $Camera
@onready var _environment: Environment = $WorldEnvironment.environment
@onready var _black: ColorRect = $Fade/Black


func _enter_tree() -> void:
	if not Engine.is_editor_hint():
		_read_arguments()


func _ready() -> void:
	if Engine.is_editor_hint():
		return
	setup()
	evaluate(_from)
	if autoplay:
		play(_from)


## Enlaza con la casa por nombre de nodo; vale para las cajas y para la casa real.
func setup() -> void:
	timeline = Timeline.new()
	if audio == null:
		audio = Sound.new()
		audio.name = "Sound"
		add_child(audio)
		cue_reached.connect(audio.on_cue)
	_door = _house.find_child("Door_Main", true, false)
	if _house.has_method("door_open_angle"):
		_door_scale = _house.door_open_angle() / float(timeline.data["door"][0]["to"])
	for node: Node in _house.find_children("Source_*", "Node3D", true, false):
		_sources[str(node.name).trim_prefix("Source_")] = _collect_source(node)


func play(from: float = 0.0) -> void:
	time = from
	playing = true
	_frame = 0
	_shot = -1
	_next_cue = 0
	if audio != null:
		audio.reset()
		audio.update(from)
	while _next_cue < timeline.cues.size() and timeline.cues[_next_cue]["t"] < from:
		_next_cue += 1


func _process(delta: float) -> void:
	if not playing or Engine.is_editor_hint():
		return
	if _preroll > 0:
		_preroll -= 1
		return
	# Al grabar, el reloj es el número de fotograma: el vídeo sale clavado.
	if OS.has_feature("movie"):
		time = _from + float(_frame) / float(timeline.data["fps"])
	elif _frame > 0:
		time += delta
	_frame += 1
	evaluate(time)
	_emit_until(time)
	audio.update(time)
	if time >= timeline.duration + float(timeline.data["black_tail"]) - 0.0001:
		_finish()


## Coloca la escena entera en el segundo `t`. Sin memoria: mismo `t`, misma imagen.
func evaluate(t: float) -> void:
	var clock := minf(t, timeline.duration - 0.0001)
	_black.visible = t >= timeline.duration - 0.0001
	_evaluate_actor(timeline.actor_at(clock))
	var shot := timeline.camera_at(clock)
	_camera.fov = shot["fov"]
	_camera.look_at_from_position(shot["position"], shot["look"])
	var tento_light := get_node_or_null("TentoLight")
	if tento_light != null:
		var fill_k := 1.0
		var rim_k := 1.0
		if str(timeline.shots[timeline.shot_index(clock)].get("id", "")) == "4_bedroom":
			fill_k = timeline.source_level_at("bedroom_bulb", clock) if timeline.source_visible_at("bedroom_bulb", clock) else 0.0
			if fill_k <= 0.0:
				rim_k = 0.5
		tento_light.update(_tento, _camera, fill_k, rim_k)
	_environment.tonemap_exposure = timeline.exposure_at(clock)
	_door.rotation.y = deg_to_rad(timeline.door_angle_at(clock) * _door_scale)
	for id: String in _sources:
		_apply_source(_sources[id], timeline.source_level_at(id, clock), timeline.source_visible_at(id, clock))


func _evaluate_actor(state: Dictionary) -> void:
	_tento.visible = state["visible"]
	if not state["visible"]:
		return
	_tento.position = state["position"]
	_tento.rotation = Vector3(0.0, state["yaw"], 0.0)
	var idle_time := fposmod(state["time_a"], _tento.clip_length(state["clip_a"]))
	var time_b := 0.0
	if state["weight"] > 0.0:
		time_b = state["time_b"] * _tento.clip_length(state["clip_b"])
	_tento.apply_pose(state["clip_a"], idle_time, state["clip_b"], time_b, state["weight"])


func _emit_until(t: float) -> void:
	var index := timeline.shot_index(t)
	if index != _shot:
		_shot = index
		shot_changed.emit(StringName(timeline.shots[index]["id"]))
	while _next_cue < timeline.cues.size() and timeline.cues[_next_cue]["t"] <= t:
		var cue := timeline.cues[_next_cue]
		_next_cue += 1
		var where: Vector3 = cue["position"]
		if cue["node"] != "":
			var node := _house.find_child(cue["node"], true, false) as Node3D
			where = node.global_position if node != null else Vector3.ZERO
		cue_reached.emit(cue["id"], cue["t"], where)


func _finish() -> void:
	finished.emit()
	if loop:
		restarted.emit()
		play()
		return
	playing = false
	if OS.has_feature("movie") or OS.get_cmdline_user_args().has("--once"):
		get_tree().quit()


func _read_arguments() -> void:
	for argument: String in OS.get_cmdline_user_args():
		if argument == "--once":
			loop = false
		elif argument.begins_with("--preroll="):
			_preroll = argument.get_slice("=", 1).to_int()
		elif argument.begins_with("--from="):
			_from = argument.get_slice("=", 1).to_float()
		elif argument.begins_with("--shells="):
			$Tento.shell_count = argument.get_slice("=", 1).to_int()
	if OS.has_feature("movie"):
		loop = false


## Luces y materiales emisivos bajo un `Source_<id>`, con su valor de encendido.
func _collect_source(root: Node) -> Dictionary:
	var lights: Array = []
	var glows: Array = []
	for node: Node in root.find_children("*", "Light3D", true, false):
		lights.append([node, node.light_energy])
	for node: Node in root.find_children("*", "MeshInstance3D", true, false):
		var mesh := node as MeshInstance3D
		for surface in mesh.mesh.get_surface_count():
			var mat := mesh.get_active_material(surface) as BaseMaterial3D
			if mat == null or not mat.emission_enabled:
				continue
			var own: BaseMaterial3D = mat.duplicate()
			if mesh.material_override != null:
				mesh.material_override = own
			else:
				mesh.set_surface_override_material(surface, own)
			glows.append([own, own.emission_energy_multiplier])
	return {"root": root, "lights": lights, "glows": glows}


func _apply_source(source: Dictionary, level: float, shown: bool) -> void:
	source["root"].visible = shown
	for entry: Array in source["lights"]:
		entry[0].light_energy = entry[1] * level
	for entry: Array in source["glows"]:
		entry[0].emission_energy_multiplier = entry[1] * level
