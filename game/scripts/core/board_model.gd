class_name BoardModel
extends RefCounted
## Reglas del buscaminas (GDD §6, spec T-003 §2, §4 y §5), sin nodos: testeable en aislamiento.
##
## Celdas: Vector2i(x = col, y = row), igual que BoardGeometry. row 0 = fila sur.
## El modelo no conoce fases de partida, tiempo, pausa ni presentación (eso es de GameState
## y de Board). Toda la lógica de una acción se resuelve en la misma llamada (spec §5.4).
## Se crea una vez y se reutiliza con reset(): las referencias a él siguen siendo válidas.

## Estados lógicos. Los visuales de la derrota (EXPLODED, MINE_REVEALED, FLAG_WRONG, spec §4)
## los deriva Board con get_exploded_cell(), get_mine_cells() y get_wrong_flags().
enum CellState { COVERED, FLAGGED, OPEN }
enum FlagChange { NONE, PLACED, REMOVED }

## neighbor_order de la spec §5.1 en (Δrow, Δcol) = (−1,−1), (−1,0), (−1,1), (0,−1), (0,1),
## (1,−1), (1,0), (1,1), escrito como Vector2i(Δcol, Δrow).
const NEIGHBOR_OFFSETS: Array[Vector2i] = [
	Vector2i(-1, -1), Vector2i(0, -1), Vector2i(1, -1),
	Vector2i(-1, 0), Vector2i(1, 0),
	Vector2i(-1, 1), Vector2i(0, 1), Vector2i(1, 1),
]
const NO_CELL: Vector2i = Vector2i(-1000, -1000)
## T-629.5: intentos de azar para que la zona despejada no deje la partida ganada antes de empezar.
const MAX_CLEARED_ATTEMPTS: int = 32

var width: int
var height: int
var mine_count: int

var _states: PackedInt32Array = PackedInt32Array()
var _mines: PackedByteArray = PackedByteArray()
var _numbers: PackedInt32Array = PackedInt32Array()
var _mines_placed: bool = false
var _exploded_cell: Vector2i = NO_CELL
var _flag_count: int = 0
var _open_safe_count: int = 0
var _rng: RandomNumberGenerator = RandomNumberGenerator.new()

# T-629.5: datos del nivel. Vacíos en el nivel por defecto (minas al azar en el primer sondeo).
var _configured_mine_count: int = 0
var _layouts: Array[Array] = []
var _cleared: Array[Vector2i] = []
var _last_layout: int = -1
var _first_probe_done: bool = false
var _initial_open: Array[Vector2i] = []


## rng_seed < 0: randomize() una vez. rng_seed >= 0: tablero reproducible (spec §2, §16).
func _init(p_width: int = 10, p_height: int = 10, p_mine_count: int = 15, rng_seed: int = -1) -> void:
	width = maxi(p_width, 1)
	height = maxi(p_height, 1)
	var max_mines: int = maxi(width * height - 9, 0)
	if p_mine_count > max_mines:
		push_error("BoardModel: %d minas no caben en %dx%d con zona segura de 3x3; se usan %d." % [p_mine_count, width, height, max_mines])
	mine_count = clampi(p_mine_count, 0, max_mines)
	_configured_mine_count = mine_count
	var size: int = width * height
	_states.resize(size)
	_mines.resize(size)
	_numbers.resize(size)
	if rng_seed < 0:
		_rng.randomize()
	reset(rng_seed)


## T-629.5: repartos de minas (cada uno Array[Vector2i]) y zona despejada del nivel. Repone el tablero.
## Los datos llegan ya validados (GameConfig.find_level_errors). Con los dos vacíos, reglas de siempre.
func configure_level(p_layouts: Array[Array], p_cleared: Array[Vector2i], rng_seed: int = -1) -> void:
	_layouts = p_layouts.duplicate(true)
	_cleared = p_cleared.duplicate()
	_last_layout = -1
	reset(rng_seed)


## board_reset (spec §3): todo tapado, sin minas ni banderas. Con rng_seed >= 0 se resiembra.
## Con repartos o zona despejada (T-629.5) las minas quedan puestas y la zona, abierta, ya aquí.
func reset(rng_seed: int = -1) -> void:
	if rng_seed >= 0:
		_rng.seed = rng_seed  # Asignar seed reinicia el estado interno de la RNG.
		_last_layout = -1  # Misma semilla, mismo reparto.
	mine_count = _configured_mine_count
	_first_probe_done = false
	_initial_open = []
	_clear_cells()
	if not _layouts.is_empty():
		_last_layout = _pick_layout()
		var layout: Array[Vector2i] = []
		layout.assign(_layouts[_last_layout])
		place_mines_at(layout)
		_open_cleared()
	elif not _cleared.is_empty():
		for attempt: int in MAX_CLEARED_ATTEMPTS:
			_clear_cells()
			_place_mines_excluding(_cleared)
			_open_cleared()
			if not is_won():
				break


