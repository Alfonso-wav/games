extends RefCounted
## T-209.2: prueba mínima del ojo de esfera incrustada del Orox v3 (shader orox_eye.gdshader).
## Sustituye la escena principal por res://scenes/tests/orox_eye_test.tscn (dark_room + cabeza de prueba con dos
## ojos, córneas, cuencas, luz de contacto en la capa hero y 5 muestras de tela) y saca 5 vistas:
## eye_0.5m (frontal, 15° de lado), eye_0.5m_profile (perfil, para el casquete de la córnea), head_1.1m_3q (retrato
## 3/4), game_3.2m y game_4.5m (fov 60, altura de la cámara de juego), swatches_1.8m y swatches_3.2m_M6 (las 11
## muestras de tela; M6 = σL* a 3,2 m). Uso con contact_sheet.py:
##     python tools/lib/pipeline/contact_sheet.py <salida> "v=@tools/lib/pipeline/shots/t209_2_orox_eye.gd"

const TEST_SCENE := "res://scenes/tests/orox_eye_test.tscn"
## Centro del ojo L en mundo (Rig (10,0,-6) + Head (0,1.35,0) + EyeL (0.075,0,0)).
const EYE_L := Vector3(10.075, 1.35, -6.0)
const HEAD := Vector3(10.0, 1.35, -6.0)
## Centro de las dos filas de muestras de tela (Rig + Swatches y 0,85 / 0,49).
const SWATCHES := Vector3(10.0, 0.67, -6.0)

func run(runner: SceneTree, main: Node, _out_dir: String) -> void:
	main.queue_free()
	await runner.frames(2)
	var test: Node = (load(TEST_SCENE) as PackedScene).instantiate()
	runner.root.add_child(test)
	var cam: Camera3D = test.get_node("Camera") as Camera3D
	cam.make_current()
	await runner.seconds(2.0)
	# [nombre, objetivo, dirección desde el objetivo (se normaliza), distancia, fov]
	var views: Array = [
		["eye_0.5m", EYE_L, Vector3(0.27, 0.08, 1.0), 0.5, 40.0],
		["eye_0.5m_profile", EYE_L, Vector3(1.0, 0.05, 0.12), 0.5, 40.0],
		["head_1.1m_3q", HEAD, Vector3(0.6, 0.12, 1.0), 1.1, 40.0],
		["game_3.2m", HEAD + Vector3(0, -0.35, 0), Vector3(0.0, 0.55, 1.0), 3.2, 60.0],
		["game_4.5m", HEAD + Vector3(0, -0.35, 0), Vector3(0.0, 0.55, 1.0), 4.5, 60.0],
		["swatches_1.8m", SWATCHES, Vector3(0.0, 0.1, 1.0), 1.8, 60.0],
		["swatches_3.2m_M6", SWATCHES, Vector3(0.0, 0.55, 1.0), 3.2, 60.0],
	]
	for v: Array in views:
		var target: Vector3 = v[1]
		cam.fov = float(v[4])
		cam.global_position = target + (v[2] as Vector3).normalized() * float(v[3])
		cam.look_at(target, Vector3.UP)
		await runner.seconds(0.6)
		await runner.shot(String(v[0]), 4)
