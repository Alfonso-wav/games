extends SceneTree
## Capturas de juego a una resolución exacta, sin el editor (T-023). Genérico: carga la escena
## principal del proyecto y ejecuta un «escenario» (un .gd con `func run(runner, main, out_dir)`),
## que llama a `await runner.shot("nombre")` cuando quiere una captura PNG de la ventana.
## Se lanza SIEMPRE sobre una COPIA del proyecto (L-020), con ventana real (no --headless):
##     godot --path <copia> --resolution 1280x720 --windowed -s <este fichero> -- <escenario.gd> <carpeta_salida>
## El escenario se carga por ruta absoluta (GDScript.new + source_code), así no hace falta que viva en res://.

var out_dir: String = ""


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	if args.size() < 2:
		printerr("uso: -- <escenario.gd> <carpeta_salida>")
		quit(2)
		return
	out_dir = args[1]
	DirAccess.make_dir_recursive_absolute(out_dir)
	var main: Node = (load(ProjectSettings.get_setting("application/run/main_scene")) as PackedScene).instantiate()
	root.add_child(main)
	for i: int in 8:
		await process_frame
	var script := GDScript.new()
	script.source_code = FileAccess.get_file_as_string(args[0])
	if script.reload() != OK:
		printerr("escenario con errores de sintaxis: ", args[0])
		quit(3)
		return
	var scenario: Object = script.new()
	await scenario.run(self, main, out_dir)
	print("SHOT_RUNNER_DONE")
	quit(0)


## Espera unos frames y guarda la ventana en <out_dir>/<name>.png.
func shot(shot_name: String, settle_frames: int = 4) -> void:
	for i: int in settle_frames:
		await process_frame
	var img: Image = root.get_texture().get_image()
	var path: String = out_dir.path_join(shot_name + ".png")
	var err: Error = img.save_png(path)
	print("SHOT ", path, " ", img.get_width(), "x", img.get_height(), " err=", err)


func frames(count: int) -> void:
	for i: int in count:
		await process_frame


func seconds(duration_s: float) -> void:
	await create_timer(duration_s).timeout