func _clear_cells() -> void:
	_states.fill(CellState.COVERED)
	_mines.fill(0)
	_numbers.fill(0)
	_mines_placed = false
	_exploded_cell = NO_CELL
	_flag_count = 0
	_open_safe_count = 0


# --- Consultas ---------------------------------------------------------------

func is_in_bounds(cell: Vector2i) -> bool:
	return cell.x >= 0 and cell.y >= 0 and cell.x < width and cell.y < height


func has_mines_placed() -> bool:
	return _mines_placed


func is_exploded() -> bool:
	return _exploded_cell != NO_CELL


## Celda de la mina sondeada, o NO_CELL.
func get_exploded_cell() -> Vector2i:
	return _exploded_cell


func is_won() -> bool:
	return _mines_placed and not is_exploded() and _open_safe_count == get_safe_cell_count()


func is_finished() -> bool:
	return is_exploded() or is_won()


func get_state(cell: Vector2i) -> CellState:
	return _states[_index(cell)] as CellState


func is_mine(cell: Vector2i) -> bool:
	return _mines[_index(cell)] == 1


## Minas en las 8 vecinas (0-8). Vale 0 en todas hasta colocar las minas.
func get_number(cell: Vector2i) -> int:
	return _numbers[_index(cell)]


func get_flag_count() -> int:
	return _flag_count


## Contador del HUD: minas − banderas. Puede ser negativo (hasta −85).
func get_mines_remaining() -> int:
	return mine_count - _flag_count


func get_safe_cell_count() -> int:
	return width * height - mine_count


func get_open_safe_count() -> int:
	return _open_safe_count


## T-629.5: losas que el nivel deja abiertas en el reset (zona despejada y su cascada), en orden.
## Board las presenta tras board_reset; la ronda sigue sin empezar hasta el primer sondeo.
func get_initial_open_cells() -> Array[Vector2i]:
	return _initial_open.duplicate()


## Índice del reparto en juego, o -1 si las minas van al azar.
func get_layout_index() -> int:
	return _last_layout


func get_neighbors(cell: Vector2i) -> Array[Vector2i]:
	var result: Array[Vector2i] = []
	for offset: Vector2i in NEIGHBOR_OFFSETS:
		var n: Vector2i = cell + offset
		if is_in_bounds(n):
			result.append(n)
	return result


## Minas en orden row/col (el orden de las autobanderas y del revelado).
func get_mine_cells() -> Array[Vector2i]:
	var result: Array[Vector2i] = []
	for i: int in _mines.size():
		if _mines[i] == 1:
			result.append(_cell(i))
	return result


## Minas sin bandera salvo la que explotó, en orden row/col (MINE_REVEALED en la derrota).
func get_unflagged_mine_cells() -> Array[Vector2i]:
	var result: Array[Vector2i] = []
	for i: int in _mines.size():
		if _mines[i] == 1 and _states[i] == CellState.COVERED and _cell(i) != _exploded_cell:
			result.append(_cell(i))
	return result


## Banderas sobre losas sin mina (FLAG_WRONG en la derrota).
func get_wrong_flags() -> Array[Vector2i]:
	var result: Array[Vector2i] = []
	for i: int in _states.size():
		if _states[i] == CellState.FLAGGED and _mines[i] == 0:
			result.append(_cell(i))
	return result


# --- Acciones ----------------------------------------------------------------

## resolver_sondeo (spec §5.3). Se llama en el IMPACTO de la vara.
## En el primer sondeo válido coloca las minas fuera de la celda y sus vecinas (§5.1).
## Si gana, las autobanderas se aplican aquí mismo (§5.5) y vienen en result.auto_flagged.
func probe(cell: Vector2i) -> ProbeResult:
	var result := ProbeResult.new()
	result.cell = cell
	if not is_in_bounds(cell) or is_finished():
		result.outcome = ProbeResult.Outcome.IGNORED
		return result
	if get_state(cell) != CellState.COVERED:
		result.outcome = ProbeResult.Outcome.BLOCKED
		return result

	if not _mines_placed:
		_place_mines_random(cell)
	if not _first_probe_done:
		_first_probe_done = true
		result.was_first_probe = true

	if is_mine(cell):
		_exploded_cell = cell
		result.outcome = ProbeResult.Outcome.MINE
		return result

	_open_from(cell, result)
	result.outcome = ProbeResult.Outcome.OPENED
	if is_won():
		result.won = true
		result.auto_flagged = _flag_all_mines()
	return result


