extends Node
## Escena de prueba A5 (T-021.E6): Tento con mole_v2_rig andando y corriendo por el diorama real a
## cámara de juego. No es del juego. Abre main.tscn como hijo y, con autostart, hace un recorrido por
## script con la entrada del jugador (acciones move_*, como un mando analógico): walk a
## walk_anim_speed_mps y run a run_anim_speed_mps de board.json. Mientras tanto mide:
## - pasos: cada Events.footstep con el frame del clip dominante (deben caer en
##   animation.walk_footstep_frames / run_footstep_frames);
## - patinaje: velocidad horizontal del pie apoyado (el más bajo) en pantalla de mundo, por tramo.
## El resultado queda en `report` (game_eval) y se imprime al acabar («A5 REPORT …»).
## También la usa el escenario de capturas tests/a5/a5_shots.gd con autostart = false.

## Recorrido por script al arrancar. false = lo maneja otro (el jugador o un escenario de capturas).
@export var autostart: bool = true
## Tramos del recorrido: (x, y) = dirección del stick (x derecha, y adelante), z = velocidad en m/s
## (-1 = run de los datos, -2 = walk de los datos, 0 = parado), w = segundos.
@export var route: Array[Vector4] = [
	Vector4(0, 0, 0, 1.0), Vector4(0, 1, -2, 2.5), Vector4(0, 0, 0, 0.6), Vector4(1, 0, -1, 1.2),
	Vector4(0, 0, 0, 0.6), Vector4(-1, 0, -1, 1.6), Vector4(0, 0, 0, 0.6), Vector4(0, 1, -2, 2.0),
	Vector4(0, 0, 0, 0.8),
]
## Segundos al principio de cada tramo que no cuentan para el patinaje (aceleración y giro).
@export var settle_s: float = 0.35
## Altura sobre el pie más bajo del tramo hasta la que un pie cuenta como apoyado.
@export var contact_height_m: float = 0.015
@export var left_foot_bone: StringName = &"LeftFoot"
@export var right_foot_bone: StringName = &"RightFoot"

const MOVE_ACTIONS: Array[StringName] = [&"move_left", &"move_right", &"move_forward", &"move_back"]

var report: Dictionary = {"segments": [], "footsteps": [], "done": false}
var main: Node
var mole: Mole

var _config: GameConfig
var _skeleton: Skeleton3D
var _feet: PackedInt32Array = PackedInt32Array()
var _segment: Dictionary = {}
var _segment_time: float = 0.0
var _prev_contact: int = -1
var _prev_contact_pos: Vector3 = Vector3.ZERO


func _ready() -> void:
	# Después del animador: mide la pose ya avanzada en este frame.
	process_priority = 100
	main = get_node_or_null(^"Main")
	if main != null:
		attach(main)
	if autostart and mole != null:
		_run_route.call_deferred()


## Engancha la escena principal (también desde un escenario de capturas).
func attach(main_node: Node) -> void:
	main = main_node
	mole = main.get_node(^"World/Mole") as Mole
	_config = GameState.config
	var found: Array[Node] = mole.find_children("*", "Skeleton3D", true, false)
	_skeleton = found[0] as Skeleton3D if not found.is_empty() else null
	if _skeleton != null:
		_feet = PackedInt32Array([_skeleton.find_bone(left_foot_bone), _skeleton.find_bone(right_foot_bone)])
	if not Events.footstep.is_connected(_on_footstep):
		Events.footstep.connect(_on_footstep)


## Velocidad de juego → magnitud del stick (MoleMotion.magnitude_for_ratio con los datos, revisión
## T-021.E15 B4: si cambia la curva del mando, la prueba sigue midiendo la velocidad pedida).
func stick_for_speed(speed_mps: float) -> float:
	if speed_mps <= 0.0:
		return 0.0
	return MoleMotion.magnitude_for_ratio(speed_mps / _config.max_speed_mps,
			_config.get_float("input", "gamepad_move_deadzone", 0.2),
			_config.get_float("input", "gamepad_turn_only_max", 0.45),
			_config.get_float("character", "gamepad_min_walk_speed_ratio", 0.4))


## Pulsa las acciones de movimiento con un stick en direction a la velocidad pedida.
## Input.action_press vale aquí solo porque Mole lee el movimiento por sondeo (Input.get_vector).
## No lo copies para acciones que se leen por evento (probe, flag...): no llegan a
## _unhandled_input (L-038); usa Input.parse_input_event con un InputEventAction.
func set_move(direction: Vector2, speed_mps: float, label: String = "") -> void:
	for action: StringName in MOVE_ACTIONS:
		Input.action_release(action)
	_close_segment()
	var magnitude: float = stick_for_speed(speed_mps)
	if magnitude > 0.0 and direction != Vector2.ZERO:
		var stick: Vector2 = direction.normalized() * magnitude
		if stick.x > 0.0:
			Input.action_press(&"move_right", stick.x)
		elif stick.x < 0.0:
			Input.action_press(&"move_left", -stick.x)
		if stick.y > 0.0:
			Input.action_press(&"move_forward", stick.y)
		elif stick.y < 0.0:
			Input.action_press(&"move_back", -stick.y)
	_segment = {"label": label if label != "" else "%.1f m/s" % speed_mps, "target_mps": speed_mps,
			"time": 0.0, "speed_sum": 0.0, "slip_sum": 0.0, "slip_along_sum": 0.0, "slip_time": 0.0, "min_foot_y": INF}
	_segment_time = 0.0
	_prev_contact = -1


