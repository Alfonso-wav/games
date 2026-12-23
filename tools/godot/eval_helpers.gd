extends RefCounted
## T-584: ayudas para game_eval de QA. Todo es static y busca por nombre bajo root (sin /root/... ni editor).
## Cada llamada es corta (< 8 s): un ciclo de R por eval, nunca esperas largas dentro de un eval.
## Carga (cada eval debe recargar, el script no registra class_name):
##   var S := GDScript.new()
##   S.source_code = FileAccess.get_file_as_string("./tools/godot/eval_helpers.gd")
##   S.reload()
##   return S.audio_counts(get_tree())
## Contador de audio (autoload Audio): play_count(&"probe_tap"), alias probe_tap, tile_reveal, blocked_tap,
## cascade_reveal, flag_place, flag_unplant; cualquier otro nombre = nombre del reproductor en snake_case.


## Diccionario evento -> veces desde el ultimo reset (incluye los alias de la checklist con su cuenta).
static func audio_counts(tree: SceneTree) -> Dictionary:
	var a: Node = tree.root.get_node_or_null("Audio")
	if a == null:
		return {"error": "sin autoload Audio"}
	var out: Dictionary = {}
	for k: Variant in a.play_counts:
		out[str(k)] = a.play_counts[k]
	for alias: Variant in a.EVENT_ALIASES:
		out[str(alias)] = a.play_count(alias)
	out["tento_brake_plays"] = a.tento_brake_plays
	return out


## Pone a cero el contador generico (no toca tento_brake_plays ni throw_sfx_plays).
static func audio_reset(tree: SceneTree) -> bool:
	var a: Node = tree.root.get_node_or_null("Audio")
	if a == null:
		return false
	a.reset_play_counts()
	return true


## Veces que ha sonado un evento (nombre o alias). -1 si no hay autoload Audio.
static func audio_count(tree: SceneTree, event: String) -> int:
	var a: Node = tree.root.get_node_or_null("Audio")
	return -1 if a == null else int(a.play_count(StringName(event)))


## Estado de Tento en una linea: posicion, velocidad horizontal, lean de aceleracion. Busca el Mole bajo la escena actual.
static func mole_state(tree: SceneTree) -> Dictionary:
	var m: Node = _find_by_script_name(tree.root, "mole.gd")
	if m == null:
		return {"error": "sin Mole"}
	return {"pos": m.global_position, "vel_h": Vector2(m.velocity.x, m.velocity.z).length(),
		"accel_lean_deg": m.accel_lean_deg, "brake_plays": tree.root.get_node("Audio").tento_brake_plays}


static func _find_by_script_name(n: Node, file: String) -> Node:
	var s: Script = n.get_script()
	if s != null and s.resource_path.get_file() == file:
		return n
	for c: Node in n.get_children():
		var r: Node = _find_by_script_name(c, file)
		if r != null:
			return r
	return null