## Pone o quita la bandera de una losa tapada. Permitido antes del primer sondeo.
func toggle_flag(cell: Vector2i) -> FlagChange:
	if not is_in_bounds(cell) or is_finished():
		return FlagChange.NONE
	var i: int = _index(cell)
	match _states[i]:
		CellState.COVERED:
			_states[i] = CellState.FLAGGED
			_flag_count += 1
			return FlagChange.PLACED
		CellState.FLAGGED:
			_states[i] = CellState.COVERED
			_flag_count -= 1
			return FlagChange.REMOVED
	return FlagChange.NONE


## Coloca minas en celdas concretas (tests y depuración). Sustituye a la colocación aleatoria.
func place_mines_at(cells: Array[Vector2i]) -> void:
	_mines.fill(0)
	for c: Vector2i in cells:
		if is_in_bounds(c):
			_mines[_index(c)] = 1
	mine_count = get_mine_cells().size()
	_mines_placed = true
	_recompute_numbers()


# --- Interno -----------------------------------------------------------------

## Reparto al azar sin repetir el inmediato anterior.
func _pick_layout() -> int:
	var count: int = _layouts.size()
	if count == 1:
		return 0
	if _last_layout < 0:
		return _rng.randi_range(0, count - 1)
	var pick: int = _rng.randi_range(0, count - 2)
	return pick + 1 if pick >= _last_layout else pick


## Abre la zona despejada con las reglas normales (cascada en los 0) y apunta lo abierto.
func _open_cleared() -> void:
	_initial_open = []
	for cell: Vector2i in _cleared:
		if not is_in_bounds(cell) or is_mine(cell) or get_state(cell) == CellState.OPEN:
			continue
		var opened := ProbeResult.new()
		_open_from(cell, opened)
		_initial_open.append_array(opened.opened)


## Spec §5.1: la celda del primer sondeo y sus vecinas quedan sin mina.
func _place_mines_random(safe_center: Vector2i) -> void:
	var safe: Array[Vector2i] = get_neighbors(safe_center)
	safe.append(safe_center)
	_place_mines_excluding(safe)


## Spec §5.1: candidatas en orden row/col, Fisher-Yates completo de len−1 a 1 con
## j = randi_range(0, i), y las mine_count primeras reciben mina.
func _place_mines_excluding(safe: Array[Vector2i]) -> void:
	var candidates: Array[int] = []
	for i: int in width * height:
		if safe.has(_cell(i)):
			continue
		candidates.append(i)
	for i: int in range(candidates.size() - 1, 0, -1):
		var j: int = _rng.randi_range(0, i)
		var tmp: int = candidates[i]
		candidates[i] = candidates[j]
		candidates[j] = tmp
	for k: int in mini(mine_count, candidates.size()):
		_mines[candidates[k]] = 1
	_mines_placed = true
	_recompute_numbers()


func _recompute_numbers() -> void:
	for i: int in _numbers.size():
		var count: int = 0
		for n: Vector2i in get_neighbors(_cell(i)):
			count += _mines[_index(n)]
		_numbers[i] = count


## abrir_desde (spec §5.4): BFS; el anillo es la profundidad. Las banderas que encuentra
## se abren y se quitan. Solo expande desde losas con número 0.
func _open_from(start: Vector2i, result: ProbeResult) -> void:
	var queue: Array[Vector2i] = [start]
	var depth: Array[int] = [0]
	var queued: Dictionary[Vector2i, bool] = {start: true}
	var head: int = 0
	while head < queue.size():
		var cell: Vector2i = queue[head]
		var d: int = depth[head]
		head += 1
		var i: int = _index(cell)
		if _states[i] == CellState.FLAGGED:
			_flag_count -= 1
			result.unflagged.append(cell)
		_states[i] = CellState.OPEN
		_open_safe_count += 1
		result.opened.append(cell)
		result.rings.append(d)
		if _numbers[i] != 0:
			continue
		for n: Vector2i in get_neighbors(cell):
			if queued.has(n) or get_state(n) == CellState.OPEN:
				continue
			queued[n] = true
			queue.append(n)
			depth.append(d + 1)


## Victoria (spec §5.5): toda losa tapada con mina pasa a bandera. Orden row/col.
func _flag_all_mines() -> Array[Vector2i]:
	var placed: Array[Vector2i] = []
	for i: int in _mines.size():
		if _mines[i] == 1 and _states[i] == CellState.COVERED:
			_states[i] = CellState.FLAGGED
			_flag_count += 1
			placed.append(_cell(i))
	return placed


func _index(cell: Vector2i) -> int:
	return cell.y * width + cell.x


func _cell(index: int) -> Vector2i:
	@warning_ignore("integer_division")
	return Vector2i(index % width, index / width)