## Velocidad del tramo según el código de route (-1 run, -2 walk).
func route_speed(code: float) -> float:
	if code == -1.0:
		return _config.run_anim_speed_mps
	if code == -2.0:
		return _config.walk_anim_speed_mps
	return code


func finish() -> void:
	set_move(Vector2.ZERO, 0.0, "fin")
	_segment = {}
	report["done"] = true
	print("A5 REPORT ", JSON.stringify(report))


func _process(delta: float) -> void:
	if GameState.is_paused:
		GameState.set_paused(false)  # L-012: la ventana sin foco pausa el juego.
	if _segment.is_empty() or _skeleton == null:
		return
	_segment_time += delta
	if _segment_time < settle_s:
		return
	var speed: float = Vector2(mole.velocity.x, mole.velocity.z).length()
	_segment["time"] = float(_segment["time"]) + delta
	_segment["speed_sum"] = float(_segment["speed_sum"]) + speed * delta
	# Pie apoyado = el más bajo; patina si se mueve en horizontal mientras sigue apoyado.
	var xform: Transform3D = _skeleton.get_global_transform_interpolated()
	var low: int = -1
	var low_pos: Vector3 = Vector3.ZERO
	for i: int in _feet.size():
		if _feet[i] < 0:
			continue
		var pos: Vector3 = xform * _skeleton.get_bone_global_pose(_feet[i]).origin
		if low < 0 or pos.y < low_pos.y:
			low = i
			low_pos = pos
	if low < 0:
		return
	_segment["min_foot_y"] = minf(float(_segment["min_foot_y"]), low_pos.y)
	var planted: bool = low_pos.y <= float(_segment["min_foot_y"]) + contact_height_m
	if planted and low == _prev_contact:
		var step: Vector2 = Vector2(low_pos.x - _prev_contact_pos.x, low_pos.z - _prev_contact_pos.z)
		_segment["slip_sum"] = float(_segment["slip_sum"]) + step.length()
		# Con signo a lo largo de la marcha: + el pie se adelanta (clip lento), - se va atrás (rápido).
		var heading: Vector2 = Vector2(mole.velocity.x, mole.velocity.z).normalized()
		_segment["slip_along_sum"] = float(_segment["slip_along_sum"]) + step.dot(heading)
		_segment["slip_time"] = float(_segment["slip_time"]) + delta
	_prev_contact = low if planted else -1
	_prev_contact_pos = low_pos


func _run_route() -> void:
	var tree: SceneTree = get_tree()
	for step: Vector4 in route:
		set_move(Vector2(step.x, step.y), route_speed(step.z))
		await tree.create_timer(step.w).timeout
	finish()


func _close_segment() -> void:
	if _segment.is_empty() or float(_segment["time"]) <= 0.0:
		return
	var t: float = float(_segment["time"])
	var slip_t: float = float(_segment["slip_time"])
	(report["segments"] as Array).append({
		"label": _segment["label"],
		"mean_speed_mps": snappedf(float(_segment["speed_sum"]) / t, 0.001),
		"planted_slip_mps": snappedf(float(_segment["slip_sum"]) / slip_t, 0.001) if slip_t > 0.0 else -1.0,
		"planted_slip_along_mps": snappedf(float(_segment["slip_along_sum"]) / slip_t, 0.001) if slip_t > 0.0 else 0.0,
		"planted_fraction": snappedf(slip_t / t, 0.01),
	})


func _on_footstep() -> void:
	var animator := mole.animator as MoleAnimatorTree
	if animator == null:
		return
	var speed: float = Vector2(mole.velocity.x, mole.velocity.z).length()
	var clip: StringName = MoleAnimator.ANIM_RUN if speed >= _config.walk_run_threshold_mps else MoleAnimator.ANIM_WALK
	var position_s: float = float(animator.get_animation_tree().get(MoleAnimatorTree.P_CLIP_POSITION[clip]))
	var fps: float = float(_config.get_int("animation", "fps", 30))
	(report["footsteps"] as Array).append({"clip": clip, "frame": snappedf(position_s * fps, 0.01),
			"speed_mps": snappedf(speed, 0.01)})
