class_name OroxChipDelivery
extends RefCounted
## T-273.4: secuencia del chip en la primera victoria (toma -> encaje -> texto). Reloj propio, reentrante:
## begin() reinicia todo y reset() (la R) deja el estado limpio sin nada suelto.
## El gancho y el piloto se cuelgan de las señales; si faltan los clips (glb v3 aun fuera del juego) no hay gesto ni error.

signal text_requested(key: StringName)
signal sequence_finished
signal sequence_reset

const TEXT_KEY: StringName = &"chip_received_01"

enum Phase { IDLE, TAKE, MOUNT, DONE }

var gesture: OroxChipGesture = OroxChipGesture.load_from_file()
var phase: Phase = Phase.IDLE
var chip_in_hand: bool = false
var chip_mounted: bool = false
var text_sent: bool = false


func _init() -> void:
	gesture.chip_taken.connect(_on_taken)
	gesture.chip_seated.connect(_on_seated)
	gesture.gesture_finished.connect(_on_finished)


## player puede ser null o no traer los clips: se avanza igual con el reloj (modo sin clip), solo sin pose.
func begin(player: AnimationPlayer = null) -> void:
	reset(false)
	phase = Phase.TAKE
	if not gesture.begin(OroxChipGesture.KIND_TAKE, player):
		gesture.start_clock(OroxChipGesture.KIND_TAKE)


func step(delta: float) -> void:
	gesture.step(delta)


func is_active() -> bool:
	return phase == Phase.TAKE or phase == Phase.MOUNT


func reset(announce: bool = true) -> void:
	gesture.cancel()
	phase = Phase.IDLE
	chip_in_hand = false
	chip_mounted = false
	text_sent = false
	if announce:
		sequence_reset.emit()


func _on_taken(_f: int) -> void:
	chip_in_hand = true


func _on_seated(_f: int) -> void:
	chip_in_hand = false
	chip_mounted = true
	if not text_sent:
		text_sent = true
		text_requested.emit(TEXT_KEY)


func _on_finished(clip: StringName) -> void:
	if clip == gesture.take_clip:
		phase = Phase.MOUNT
		gesture.start_clock(OroxChipGesture.KIND_MOUNT)
	else:
		phase = Phase.DONE
		sequence_finished.emit()
