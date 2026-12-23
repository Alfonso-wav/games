@tool
extends McpTestSuite
## T-629.5 fase B: el tablero se ve al tamaño de su nivel (losa de 2 m y de 1 m), la zona despejada sale
## abierta sin arrancar la ronda y el ciclo ganar/perder/reiniciar no deja estado roto.

const HALL: String = "res://data/minesweeper3d/levels/house_hall.json"
const TMP: String = "user://test_level_board.json"
## Más que cualquier animación de losa o bandera: deja los tweens terminados.
const TWEEN_END_S: float = 10.0
const EPS: float = 0.0001

var _board: Board
var _events: Array[String] = []


func suite_name() -> String:
	return "level_board"


func suite_setup(_ctx: Dictionary) -> void:
	if Engine.is_editor_hint():
		skip_suite("Usa GameState: tools/godot/run_tests_headless.ps1")


func setup() -> void:
	_events.clear()
	Events.tile_probed.connect(_on_tile_probed)
	Events.tile_opened.connect(_on_tile_opened)
	Events.ring_opened.connect(_on_ring_opened)
	Events.mines_placed.connect(_on_mines_placed)
	Events.timer_started.connect(_on_timer_started)


func teardown() -> void:
	Events.tile_probed.disconnect(_on_tile_probed)
	Events.tile_opened.disconnect(_on_tile_opened)
	Events.ring_opened.disconnect(_on_ring_opened)
	Events.mines_placed.disconnect(_on_mines_placed)
	Events.timer_started.disconnect(_on_timer_started)
	_free_board()
	GameState.load_level()
	if FileAccess.file_exists(TMP):
		DirAccess.remove_absolute(TMP)


func _on_tile_probed(_c: Vector2i) -> void:
	_events.append("tile_probed")


func _on_tile_opened(_c: Vector2i, _n: int) -> void:
	_events.append("tile_opened")


func _on_ring_opened(_r: int, _c: Array[Vector2i]) -> void:
	_events.append("ring_opened")


func _on_mines_placed(_c: Vector2i) -> void:
	_events.append("mines_placed")


func _on_timer_started() -> void:
	_events.append("timer_started")


# --- Ayudas -----------------------------------------------------------------------

func _free_board() -> void:
	if _board != null:
		_board.free()
		_board = null


## Cambia de nivel como el juego: primero los datos y después la escena.
func _enter_level(path: String) -> bool:
	_free_board()
	if not GameState.load_level(path):
		return false
	_board = (load("res://scenes/board/board.tscn") as PackedScene).instantiate() as Board
	(Engine.get_main_loop() as SceneTree).root.add_child(_board)
	GameState.new_round()
	return true


## El recibidor con un reparto y tres losas despejadas de prueba (los de verdad son de T-629.7).
## Minas (fila, columna): (0,3) (1,5) (2,2) (2,6). Despejadas (0,0), (0,1) y (1,1); la (1,1) toca una mina y lleva número.
func _write_cleared_hall() -> void:
	var level: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(HALL))
	var board: Dictionary = level["board"]
	board["layouts"] = [[_cell(0, 3), _cell(1, 5), _cell(2, 2), _cell(2, 6)]]
	board["cleared_cells"] = [_cell(0, 0), _cell(0, 1), _cell(1, 1)]
	var file := FileAccess.open(TMP, FileAccess.WRITE)
	file.store_string(JSON.stringify(level))
	file.close()


func _cell(row: int, col: int) -> Dictionary:
	return {"row": row, "col": col}


func _finish(tween: Tween) -> void:
	if tween != null and tween.is_valid():
		tween.custom_step(TWEEN_END_S)


func _is_scale(node: Node3D, expected: Vector3) -> bool:
	return node.scale.distance_to(expected) < EPS


func _face_mesh(cell: Vector2i) -> Mesh:
	return _board._tiles[cell]._glyph_faces[0].mesh


func _face_material(cell: Vector2i) -> ShaderMaterial:
	return _board._tiles[cell]._glyph_faces[0].material_override as ShaderMaterial


