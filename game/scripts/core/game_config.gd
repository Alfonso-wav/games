class_name GameConfig
extends RefCounted
## Datos de juego leídos de res://data/minesweeper3d/board.json, copia exacta de
## design/data/minesweeper3d/board.json (la fuente la mantiene diseño; ver ARCHITECTURE.md §7).
##
## Lo que usa el núcleo tiene campos tipados. El resto se lee con get_float/get_int/
## get_bool/get_color/get_value, que hacen push_error si falta la clave.
## Las claves que empiezan por «_» son comentarios de diseño y se ignoran.

const DEFAULT_PATH: String = "res://data/minesweeper3d/board.json"
const SUPPORTED_VERSION: int = 3
## Único literal del tope del cronómetro: 99:59 (spec §11). board.json lo puede cambiar.
const DEFAULT_TIMER_CAP_S: float = 5999.0
## T-629.5: tamaño de losa para el que se modelaron las piezas (tapa, mina, bandera).
const PIECE_BASE_TILE_M: float = 2.0
## Claves que v3 añade o renombra (spec T-003 1.3, apéndice de §6.4 y §14/§18). Si falta alguna,
## el fichero se rechaza entero con un error que la nombra, igual que las claves de "board".
const REQUIRED_V3_KEYS: Dictionary[String, Array] = {
	"character": ["max_speed_mps", "acceleration_mps2", "deceleration_mps2", "walk_anim_speed_mps",
			"run_anim_speed_mps", "walk_stride_m", "run_stride_m", "walk_run_threshold_mps",
			"footstep_fallback_distance_m"],
	"animation": ["fps", "action_fade_in_s", "action_fade_out_s", "end_state_xfade_s",
			"locomotion_max_transition_s", "reset_xfade_s"],
	"vfx": ["explosion_flash_color", "explosion_flash_s", "explosion_burst_s",
			"explosion_residue_fade_s",
			"exploded_tile_color"],
}

var version: int = 0
var source_path: String = ""

# Sección "board" (tipada: la usa el núcleo).
var board_width: int = 10
var board_height: int = 10
var mine_count: int = 15
var tile_size_m: float = 2.0
## T-629.5: escala de las piezas, tile_size_m / PIECE_BASE_TILE_M. 1.0 en el nivel por defecto.
var piece_scale: float = 1.0
## T-629.5: repartos de minas del nivel (cada uno Array[Vector2i]). Clave opcional board.layouts.
var layouts: Array[Array] = []
## T-629.5: losas abiertas al empezar, Vector2i(col, row). Clave opcional board.cleared_cells.
var cleared_cells: Array[Vector2i] = []
## Plataforma de salida, Vector2i(col, row).
var start_cell: Vector2i = Vector2i(4, -1)
var start_position: Vector3 = Vector3(9.0, 0.05, 1.0)
var start_facing_sector: int = 0
# Sección "character" (tipada: la comparten Mole y el animador, spec §6.4-§6.5).
var max_speed_mps: float = 3.0
## Puntos del BlendSpace1D de walk y run: velocidades de juego en las que cada clip pesa 1 (spec §6.5).
var walk_anim_speed_mps: float = 1.2
var run_anim_speed_mps: float = 3.0
## Velocidad de autor de cada clip (base del TimeScale). Es un dato distinto de los puntos (L-017): con
## clips de librería no coinciden. Claves opcionales character.walk_clip_author_speed_mps y
## run_clip_author_speed_mps; si faltan, valen lo mismo que los puntos (clips propios de la spec).
var walk_clip_author_speed_mps: float = 1.2
var run_clip_author_speed_mps: float = 3.0
var walk_stride_m: float = 0.36
var run_stride_m: float = 0.5
## Por debajo emite footstep walk; desde aquí, run (spec §6.5).
var walk_run_threshold_mps: float = 2.1
## Respaldo de pasos sin marcadores: un paso cada tantos metros recorridos.
var footstep_fallback_distance_m: float = 0.5
# Sección "hud" (tipada: la comparten GameState, que limita el cronómetro, y el Hud; T-014 F9).
## Tope del cronómetro en segundos («99:59»). Clave opcional hud.timer_cap_s.
var timer_cap_s: float = DEFAULT_TIMER_CAP_S
# Sección "debug".
var debug_seed: int = -1

