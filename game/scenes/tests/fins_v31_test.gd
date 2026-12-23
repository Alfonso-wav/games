extends Node
## T-064 fase 2 (Ximena Rauch, lookdev): aletas de silueta sobre Tento v3.1 con la luz real del juego.
## El Tento v2 que se ve hoy no casa con las aletas del v3.1 (mismas 20 juntas de nombre, pero otra malla y otras
## poses de bind): LookdevTento.skins_match() lo rechaza. Aquí se oculta el v2 y se monta la base v3.1 skineada bajo
## el mismo Pivot; LookdevTento.bind_model() le pone capas de pelo, aletas y la capa del contraluz T1.
## Cuando llegue tento_v31.glb (T-037.A10): base_scene = ese glb; si casa, basta con poner Model y fins_scene en
## mole.tscn y esta escena sobra.
## Medir desde game_eval: get_tree().root.find_child("FinsTest", true, false).set_head_yaw(20.0)

@export var base_scene: PackedScene = preload("res://assets/models/characters/fins_test/tento_v31_base_skin.glb")
@export var fins_scene: PackedScene = preload("res://assets/models/characters/fins_test/tento_fins_head_skin.glb")
## Giro del modelo en el Pivot (el v2 va girado 180°: mira hacia la cámara de juego).
@export_range(-180.0, 180.0) var model_yaw_deg: float = 180.0
## Giro del hueso Head (grados, eje Y del mundo) para comprobar el torso con la cabeza girada.
@export_range(-60.0, 60.0) var head_yaw_deg: float = 0.0

var model: Node3D = null
var skeleton: Skeleton3D = null


func _ready() -> void:
	await get_tree().process_frame
	await get_tree().process_frame
	var main: Node = get_parent()
	var cd := main.get_node_or_null("CineDirector") as CineDirector
	if cd != null and cd.state == CineDirector.State.PLAYING:
		cd._end_opening()
	var visual: Node3D = main.get_node("World/Mole/Visual")
	var pivot: Node3D = visual.get_node("Pivot")
	(pivot.get_node("Model") as Node3D).visible = false
	model = base_scene.instantiate() as Node3D
	model.name = "ModelV31"
	model.rotation_degrees.y = model_yaw_deg
	pivot.add_child(model)
	HeroLayer._apply(model)
	var look := visual.get_node("Lookdev") as LookdevTento
	look.fins_scene = fins_scene
	look.model_root = look.get_path_to(model)
	look.bind_model()
	skeleton = model.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
	set_head_yaw(head_yaw_deg)
	print("FINS_V31_TEST montado: fins=", model.find_child("FurFins", true, false) != null)


func set_head_yaw(deg: float) -> void:
	head_yaw_deg = deg
	if skeleton == null:
		return
	var i := skeleton.find_bone("Head")
	skeleton.reset_bone_pose(i)
	if is_zero_approx(deg):
		return
	var par := skeleton.get_bone_parent(i)
	var par_rot := skeleton.get_bone_global_pose(par).basis.get_rotation_quaternion() if par >= 0 else Quaternion.IDENTITY
	var glob := skeleton.get_bone_global_pose(i).basis.get_rotation_quaternion()
	skeleton.set_bone_pose_rotation(i, par_rot.inverse() * Quaternion(Vector3.UP, deg_to_rad(deg)) * glob)
