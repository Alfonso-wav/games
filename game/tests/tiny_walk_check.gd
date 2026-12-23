extends SceneTree
## T-630.8 — Comprobación del paseo con entradas simuladas. Uso (desde game/):
##   Godot --headless --path . --script res://tests/tiny_walk_check.gd

var tw: Node3D
var fails := 0


func _init() -> void:
	var packed := load("res://scenes/tests/tiny_walk.tscn") as PackedScene
	tw = packed.instantiate() as Node3D
	root.add_child(tw)
	_run()


func _check(ok: bool, msg: String) -> void:
	print(("OK    " if ok else "FALLO ") + msg)
	if not ok:
		fails += 1


func _frames(n: int) -> void:
	for i in n:
		await physics_frame


## Camina hacia un punto en XZ; devuelve true si llega. Salta si se atasca.
func _goto(x: float, z: float, run: bool, secs: float) -> bool:
	tw.ai_active = true
	tw.ai_run = run
	var p := tw.player as CharacterBody3D
	var last := p.global_position
	var stuck := 0
	var steps := int(secs * 120.0)
	var min_y := 99.0
	for i in steps:
		var d := Vector3(x - p.global_position.x, 0, z - p.global_position.z)
		if d.length() < 0.05:
			break
		tw.ai_dir = d.normalized()
		tw.ai_jump = stuck > 40
		await physics_frame
		min_y = minf(min_y, p.global_position.y)
		if i % 20 == 0:
			stuck = stuck + 20 if p.global_position.distance_to(last) < 0.004 else 0
			last = p.global_position
	tw.ai_dir = Vector3.ZERO
	tw.ai_jump = false
	await _frames(30)
	_check(min_y > -0.05, "no cae al vacio (y minima %.3f)" % min_y)
	var dist := Vector2(p.global_position.x - x, p.global_position.z - z).length()
	print("   llegada a (%.2f, %.2f): pos %s dist %.3f" % [x, z, p.global_position, dist])
	return dist < 0.12


func _run() -> void:
	await _frames(5)
	var p := tw.player as CharacterBody3D
	var sy: float = p.global_position.y
	await _frames(120)
	var fy := p.global_position.y
	_check(p.is_on_floor(), "cae al suelo y se queda (y %.3f, desde %.3f)" % [fy, sy])
	_check(absf(fy - 0.60) < 0.03, "suelo del recibidor ~0.60")
	# Recto en el recibidor: hacia -z 0.8 m
	var x0 := p.global_position.x
	tw.ai_active = true
	tw.ai_dir = Vector3(0, 0, -1)
	await _frames(150)
	tw.ai_dir = Vector3.ZERO
	await _frames(20)
	_check(absf(p.global_position.x - x0) < 0.03 and p.global_position.z < 2.3, "anda recto en el recibidor (dx %.3f, z %.2f)" % [p.global_position.x - x0, p.global_position.z])
	tw.teleport(0)
	await _frames(60)
	_check(await _goto(-1.0, -0.6, true, 8.0), "recibidor -> pasillo")
	_check(await _goto(-1.1, -1.9, true, 5.0), "pasillo -> estudio (puerta)")
	_check(await _goto(-2.6, -1.6, true, 5.0), "dentro del estudio")
	tw.teleport(0)
	await _frames(60)
	_check(await _goto(-1.2, 5.25, false, 14.0), "recibidor -> puerta principal")
	_check(await _goto(-1.2, 7.5, false, 10.0), "puerta principal -> jardin")
	_check(p.global_position.y < 0.45, "en el jardin (y %.3f)" % p.global_position.y)
	for i in 4:
		tw.teleport(i)
		await _frames(90)
		_check(p.is_on_floor(), "teletransporte %d con suelo (y %.3f)" % [i + 1, p.global_position.y])
	print("RESULTADO: %s (%d fallos)" % ["OK" if fails == 0 else "FALLO", fails])
	quit(fails)
