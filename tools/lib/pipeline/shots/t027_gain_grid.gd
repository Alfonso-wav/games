extends RefCounted
## Escenario de godot_shoot (T-027): rejilla de parches unshaded (los 8 colores de numero y el halo) con
## varias ganancias, renderizados con el Environment real (tonemap incluido). Sirve para calibrar
## `display_gain` de tile_glyph.gdshader con colorprobe.py. Salida: gain_grid.png.
## Columnas 0..7 = numeros 1..8, columna 8 = halo. Filas = ganancias GAINS.
## Cada fila es "ganancia_numero/ganancia_halo". Otras filas: variable de entorno GAINS="1.0/1.0,1.0/2.0" (la fila 0 queda tapada por el HUD: dejala de relleno).

const COLORS: Array[String] = ["1F5FD0", "00695C", "C93C20", "4B2A8A", "6E3A00", "9C2F8F", "1E1E1E", "7D7D7D", "FFF6DF"]


func run(runner: SceneTree, main: Node, out_dir: String) -> void:
	var gains: Array = ["1.0/1.0", "1.0/1.5", "1.0/2.0", "1.0/2.5", "1.0/3.0"]
	var env_gains := OS.get_environment("GAINS")
	if env_gains != "":
		gains = Array(env_gains.split(","))
	var holder := Node3D.new()
	holder.position = Vector3(0, 300, 0)
	main.add_child(holder)
	for r: int in gains.size():
		var gf: float = String(gains[r]).split("/")[0].to_float()
		var gh: float = String(gains[r]).split("/")[1].to_float()
		for c: int in COLORS.size():
			var mi := MeshInstance3D.new()
			var q := QuadMesh.new()
			q.size = Vector2(0.95, 0.95)
			q.orientation = PlaneMesh.FACE_Y
			mi.mesh = q
			var m := StandardMaterial3D.new()
			m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			var col := Color.html(COLORS[c])
			var k: float = gf if c < 8 else gh
			m.albedo_color = Color(col.r * k, col.g * k, col.b * k)
			mi.material_override = m
			mi.position = Vector3((c - 4) * 0.95, 0, (r - (gains.size() - 1) / 2.0) * 1.0)
			holder.add_child(mi)
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.size = float(gains.size())
	cam.near = 1.0
	cam.far = 400.0
	main.add_child(cam)
	cam.global_transform = Transform3D(Basis.looking_at(Vector3.DOWN, Vector3(0, 0, -1)), Vector3(0, 400, 0))
	cam.make_current()
	await runner.frames(5)
	await runner.shot("gain_grid", 10)
