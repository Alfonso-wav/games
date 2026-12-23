class_name OroxChipScene
extends Node3D
## T-273.4b: la entrega del primer chip en la primera victoria (spec T-003 Parte O, brief T-273).
## Linea de tiempo: espera (deliver_start_s) -> baja el gancho (descend_s) -> OroxChipDelivery (toma, encaje, texto)
## -> el gancho sube (ascend_s) mientras el piloto del chip parpadea y pasa a pulsar.
## Reloj propio (step(dt)), sin Timers: reentrante. reset() (la R) deja todo limpio, sin gancho ni chip sueltos.
## Sin clips en el glb (o sin poser) la secuencia avanza igual, solo que sin pose; sin victory_loop lo decide Mole.

## El texto se pide una sola vez por secuencia y ya consumido (flag de UserPrefs): line_ready sale con la linea o no sale.
signal line_ready(line: String)
## Gancho arriba y gesto terminado: Mole puede volver a idle o a victory_loop.
signal gesture_done
signal sequence_reset

enum Stage { IDLE, WAIT, DESCEND, GESTURE, ASCEND, DONE }

const HOOK_SCENE: String = "res://assets/models/characters/orox_modules/pawn_hook.glb"
const CHIP_SCENE: String = "res://assets/models/characters/orox_modules/chip_01.glb"
const FLICKER_OFF_WINDOWS_U: Array = [[0.15, 0.30], [0.45, 0.55], [0.70, 0.78]]

## Altura de salida del gancho (oscuridad del techo del sotano).
@export var hook_start_height_m: float = 3.2  # PLACEHOLDER_ajuste: lo afina el tech-artist con el techo real.
## Origen del gancho sobre la mano (brief: origen ~0,965 m con la mano a 0,75 m).
@export var hook_origin_above_hand_m: float = 0.215
@export var chip_slot_local: Vector3 = Vector3(0.0, -0.215, 0.0)
## Energia pico del piloto (brief: 1,2 < umbral de glow).
@export var pilot_peak_energy: float = 1.2
## T-273.6: giro del chip montado sobre su propio eje vertical (tras el +90 X de AttachModule, que no se toca). 180 = de frente.
@export var chip_mount_yaw_deg: float = 180.0

var delivery: OroxChipDelivery = OroxChipDelivery.new()
var stage: Stage = Stage.IDLE
var poser: OroxPoser
var skeleton: Skeleton3D
var text: UiText
var hook: Node3D
var mounted_chip: BoneAttachment3D
## T-273.6: ojos de Orox (destello al encender el piloto). Opcional.
var eyes: OroxEyeController

var _t: float = 0.0
var _deliver_start_s: float = 1.2
var _descend_s: float = 1.4
var _ascend_s: float = 1.0
var _offset_m: float = 0.35
var _hand_h: float = 0.75
var _sway_deg: float = 4.0
var _flicker_s: float = 0.45
var _pulse_period_s: float = 2.5
var _pulse_min_ratio: float = 0.4
var _port_bone: StringName = &"socket_belt_L"
var _last_phase: OroxChipDelivery.Phase = OroxChipDelivery.Phase.IDLE
var _hook_target: Vector3 = Vector3.ZERO
var _pilot_t: float = -1.0
var _eyes_flash_s: float = 0.1
var _pilot_materials: Array[StandardMaterial3D] = []
## Contador visible para los tests: cuantas veces salio la linea del chip.
var lines_emitted: int = 0


func _init() -> void:
	top_level = true
	delivery.text_requested.connect(_on_text_requested)
	delivery.sequence_finished.connect(_on_sequence_finished)
	delivery.gesture.chip_taken.connect(func(_f: int) -> void: _audio(&"take"))
	delivery.gesture.chip_seated.connect(_on_seated)
	delivery.gesture.chip_clicked.connect(func(_f: int) -> void: _audio(&"click"))
	_load_data()


func setup(p_poser: OroxPoser, p_skeleton: Skeleton3D, p_text: UiText) -> void:
	poser = p_poser
	skeleton = p_skeleton
	text = p_text


