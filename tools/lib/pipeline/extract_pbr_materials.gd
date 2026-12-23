extends SceneTree
## Genera un .tres por token de material (copiando el color del glb) con la tabla PBR y escribe
## los `.import` de cada glb para que usen esos .tres como material externo (T-027, guia 6.3.7).
## Uso (sobre una COPIA del proyecto, L-020):
##   godot --headless --path <copia> -s tools/lib/pipeline/extract_pbr_materials.gd -- <tabla.json> <dir_salida_abs> <proyecto_real_abs>
## Genera <dir_salida>/<token>.tres y escribe <proyecto_real>/assets/models/<glb>.import (solo _subresources).
## Tokens sin fila en la tabla se dejan como estan.

func _init() -> void:
	var args := OS.get_cmdline_user_args()
	var table: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(args[0]))
	var out_dir: String = args[1]
	var real_project: String = args[2]
	var by_token := {}
	for fam: Dictionary in table["families"]:
		for t: String in fam["tokens"]:
			by_token[t] = fam
	var tokens_per_glb := {}
	var saved := {}
	for glb: String in table["glbs"]:
		var inst: Node = (load("res://assets/models/%s.glb" % glb) as PackedScene).instantiate()
		var names := {}
		_collect(inst, names, saved, by_token, out_dir)
		tokens_per_glb[glb] = names.keys()
		inst.free()
	var report := {"glbs": tokens_per_glb}
	var f := FileAccess.open(out_dir.path_join("_report.json"), FileAccess.WRITE)
	f.store_string(JSON.stringify(report, "  "))
	f.close()
	quit()


func _collect(n: Node, names: Dictionary, saved: Dictionary, by_token: Dictionary, out_dir: String) -> void:
	if n is MeshInstance3D and n.mesh:
		for i in n.mesh.get_surface_count():
			var m: Material = n.mesh.surface_get_material(i)
			if m is BaseMaterial3D and by_token.has(m.resource_name):
				names[m.resource_name] = true
				if not saved.has(m.resource_name):
					var fam: Dictionary = by_token[m.resource_name]
					var nm := m.duplicate() as BaseMaterial3D
					nm.roughness = fam["roughness"]
					nm.metallic = fam["metallic"]
					nm.metallic_specular = fam["specular"]
					if fam.has("albedo") and fam["albedo"].has(m.resource_name):
						nm.albedo_color = Color.html(fam["albedo"][m.resource_name])
					if fam.has("rim"):
						nm.rim_enabled = true
						nm.rim = fam["rim"]
						nm.rim_tint = fam["rim_tint"]
					nm.resource_name = m.resource_name
					var err := ResourceSaver.save(nm, out_dir.path_join(m.resource_name + ".tres"))
					saved[m.resource_name] = err
					print("SAVED ", m.resource_name, " err=", err)
	for c in n.get_children():
		_collect(c, names, saved, by_token, out_dir)