## Comprueba el tamaño de todas las piezas de una losa, también al acabar sus animaciones.
func _check_piece_scale(k: float) -> void:
	var cell := Vector2i(2, 1)
	var tile: Tile = _board._tiles[cell]
	var full: Vector3 = Vector3.ONE * k
	var flat := Vector3(k, 1.0, k)
	assert_true(_is_scale(tile._lid, flat), "Tapa a %s: %s" % [k, tile._lid.scale])
	assert_true(_is_scale(tile._flag, full), "Bandera a %s" % k)
	assert_true(_is_scale(tile._mine, full), "Mina a %s" % k)
	assert_true(_is_scale(tile._mine_broken, full), "Mina rota a %s" % k)
	assert_true(_is_scale(tile._debug_mine_mark, flat), "Marca de depuración a %s" % k)
	assert_true(absf(tile._glyph_pool.size.x - 1.6 * k) < EPS, "Charco de %s m" % tile._glyph_pool.size.x)
	assert_true(absf(tile._beacon_light.omni_range - 1.2 * k) < EPS, "Piloto de %s m" % tile._beacon_light.omni_range)
	assert_true(_is_scale(tile._beacon_halo, Vector3.ONE), "El halo hereda la escala de Flag, no la repite")
	# Bandera: poner, quitar y volver a poner acaba en la escala del nivel.
	for i: int in 2:
		tile.set_flag_visible(true)
		_finish(tile._flag_tween)
		assert_true(_is_scale(tile._flag, full), "Bandera animada a %s: %s" % [k, tile._flag.scale])
		tile.set_flag_visible(false)
		_finish(tile._flag_tween)
		assert_false(tile._flag.visible, "Bandera retirada")
		assert_true(_is_scale(tile._flag, full), "Bandera oculta a %s: %s" % [k, tile._flag.scale])
	# Mina revelada al perder.
	tile.show_loss_state(Tile.Visual.MINE_REVEALED)
	_finish(tile._reveal_tween)
	assert_true(_is_scale(tile._mine, full), "Mina revelada a %s" % k)
	tile.reset()
	assert_true(_is_scale(tile._mine, full) and _is_scale(tile._flag, full), "Tras reset() sigue a %s" % k)
	# Mástil plantado y bandera lanzada.
	assert_true(_board.flag_masts != null, "Hay mástiles")
	assert_true(absf(_board.flag_masts._pivot_of(cell).basis.get_scale().x - k) < EPS, "Mástil a %s" % k)


func _no_round_events() -> bool:
	return _events.is_empty()


# --- Escala -----------------------------------------------------------------------

func test_default_level_keeps_its_size() -> void:
	assert_true(_enter_level(GameConfig.DEFAULT_PATH), "Carga el nivel actual")
	assert_eq(_board._tiles.size(), 100, "10x10")
	assert_eq(_board.model.get_initial_open_cells().size(), 0, "Sin zona despejada")
	_check_piece_scale(1.0)


func test_hall_pieces_are_half_size() -> void:
	assert_true(_enter_level(HALL), "Carga el recibidor")
	assert_eq(_board._tiles.size(), 21, "7x3")
	var step: float = _board.geometry.cell_to_world(Vector2i(1, 0)).distance_to(_board.geometry.cell_to_world(Vector2i(0, 0)))
	assert_true(absf(step - 1.0) < EPS, "Losas a 1 m: %s" % step)
	_check_piece_scale(0.5)


func test_thrown_flag_matches_planted_one() -> void:
	for path: String in [GameConfig.DEFAULT_PATH, HALL]:
		assert_true(_enter_level(path), path)
		var masts: FlagMasts = _board.flag_masts
		var cell := Vector2i(1, 1)
		var thrown: Node3D = masts.make_projectile()
		var pivot := Transform3D(Basis.IDENTITY, masts._base_of(cell))
		var planted: Transform3D = masts.mast_transform(cell)
		var flying: Transform3D = pivot * (thrown.get_child(0) as Node3D).transform
		thrown.free()
		assert_true(flying.is_equal_approx(planted), "Sin salto al clavarse en %s" % path)


# --- Zona despejada ---------------------------------------------------------------

