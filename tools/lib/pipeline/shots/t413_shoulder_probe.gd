extends RefCounted
## T-413: mide de que lado sale el arco. Imprime lado de _throw_a respecto a Tento y los huesos de hombro/mano.
func run(runner: SceneTree, main: Node, _out_dir: String) -> void:
	var gs: Node = runner.root.get_node("GameState")
	var board: Node = main.get_node("World/Board")
	var mole: Node3D = main.get_node("World/Mole")
	var dirs: Array = main.find_children("*", "CineDirector", true, false)
	if not dirs.is_empty() and dirs[0].state != dirs[0].State.DONE:
		dirs[0]._end_opening()
		dirs[0]._finish()
	await runner.seconds(0.5)
	if gs.is_paused:
		gs.set_paused(false)
	gs.config.debug_seed = 11
	gs.new_round()
	await runner.frames(10)
	board.resolve_probe(Vector2i(5, 5))
	await runner.seconds(2.0)
	var geo = mole._geometry
	var w: Vector3 = geo.cell_to_world(Vector2i(2, 2))
	mole.global_position = Vector3(w.x, 0.05, w.z)
	mole.facing_sector = 0
	mole.facing_deg = 0.0
	await runner.frames(6)
	mole._try_flag()
	var g: int = 0
	while not mole._throw_released and g < 300:
		await runner.frames(1)
		g += 1
	var vis: Node3D = mole.get_node("Visual")
	var fwd: Vector3 = -vis.global_transform.basis.z
	var rgt: Vector3 = fwd.cross(Vector3.UP).normalized()
	print("T413 visual_fwd=", fwd, " right=", rgt)
	print("T413 throw_a_rel=", mole._throw_a - mole.global_position, " lado(+=derecha)=", (mole._throw_a - mole.global_position).dot(rgt))
	for sk: Node in mole.find_children("*", "Skeleton3D", true, false):
		var s := sk as Skeleton3D
		for i: int in s.get_bone_count():
			var n: String = s.get_bone_name(i).to_lower()
			if "shoulder" in n or "hand" in n or "arm" in n:
				var p: Vector3 = (s.global_transform * s.get_bone_global_pose(i)).origin - mole.global_position
				print("T413 bone ", s.get_bone_name(i), " lado=", p.dot(rgt), " alt=", p.y)
