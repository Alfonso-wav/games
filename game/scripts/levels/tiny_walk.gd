extends Node3D
## T-630.8 — Paseo del humano diminuto por la casa de Tento (solo prueba de paseo).
## Casa real con choque trimesh, cámara tercera persona con SpringArm3D, andar procedural por huesos
## y luz de casco. Controles leídos aquí mismo (no toca project.godot).

const HUMAN_PATH := "res://assets/models/characters/tiny_human_v8.glb"
const HUMAN_PATH_B := "res://assets/models/characters/tiny_human_v3d.glb"  ## plan B
const TENTO_PATH := "res://assets/models/characters/tento_v31.glb"
const HOUSE_SCENE := "res://scenes/cinematics/house_real.tscn"
const NOT_SOLID := ["glass", "win_", "filament", "Source_", "gas"]

@export_group("Cuerpo")
@export var capsule_height := 0.105
@export var capsule_radius := 0.018
@export var walk_speed := 0.35
@export var run_speed := 1.0
@export var accel := 4.0
@export var decel := 7.0
@export var gravity := 4.0
@export var jump_speed := 1.25
@export var step_height := 0.016
@export var model_yaw_offset := 0.0  ## radianes; 0 = el frente del modelo es +Z
@export_group("Cámara")
@export var arm_start := 0.28
@export var arm_min := 0.06
@export var arm_max := 1.4
@export var mouse_sens := 0.0025
@export_group("Luz de casco")
@export var lamp_energy := 0.9
@export var lamp_range := 2.5

## Teletransportes: [nombre, x, z] (coordenadas Godot; suelo comprobado con floor_y).
const SPOTS := [
	["Recibidor", -1.0, 2.5],
	["Estudio", -2.6, -1.6],
	["Pasillo", -1.0, -0.6],
	["Jardín", -1.2, 7.5],
]

## Entradas simuladas (tests).
var ai_active := false
var ai_dir := Vector3.ZERO  ## dirección en mundo
var ai_run := false
var ai_jump := false

var house: Node3D
var player: CharacterBody3D
var model: Node3D
var skel: Skeleton3D
var pivot: Node3D
var arm: SpringArm3D
var cam: Camera3D
var lamp: SpotLight3D
var hud: Label
var tento: Node3D
var yaw := 0.0
var pitch := 0.35
var face_yaw := 0.0
var lamp_on := true
var hud_on := true
var esc_once := false
var phase := 0.0
var t := 0.0
var speed_h := 0.0
var used_plan_b := false
var _rest: Dictionary = {}   ## hueso -> [idx, parent, rest_local Transform3D, rest_global Basis]
var _b: Dictionary = {}
var _frames := 0
var _fps_acc := 0.0
var _fps_n := 0


func _ready() -> void:
	Engine.physics_ticks_per_second = 120
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_build_environment()
	_build_house()
	_build_player()
	_build_tento()
	_build_hud()
	teleport(0)
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _build_environment() -> void:
	var sky_mat := ProceduralSkyMaterial.new()
	sky_mat.sky_top_color = Color(0.006, 0.009, 0.018)
	sky_mat.sky_horizon_color = Color(0.022, 0.032, 0.052)
	sky_mat.sky_curve = 0.12
	sky_mat.ground_horizon_color = Color(0.03, 0.04, 0.065)
	sky_mat.ground_bottom_color = Color(0.008, 0.012, 0.025)
	sky_mat.sun_angle_max = 6.0
	sky_mat.sun_curve = 0.4
	var sky := Sky.new()
	sky.sky_material = sky_mat
	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.42, 0.52, 0.68)
	env.ambient_light_energy = 0.16
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)
	var moon := DirectionalLight3D.new()
	moon.name = "Moon"
	moon.transform = Transform3D(Basis(Vector3(0.33282, 0, 0.94299), Vector3(0.40601, 0.90256, -0.1433), Vector3(-0.85111, 0.43056, 0.30039)), Vector3(0, 12, 0))
	moon.light_color = Color(0.561, 0.667, 0.839)
	moon.light_energy = 1.4
	moon.light_angular_distance = 0.5
	moon.shadow_enabled = true
	moon.directional_shadow_max_distance = 60.0
	add_child(moon)
	var rim := DirectionalLight3D.new()
	rim.name = "MoonRim"
	rim.transform = Transform3D(Basis(Vector3(-0.9404, 0, 0.3399), Vector3(0.1598, 0.8825, 0.442), Vector3(-0.3, 0.47, -0.83)), Vector3(0, 12, 0))
	rim.light_color = Color(0.62, 0.72, 0.9)
	rim.light_energy = 0.12
	rim.light_angular_distance = 0.7
	rim.shadow_enabled = true
	rim.directional_shadow_max_distance = 80.0
	add_child(rim)