func test_cleared_cells_are_shown_without_starting() -> void:
	_write_cleared_hall()
	assert_true(_enter_level(TMP), "Carga el recibidor de prueba")
	var open_cells: Array[Vector2i] = _board.model.get_initial_open_cells()
	assert_true(open_cells.size() >= 3, "Hay zona despejada")
	var numbered: int = 0
	for c: Vector2i in _board._tiles:
		var tile: Tile = _board._tiles[c]
		_finish(tile._lid_tween)
		var is_open: bool = c in open_cells
		assert_eq(tile._lid_open.visible, is_open, "Tapa abierta solo en la zona despejada: %s" % c)
		var number: int = _board.model.get_number(c) if is_open else 0
		assert_eq(tile._glyph.visible, number > 0, "Número a la vista en %s" % c)
		if number > 0:
			numbered += 1
	assert_true(numbered > 0, "La prueba cubre alguna losa con número")
	assert_eq(GameState.phase, GameState.Phase.READY, "La ronda no ha empezado")
	assert_true(_no_round_events(), "Sin eventos de partida: %s" % [_events])
	assert_eq(GameState.mines_remaining, 4, "Contador con las 4 minas")
	# El primer sondeo del jugador es el que arranca.
	_board.resolve_probe(Vector2i(4, 1))
	assert_eq(GameState.phase, GameState.Phase.PLAYING, "Arranca con el primer sondeo")
	assert_eq(_events.count("timer_started"), 1, "El reloj arranca una vez")
	assert_eq(_events.count("mines_placed"), 1, "Aviso de primer sondeo una vez")


# --- Números entre niveles ---------------------------------------------------------

func test_glyphs_keep_the_size_of_their_level() -> void:
	var cell := Vector2i(2, 1)
	var heights: Array[float] = []
	var cells_m: Array[float] = []
	for path: String in [GameConfig.DEFAULT_PATH, HALL, GameConfig.DEFAULT_PATH, HALL]:
		assert_true(_enter_level(path), path)
		_board._tiles[cell].open(3, GameState.config.number_colors[3])
		heights.append(_face_mesh(cell).get_aabb().size.y)
		cells_m.append(float(_face_material(cell).get_shader_parameter(&"cell_m")))
	assert_true(absf(heights[1] - heights[0] * 0.5) < 0.02, "Malla a la mitad en el recibidor: %s" % [heights])
	assert_true(absf(cells_m[1] - cells_m[0] * 0.5) < EPS, "Rejilla a la mitad en el recibidor: %s" % [cells_m])
	assert_eq(heights[2], heights[0], "Al volver, el número grande")
	assert_eq(cells_m[2], cells_m[0], "Al volver, la rejilla grande")
	assert_eq(heights[3], heights[1], "Segunda ida, el número pequeño")
	assert_eq(cells_m[3], cells_m[1], "Segunda ida, la rejilla pequeña")


# --- Reentrada --------------------------------------------------------------------

func _play(win: bool) -> void:
	for c: Vector2i in _board._tiles:
		if _board.model.is_mine(c) != win and _board.model.get_state(c) == BoardModel.CellState.COVERED:
			_board.resolve_probe(c)
			if not win:
				return


func test_win_lose_restart_leaves_no_broken_state() -> void:
	_write_cleared_hall()
	assert_true(_enter_level(TMP), "Carga el recibidor de prueba")
	for i: int in 6:
		var win: bool = i % 2 == 0
		assert_eq(GameState.phase, GameState.Phase.READY, "Ronda %d lista" % i)
		assert_eq(GameState.mines_remaining, 4, "Ronda %d con 4 minas" % i)
		_events.clear()
		_board.resolve_flag(Vector2i(6, 2))
		_board.resolve_flag(Vector2i(6, 2))
		_play(win)
		assert_eq(GameState.phase, GameState.Phase.WON if win else GameState.Phase.LOST, "Ronda %d acabada" % i)
		assert_eq(_events.count("timer_started"), 1, "Ronda %d: un arranque" % i)
		_events.clear()
		GameState.new_round()
		assert_true(_no_round_events(), "Reiniciar no juega sola: %s" % [_events])
		for c: Vector2i in _board._tiles:
			var tile: Tile = _board._tiles[c]
			assert_eq(tile._lid_open.visible, c in _board.model.get_initial_open_cells(), "Ronda %d, tapa %s" % [i, c])
			assert_false(tile._flag.visible or tile._mine.visible or tile._mine_broken.visible or tile._wrong_flag_mark.visible,
				"Ronda %d, restos en %s" % [i, c])
			assert_true(_is_scale(tile._flag, Vector3.ONE * 0.5) and _is_scale(tile._mine, Vector3.ONE * 0.5), "Ronda %d, escala de %s" % [i, c])
	assert_eq(_board.flag_masts.count(), 0, "Sin mástiles sueltos")


# --- T-629.7: datos reales del recibidor y efectos a escala de losa ------------------

func _hall_mines() -> Array[Vector2i]:
	var mines: Array[Vector2i] = []
	for c: Vector2i in _board._tiles:
		if _board.model.is_mine(c):
			mines.append(c)
	return mines