## Colores de los glifos 1-8.
var number_colors: Dictionary[int, Color] = {}

var _data: Dictionary = {}


## Carga y valida el fichero. Devuelve null (con push_error) si no se puede usar.
static func load_from_file(path: String = DEFAULT_PATH) -> GameConfig:
	var parsed: Variant = JsonFile.load_dictionary(path, "GameConfig")
	if parsed == null:
		return null
	var config := GameConfig.new()
	config.source_path = path
	if not config.apply(parsed as Dictionary):
		return null
	return config


## T-629.5: nivel = board.json + las diferencias del fichero path. null si algo no vale, con push_error
## que nombra el fichero (quiet = true lo calla, para tests; el texto queda en JsonFile.last_error).
static func load_level(path: String, quiet: bool = false) -> GameConfig:
	var base: Variant = JsonFile.load_dictionary(DEFAULT_PATH, "GameConfig", quiet)
	if base == null:
		return null
	var level: Variant = JsonFile.load_dictionary(path, "GameConfig", quiet)
	if level == null:
		return null
	var merged: Dictionary = merge_level(base as Dictionary, level as Dictionary)
	var board: Variant = merged.get("board")
	var errors: PackedStringArray = find_level_errors(board if board is Dictionary else {})
	if not errors.is_empty():
		JsonFile.last_error = "GameConfig: %s: %s" % [path, "; ".join(errors)]
		if not quiet:
			push_error(JsonFile.last_error)
		return null
	var config := GameConfig.new()
	config.source_path = path
	return config if config.apply(merged) else null


## Funde level sobre una copia de base: los objetos, clave a clave; lo demás (listas incluidas) sustituye.
## Ignora los comentarios «_» del nivel. No modifica ninguno de los dos.
static func merge_level(base: Dictionary, level: Dictionary) -> Dictionary:
	var merged: Dictionary = base.duplicate(true)
	for key: String in level:
		if key.begins_with("_"):
			continue
		var value: Variant = level[key]
		if value is Dictionary and merged.get(key) is Dictionary:
			merged[key] = merge_level(merged[key], value)
		elif value is Dictionary or value is Array:
			merged[key] = value.duplicate(true)
		else:
			merged[key] = value
	return merged


## Problemas de la sección board, uno por línea; vacío si vale. No emite errores: los emite quien llama.
static func find_level_errors(board: Dictionary) -> PackedStringArray:
	var errors := PackedStringArray()
	for key: String in ["width", "height", "mines"]:
		if not _is_whole(board.get(key)):
			errors.append("board.%s debe ser un entero" % key)
	var tile: Variant = board.get("tile_size_m")
	if not (tile is float or tile is int) or float(tile) <= 0.0:
		errors.append("board.tile_size_m debe ser > 0")
	if not errors.is_empty():
		return errors
	var size := Vector2i(int(board["width"]), int(board["height"]))
	var mines: int = int(board["mines"])
	if size.x < 1 or size.y < 1:
		errors.append("board.width y board.height deben ser >= 1")
		return errors
	var max_mines: int = maxi(size.x * size.y - 9, 0)
	if mines < 0 or mines > max_mines:
		errors.append("board.mines = %d; en %dx%d caben de 0 a %d" % [mines, size.x, size.y, max_mines])
	var cleared: Array[Vector2i] = _read_cells(board.get("cleared_cells", []), "board.cleared_cells", size, errors)
	if mines >= size.x * size.y - cleared.size():
		errors.append("board.cleared_cells no deja losas sin mina por abrir")
	var raw_layouts: Variant = board.get("layouts", [])
	if not raw_layouts is Array:
		errors.append("board.layouts debe ser una lista")
		return errors
	var parsed: Array[Array] = []
	for i: int in (raw_layouts as Array).size():
		var who: String = "board.layouts[%d]" % i
		var cells: Array[Vector2i] = _read_cells(raw_layouts[i], who, size, errors)
		parsed.append(cells)
		if cells.size() != mines:
			errors.append("%s tiene %d minas y board.mines es %d" % [who, cells.size(), mines])
		for cell: Vector2i in cells:
			if cleared.has(cell):
				errors.append("%s pone una mina en la zona despejada (row %d, col %d)" % [who, cell.y, cell.x])
	if not errors.is_empty() or cleared.is_empty():
		return errors
	for i: int in parsed.size():
		var model := BoardModel.new(size.x, size.y, mines, 0)
		var only: Array[Array] = [parsed[i]]
		model.configure_level(only, cleared, 0)
		if model.is_won():
			errors.append("board.layouts[%d]: al abrir la zona despejada la partida queda ganada" % i)
	return errors


