extends SceneTree
## T-581: prueba del grabador. Sobre una COPIA de game/ (ver run_tests_headless.ps1):
##   godot --headless --path <copia> --script <abs>/tools/godot/frame_recorder_test.gd -- <csv_abs> <frame_recorder.gd abs>
## Graba 60 frames de main.tscn, para, y repite (reentrada). Imprime "RECTEST OK|FAIL ...".

var _step: int = 0
var _frames: int = 0
var _out: String = "user://frame_recorder_test.csv"
var _Rec: GDScript


func _initialize() -> void:
	var a: PackedStringArray = OS.get_cmdline_user_args()
	if a.size() > 0:
		_out = a[0]
	var s := GDScript.new()
	s.source_code = FileAccess.get_file_as_string(a[1] if a.size() > 1 else "res://../tools/godot/frame_recorder.gd")
	s.reload()
	_Rec = s
	root.add_child((load("res://scenes/main/main.tscn") as PackedScene).instantiate())


func _process(_d: float) -> bool:
	_frames += 1
	if _frames == 5 and _step == 0:
		_start(0)
		_step = 1
	elif _step == 1 and _frames == 5 + 60:
		var n: int = _Rec.stop(self)
		var n2: int = _Rec.stop(self)  # idempotente
		_step = 2
		if n < 55 or n2 != 0:
			return _fail("rows=%d stop2=%d" % [n, n2])
		_start(10)  # reentrada con tope
		_start(10)  # begin sobre begin
	elif _step == 2 and _frames == 5 + 60 + 20:
		var lines: PackedStringArray = FileAccess.get_file_as_string(_out).strip_edges().split("\n")
		if lines.size() != 11:
			return _fail("segunda grabacion lines=%d" % lines.size())
		if root.get_node_or_null("FrameRecorder") != null:
			return _fail("nodo sin liberar")
		print("RECTEST OK rows=%d header=%s last=%s" % [lines.size() - 1, lines[0], lines[-1]])
		quit(0)
		return true
	return false


func _start(max_f: int) -> void:
	var r: Node = _Rec.new()
	if not r.begin(self, _out, max_f):
		_fail("begin")


func _fail(msg: String) -> bool:
	print("RECTEST FAIL ", msg)
	quit(1)
	return true