func _load_data() -> void:
	var path: String = OroxChipGesture.DATA_PATH
	if not FileAccess.file_exists(path):
		return
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not parsed is Dictionary:
		return
	var c: Dictionary = (parsed as Dictionary).get("chip", {})
	_deliver_start_s = float(c.get("deliver_start_s", _deliver_start_s))
	_descend_s = maxf(float(c.get("descend_s", _descend_s)), 0.01)
	_ascend_s = maxf(float(c.get("ascend_s", _ascend_s)), 0.01)
	_offset_m = float(c.get("hook_offset_m", _offset_m))
	_hand_h = float(c.get("hook_hand_height_m", _hand_h))
	_sway_deg = float(c.get("hook_sway_deg", _sway_deg))
	_flicker_s = maxf(float(c.get("power_on_flicker_s", _flicker_s)), 0.01)
	_pulse_period_s = maxf(float(c.get("idle_pulse_period_s", _pulse_period_s)), 0.1)
	_pulse_min_ratio = clampf(float(c.get("idle_pulse_min_ratio", _pulse_min_ratio)), 0.0, 1.0)
	_port_bone = StringName(c.get("port_bone", String(_port_bone)))
	_eyes_flash_s = maxf(float(c.get("eyes_flash_s", _eyes_flash_s)), 0.01)


## true si la secuencia arranca: solo con la linea aun sin consumir (primera victoria). anchor = posicion de Orox
## en el mundo; forward = direccion horizontal en la que mira (el gancho baja delante).
func start(anchor: Vector3, forward: Vector3) -> bool:
	if text == null or not text.has_key(Hud.CHIP_KEY):
		return false
	if UserPrefs.get_bool(UserPrefs.SECTION_PROGRESS, UserPrefs.KEY_CHIP_SHOWN, false):
		return false
	reset(false)
	_place(anchor, forward)
	stage = Stage.WAIT
	_t = 0.0
	return true


func _place(anchor: Vector3, forward: Vector3) -> void:
	var f: Vector3 = Vector3(forward.x, 0.0, forward.z)
	f = f.normalized() if f.length() > 0.001 else Vector3(0.0, 0.0, -1.0)
	_hook_target = anchor + f * _offset_m + Vector3(0.0, _hand_h + hook_origin_above_hand_m, 0.0)
	position = Vector3(_hook_target.x, position.y if stage != Stage.IDLE else hook_start_height_m, _hook_target.z)
	rotation.y = atan2(-f.x, -f.z)


## T-273.6: Orox se ha recolocado (cine_pose de EndDirector) con la secuencia ya en marcha: el gancho lo sigue.
## No reinicia el reloj ni la etapa; solo mueve el objetivo y la posicion horizontal.
func reanchor(anchor: Vector3, forward: Vector3) -> void:
	if stage == Stage.IDLE:
		return
	_place(anchor, forward)


func is_active() -> bool:
	return stage != Stage.IDLE


## Deja todo limpio: sin gancho, sin chip montado, sin clip colgado, reloj parado. Se puede volver a start().
func reset(announce: bool = true) -> void:
	delivery.reset(false)
	if poser != null:
		poser.end_chip_clip()
	if hook != null:
		hook.queue_free()
		hook = null
	if mounted_chip != null:
		mounted_chip.queue_free()
		mounted_chip = null
	_pilot_materials.clear()
	_pilot_t = -1.0
	_last_phase = OroxChipDelivery.Phase.IDLE
	stage = Stage.IDLE
	_t = 0.0
	if announce:
		sequence_reset.emit()


func _physics_process(delta: float) -> void:
	step(delta)


func step(delta: float) -> void:
	if stage == Stage.IDLE:
		return
	_t += delta
	match stage:
		Stage.WAIT:
			if _t >= _deliver_start_s:
				_spawn_hook()
				stage = Stage.DESCEND
				_t = 0.0
		Stage.DESCEND:
			var u: float = clampf(_t / _descend_s, 0.0, 1.0)
			var e: float = 1.0 - pow(1.0 - u, 3.0)
			position.y = lerpf(hook_start_height_m, _hook_target.y, e)
			rotation.z = deg_to_rad(_sway_deg) * (1.0 - u) * sin(u * TAU * 2.0)
			if u >= 1.0:
				rotation.z = 0.0
				stage = Stage.GESTURE
				_t = 0.0
				_begin_gesture()
		Stage.GESTURE:
			delivery.step(delta)
			if delivery.phase != _last_phase:
				if delivery.phase == OroxChipDelivery.Phase.MOUNT and poser != null:
					poser.play_chip_clip(delivery.gesture.mount_clip)
				_last_phase = delivery.phase
		Stage.ASCEND:
			var u2: float = clampf(_t / _ascend_s, 0.0, 1.0)
			position.y = lerpf(_hook_target.y, hook_start_height_m, u2 * u2)
			if u2 >= 1.0:
				if hook != null:
					hook.queue_free()
					hook = null
				stage = Stage.DONE
				gesture_done.emit()
		Stage.DONE:
			pass
	_update_pilot(delta)


