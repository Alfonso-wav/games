@tool
class_name HumanoidRetargetTools
extends RefCounted
## Utilidades de importación de humanoides a SkeletonProfileHumanoid (T-021.E4b). Genéricas: ninguna
## ruta ni hueso fijo, todo llega por parámetro. Solo para el editor (@tool): se llaman desde un
## EditorScript o desde un test del editor; nada de esto corre en el juego. Vive en studio_lib desde
## T-014b (L4). No nombra EditorInterface en el código (lo pide a Engine), así compila también en una
## exportación aunque algo llegue a cargarlo (T-014 R2).
##
## Flujo (la 1.ª vez que se importa un glb humanoide):
##     var map := HumanoidRetargetTools.make_bone_map(HumanoidRetargetTools.load_mapping_json(json))
##     ResourceSaver.save(map, "res://.../x_bone_map.tres")
##     HumanoidRetargetTools.write_scene_import("res://.../x.glb", "Armature/Skeleton3D", map)
##     # tras write_scene_import se reimporta solo (reimport=true)
## Después, build_library() junta clips de varios glb ya importados en una AnimationLibrary.
## Godot no auto-mapea al importar (el automapeo es de la UI del diálogo): el mapa se da a mano.

## Opciones fijas del importador de escenas 4.8 para compartir clips entre rigs (T-019 §3).
const REST_FIXER_OPTIONS: Dictionary = {
	"retarget/rest_fixer/retarget_method": 1, # Overwrite Axis
	"retarget/rest_fixer/normalize_position_tracks": true,
	"retarget/rest_fixer/reset_all_bone_poses_after_import": true,
	"retarget/rest_fixer/fix_silhouette/enable": false,
}


## {hueso_perfil: hueso_glb}. Las claves que empiezan por «_» (comentarios) se ignoran.
## Si el JSON no existe o no es un objeto, push_error con la ruta y {} (T-014 R1).
static func load_mapping_json(path: String) -> Dictionary:
	var parsed: Variant = JsonFile.load_dictionary(path, "HumanoidRetargetTools")
	var mapping: Dictionary = {}
	if parsed == null:
		return mapping
	for key: String in parsed:
		if not key.begins_with("_"):
			mapping[key] = String(parsed[key])
	return mapping


## BoneMap con SkeletonProfileHumanoid. Devuelve null si alguna clave no es un hueso del perfil.
static func make_bone_map(mapping: Dictionary) -> BoneMap:
	var profile := SkeletonProfileHumanoid.new()
	var valid: Dictionary = {}
	for i: int in profile.bone_size:
		valid[profile.get_bone_name(i)] = true
	var bone_map := BoneMap.new()
	bone_map.profile = profile
	for profile_bone: String in mapping:
		if not valid.has(profile_bone):
			push_error("HumanoidRetargetTools: «%s» no es un hueso de SkeletonProfileHumanoid" % profile_bone)
			return null
		bone_map.set_skeleton_bone_name(profile_bone, StringName(mapping[profile_bone]))
	return bone_map


## Huesos del perfil sin hueso asignado (informe).
static func unmapped_profile_bones(bone_map: BoneMap) -> PackedStringArray:
	var missing := PackedStringArray()
	var profile: SkeletonProfile = bone_map.profile
	for i: int in profile.bone_size:
		var bone: StringName = profile.get_bone_name(i)
		if bone_map.get_skeleton_bone_name(bone) == &"":
			missing.append(String(bone))
	return missing


