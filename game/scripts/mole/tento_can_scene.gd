class_name TentoCanScene
extends Node3D
## T-383 / T.5: primera victoria de Tento. Baja el gancho oxidado con la lata 0417 abierta y vacia, la casa paga
## (golpe de lata, T-385) y el gancho sube. Sin chip, sin montaje, sin tocar el esqueleto: el nodo es top_level.
## El libro M3 lo pinta el cine de la victoria (CrtScreens). Reentrada: reset() lo deja todo limpio.

signal can_paid
## T-444 (spec T-442): E1 la lata entra en cuadro (t = deliver_start) y E6 el gancho tira hacia arriba (t = ascend_at).
signal can_hook_spawned
signal can_lift_started
signal sequence_done

enum Stage { IDLE, WAIT, DESCEND, HOLD, ASCEND, DONE }

const HOOK_SCENE: String = "res://assets/models/characters/orox_modules/pawn_hook.glb"
const CAN_SCENE: String = "res://assets/models/props/can_peach_syrup.glb"
## T-426: modelo real de la lata 0417 (llega del tech-artist). Si existe, manda a escala 1.0; si no, el placeholder.
const CAN_REAL_SCENE: String = "res://assets/models/props/can_0417.glb"

@export var hook_start_height_m: float = 3.2  # PLACEHOLDER_ajuste: techo real lo afina el tech-artist.
@export var hook_origin_above_hand_m: float = 0.215
@export var can_slot_local: Vector3 = Vector3(0.0, -0.215, 0.0)
@export var can_scale: float = 0.6  # PLACEHOLDER_ajuste: escala del placeholder hasta tener la lata 0417.
@export var can_real_scale: float = 1.0  # escala del modelo real can_0417.glb (1 ud = 1 m).
## T-439: lata real con origen base_center. Fondo interior de la garganta del gancho en y=-0.288 (pawn_hook.glb, medido)
## y can_0417_grip a Z 0.170-0.178 (brief T-391, medio 0.174): y = -(0.288 + 0.174).
@export var can_real_slot_local: Vector3 = Vector3(0.0, -0.462, 0.0)

## T-444: tiempos y dB de los eventos de la lata (spec T-442 §2). dB relativos a Audio.tento_can_drop_db.
@export var can_rattle_spawn_rel_db: float = -14.0
@export var can_rattle_lift_rel_db: float = -8.0
## Duda de la spec §9 (la decide el CEO): 0 = set_down en el frame 0 del cobro; 0.14 = cola tras el golpe.
@export var can_hook_cut_at_s: float = 2.55
@export var can_hook_cut_fade_s: float = 0.06
@export var can_set_down_delay_s: float = 0.0
@export var can_creak_delay_s: float = 0.14
@export var can_settle_deg: float = 3.0
@export var can_settle_hz: float = 2.0
@export var can_settle_zeta: float = 0.25
@export var can_settle_s: float = 0.6
@export var can_lift_tilt_deg: float = 4.0
@export var can_lift_tilt_s: float = 0.2
@export var can_lid_open_deg: float = -6.0  # T-483: -6 abre MAS la tapa (96,9 grados en geometria); +6 la cierra. T-442 E5 dice "+6", ambiguo.
@export var can_lid_open_s: float = 0.35

## T-498 (D-068 B): luz de acento para que se lea el 0417. Recorte calido y corto, en el lado de la etiqueta (+Z local de la lata, el que mira a Tento).
@export var can_accent_enabled: bool = true
@export var can_accent_color: Color = Color(1.0, 0.72, 0.45)
@export var can_accent_energy: float = 0.6
@export var can_accent_range_m: float = 0.55
@export var can_accent_offset_local: Vector3 = Vector3(-0.12, 0.10, 0.24)  # respecto al centro de la lata: algo a un lado y arriba, rasante

const CAN_ACCENT_LAYER: int = 2
const EV_SPAWN: int = 1
const EV_SET_DOWN: int = 2
const EV_CREAK: int = 4
const EV_LIFT: int = 8
const EV_HOOK_CUT: int = 16  # T-453: fade del rattle de E1 antes del golpe de E3

var stage: Stage = Stage.IDLE
var hook: Node3D
var paid: bool = false
var _t: float = 0.0
var _deliver_start_s: float = 1.2
var _descend_s: float = 1.4
var _ascend_s: float = 1.0
var _pay_at_s: float = 2.6
var _ascend_at_s: float = 3.1
var _offset_m: float = 0.35
var _hand_h: float = 0.75
var _sway_deg: float = 4.0
var _hook_target: Vector3 = Vector3.ZERO
var _fired: int = 0  # mascara de eventos ya disparados en este start() (sin Timer: reset() lo limpia todo)
var _pay_t: float = -1.0  # _t en que se cobro; base de balanceo, set_down y crujido
var _can_node: Node3D
var _lid_node: Node3D
var _can_pivot: Vector3 = Vector3.ZERO  # can_0417_grip en local de la lata, ya escalado
var _can_base_pos: Vector3 = Vector3.ZERO


