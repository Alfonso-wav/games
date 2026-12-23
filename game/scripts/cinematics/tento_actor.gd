@tool
extends Node3D
## Tento para cinemáticas (T-628.4a): pelo completo y pose por muestreo directo de los clips.
## No depende de autoloads, addons ni de los scripts del topo del buscaminas.
## La pose es función pura de (clip, tiempo): se puede ir hacia atrás y repetir sin estado.

const FUR_BODY := "res://materials/characters/tento_fur.tres"
const FUR_CARDS := "res://materials/characters/tento_fur_cards.tres"
const FUR_FINS := "res://materials/tento_v2_dark/tento_fur_fins.tres"
const FINS_MODEL := "res://assets/models/characters/fins_test/tento_fins_head_skin_v31.glb"

@export_range(0, 64) var shell_count: int = 64
@export var fur_length: float = 0.022

var skeleton: Skeleton3D
var _player: AnimationPlayer
var _tracks: Dictionary = {}


func _ready() -> void:
	setup()
	if not Engine.is_editor_hint():
		build_fur()


## Localiza esqueleto y clips. Se puede llamar sin árbol (tests).
func setup() -> void:
	if skeleton != null:
		return
	skeleton = find_children("*", "Skeleton3D", true, false)[0]
	_player = find_children("*", "AnimationPlayer", true, false)[0]
	_player.active = false


func clip_length(clip: StringName) -> float:
	return _player.get_animation(clip).length


## Pose = mezcla de `clip_a` (peso 1-w) y `clip_b` (peso w), con tiempos en segundos.
func apply_pose(clip_a: StringName, time_a: float, clip_b: StringName = &"", time_b: float = 0.0, weight: float = 0.0) -> void:
	for bone in skeleton.get_bone_count():
		var pose := _sample(clip_a, bone, time_a)
		if weight > 0.0:
			pose = pose.interpolate_with(_sample(clip_b, bone, time_b), weight)
		skeleton.set_bone_pose(bone, pose)


func _sample(clip: StringName, bone: int, time: float) -> Transform3D:
	var anim := _player.get_animation(clip)
	if not _tracks.has(clip):
		_tracks[clip] = _index_tracks(anim)
	var rest := skeleton.get_bone_rest(bone)
	var found: Array = _tracks[clip][bone]
	var pos := rest.origin if found[0] < 0 else anim.position_track_interpolate(found[0], time)
	var rot := rest.basis.get_rotation_quaternion() if found[1] < 0 else anim.rotation_track_interpolate(found[1], time)
	var scl := rest.basis.get_scale() if found[2] < 0 else anim.scale_track_interpolate(found[2], time)
	return Transform3D(Basis(rot).scaled_local(scl), pos)


func _index_tracks(anim: Animation) -> Array:
	var result: Array = []
	for bone in skeleton.get_bone_count():
		result.append([-1, -1, -1])
	for track in anim.get_track_count():
		var kind := anim.track_get_type(track) - Animation.TYPE_POSITION_3D
		var bone := skeleton.find_bone(anim.track_get_path(track).get_concatenated_subnames())
		if bone >= 0 and kind >= 0 and kind <= 2:
			result[bone][kind] = track
	return result


## Capas, cartas y aletas, con los mismos materiales que el juego. Sin trucos de luz.
func build_fur() -> void:
	var body: MeshInstance3D = skeleton.find_child("Tento_game", true, false)
	var fur: ShaderMaterial = load(FUR_BODY).duplicate()
	fur.set_shader_parameter(&"fur_length", fur_length)
	for surface in body.mesh.get_surface_count():
		body.set_surface_override_material(surface, fur)
	for i in shell_count:
		var shell := _add_skinned("FurShell_%02d" % i, body.mesh, body.skin, fur)
		shell.set_instance_shader_parameter(&"shell_t", float(i + 1) / float(shell_count))
	var cards := skeleton.find_child("Tento_fur_cards", true, false) as MeshInstance3D
	if cards != null:
		cards.material_override = load(FUR_CARDS)
		cards.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var fins_scene: Node = (load(FINS_MODEL) as PackedScene).instantiate()
	var fins: MeshInstance3D = fins_scene.find_children("*", "MeshInstance3D", true, false)[0]
	_add_skinned("FurFins", fins.mesh, fins.skin, load(FUR_FINS))
	fins_scene.free()


func _add_skinned(node_name: String, mesh: Mesh, skin: Skin, mat: Material) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.name = node_name
	node.mesh = mesh
	node.skin = skin
	node.material_override = mat
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	skeleton.add_child(node)
	node.skeleton = NodePath("..")
	return node
