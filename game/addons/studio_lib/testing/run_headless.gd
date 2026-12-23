extends SceneTree
## Ejecuta las suites McpTestSuite (tests/**/test_*.gd) sin el editor (T-014, T-059). Sirve cuando
## el editor de Godot lo tiene otro agente. Se lanza sobre una COPIA del proyecto, nunca sobre game/
## con el editor abierto. Lo normal es no llamarlo a mano sino con tools/godot/run_tests_headless.ps1,
## que hace la copia. Ver ARCHITECTURE.md §9.
##     godot --headless --path <copia> -s res://addons/studio_lib/testing/run_headless.gd [-- opciones]
## Opciones (tras «--»): --suite=<suite_name>  --test=<subcadena>  --exclude=<a,b>  --verbose
## Imprime «RESULT passed=… failed=… skipped=… total=… ms=…» y una línea «FAIL suite::test -> motivo»
## por fallo. Código de salida: 0 verde, 1 hay fallos o suites que no cargan, 2 el filtro no casa con nada.
## Las carpetas que empiezan por «_» o «.» y las que tienen .gdignore se saltan.


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	# Un frame primero: los autoloads y las suites que cuelgan nodos de root necesitan el árbol en marcha.
	await process_frame
	var opts: Dictionary = _parse_args(OS.get_cmdline_user_args())
	var files: Array[String] = []
	_collect("res://tests", files)
	var suites: Array = []
	var load_fails: int = 0
	for path: String in files:
		var script: GDScript = load(path)
		var suite: Object = script.new() if script != null and script.can_instantiate() else null
		if suite == null:
			print("LOAD_FAIL ", path)
			load_fails += 1
			continue
		suites.append(suite)
	var runner: Object = load("res://addons/godot_ai/testing/test_runner.gd").new()
	var result: Dictionary = runner.run_suites(suites, opts.suite, opts.test, {}, opts.verbose, opts.exclude)
	if opts.verbose:
		for entry: Variant in result.get("results", []):
			var e: Dictionary = entry
			var tag: String = "SKIP" if e.get("skipped", false) else ("PASS" if e.get("passed", false) else "FAIL")
			print("  %s %s::%s (%d ms)" % [tag, e.get("suite"), e.get("test"), e.get("duration_ms", 0)])
	print("SUITES ", ", ".join(PackedStringArray(result.get("suites_run", []))))
	print("RESULT passed=%d failed=%d skipped=%d total=%d ms=%d load_fail=%d" % [result.get("passed", 0),
			result.get("failed", 0), result.get("skipped", 0), result.get("total", 0),
			result.get("duration_ms", 0), load_fails])
	for failure: Variant in result.get("failures", []):
		var f: Dictionary = failure
		print("FAIL ", f.get("suite"), "::", f.get("test"), " -> ", f.get("message"))
	var code: int = 0
	if int(result.get("failed", 0)) > 0 or load_fails > 0:
		code = 1
	elif int(result.get("total", 0)) == 0:
		print("NO_TESTS el filtro no casa con ninguna suite o test")
		code = 2
	# Soltar las suites antes de salir: si no, «ObjectDB instances were leaked».
	suites.clear()
	_release_audio(root)
	# El hilo de audio suelta los playbacks con retraso real: unos frames no bastan (flaky), medio segundo sí.
	await create_timer(0.5).timeout
	quit(code)


## Para y suelta los streams de todos los reproductores vivos (autoloads incluidos): un playback activo
## retiene el .ogg y el motor avisa «resources still in use at exit» (T-212).
func _release_audio(node: Node) -> void:
	if node is AudioStreamPlayer or node is AudioStreamPlayer2D or node is AudioStreamPlayer3D:
		node.call("stop")
		node.set("stream", null)
	for child: Node in node.get_children():
		_release_audio(child)


func _parse_args(args: PackedStringArray) -> Dictionary:
	var opts: Dictionary = {"suite": "", "test": "", "exclude": "", "verbose": false}
	for arg: String in args:
		if arg == "--verbose":
			opts.verbose = true
		elif arg.begins_with("--") and arg.contains("="):
			var key: String = arg.substr(2, arg.find("=") - 2)
			if opts.has(key) and key != "verbose":
				opts[key] = arg.substr(arg.find("=") + 1)
	return opts


func _collect(dir: String, out: Array[String]) -> void:
	var access := DirAccess.open(dir)
	if access == null:
		return
	if dir != "res://tests" and FileAccess.file_exists(dir + "/.gdignore"):
		return
	for sub: String in access.get_directories():
		if not sub.begins_with(".") and not sub.begins_with("_"):
			_collect(dir + "/" + sub, out)
	for file: String in access.get_files():
		if file.begins_with("test_") and file.ends_with(".gd"):
			out.append(dir + "/" + file)
