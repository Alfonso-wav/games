class_name OroxSockets
extends RefCounted
## T-145.10: UNICA tabla id de chip -> hueso socket (convencion T-153: socket_<zona>[_L|_R]).
## chips.json (design/data/orox) guarda el mismo valor; test_orox_sockets las compara.
## Uso: AttachModule.attach(skeleton, OroxSockets.socket_for(&"palm"), modulo).

const SOCKET_BY_CHIP: Dictionary[String, String] = {
	"palm": "socket_forearm_R",
	"reticle": "socket_temple_R",
	"capacitor": "socket_back",
	"claw": "socket_forearm_L",
}


## T-294: props que no son chips (fuera de chips.json, por eso tabla aparte). pawn_hook cuelga del cinturon izquierdo.
const SOCKET_BY_PROP: Dictionary[String, String] = {
	"pawn_hook": "socket_belt_L",
}


## false silencia el push_warning (los tests que piden a proposito un id inexistente). Por defecto avisa.
static var warn_unknown: bool = true
## Ultimo id pedido que no existia (dato para el test en vez de la traza).
static var last_unknown: String = ""


## Devuelve el socket del prop, o "" (con aviso) si no existe.
static func socket_for_prop(prop_id: StringName) -> String:
	var key: String = String(prop_id)
	if not SOCKET_BY_PROP.has(key):
		last_unknown = key
		if warn_unknown:
			push_warning("OroxSockets: prop '%s' sin socket" % key)
		return ""
	return SOCKET_BY_PROP[key]


## Devuelve el socket del chip, o "" (con aviso) si el id no existe.
static func socket_for(chip_id: StringName) -> String:
	var key: String = String(chip_id)
	if not SOCKET_BY_CHIP.has(key):
		last_unknown = key
		if warn_unknown:
			push_warning("OroxSockets: chip '%s' sin socket" % key)
		return ""
	return SOCKET_BY_CHIP[key]
