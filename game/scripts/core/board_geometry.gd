class_name BoardGeometry
extends RefCounted
## Conversión rejilla <-> mundo y sectores de orientación (spec T-003 §1, §6.2, §7, §9.4).
## Sin nodos: testeable.
##
## Mundo: origen en la esquina SUROESTE del tablero, y = 0. +X = este, -Z = norte.
## Celdas: Vector2i(x = col, y = row). La spec escribe (row, col): (−1, 4) == Vector2i(4, −1).
## row 0 = fila sur; col 0 = columna oeste. La plataforma de salida es Vector2i(4, −1).
## Centro de celda: x = (col + 0,5)·tile, z = −(row + 0,5)·tile.
## Sectores (8), horario desde el norte: 0 N, 1 NE, 2 E, 3 SE, 4 S, 5 SO, 6 O, 7 NO.
## Cuadrantes de cámara (4): 0 N, 1 E, 2 S, 3 O.

const SECTOR_COUNT: int = 8
## Vector2i(Δcol, Δrow) por sector. Igual que board.json "sector_offsets" (que va en [Δrow, Δcol]).
const SECTOR_OFFSETS: Array[Vector2i] = [
	Vector2i(0, 1), Vector2i(1, 1), Vector2i(1, 0), Vector2i(1, -1),
	Vector2i(0, -1), Vector2i(-1, -1), Vector2i(-1, 0), Vector2i(-1, 1),
]

var width: int
var height: int
var tile_size: float


func _init(p_width: int = 10, p_height: int = 10, p_tile_size: float = 2.0) -> void:
	width = p_width
	height = p_height
	tile_size = p_tile_size


func is_in_bounds(cell: Vector2i) -> bool:
	return cell.x >= 0 and cell.y >= 0 and cell.x < width and cell.y < height


## Centro de la celda en y = 0. Acepta celdas fuera del tablero (p. ej. la plataforma).
func cell_to_world(cell: Vector2i) -> Vector3:
	return Vector3((cell.x + 0.5) * tile_size, 0.0, -(cell.y + 0.5) * tile_size)


## Celda que contiene el punto (se ignora Y). Puede quedar fuera del tablero.
func world_to_cell(world_position: Vector3) -> Vector2i:
	return Vector2i(floori(world_position.x / tile_size), floori(-world_position.z / tile_size))


## Losa objetivo: la vecina en la dirección del sector. Comprueba is_in_bounds() antes de usarla.
func target_cell(cell: Vector2i, sector: int) -> Vector2i:
	return cell + SECTOR_OFFSETS[posmod(sector, SECTOR_COUNT)]


## Rumbo en grados [0, 360), horario desde el norte, de una dirección en el plano XZ.
static func heading_deg(direction: Vector3) -> float:
	return fposmod(rad_to_deg(atan2(direction.x, -direction.z)), 360.0)


## Dirección horizontal (unitaria) de un rumbo horario desde el norte.
static func heading_to_direction(heading: float) -> Vector3:
	var r: float = deg_to_rad(heading)
	return Vector3(sin(r), 0.0, -cos(r))


## Rumbo -> rotation.y de Godot para un modelo que mira a -Z en reposo (spec §6.3).
static func heading_to_rotation_y(heading: float) -> float:
	return -deg_to_rad(heading)


## Sector con histéresis (spec §6.2): solo cambia si |δ| > 22,5 + hysteresis_deg.
## current_sector < 0 = sin sector previo.
static func sector_from_heading(heading: float, current_sector: int = -1, hysteresis_deg: float = 0.0) -> int:
	return _bucket(heading, SECTOR_COUNT, current_sector, hysteresis_deg)


## Rumbo del centro de un sector (0 N = 0°, 1 NE = 45°…). Lo usa Mole al encararse a la losa objetivo.
static func sector_to_heading(sector: int) -> float:
	return posmod(sector, SECTOR_COUNT) * (360.0 / SECTOR_COUNT)


static func sector_from_direction(direction: Vector3, current_sector: int = -1, hysteresis_deg: float = 0.0) -> int:
	return sector_from_heading(heading_deg(direction), current_sector, hysteresis_deg)


## Cuadrante de cámara con histéresis (spec §9.4): cambia si |δ| > 45 + hysteresis_deg.
static func quadrant_from_heading(heading: float, current_quadrant: int = -1, hysteresis_deg: float = 0.0) -> int:
	return _bucket(heading, 4, current_quadrant, hysteresis_deg)


static func _bucket(heading: float, buckets: int, current: int, hysteresis_deg: float) -> int:
	var span: float = 360.0 / buckets
	if current >= 0:
		var delta: float = absf(rad_to_deg(angle_difference(deg_to_rad(current * span), deg_to_rad(heading))))
		if delta <= span * 0.5 + hysteresis_deg:
			return current
	return posmod(floori((fposmod(heading, 360.0) + span * 0.5) / span), buckets)
