class_name AttachModule
extends RefCounted
## T-149/T-153: cuelga un modulo (PackedScene/glb) de un hueso `socket_*` con BoneAttachment3D.
## Nombre del hueso: socket_<zona>[_L|_R] (T-153), p. ej. socket_back, socket_forearm_L, socket_temple_R.
## Uso: var att := AttachModule.attach(skeleton, "socket_forearm_L", load("res://assets/models/characters/orox_modules/x.glb"))
## Quitar: att.queue_free() (o AttachModule.detach(skeleton, "socket_forearm_L")).
## Rig de Orox (T-153c): 7 sockets = socket_back, socket_forearm_L/_R, socket_temple_R, socket_belt_L, socket_shin_L y socket_palm_R;
## sin espejos (temple_L, shin_R) ni socket de cuello. Tabla chip -> socket: game/scripts/core/orox_sockets.gd.
## Los empties `_viz` no llegan al glb (hide_viewport + export use_visible=True); el roll del hueso va con align_roll.
## Convencion completa: tools/pipeline/docs/sockets-modulos.md y art/briefs/minesweeper3d/T-153-sockets.md.
## El +90 grados en X de abajo es la UNICA correccion de ejes: no repetirla en el hueso ni en el glb.

const SOCKET_NAME_RE := "^socket_[a-z]+(_[LR])?$"
## T-300: huecos de chip (hook_chip_slot...) validos sin aviso.
const CHIP_SLOT_RE := "^[a-z]+_chip_slot$"


static func is_valid_socket_name(socket: String) -> bool:
	return RegEx.create_from_string(SOCKET_NAME_RE).search(socket) != null \
		or RegEx.create_from_string(CHIP_SLOT_RE).search(socket) != null


static func attach(skeleton: Skeleton3D, socket: String, module: PackedScene) -> BoneAttachment3D:
	if not is_valid_socket_name(socket):
		push_warning("AttachModule: '%s' no cumple la convencion socket_<zona>[_L|_R] (T-153)" % socket)
	if skeleton.find_bone(socket) < 0:
		push_error("AttachModule: el esqueleto no tiene el hueso '%s'" % socket)
		return null
	detach(skeleton, socket)
	var att := BoneAttachment3D.new()
	att.name = "Att_" + socket
	att.bone_name = socket
	skeleton.add_child(att)  # hijo directo del Skeleton3D
	var inst := module.instantiate() as Node3D
	# El glb del modulo (Blender Z arriba) llega a Godot con ejes y-arriba; el hueso conserva
	# sus ejes de Blender. Giro fijo +90 grados en X: ejes del modulo en Blender == ejes del hueso.
	inst.basis = Basis(Vector3.RIGHT, deg_to_rad(90.0))
	att.add_child(inst)
	return att

static func detach(skeleton: Skeleton3D, socket: String) -> void:
	var n := skeleton.get_node_or_null("Att_" + socket)
	if n:
		n.get_parent().remove_child(n)
		n.queue_free()
