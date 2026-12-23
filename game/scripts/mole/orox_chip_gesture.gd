class_name OroxChipGesture
extends RefCounted
## T-309 (T-273.4, parte código): gesto de la mano izquierda de Orox al tomar y encajar el chip.
## Reloj propio (step(dt)), sin Timers: los eventos salen por frame del clip (datos en orox.json, bloque "chip").
## Si el AnimationPlayer no trae el clip (glb v3 aún no está en el juego, T-209.5/D-028) el gesto se omite:
## begin() devuelve false, sin error ni aviso. Reentrada: begin() reinicia el reloj y se puede repetir.

## Cada evento lleva el frame del clip en que salta.
signal chip_taken(at_frame: int)
signal chip_seated(at_frame: int)
signal chip_clicked(at_frame: int)
signal gesture_finished(clip: StringName)

const DATA_PATH: String = "res://data/minesweeper3d/orox.json"
const KIND_TAKE: StringName = &"take"
const KIND_MOUNT: StringName = &"mount"

var fps: float = 30.0
var take_clip: StringName = &"chip_take"
var mount_clip: StringName = &"chip_mount"
var take_clip_frames: int = 15
var take_frame: int = 8
var mount_clip_frames: int = 18
var mount_frame: int = 12
var click_frame: int = 13
var hook_slot_m: Vector3 = Vector3(0.20, -0.33, 0.75)
var port_bone: StringName = &"socket_belt_L"
var anchor: StringName = &"anchor_chip_01"

var _kind: StringName = &""
var _clip: StringName = &""
var _t: float = 0.0
var _fired_main: bool = false
var _fired_click: bool = false


static func load_from_file(path: String = DATA_PATH) -> OroxChipGesture:
	var g: OroxChipGesture = OroxChipGesture.new()
	if not FileAccess.file_exists(path):
		return g
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if parsed is Dictionary:
		g.apply_data((parsed as Dictionary).get("chip", {}))
	return g


func apply_data(chip: Dictionary) -> void:
	fps = maxf(float(chip.get("gesture_fps", fps)), 1.0)
	take_clip = StringName(chip.get("take_clip", String(take_clip)))
	mount_clip = StringName(chip.get("mount_clip", String(mount_clip)))
	take_clip_frames = int(chip.get("take_clip_frames", take_clip_frames))
	take_frame = int(chip.get("take_frame", take_frame))
	mount_clip_frames = int(chip.get("mount_clip_frames", mount_clip_frames))
	mount_frame = int(chip.get("mount_frame", mount_frame))
	click_frame = int(chip.get("mount_click_frame", click_frame))
	port_bone = StringName(chip.get("port_bone", String(port_bone)))
	anchor = StringName(chip.get("anchor", String(anchor)))
	var slot: Variant = chip.get("hook_slot_m", null)
	if slot is Array and (slot as Array).size() == 3:
		var a: Array = slot
		hook_slot_m = Vector3(float(a[0]), float(a[1]), float(a[2]))


func clip_for(kind: StringName) -> StringName:
	return take_clip if kind == KIND_TAKE else mount_clip


## Arranca el gesto. false (sin aviso) si el reproductor no tiene el clip. Reinicia cualquier gesto en curso.
func begin(kind: StringName, player: AnimationPlayer) -> bool:
	var clip: StringName = clip_for(kind)
	if player == null or not is_instance_valid(player) or not player.has_animation(clip):
		return false
	start_clock(kind)
	return true


## Arranca solo el reloj de eventos (los tests y los modos sin clip lo usan directamente).
func start_clock(kind: StringName) -> void:
	_kind = kind
	_clip = clip_for(kind)
	_t = 0.0
	_fired_main = false
	_fired_click = false


func is_active() -> bool:
	return _kind != &""


func current_kind() -> StringName:
	return _kind


func cancel() -> void:
	_kind = &""
	_clip = &""
	_t = 0.0


func frame() -> int:
	return int(floor(_t * fps + 0.0001))


func length_s() -> float:
	var frames: int = take_clip_frames if _kind == KIND_TAKE else mount_clip_frames
	return float(frames) / fps


func step(delta: float) -> void:
	if _kind == &"":
		return
	_t += delta
	var f: int = frame()
	if not _fired_main:
		var main_frame: int = take_frame if _kind == KIND_TAKE else mount_frame
		if f >= main_frame:
			_fired_main = true
			if _kind == KIND_TAKE:
				chip_taken.emit(f)
			else:
				chip_seated.emit(f)
	if _kind == KIND_MOUNT and not _fired_click and f >= click_frame:
		_fired_click = true
		chip_clicked.emit(f)
	if _t >= length_s():
		var done: StringName = _clip
		cancel()
		gesture_finished.emit(done)
