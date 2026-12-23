extends Node
## T-581: grabador de frames a CSV para QA. Sin editor ni rutas /root: usa get_tree().root.get_node_or_null.
## Columnas: time_s,frame,pos_x,pos_y,pos_z,vel_x,vel_y,vel_z,speed_h,gear,fast,phase,fps
## gear: slow|fast|none (none = Mole sin MoleGears); phase: nombre de GameState.Phase (o "?").
## Reentrante: start() corta una grabacion previa (cierra su fichero) antes de abrir otra; stop() es
## idempotente. El nodo se llama "FrameRecorder" bajo root y se libera al parar.
##
## Uso desde game_eval (juego en marcha; el fichero esta fuera de res://, se carga por codigo fuente):
##   var S := GDScript.new()
##   S.source_code = FileAccess.get_file_as_string("./tools/godot/frame_recorder.gd")
##   S.reload()
##   var ok: bool = S.new().begin(get_tree(), "./game/tests/captures/T-546/rec.csv", 600)
##   ... luego, en otra llamada (hay que recargar S igual; stop es static y busca el nodo por nombre):
##   var n: int = S.stop(get_tree())      # filas escritas; idempotente
## max_frames 0 = hasta stop. Si el juego ya tiene un FrameRecorder, begin() lo para antes (reentrada).

const NODE_NAME: StringName = &"FrameRecorder"
const HEADER: String = "time_s,frame,pos_x,pos_y,pos_z,vel_x,vel_y,vel_z,speed_h,gear,fast,phase,fps"
const FLUSH_EVERY: int = 30

var rows: int = 0
var max_frames: int = 0
var path: String = ""
var _file: FileAccess
var _t: float = 0.0
var _mole: Node3D


## Empieza a grabar (este nodo se cuelga de root). Devuelve true si abre el fichero.
func begin(tree: SceneTree, out_path: String, max_frames_: int = 0) -> bool:
	stop(tree)
	name = NODE_NAME
	path = out_path
	max_frames = max_frames_
	var dir: String = out_path.get_base_dir()
	if not dir.is_empty():
		DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(dir))
	_file = FileAccess.open(out_path, FileAccess.WRITE)
	if _file == null:
		push_error("FrameRecorder: no puedo abrir %s (err %d)" % [out_path, FileAccess.get_open_error()])
		free()
		return false
	_file.store_line(HEADER)
	tree.root.add_child(self)
	return true


## Para y cierra la grabacion en curso. Devuelve filas escritas (0 si no habia). Idempotente.
static func stop(tree: SceneTree) -> int:
	var rec: Node = tree.root.get_node_or_null(NodePath(String(NODE_NAME)))
	if rec == null:
		return 0
	var n: int = rec.get("rows")
	rec.call("_close")
	tree.root.remove_child(rec)
	rec.queue_free()
	return n


func _process(delta: float) -> void:
	if _file == null:
		return
	_t += delta
	if _mole == null or not is_instance_valid(_mole):
		_mole = _find_mole()
	var pos := Vector3.ZERO
	var vel := Vector3.ZERO
	var gear := "none"
	var fast := false
	if _mole != null:
		pos = _mole.global_position
		if _mole is CharacterBody3D:
			vel = (_mole as CharacterBody3D).velocity
		var fv: Variant = _mole.get("_fast_gear")
		var gv: Variant = _mole.get("_gears")
		if gv != null:
			fast = bool(fv)
			gear = "fast" if fast else "slow"
	_file.store_line("%.4f,%d,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%s,%d,%s,%d" % [
		_t, Engine.get_process_frames(), pos.x, pos.y, pos.z, vel.x, vel.y, vel.z,
		Vector2(vel.x, vel.z).length(), gear, 1 if fast else 0, _phase_name(),
		roundi(Engine.get_frames_per_second())])
	rows += 1
	if rows % FLUSH_EVERY == 0:
		_file.flush()
	if max_frames > 0 and rows >= max_frames:
		stop(get_tree())


func _find_mole() -> Node3D:
	var scene: Node = get_tree().current_scene
	if scene != null:
		return scene.get_node_or_null("World/Mole") as Node3D
	# Sin current_scene (arranque por SceneTree propio): busca bajo los hijos de root.
	for c: Node in get_tree().root.get_children():
		var m: Node3D = c.get_node_or_null("World/Mole") as Node3D
		if m != null:
			return m
	return null


func _phase_name() -> String:
	var gs: Node = get_tree().root.get_node_or_null("GameState")
	if gs == null:
		return "?"
	var ph: Variant = gs.get("phase")
	if ph == null:
		return "?"
	var names: Array = gs.get_script().get_script_constant_map().get("Phase", {}).keys()
	var i: int = int(ph)
	return String(names[i]) if i >= 0 and i < names.size() else str(i)


func _close() -> void:
	if _file != null:
		_file.flush()
		_file.close()
		_file = null


func _exit_tree() -> void:
	_close()