func _init() -> void:
	top_level = true


func _ready() -> void:
	_load_data()
	Events.board_reset.connect(reset)
	Events.mine_exploded.connect(func(_c: Vector2i) -> void: reset())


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
	_pay_at_s = float(c.get("can_pay_at_s", _deliver_start_s + _descend_s))
	_ascend_at_s = float(c.get("can_ascend_at_s", _pay_at_s + 0.5))
	can_creak_delay_s = float(c.get("can_creak_delay_s", can_creak_delay_s))
	can_lift_tilt_deg = float(c.get("can_lift_tilt_deg", can_lift_tilt_deg))
	can_settle_deg = float(c.get("can_settle_deg", can_settle_deg))
	can_settle_hz = float(c.get("can_settle_hz", can_settle_hz))
	can_settle_zeta = float(c.get("can_settle_zeta", can_settle_zeta))
	can_settle_s = float(c.get("can_settle_s", can_settle_s))


## true si arranca: solo en la primera victoria (marca de progreso aun sin consumir).
func start(anchor: Vector3, forward: Vector3) -> bool:
	if UserPrefs.get_bool(UserPrefs.SECTION_PROGRESS, UserPrefs.KEY_CHIP_SHOWN, false):
		return false
	UserPrefs.set_bool(UserPrefs.SECTION_PROGRESS, UserPrefs.KEY_CHIP_SHOWN, true)
	reset()
	var f: Vector3 = Vector3(forward.x, 0.0, forward.z)
	f = f.normalized() if f.length() > 0.001 else Vector3(0.0, 0.0, -1.0)
	var above: float = -can_real_slot_local.y if ResourceLoader.exists(CAN_REAL_SCENE) else hook_origin_above_hand_m
	_hook_target = anchor + f * _offset_m + Vector3(0.0, _hand_h + above, 0.0)
	global_position = Vector3(_hook_target.x, hook_start_height_m, _hook_target.z)
	rotation = Vector3(0.0, atan2(-f.x, -f.z), 0.0)
	stage = Stage.WAIT
	_t = 0.0
	return true


func is_active() -> bool:
	return stage != Stage.IDLE and stage != Stage.DONE


func reset() -> void:
	if hook != null:
		hook.queue_free()
		hook = null
	stage = Stage.IDLE
	paid = false
	_t = 0.0
	_fired = 0
	_pay_t = -1.0
	_can_node = null
	_lid_node = null
	rotation.z = 0.0
	Audio.stop_tento_can_sfx()


func _physics_process(delta: float) -> void:
	step(delta)


func step(delta: float) -> void:
	if stage == Stage.IDLE or stage == Stage.DONE:
		return
	_t += delta
	if stage == Stage.WAIT and _t >= _deliver_start_s:
		_spawn_hook()
		stage = Stage.DESCEND
		_fire(EV_SPAWN)
	if stage == Stage.DESCEND:
		var u: float = clampf((_t - _deliver_start_s) / _descend_s, 0.0, 1.0)
		global_position.y = lerpf(hook_start_height_m, _hook_target.y, 1.0 - pow(1.0 - u, 3.0))
		rotation.z = deg_to_rad(_sway_deg) * (1.0 - u) * sin(u * TAU * 2.0)
		if u >= 1.0:
			rotation.z = 0.0
			stage = Stage.HOLD
	if stage == Stage.HOLD and not paid and _t >= _pay_at_s:
		paid = true
		_pay_t = _t
		Audio.play_tento_can_drop()
		can_paid.emit()
	if stage == Stage.HOLD and _t >= _ascend_at_s:
		stage = Stage.ASCEND
		_step_cues()  # pendientes E3/E5 antes que E6 si un frame cruza varios umbrales
		_fire(EV_LIFT)
	_step_cues()
	if stage == Stage.ASCEND:
		var u2: float = clampf((_t - _ascend_at_s) / _ascend_s, 0.0, 1.0)
		global_position.y = lerpf(_hook_target.y, hook_start_height_m, u2 * u2)
		if u2 >= 1.0:
			if hook != null:
				hook.queue_free()
				hook = null
			stage = Stage.DONE
			sequence_done.emit()


