class_name VoxelGlyph
extends RefCounted
## T-114 (orden del CEO): dígitos del tablero hechos de cubos, como pixel art con volumen.
## Fuente propia 5×7 de trazo de un píxel, con las esquinas mordidas (rótulo de chapa, no de juguete).
## Cada celda llena es un bloque: tapa frontal (+Z, la que emite en dy_emissive_glyph) y cuatro
## laterales (chapa oscura del shader). La tapa −Z no se genera: quedaría pegada a la otra cara del
## glifo doble y el shader la descarta igual. Con hueco 0 se quitan los laterales internos.
## Imperfección: cada bloque saca la tapa una cantidad pseudoaleatoria (determinista por número),
## así los cubos no quedan en un plano perfecto y la luz rasante los separa.

const COLS: int = 5
const ROWS: int = 7

## Filas de arriba abajo; '#' = cubo. Diseño original del estudio (Fernando, T-114).
const DIGITS: Dictionary = {
	1: ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
	2: [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
	3: ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
	4: ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
	5: ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
	6: ["..##.", ".#...", "#....", "####.", "#...#", "#...#", ".###."],
	7: ["#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."],
	8: [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
}


## Celdas llenas del dígito como Vector2i(col, fila desde arriba). Vacío si no hay dígito.
static func cells(number: int) -> Array[Vector2i]:
	var out: Array[Vector2i] = []
	var rows: Variant = DIGITS.get(number)
	if not rows is Array:
		return out
	for r: int in (rows as Array).size():
		var line: String = rows[r]
		for c: int in line.length():
			if line[c] == "#":
				out.append(Vector2i(c, r))
	return out


## Malla del dígito centrada en XY; en Z va de −depth/2 a +depth/2 (+ el saliente de jitter),
## igual que el TextMesh al que sustituye. cell_m = lado de la celda; gap = fracción de hueco
## entre cubos (0..0,5); jitter_m = saliente máximo extra de la tapa frontal.
static func build(number: int, cell_m: float, depth_m: float, gap: float = 0.1, jitter_m: float = 0.0) -> ArrayMesh:
	var filled: Array[Vector2i] = cells(number)
	var mesh := ArrayMesh.new()
	if filled.is_empty() or cell_m <= 0.0:
		return mesh
	var lookup: Dictionary = {}
	for p: Vector2i in filled:
		lookup[p] = true
	var g: float = clampf(gap, 0.0, 0.45)
	var half: float = cell_m * (1.0 - g) * 0.5
	var z0: float = -depth_m * 0.5
	var rng := RandomNumberGenerator.new()
	rng.seed = 1140 + number
	var verts := PackedVector3Array()
	var normals := PackedVector3Array()
	var uvs := PackedVector2Array()
	var idx := PackedInt32Array()
	for p: Vector2i in filled:
		var cx: float = (float(p.x) - (COLS - 1) * 0.5) * cell_m
		var cy: float = ((ROWS - 1) * 0.5 - float(p.y)) * cell_m
		var z1: float = depth_m * 0.5 + rng.randf() * maxf(jitter_m, 0.0)
		var x0: float = cx - half
		var x1: float = cx + half
		var y0: float = cy - half
		var y1: float = cy + half
		# Tapa frontal (+Z).
		_quad(verts, normals, uvs, idx, Vector3(x0, y0, z1), Vector3(x1, y0, z1), Vector3(x1, y1, z1), Vector3(x0, y1, z1), Vector3.BACK)
		var open_sides: bool = g > 0.0
		if open_sides or not lookup.has(p + Vector2i(1, 0)):
			_quad(verts, normals, uvs, idx, Vector3(x1, y0, z1), Vector3(x1, y0, z0), Vector3(x1, y1, z0), Vector3(x1, y1, z1), Vector3.RIGHT)
		if open_sides or not lookup.has(p + Vector2i(-1, 0)):
			_quad(verts, normals, uvs, idx, Vector3(x0, y0, z0), Vector3(x0, y0, z1), Vector3(x0, y1, z1), Vector3(x0, y1, z0), Vector3.LEFT)
		if open_sides or not lookup.has(p + Vector2i(0, -1)):  # fila de arriba = +Y
			_quad(verts, normals, uvs, idx, Vector3(x0, y1, z1), Vector3(x1, y1, z1), Vector3(x1, y1, z0), Vector3(x0, y1, z0), Vector3.UP)
		if open_sides or not lookup.has(p + Vector2i(0, 1)):
			_quad(verts, normals, uvs, idx, Vector3(x0, y0, z0), Vector3(x1, y0, z0), Vector3(x1, y0, z1), Vector3(x0, y0, z1), Vector3.DOWN)
	var arrays: Array = []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_TEX_UV] = uvs
	arrays[Mesh.ARRAY_INDEX] = idx
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh


## Quad a, b, c, d en sentido antihorario visto desde fuera (n); Godot toma el horario como cara frontal,
## así que los índices van al revés. El shader es cull_disabled: el orden solo importa por limpieza.
static func _quad(verts: PackedVector3Array, normals: PackedVector3Array, uvs: PackedVector2Array,
		idx: PackedInt32Array, a: Vector3, b: Vector3, c: Vector3, d: Vector3, n: Vector3) -> void:
	var base: int = verts.size()
	verts.append_array(PackedVector3Array([a, b, c, d]))
	normals.append_array(PackedVector3Array([n, n, n, n]))
	uvs.append_array(PackedVector2Array([Vector2(0, 1), Vector2(1, 1), Vector2(1, 0), Vector2(0, 0)]))
	idx.append_array(PackedInt32Array([base, base + 2, base + 1, base, base + 3, base + 2]))