func _skip(tag: String) -> bool:
	for key: String in NOT_SOLID:
		if tag.contains(key):
			return true
	return false


func _build_house() -> void:
	house = (load(HOUSE_SCENE) as PackedScene).instantiate() as Node3D
	house.name = "House"
	add_child(house)
	var door := house.find_child("Door_Main", true, false) as Node3D
	if door != null:
		door.visible = false  ## puerta principal abierta del todo: oculta y sin choque
	var body := StaticBody3D.new()
	body.name = "HouseCollision"
	add_child(body)
	for node: Node in house.find_children("*", "MeshInstance3D", true, false):
		var mi := node as MeshInstance3D
		if mi.mesh == null:
			continue
		if door != null and door.is_ancestor_of(mi):
			continue
		if _skip(str(mi.name)):
			continue
		var shape := mi.mesh.create_trimesh_shape()
		if shape == null:
			continue
		shape.backface_collision = true
		var cs := CollisionShape3D.new()
		cs.shape = shape
		body.add_child(cs)
		cs.global_transform = _world_xf(mi)


static func _world_xf(node: Node3D) -> Transform3D:
	var xf := Transform3D.IDENTITY
	var cur: Node = node
	while cur is Node3D and cur.get_parent() != null:
		xf = (cur as Node3D).transform * xf
		cur = cur.get_parent()
	return xf


func _build_player() -> void:
	player = CharacterBody3D.new()
	player.name = "Player"
	player.safe_margin = 0.001
	player.floor_snap_length = 0.02
	player.floor_max_angle = deg_to_rad(50.0)
	player.floor_stop_on_slope = true
	player.max_slides = 6
	var cap := CapsuleShape3D.new()
	cap.radius = capsule_radius
	cap.height = capsule_height
	var cs := CollisionShape3D.new()
	cs.shape = cap
	cs.position.y = capsule_height * 0.5
	player.add_child(cs)
	add_child(player)
	var res: Resource = load(HUMAN_PATH)
	if res == null:
		res = load(HUMAN_PATH_B)
		used_plan_b = true
	model = (res as PackedScene).instantiate() as Node3D
	model.name = "Model"
	player.add_child(model)
	var sks := model.find_children("*", "Skeleton3D", true, false)
	if sks.size() > 0:
		skel = sks[0] as Skeleton3D
		_cache_rig()
	# Cámara
	pivot = Node3D.new()
	pivot.name = "CamPivot"
	add_child(pivot)
	arm = SpringArm3D.new()
	var ball := SphereShape3D.new()
	ball.radius = 0.01
	arm.shape = ball
	arm.margin = 0.002
	arm.spring_length = arm_start
	arm.collision_mask = 1
	arm.add_excluded_object(player.get_rid())
	pivot.add_child(arm)
	cam = Camera3D.new()
	cam.near = 0.005
	cam.far = 400.0
	cam.fov = 62.0
	cam.current = true
	arm.add_child(cam)
	# Luz de casco
	lamp = SpotLight3D.new()
	lamp.name = "HelmetLamp"
	lamp.light_color = Color(1.0, 0.8, 0.52)
	lamp.light_energy = lamp_energy
	lamp.spot_range = lamp_range
	lamp.spot_angle = 38.0
	lamp.spot_attenuation = 1.2
	lamp.shadow_enabled = true
	lamp.shadow_bias = 0.01
	lamp.shadow_normal_bias = 0.2
	add_child(lamp)


func _cache_rig() -> void:
	for i in skel.get_bone_count():
		var n := skel.get_bone_name(i)
		_b[n] = i
		_rest[i] = [skel.get_bone_parent(i), skel.get_bone_rest(i), skel.get_bone_global_rest(i).basis]


func _build_tento() -> void:
	var res: Resource = load(TENTO_PATH)
	if res == null:
		return
	tento = (res as PackedScene).instantiate() as Node3D
	tento.name = "TentoRef"
	var y := house.call("floor_y", Vector3(0.45, 0.7, 2.0)) as float
	tento.position = Vector3(0.45, 0.6 if is_nan(y) else y, 2.0)
	add_child(tento)
	var sb := StaticBody3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(0.7, 1.2, 0.95)
	var cs := CollisionShape3D.new()
	cs.shape = bs
	cs.position = Vector3(0, 0.6, 0)
	sb.add_child(cs)
	tento.add_child(sb)


