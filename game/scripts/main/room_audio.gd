class_name RoomAudio
extends Node
## T-045i: ambiente de la sala (audio/briefs/T-045-audio.md, «Integración»). Solo escucha: no emite nada.
## room_ambience suena en todo el nivel; el zumbido del neón cuelga del respiradero (L4) y el de los CRT
## del grupo de monitores de la pared norte. T-037.24: las anclas son @export Node3D asignadas en main.tscn
## (antes se buscaban por nombre: renombrar el tubo dejaba el zumbido mudo). Bus Ambience (default_bus_layout.tres).

const BUS_AMBIENCE: StringName = &"Ambience"

@export var room_ambience: AudioStream = preload("res://assets/audio/sfx/room_ambience.ogg")
@export var room_ambience_db: float = -11.9  # T-073 (#16): L0 de presión es la cama de sala; esto queda ~4 dB debajo y no se suman dos camas.
@export var neon_buzz: AudioStream = preload("res://assets/audio/sfx/neon_buzz_loop.ogg")
@export var neon_buzz_db: float = -7.0  # T-073 (#15): a la par de la sala (-20 del mapa +1: la reexportación quedó 1 dB más baja); antes tapaba los pasos cerca del tubo de L4.
@export var neon_buzz_max_distance_m: float = 8.0
## Tubo de L4: el zumbido cuelga de este nodo.
@export var neon_anchor: Node3D
@export var crt_hum: AudioStream = preload("res://assets/audio/sfx/crt_hum_loop.ogg")
@export var crt_hum_db: float = -6.1
@export var crt_hum_max_distance_m: float = 6.0
## Un solo zumbido en el centro del grupo de monitores.
@export var monitors_anchor: Node3D


func _ready() -> void:
	if AudioServer.get_bus_index(BUS_AMBIENCE) < 0:
		push_error("RoomAudio: falta el bus «%s» en default_bus_layout.tres" % BUS_AMBIENCE)
	if not Audio.has_audio_output():
		return  # Sin salida (Dummy): un bucle vivo al salir no se libera (ver Audio.has_audio_output).
	var bed := AudioStreamPlayer.new()
	bed.name = "RoomAmbience"
	bed.stream = room_ambience
	bed.volume_db = room_ambience_db
	bed.bus = BUS_AMBIENCE
	add_child(bed)
	bed.play()
	_attach_loop(neon_anchor, "NeonBuzz", neon_buzz, neon_buzz_db, neon_buzz_max_distance_m)
	_attach_loop(monitors_anchor, "CrtHum", crt_hum, crt_hum_db, crt_hum_max_distance_m)


func _attach_loop(anchor: Node3D, player_name: String, stream: AudioStream, db: float, max_distance_m: float) -> void:
	if anchor == null:
		push_warning("RoomAudio: ancla sin asignar; %s no suena" % player_name)
		return
	var player := AudioStreamPlayer3D.new()
	player.name = player_name
	player.stream = stream
	player.volume_db = db
	player.bus = BUS_AMBIENCE
	player.max_distance = max_distance_m
	player.attenuation_model = AudioStreamPlayer3D.ATTENUATION_INVERSE_DISTANCE
	anchor.add_child(player)
	player.play()