## Lista de {row, col} a celdas Vector2i(col, row). Apunta en errors lo que no vale.
static func _read_cells(raw: Variant, who: String, size: Vector2i, errors: PackedStringArray) -> Array[Vector2i]:
	var cells: Array[Vector2i] = []
	if not raw is Array:
		errors.append("%s debe ser una lista de {row, col}" % who)
		return cells
	for item: Variant in raw:
		if not item is Dictionary or not _is_whole(item.get("row")) or not _is_whole(item.get("col")):
			errors.append("%s: cada celda es {row, col} con enteros" % who)
			continue
		var cell := Vector2i(int(item["col"]), int(item["row"]))
		if cell.x < 0 or cell.y < 0 or cell.x >= size.x or cell.y >= size.y:
			errors.append("%s: (row %d, col %d) está fuera del tablero" % [who, cell.y, cell.x])
		elif cells.has(cell):
			errors.append("%s: (row %d, col %d) está repetida" % [who, cell.y, cell.x])
		else:
			cells.append(cell)
	return cells


static func _is_whole(value: Variant) -> bool:
	return value is int or (value is float and value == floorf(value))


## Rellena los campos desde un diccionario ya parseado. false si faltan datos obligatorios.
func apply(data: Dictionary) -> bool:
	_data = data
	version = int(data.get("version", 0))
	if version != SUPPORTED_VERSION:
		push_error("GameConfig: board.json versión %d; el código espera %d. Revisa los cambios de la spec y actualiza GameConfig."
				% [version, SUPPORTED_VERSION])
		return false
	for section: String in REQUIRED_V3_KEYS:
		var values: Dictionary = get_section(section)
		for key: String in REQUIRED_V3_KEYS[section]:
			if not values.has(key):
				push_error("GameConfig: falta %s.%s (board.json v3) en %s" % [section, key, source_path])
				return false
	var board: Dictionary = get_section("board")
	for key: String in ["width", "height", "mines", "tile_size_m", "start_cell", "start_position_m"]:
		if not board.has(key):
			push_error("GameConfig: falta board.%s en %s" % [key, source_path])
			return false
	var errors: PackedStringArray = find_level_errors(board)
	if not errors.is_empty():
		push_error("GameConfig: %s: %s" % [source_path, "; ".join(errors)])
		return false
	board_width = int(board["width"])
	board_height = int(board["height"])
	mine_count = int(board["mines"])
	tile_size_m = float(board["tile_size_m"])
	piece_scale = tile_size_m / PIECE_BASE_TILE_M
	var size := Vector2i(board_width, board_height)
	cleared_cells = _read_cells(board.get("cleared_cells", []), "board.cleared_cells", size, errors)
	layouts.clear()
	for raw_layout: Variant in board.get("layouts", []):
		layouts.append(_read_cells(raw_layout, "board.layouts", size, errors))
	var start: Dictionary = board["start_cell"]
	start_cell = Vector2i(int(start.get("col", 4)), int(start.get("row", -1)))
	var pos: Dictionary = board["start_position_m"]
	start_position = Vector3(float(pos.get("x", 0.0)), float(pos.get("y", 0.0)), float(pos.get("z", 0.0)))
	start_facing_sector = int(board.get("start_facing_sector", 0))
	debug_seed = int(get_section("debug").get("seed", -1))
	var character: Dictionary = get_section("character")
	max_speed_mps = float(character["max_speed_mps"])
	walk_anim_speed_mps = float(character["walk_anim_speed_mps"])
	run_anim_speed_mps = float(character["run_anim_speed_mps"])
	walk_clip_author_speed_mps = float(character.get("walk_clip_author_speed_mps", walk_anim_speed_mps))
	run_clip_author_speed_mps = float(character.get("run_clip_author_speed_mps", run_anim_speed_mps))
	# T-014 F4: la mezcla walk/run divide por (run − walk). El animador se protege, pero diseño lo ve aquí.
	if run_anim_speed_mps <= walk_anim_speed_mps:
		push_error("GameConfig: character.run_anim_speed_mps (%.2f) debe ser mayor que walk_anim_speed_mps (%.2f) en %s"
				% [run_anim_speed_mps, walk_anim_speed_mps, source_path])
	if walk_clip_author_speed_mps <= 0.0 or run_clip_author_speed_mps <= 0.0:
		push_error("GameConfig: las velocidades de autor de walk/run deben ser > 0 en %s" % source_path)
	walk_stride_m = float(character["walk_stride_m"])
	run_stride_m = float(character["run_stride_m"])
	walk_run_threshold_mps = float(character["walk_run_threshold_mps"])
	footstep_fallback_distance_m = float(character["footstep_fallback_distance_m"])
	timer_cap_s = float(get_section("hud").get("timer_cap_s", DEFAULT_TIMER_CAP_S))

	number_colors.clear()
	var colors: Dictionary = get_section("number_colors")
	for key: String in colors:
		if key.begins_with("_"):
			continue
		number_colors[int(key)] = Color.html(String(colors[key]))
	return true