func _build_hud() -> void:
	var layer := CanvasLayer.new()
	add_child(layer)
	hud = Label.new()
	hud.position = Vector2(14, 10)
	hud.add_theme_font_size_override("font_size", 15)
	hud.add_theme_color_override("font_color", Color(0.85, 0.9, 1.0, 0.85))
	hud.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.9))
	hud.add_theme_constant_override("shadow_offset_x", 1)
	hud.add_theme_constant_override("shadow_offset_y", 1)
	layer.add_child(hud)


func teleport(index: int) -> void:
	var spot: Array = SPOTS[index]
	var at := Vector3(spot[1], 0.7, spot[2])
	var y := house.call("floor_y", at, 0.45) as float
	if is_nan(y):
		y = 0.6
	player.velocity = Vector3.ZERO
	player.global_position = Vector3(at.x, y + 0.01, at.z)
	pivot.global_position = player.global_position + Vector3(0, 0.07, 0)
	if index == 0:
		yaw = 0.0
		face_yaw = PI  ## mira a -z (hacia el estudio): el frente del modelo es +Z
	phase = 0.0


func _input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		var mm := event as InputEventMouseMotion
		yaw -= mm.relative.x * mouse_sens
		pitch = clampf(pitch + mm.relative.y * mouse_sens, -0.05, 1.35)
	elif event is InputEventMouseButton and event.pressed:
		var mb := event as InputEventMouseButton
		if mb.button_index == MOUSE_BUTTON_WHEEL_UP:
			arm.spring_length = clampf(arm.spring_length * 0.88, arm_min, arm_max)
		elif mb.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			arm.spring_length = clampf(arm.spring_length * 1.14, arm_min, arm_max)
		elif Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
			Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
			esc_once = false
	elif event is InputEventKey and event.pressed and not event.echo:
		var k := (event as InputEventKey).physical_keycode
		match k:
			KEY_F:
				lamp_on = not lamp_on
			KEY_R:
				teleport(0)
			KEY_1: teleport(0)
			KEY_2: teleport(1)
			KEY_3: teleport(2)
			KEY_4: teleport(3)
			KEY_H:
				hud_on = not hud_on
			KEY_ESCAPE:
				if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
					Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
					esc_once = true
				else:
					get_tree().quit()


func _move_input() -> Vector3:
	if ai_active:
		return ai_dir
	var v := Vector2.ZERO
	if Input.is_physical_key_pressed(KEY_W): v.y -= 1.0
	if Input.is_physical_key_pressed(KEY_S): v.y += 1.0
	if Input.is_physical_key_pressed(KEY_A): v.x -= 1.0
	if Input.is_physical_key_pressed(KEY_D): v.x += 1.0
	if v == Vector2.ZERO:
		return Vector3.ZERO
	var yb := Basis(Vector3.UP, yaw)
	return (yb * Vector3(v.x, 0, v.y)).normalized()


func _physics_process(delta: float) -> void:
	if player == null:
		return
	var dir := _move_input()
	var run := ai_run if ai_active else Input.is_physical_key_pressed(KEY_SHIFT)
	var want_jump := ai_jump if ai_active else Input.is_physical_key_pressed(KEY_SPACE)
	var target := dir * (run_speed if run else walk_speed)
	var hv := Vector3(player.velocity.x, 0, player.velocity.z)
	hv = hv.move_toward(target, (accel if dir != Vector3.ZERO else decel) * delta)
	player.velocity.x = hv.x
	player.velocity.z = hv.z
	if player.is_on_floor():
		if want_jump:
			player.velocity.y = jump_speed
		else:
			player.velocity.y = 0.0
	else:
		player.velocity.y -= gravity * delta
	# Subir escalones bajos: si algo frena el avance, probar la misma marcha subida un escalón.
	if player.is_on_floor() and hv.length() > 0.02 and player.velocity.y <= 0.0:
		var motion := hv * delta * 2.0
		if player.test_move(player.global_transform, motion):
			var up := player.global_transform
			up.origin.y += step_height
			if not player.test_move(up, motion) and not player.test_move(player.global_transform, Vector3(0, step_height, 0)):
				player.global_position.y += step_height
	player.move_and_slide()
	if player.global_position.y < -3.0:
		teleport(0)  ## red de seguridad: nunca cae al vacío
	speed_h = Vector2(player.velocity.x, player.velocity.z).length()
	if speed_h > 0.03:
		face_yaw = lerp_angle(face_yaw, atan2(player.velocity.x, player.velocity.z), minf(1.0, delta * 14.0))
	model.rotation.y = face_yaw + model_yaw_offset


