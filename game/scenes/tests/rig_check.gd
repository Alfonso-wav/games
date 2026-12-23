extends Node3D
## Escena de comprobacion del rig de Tento (T-021.E14, provisional). No es del juego.
## Dos copias de mole_v2_rig.glb: walk (izquierda) y run (derecha), mirando a -Z como el topo del juego.
## Camara con los valores de camera_rig.tscn (fov 60, pitch 45, distancia 10) mas una opcion de cerca.

const RIG: PackedScene = preload("res://assets/models/characters/mole_v2_rig.glb")

@export var cam_distance_m: float = 10.0
@export var cam_yaw_deg: float = 0.0

var camera: Camera3D
var walker: Node3D
var runner: Node3D


func _ready() -> void:
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(0.36, 0.30, 0.24)
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color(0.7, 0.7, 0.75)
	env.environment.ambient_light_energy = 0.6
	add_child(env)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-50.0, 30.0, 0.0)
	add_child(sun)
	var ground := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(12.0, 12.0)
	ground.mesh = plane
	var gm := StandardMaterial3D.new()
	gm.albedo_color = Color(0.55, 0.43, 0.30)
	ground.material_override = gm
	add_child(ground)
	walker = _spawn(Vector3(-0.7, 0.0, 0.0), &"walk")
	runner = _spawn(Vector3(0.7, 0.0, 0.0), &"run")
	camera = Camera3D.new()
	camera.fov = 60.0
	add_child(camera)
	look(cam_distance_m, cam_yaw_deg)


func look(dist: float, yaw_deg: float, pitch_deg: float = 45.0) -> void:
	var pivot := Vector3(0.0, 0.7, 0.0)
	var basis_cam := Basis.from_euler(Vector3(deg_to_rad(-pitch_deg), deg_to_rad(yaw_deg), 0.0))
	camera.global_transform = Transform3D(basis_cam, pivot + basis_cam * Vector3(0.0, 0.0, dist))
	camera.current = true


func _spawn(pos: Vector3, clip: StringName) -> Node3D:
	var n: Node3D = RIG.instantiate()
	n.position = pos
	n.rotation_degrees.y = 180.0  # el glb trae el frente en +Z (L-023)
	add_child(n)
	var ap: AnimationPlayer = n.find_children("*", "AnimationPlayer", true, false)[0]
	ap.play(clip)
	return n


func player_of(n: Node3D) -> AnimationPlayer:
	return n.find_children("*", "AnimationPlayer", true, false)[0]
