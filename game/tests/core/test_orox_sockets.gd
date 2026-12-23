@tool
extends McpTestSuite
## T-145.10: la tabla id->socket del codigo coincide con chips.json y cumple la convencion T-153.

const CHIPS_PATH: String = "res://data/orox/chips.json"
const SOCKET_RE: String = "^socket_[a-z]+(_[LR])?$"


func suite_name() -> String:
	return "orox_sockets"


func _chips() -> Array:
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(CHIPS_PATH))
	assert_true(parsed is Dictionary, "chips.json se parsea")
	if not (parsed is Dictionary):
		return []
	return (parsed as Dictionary).get("chips", [])


func test_table_matches_chips_json() -> void:
	var chips: Array = _chips()
	assert_eq(chips.size(), OroxSockets.SOCKET_BY_CHIP.size(), "mismo numero de chips")
	for c: Variant in chips:
		var id: String = c["id"]
		assert_true(OroxSockets.SOCKET_BY_CHIP.has(id), "tabla tiene %s" % id)
		assert_eq(OroxSockets.socket_for(StringName(id)), String(c["socket"]), "socket de %s" % id)


func test_v2_sockets_and_convention() -> void:
	assert_eq(OroxSockets.socket_for(&"palm"), "socket_forearm_R", "palm")
	assert_eq(OroxSockets.socket_for(&"reticle"), "socket_temple_R", "reticle")
	var re: RegEx = RegEx.create_from_string(SOCKET_RE)
	for id: String in OroxSockets.SOCKET_BY_CHIP:
		assert_true(re.search(OroxSockets.SOCKET_BY_CHIP[id]) != null, "%s cumple T-153" % id)


func test_unknown_id_returns_empty() -> void:
	OroxSockets.warn_unknown = false  # id inexistente a proposito: sin traza en la salida
	assert_eq(OroxSockets.socket_for(&"nope"), "", "id desconocido")
	OroxSockets.warn_unknown = true
	assert_eq(OroxSockets.last_unknown, "nope", "el fallo queda como dato")
