extends SceneTree
## Hornea un VoxelGI fuera del editor (T-027). Ventana real (hace falta render), sobre una COPIA del proyecto:
##   godot --path <copia> --windowed -s tools/lib/pipeline/bake_voxelgi.gd -- <escena_con_VoxelGI.tscn res://> <ruta_nodo_VoxelGI> <nodo_raiz_a_hornear> <salida_res_abs>
## Hornea todo lo que cuelgue de <nodo_raiz_a_hornear> con gi_mode Static (por defecto) y guarda el VoxelGIData.
## Ej.: ... -- res://tests/_scratch/bake_scene.tscn VoxelGI . C:/ruta/game/assets/gi/arena_voxelgi.res

func _init() -> void:
	var a := OS.get_cmdline_user_args()
	var scene: Node = (load(a[0]) as PackedScene).instantiate()
	root.add_child(scene)
	await process_frame
	await process_frame
	var vg: VoxelGI = scene.get_node(a[1])
	var from_node: Node = scene if a[2] == "." else scene.get_node(a[2])
	var t0 := Time.get_ticks_msec()
	vg.bake(from_node, false)
	await process_frame
	print("BAKE ms=", Time.get_ticks_msec() - t0, " data=", vg.data)
	if vg.data == null:
		quit(1)
		return
	var err := ResourceSaver.save(vg.data, a[3])
	print("SAVE err=", err, " path=", a[3])
	quit(err)