func test_real_hall_data_loads_with_five_layouts_and_clear_zone() -> void:
	assert_true(GameState.load_level(HALL), "El recibidor real carga sin errores de nivel")
	var config: GameConfig = GameState.config
	assert_eq(config.layouts.size(), 5, "Cinco repartos")
	for i: int in config.layouts.size():
		var layout: Array = config.layouts[i]
		assert_eq(layout.size(), 4, "Reparto %d con 4 minas" % i)
		for cell: Vector2i in layout:
			assert_false(cell in config.cleared_cells, "Reparto %d: mina %s en la zona despejada" % [i, cell])
	assert_eq(config.cleared_cells.size(), 3, "Tres losas despejadas")
	assert_true(_enter_level(HALL), "Entra en el recibidor real")
	var open_cells: Array[Vector2i] = _board.model.get_initial_open_cells()
	assert_eq(open_cells.size(), 3, "Tres losas abiertas al empezar")
	for c: Vector2i in open_cells:
		var tile: Tile = _board._tiles[c]
		_finish(tile._lid_tween)
		assert_true(tile._lid_open.visible, "Losa despejada abierta: %s" % c)
	assert_eq(GameState.phase, GameState.Phase.READY, "La ronda no ha empezado")
	assert_true(_no_round_events(), "Sin eventos de partida: %s" % [_events])


func test_real_hall_six_rounds_use_valid_layouts() -> void:
	assert_true(_enter_level(HALL), "Entra en el recibidor real")
	var previous: Array[Vector2i] = []
	for i: int in 6:
		var mines: Array[Vector2i] = _hall_mines()
		mines.sort()
		assert_eq(mines.size(), 4, "Ronda %d con 4 minas" % i)
		assert_true(mines in _sorted_layouts(), "Ronda %d usa uno de los repartos del archivo: %s" % [i, mines])
		assert_true(mines != previous, "Ronda %d no repite el reparto anterior" % i)
		for c: Vector2i in _board.model.get_initial_open_cells():
			assert_false(c in mines, "Ronda %d: mina en zona despejada %s" % [i, c])
		previous = mines
		assert_eq(GameState.phase, GameState.Phase.READY, "Ronda %d lista" % i)
		_events.clear()
		_play(i % 2 == 0)
		_events.clear()
		GameState.new_round()
		assert_true(_no_round_events(), "Reiniciar no juega sola: %s" % [_events])
		for c: Vector2i in _board._tiles:
			var tile: Tile = _board._tiles[c]
			assert_false(tile._flag.visible or tile._mine.visible or tile._mine_broken.visible, "Ronda %d, restos en %s" % [i, c])
	assert_eq(_board.flag_masts.count(), 0, "Sin mástiles sueltos")


func _sorted_layouts() -> Array:
	var out: Array = []
	for layout: Array in GameState.config.layouts:
		var copy: Array[Vector2i] = []
		copy.assign(layout)
		copy.sort()
		out.append(copy)
	return out


func test_effects_follow_piece_scale() -> void:
	for case: Array in [[GameConfig.DEFAULT_PATH, 1.0], [HALL, 0.5]]:
		assert_true(GameState.load_level(case[0]), "Carga %s" % case[0])
		var k: float = case[1]
		var dust: TileDust = (load("res://scenes/vfx/tile_dust.tscn") as PackedScene).instantiate() as TileDust
		var plant: FlagPlantDust = (load("res://scenes/vfx/flag_plant_dust.tscn") as PackedScene).instantiate() as FlagPlantDust
		var pof: ExplosionPof = (load("res://scenes/vfx/explosion_pof.tscn") as PackedScene).instantiate() as ExplosionPof
		var root: Node = (Engine.get_main_loop() as SceneTree).root
		root.add_child(dust)
		root.add_child(plant)
		root.add_child(pof)
		assert_true(absf(dust.piece_scale - k) < EPS, "Polvo de losa, escala %s" % k)
		assert_true(absf(plant.piece_scale - k) < EPS, "Polvo de clavado, escala %s" % k)
		assert_true(_is_scale(plant, Vector3.ONE * k), "Nodo del polvo de clavado a escala %s" % k)
		assert_true(absf(pof.piece_scale - k) < EPS, "Explosión, escala %s" % k)
		assert_true(_is_scale(pof, Vector3.ONE * k), "Nodo de la explosión a escala %s" % k)
		assert_true(absf(pof._flash.omni_range - ExplosionPof.FLASH_RANGE_M * k) < EPS, "Alcance del fogonazo, escala %s" % k)
		dust.free()
		plant.free()
		pof.free()
