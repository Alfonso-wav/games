extends RefCounted
## T-350.1: ojo del Orox v3 (orox_eye_test.tscn) a 3,2 m con la camara de juego (fov 50), para medir el halo (anillo)
## y el nucleo por el punto brillante. T350_IRIS = iris_energy a probar (vacio = el del material). T350_CORE idem.
## Imprime "T350" con la posicion en pantalla de cada ojo (espacio de viewport) para cvd_e8_measure.py.
const TEST_SCENE := "res://scenes/tests/orox_eye_test.tscn"
const HEAD := Vector3(10.0, 1.35, -6.0)

func run(runner: SceneTree, main: Node, _out_dir: String) -> void:
	main.queue_free()
	await runner.frames(2)
	var test: Node = (load(TEST_SCENE) as PackedScene).instantiate()
	runner.root.add_child(test)
	var cam: Camera3D = test.get_node("Camera") as Camera3D
	cam.make_current()
	var mat: ShaderMaterial = test.get_node("Rig/Head/EyeL/Eye").get_surface_override_material(0) as ShaderMaterial
	if OS.get_environment("T350_IRIS") != "":
		mat.set_shader_parameter("iris_energy", float(OS.get_environment("T350_IRIS")))
	if OS.get_environment("T350_CORE") != "":
		mat.set_shader_parameter("core_energy", float(OS.get_environment("T350_CORE")))
	print("T350 iris_energy=", mat.get_shader_parameter("iris_energy"), " core_energy=", mat.get_shader_parameter("core_energy"))
	await runner.seconds(2.0)
	var target: Vector3 = HEAD + Vector3(0, -0.35, 0)
	cam.fov = 50.0
	cam.global_position = target + Vector3(0.0, 0.55, 1.0).normalized() * 3.2
	cam.look_at(target, Vector3.UP)
	await runner.seconds(0.6)
	for n: String in ["EyeL", "EyeR"]:
		var e: Node3D = test.get_node("Rig/Head/" + n)
		print("T350 ", n, " screen=", cam.unproject_position(e.global_position), " viewport=", test.get_viewport().get_visible_rect().size)
	await runner.shot("eye_v3", 4)