## Escribe en <glb>.import el BoneMap y las opciones de REST_FIXER_OPTIONS para el Skeleton3D de
## skeleton_node_path (ruta desde la raíz del glb, p. ej. «Armature/Skeleton3D»; la clave que usa el
## importador es «PATH:<ruta>»). extra_options se mezcla encima. Con reimport=true reimporta.
static func write_scene_import(glb_path: String, skeleton_node_path: String, bone_map: BoneMap,
		extra_options: Dictionary = {}, reimport: bool = true) -> Error:
	var import_path: String = glb_path + ".import"
	var config := ConfigFile.new()
	var err: Error = config.load(import_path)
	if err != OK:
		return err
	var subresources: Dictionary = config.get_value("params", "_subresources", {})
	var nodes: Dictionary = subresources.get("nodes", {})
	var settings: Dictionary = REST_FIXER_OPTIONS.duplicate()
	settings["retarget/bone_map"] = bone_map
	settings.merge(extra_options, true)
	nodes["PATH:" + skeleton_node_path] = settings
	subresources["nodes"] = nodes
	config.set_value("params", "_subresources", subresources)
	err = config.save(import_path)
	if err == OK and reimport:
		if not Engine.has_singleton(&"EditorInterface"):
			push_error("HumanoidRetargetTools: reimportar %s pide el editor" % glb_path)
			return ERR_UNAVAILABLE
		var editor: Object = Engine.get_singleton(&"EditorInterface")
		var filesystem: Object = editor.call(&"get_resource_filesystem")
		filesystem.call(&"reimport_files", PackedStringArray([glb_path]))
	return err


## Clips de un glb importado: nombre → Animation (sin duplicar).
static func clips_of(glb_path: String) -> Dictionary:
	var result: Dictionary = {}
	var scene: PackedScene = load(glb_path)
	if scene == null:
		return result
	var root: Node = scene.instantiate()
	for node: Node in root.find_children("*", "AnimationPlayer", true, false):
		var player := node as AnimationPlayer
		for clip_name: StringName in player.get_animation_list():
			if clip_name != &"RESET":
				result[String(clip_name)] = player.get_animation(clip_name)
	root.free()
	return result


## Tabla [{name, source, clip, loop, [trim_start_s, trim_end_s]}] → AnimationLibrary. «source» es la
## ruta del glb; «loop» true/false pone loop_mode LINEAR/NONE; trim opcional recorta el clip.
## Devuelve {library, errors[]}; los clips se duplican (la biblioteca no comparte recursos con el glb).
static func build_library(table: Array) -> Dictionary:
	var library := AnimationLibrary.new()
	var errors: PackedStringArray = PackedStringArray()
	var cache: Dictionary = {}
	for row: Dictionary in table:
		var source: String = row["source"]
		if not cache.has(source):
			cache[source] = clips_of(source)
		var clips: Dictionary = cache[source]
		if not clips.has(row["clip"]):
			errors.append("%s: no existe «%s» en %s" % [row["name"], row["clip"], source])
			continue
		var animation: Animation = (clips[row["clip"]] as Animation).duplicate(true)
		animation.loop_mode = Animation.LOOP_LINEAR if bool(row.get("loop", false)) else Animation.LOOP_NONE
		if row.has("trim_start_s") or row.has("trim_end_s"):
			_trim(animation, float(row.get("trim_start_s", 0.0)), float(row.get("trim_end_s", animation.length)))
		library.add_animation(StringName(row["name"]), animation)
	return {"library": library, "errors": errors}


## Lee una tabla JSON {"clips": [...]} (ver build_library), construye la biblioteca y la guarda en out_path.
## Devuelve la lista de errores (vacía = bien).
static func build_library_file(table_json_path: String, out_path: String) -> PackedStringArray:
	var parsed: Variant = JsonFile.load_dictionary(table_json_path, "HumanoidRetargetTools")
	if parsed == null or not (parsed as Dictionary).has("clips"):
		return PackedStringArray(["tabla inválida: " + table_json_path])
	var built: Dictionary = build_library(parsed["clips"])
	var errors: PackedStringArray = built["errors"]
	if errors.is_empty():
		var err: Error = ResourceSaver.save(built["library"], out_path)
		if err != OK:
			errors.append("no se pudo guardar %s (error %d)" % [out_path, err])
	return errors


## Recorta [start, end] y desplaza las claves a 0 (animation.length = end - start).
static func _trim(animation: Animation, start_s: float, end_s: float) -> void:
	for track: int in animation.get_track_count():
		var count: int = animation.track_get_key_count(track)
		for key: int in range(count - 1, -1, -1):
			var time: float = animation.track_get_key_time(track, key)
			if time < start_s - 0.0001 or time > end_s + 0.0001:
				animation.track_remove_key(track, key)
			else:
				animation.track_set_key_time(track, key, maxf(time - start_s, 0.0))
	animation.length = end_s - start_s