## Marcas por umbral de _t (>=, nunca ==) y una sola vez por start(): un delta grande no repite ni se salta eventos.
## El sonido va tras resolver el estado (L-331); las señales salen despues del sonido.
func _fire(ev: int) -> void:
	if _fired & ev != 0:
		return
	_fired |= ev
	match ev:
		EV_SPAWN:
			Audio.play_can_rattle(can_rattle_spawn_rel_db, false)
			can_hook_spawned.emit()
		EV_HOOK_CUT:
			Audio.fade_can_rattle_hook(can_hook_cut_fade_s)
		EV_SET_DOWN:
			Audio.play_can_set_down()
		EV_CREAK:
			Audio.play_can_lid_creak()
		EV_LIFT:
			Audio.play_can_rattle(can_rattle_lift_rel_db)
			can_lift_started.emit()


func _step_cues() -> void:
	if _fired & EV_SPAWN != 0 and _t >= can_hook_cut_at_s:
		_fire(EV_HOOK_CUT)
	if _pay_t >= 0.0:
		if _t >= _pay_t + can_set_down_delay_s:
			_fire(EV_SET_DOWN)
		if _t >= _pay_t + can_creak_delay_s:
			_fire(EV_CREAK)
	_apply_can_pose()


## Cabeceo sobre X local en torno a can_0417_grip (nunca Y: la etiqueta mira a Tento). Tapa +6 grados solo si hay can_0417_lid.
func _apply_can_pose() -> void:
	if _can_node == null or not is_instance_valid(_can_node):
		return
	var deg: float = 0.0
	if _pay_t >= 0.0:
		deg += FlagThrowMath.wobble_deg(_t - _pay_t, can_settle_deg, can_settle_hz, can_settle_zeta, can_settle_s)
	if _fired & EV_LIFT != 0:
		var u: float = clampf((_t - _ascend_at_s) / maxf(can_lift_tilt_s, 0.001), 0.0, 1.0)
		deg -= can_lift_tilt_deg * sin(u * PI)
	var b: Basis = Basis(Vector3.RIGHT, deg_to_rad(deg))
	_can_node.basis = b * Basis.from_scale(_can_node.scale)
	_can_node.position = _can_base_pos + _can_pivot - b * _can_pivot
	if _lid_node != null and is_instance_valid(_lid_node) and _fired & EV_CREAK != 0:
		var lu: float = clampf((_t - _pay_t - can_creak_delay_s) / maxf(can_lid_open_s, 0.001), 0.0, 1.0)
		_lid_node.rotation.x = deg_to_rad(can_lid_open_deg) * sin(lu * PI)


func _spawn_hook() -> void:
	if hook != null:
		hook.queue_free()
	hook = Node3D.new()
	hook.name = "PawnHook"
	add_child(hook)
	var hs: PackedScene = load(HOOK_SCENE) as PackedScene if ResourceLoader.exists(HOOK_SCENE) else null
	if hs != null:
		hook.add_child(hs.instantiate())
	var pick: Dictionary = pick_can(ResourceLoader.exists(CAN_REAL_SCENE))
	var cs: PackedScene = load(pick["path"]) as PackedScene if ResourceLoader.exists(pick["path"]) else null
	var can: Node3D = cs.instantiate() as Node3D if cs != null else Node3D.new()
	can.name = "Can0417"
	can.position = can_real_slot_local if bool(pick["real"]) else can_slot_local
	can.scale = Vector3.ONE * float(pick["scale"])
	hook.add_child(can)
	_can_node = can
	_can_base_pos = can.position
	var grip: Node = can.find_child("can_0417_grip", true, false)
	_can_pivot = ((grip as Node3D).position * can.scale.x) if grip is Node3D else Vector3.ZERO
	var lid: Node = can.find_child("can_0417_lid", true, false)
	_lid_node = lid as Node3D
	if can_accent_enabled and bool(pick["real"]):
		var lamp := OmniLight3D.new()
		lamp.name = "CanAccent"
		lamp.light_color = can_accent_color
		lamp.light_energy = can_accent_energy
		lamp.omni_range = can_accent_range_m
		lamp.omni_attenuation = 1.6
		lamp.shadow_enabled = false
		# Solo ilumina la lata (capa visual 2): gancho, Tento y fondo quedan como antes.
		lamp.light_cull_mask = 1 << (CAN_ACCENT_LAYER - 1)
		for m: Node in can.find_children("*", "MeshInstance3D", true, false):
			(m as MeshInstance3D).layers |= 1 << (CAN_ACCENT_LAYER - 1)
		lamp.position = can.position + Vector3(0.0, 0.09, 0.0) + can_accent_offset_local
		hook.add_child(lamp)


## T-426: elige modelo y escala de la lata. real_exists = si can_0417.glb esta en el proyecto.
## Devuelve {path, scale, real}. Sin el asset real: placeholder a can_scale (comportamiento previo).
func pick_can(real_exists: bool) -> Dictionary:
	if real_exists:
		return {"path": CAN_REAL_SCENE, "scale": can_real_scale, "real": true}
	return {"path": CAN_SCENE, "scale": can_scale, "real": false}