func _process(delta: float) -> void:
	if player == null:
		return
	t += delta
	_fps_acc += delta
	_fps_n += 1
	pivot.global_position = pivot.global_position.lerp(player.global_position + Vector3(0, 0.07, 0), minf(1.0, delta * 25.0))
	pivot.rotation = Vector3(-pitch, yaw, 0)
	_animate(delta)
	_update_lamp()
	if hud != null:
		hud.visible = hud_on
		hud.text = "Humano diminuto - paseo por la casa de Tento   (H oculta)\nWASD mover   Raton girar   Rueda zoom   Mayus correr   Espacio saltar\nF luz del casco   R inicio   1 recibidor  2 estudio  3 pasillo  4 jardin   Esc suelta raton / sale\n%d FPS" % Engine.get_frames_per_second()


func fps_report() -> float:
	return float(_fps_n) / maxf(_fps_acc, 0.001)


## Andar procedural: rotaciones absolutas (ejes de modelo) sobre la pose de reposo.
func _animate(delta: float) -> void:
	if skel == null:
		return
	var moving := clampf(speed_h / 0.35, 0.0, 1.6)
	var freq := 2.6 + speed_h * 5.0  ## rad/s ligado a la velocidad
	phase += delta * freq * (1.0 if speed_h > 0.03 else 0.0)
	var airborne := not player.is_on_floor()
	var amp := clampf(moving, 0.0, 1.0) * (0.55 if speed_h < 0.5 else 0.8)
	var s := sin(phase)
	var s2 := sin(phase + PI)
	var breathe := sin(t * 1.7) * 0.02 * (1.0 - clampf(moving, 0, 1))
	var rot: Dictionary = {}
	for side in ["l", "r"]:
		var sg := 1.0 if side == "l" else -1.0
		var sw := (s if side == "l" else s2)
		var thigh := -sw * amp * 0.7
		var knee := maxf(0.0, (cos(phase + (0.0 if side == "l" else PI)))) * amp * 0.9 + 0.05
		var foot := sw * amp * 0.2
		if airborne:
			thigh = -0.5 * sg * 0.3
			knee = 0.6
			foot = 0.1
		rot["thigh_" + side] = Basis(Vector3.RIGHT, thigh)
		rot["calf_" + side] = Basis(Vector3.RIGHT, thigh + knee)
		rot["foot_" + side] = Basis(Vector3.RIGHT, thigh + knee * 0.5 + foot)
		var arm_sw := (sw * amp * 0.55) if not airborne else 0.4
		var rest_x := signf(skel.get_bone_global_rest(_b["upperarm_" + side]).origin.x)
		var inward := Basis(Vector3.BACK, -rest_x * 0.10)
		rot["upperarm_" + side] = Basis(Vector3.RIGHT, arm_sw) * inward
		rot["lowerarm_" + side] = Basis(Vector3.RIGHT, arm_sw * 0.5 - (0.25 + 0.2 * amp)) * inward
	rot["spine_02"] = Basis(Vector3.RIGHT, breathe + amp * 0.05)
	rot["spine_03"] = Basis(Vector3.RIGHT, breathe * 0.7) * Basis(Vector3.UP, s * amp * 0.12)
	var g: Array[Basis] = []
	g.resize(skel.get_bone_count())
	for i in skel.get_bone_count():
		var info: Array = _rest[i]
		var p: int = info[0]
		var rest_local: Transform3D = info[1]
		var rest_g: Basis = info[2]
		var parent_g: Basis = g[p] if p >= 0 else Basis.IDENTITY
		var name := skel.get_bone_name(i)
		if rot.has(name):
			var desired: Basis = (rot[name] as Basis) * rest_g
			var local := parent_g.inverse() * desired
			skel.set_bone_pose_rotation(i, local.get_rotation_quaternion())
			g[i] = desired
		else:
			skel.set_bone_pose_rotation(i, rest_local.basis.get_rotation_quaternion())
			g[i] = parent_g * rest_local.basis
		if name == "pelvis":
			var bob := -absf(s) * amp * 0.004 if not airborne else 0.0
			var off := parent_g.inverse() * Vector3(0, bob, 0)
			skel.set_bone_pose_position(i, rest_local.origin + off)


func _update_lamp() -> void:
	lamp.visible = lamp_on
	if skel == null or not _b.has("head"):
		return
	var head_xf := skel.global_transform * skel.get_bone_global_pose(_b["head"])
	var fwd := Vector3(sin(face_yaw), 0, cos(face_yaw))  ## frente del modelo en mundo
	var pos := head_xf.origin + fwd * 0.012 + Vector3(0, 0.014, 0)
	var look := (fwd + Vector3(0, -0.06, 0)).normalized()
	lamp.global_position = pos
	lamp.look_at(pos + look, Vector3.UP)
