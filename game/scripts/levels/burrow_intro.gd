class_name BurrowIntro
extends Node3D
## T-629.17a: plano corto de la boca del túnel en el jardín, antes de jugar el recibidor (spec T-629.13 §5).
## Se mueve la luz del casco, calla el rascado y, un instante después, se apaga. El humano es solo su luz.
## Un único final, finish(): lo usan el plano entero, el salto y el aborto, así los tres dejan el mismo estado.
## Avanza por tiempo (sin tweens ni await). Valores a ojo, sin ver en pantalla: se ajustan en burrow_intro.tscn.

signal finished

@export_group("Tiempos (s)")
@export var total_s: float = 4.6
@export var scratch_from_s: float = 0.3
## El rascado se corta aquí, antes que la luz: primero calla, luego se apaga.
@export var scratch_to_s: float = 2.8
@export var light_out_s: float = 3.15
@export var light_fade_s: float = 0.08
## Fundido mínimo del corte del sonido, para que no haga chasquido.
@export var scratch_fade_s: float = 0.04

@export_group("Cámara (relativa a la boca)")
@export var camera_at: Vector3 = Vector3(-0.10, 0.075, 0.52)
@export var camera_aim: Vector3 = Vector3(0.13, 0.115, 0.0)

@export_group("Luz del casco")
## Muy por debajo de la energía de burrow_mouth.tscn: a 10 cm de la tierra, 2.0 quemaría (calculado, no visto).
@export var helmet_energy: float = 0.25
@export var helmet_rest: Vector3 = Vector3(0.0, 0.03, -0.18)
@export var helmet_sway: Vector3 = Vector3(0.015, 0.005, 0.06)
@export var helmet_shadows: bool = false

@export_group("Sonido")
@export var scratch_db: float = -8.0
@export var scratch_stream: AudioStream

## Una vez por sesión: sobrevive a cambiar de escena y a reiniciar; se pierde al cerrar el juego.
static var seen_this_session: bool = false

var is_playing: bool = false

var _t: float = 0.0
var _scratch_started: bool = false
var _mole: Mole = null
var _prev_camera: Camera3D = null
var _muted_lights: Array[Light3D] = []

@onready var _camera: Camera3D = $Camera
@onready var _moon: SpotLight3D = $Moon
@onready var _scratch: AudioStreamPlayer = $Scratch
@onready var _helmet: OmniLight3D = $BurrowMouth/HelmetLight


func _ready() -> void:
	_camera.look_at_from_position(global_transform * camera_at, global_transform * camera_aim)
	_scratch.stream = scratch_stream
	_scratch.bus = Audio.BUS_SFX
	_helmet.shadow_enabled = helmet_shadows
	_rest()
	Events.board_reset.connect(finish)
	Events.cine_state_changed.connect(_on_cine_state_changed)


func _exit_tree() -> void:
	finish()


## Lanza el plano. Devuelve false (y no toca nada) si ya se ha visto o si otro cine tiene el control.
## muted_lights: luces de juego que se apagan durante el plano y vuelven a como estaban.
func play(mole: Mole, muted_lights: Array[Light3D] = []) -> bool:
	if is_playing or seen_this_session or GameState.is_cine:
		return false
	seen_this_session = true
	is_playing = true
	_t = 0.0
	_scratch_started = false
	_mole = mole
	_prev_camera = get_viewport().get_camera_3d()
	for light: Light3D in muted_lights:
		if light.visible:
			light.visible = false
			_muted_lights.append(light)
	GameState.set_cine(true)
	if _mole != null:
		_mole.set_cine_control(true)
	_moon.visible = true
	_helmet.visible = true
	_camera.make_current()
	set_process(true)
	set_process_input(true)
	_pose_helmet()
	return true


## Fin único e idempotente: vuelve la cámara de juego, se apaga y calla todo, Tento recupera el control.
func finish() -> void:
	if not is_playing:
		return
	is_playing = false
	_rest()
	for light: Light3D in _muted_lights:
		if is_instance_valid(light):
			light.visible = true
	_muted_lights.clear()
	if is_instance_valid(_prev_camera) and _prev_camera.is_inside_tree():
		_prev_camera.make_current()
	else:
		_camera.clear_current()
	_prev_camera = null
	if is_instance_valid(_mole):
		_mole.set_cine_control(false)
	_mole = null
	GameState.set_cine(false)
	finished.emit()


func _process(delta: float) -> void:
	advance(delta)


## Un paso del plano. Público para probarlo sin fotogramas.
func advance(delta: float) -> void:
	if not is_playing:
		return
	_t += delta
	if _t >= total_s:
		finish()
		return
	_pose_helmet()
	_step_scratch()


## Cualquier tecla o botón salta, igual que en CineDirector. Se consume todo: nada llega al tablero.
func _input(event: InputEvent) -> void:
	if not is_playing:
		return
	get_viewport().set_input_as_handled()
	var pressed: bool = (event is InputEventKey or event is InputEventMouseButton or event is InputEventJoypadButton) \
			and event.is_pressed() and not event.is_echo()
	if pressed:
		finish()


func _on_cine_state_changed(active: bool) -> void:
	if not active:
		finish()  # Otro (new_round, load_level) ha soltado el cine: no se queda la cámara en el jardín.


func _rest() -> void:
	set_process(false)
	set_process_input(false)
	_moon.visible = false
	_helmet.light_energy = 0.0
	_helmet.visible = false
	_scratch.stop()


## Vaivén con periodos que no encajan entre sí: parece alguien trabajando y es siempre igual (sin azar).
func _pose_helmet() -> void:
	var sway := Vector3(sin(_t * 5.3) * 0.7 + sin(_t * 11.9) * 0.3, sin(_t * 7.7), sin(_t * 2.9 + 0.6))
	_helmet.position = helmet_rest + sway * helmet_sway
	var alive: float = 1.0 - clampf((_t - light_out_s) / maxf(light_fade_s, 0.001), 0.0, 1.0)
	_helmet.light_energy = helmet_energy * alive * (0.9 + 0.1 * sin(_t * 17.0))


func _step_scratch() -> void:
	if not _scratch_started and _t >= scratch_from_s:
		_scratch_started = true
		_scratch.volume_db = scratch_db
		_scratch.play()
	if _t >= scratch_to_s:
		_scratch.stop()
	elif _t > scratch_to_s - scratch_fade_s:
		var left: float = (scratch_to_s - _t) / maxf(scratch_fade_s, 0.001)
		_scratch.volume_db = scratch_db + linear_to_db(maxf(left, 0.001))