func has_section(section: String) -> bool:
	return _data.has(section) and _data[section] is Dictionary


func get_section(section: String) -> Dictionary:
	var value: Variant = _data.get(section, {})
	return value if value is Dictionary else {}


func get_value(section: String, key: String, fallback: Variant = null) -> Variant:
	var value: Variant = _lookup(section, key)
	return fallback if value == null else value


func get_float(section: String, key: String, fallback: float = 0.0) -> float:
	var value: Variant = _lookup(section, key)
	return fallback if value == null else float(value)


func get_int(section: String, key: String, fallback: int = 0) -> int:
	var value: Variant = _lookup(section, key)
	return fallback if value == null else int(value)


func get_bool(section: String, key: String, fallback: bool = false) -> bool:
	var value: Variant = _lookup(section, key)
	return fallback if value == null else bool(value)


func get_color(section: String, key: String, fallback: Color = Color.MAGENTA) -> Color:
	var value: Variant = _lookup(section, key)
	return fallback if value == null else Color.html(String(value))


func make_geometry() -> BoardGeometry:
	return BoardGeometry.new(board_width, board_height, tile_size_m)


func make_board_model() -> BoardModel:
	var model := BoardModel.new(board_width, board_height, mine_count, debug_seed)
	if not layouts.is_empty() or not cleared_cells.is_empty():
		model.configure_level(layouts, cleared_cells, debug_seed)
	return model


func _lookup(section: String, key: String) -> Variant:
	var values: Dictionary = get_section(section)
	if not values.has(key):
		push_error("GameConfig: falta %s.%s en %s" % [section, key, source_path])
		return null
	return values[key]
