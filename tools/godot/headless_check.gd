extends SceneTree
## Valida que cada recurso (res://...) carga. Lo lanza tools/godot/headless_check.ps1 (T-230).
## Args tras "--": rutas res://. Imprime "HCHECK OK|ERROR <ruta> ..." y sale con 0 o 1.

func _initialize() -> void:
	var bad := 0
	var paths := OS.get_cmdline_user_args()
	if paths.is_empty():
		print("HCHECK ERROR sin recursos")
		quit(1)
		return
	for p: String in paths:
		if not ResourceLoader.exists(p):
			print("HCHECK ERROR %s no existe" % p)
			bad += 1
			continue
		var r: Resource = ResourceLoader.load(p, "", ResourceLoader.CACHE_MODE_IGNORE)
		if r == null:
			print("HCHECK ERROR %s load devolvio null" % p)
			bad += 1
		else:
			print("HCHECK OK %s (%s)" % [p, r.get_class()])
	quit(1 if bad > 0 else 0)