func _begin_gesture() -> void:
	var pl: AnimationPlayer = poser.chip_player() if poser != null else null
	delivery.begin(pl)
	_last_phase = delivery.phase
	if poser != null:
		poser.play_chip_clip(delivery.gesture.take_clip)


func _on_text_requested(_key: StringName) -> void:
	var line: String = Hud.consume_chip_received_line(text)
	if line != "":
		lines_emitted += 1
		line_ready.emit(line)


func _on_seated(_f: int) -> void:
	_audio(&"fit")
	_audio(&"pilot_on")
	if eyes != null:
		eyes.flash(_eyes_flash_s)
	# El chip sale de la lata y queda encajado en el puerto; la lata sigue colgada del gancho y sube con el.
	if hook != null:
		var tin_chip: Node = hook.get_node_or_null("Chip")
		if tin_chip != null:
			tin_chip.queue_free()
	_mount_chip()
	_pilot_t = 0.0


func _on_sequence_finished() -> void:
	if poser != null:
		poser.end_chip_clip()
	stage = Stage.ASCEND
	_t = 0.0
	_audio(&"hook_up")


func _spawn_hook() -> void:
	if hook != null:
		hook.queue_free()
	_audio(&"hook_down")
	hook = Node3D.new()
	hook.name = "PawnHook"
	add_child(hook)
	var hs: PackedScene = load(HOOK_SCENE) as PackedScene if ResourceLoader.exists(HOOK_SCENE) else null
	if hs != null:
		hook.add_child(hs.instantiate())
	var cs: PackedScene = load(CHIP_SCENE) as PackedScene if ResourceLoader.exists(CHIP_SCENE) else null
	var chip: Node3D = cs.instantiate() as Node3D if cs != null else Node3D.new()
	chip.name = "Chip"
	chip.position = chip_slot_local
	hook.add_child(chip)


func _mount_chip() -> void:
	if skeleton == null or skeleton.find_bone(_port_bone) < 0:
		return
	var cs: PackedScene = load(CHIP_SCENE) as PackedScene if ResourceLoader.exists(CHIP_SCENE) else null
	if cs == null:
		return
	if mounted_chip != null:
		mounted_chip.queue_free()
	mounted_chip = AttachModule.attach(skeleton, String(_port_bone), cs)
	_pilot_materials.clear()
	if mounted_chip != null:
		for c: Node in mounted_chip.get_children():
			var c3: Node3D = c as Node3D
			if c3 != null:
				c3.basis = c3.basis * Basis(Vector3.UP, deg_to_rad(chip_mount_yaw_deg))
		_collect_pilot(mounted_chip)


## Piloto = material con «accent» en el nombre (slot ms_orox_module_accent del brief). Se duplica para no tocar el recurso compartido.
func _collect_pilot(n: Node) -> void:
	var mi: MeshInstance3D = n as MeshInstance3D
	if mi != null and mi.mesh != null:
		for s in mi.mesh.get_surface_count():
			var m: StandardMaterial3D = mi.get_active_material(s) as StandardMaterial3D
			if m != null and m.resource_name.contains("accent"):
				var d: StandardMaterial3D = m.duplicate() as StandardMaterial3D
				d.emission_enabled = true
				mi.set_surface_override_material(s, d)
				_pilot_materials.append(d)
	for c: Node in n.get_children():
		_collect_pilot(c)


## Energia del piloto en un instante: apagado, parpadeo de encendido (ventanas apagadas) y pulso suave de reposo.
func pilot_energy(t: float) -> float:
	if t < 0.0:
		return 0.0
	if t < _flicker_s:
		var u: float = t / _flicker_s
		for w: Array in FLICKER_OFF_WINDOWS_U:
			if u >= float(w[0]) and u < float(w[1]):
				return 0.0
		return pilot_peak_energy
	var k: float = 0.5 + 0.5 * sin((t - _flicker_s) / _pulse_period_s * TAU)
	return pilot_peak_energy * lerpf(_pulse_min_ratio, 1.0, k)


func _update_pilot(delta: float) -> void:
	if _pilot_t < 0.0:
		return
	_pilot_t += delta
	var e: float = pilot_energy(_pilot_t)
	for m: StandardMaterial3D in _pilot_materials:
		if m != null:
			m.emission_energy_multiplier = e


func _audio(event: StringName) -> void:
	var loop: SceneTree = Engine.get_main_loop() as SceneTree
	var a: Node = loop.root.get_node_or_null("Audio") if loop != null else null
	if a != null and a.has_method("play_orox_chip"):
		a.call("play_orox_chip", event)
