class_name Board
extends Node3D
## Tablero: es a la vez el «Board» y el «BoardView» de la spec T-003 §13.
## Tiene el BoardModel (uno, reutilizado con reset()), crea las 100 Tile bajo Tiles,
## el resaltado de la losa objetivo, resuelve las acciones en el impacto y presenta los
## ProbeResult (anillos con retardo vía GameState.call_later). El suelo de colisión, los muros,
## el bordillo y la plataforma NO son suyos: son de la escena de arena (World/Arena).
## Emite en Events: tile_probed, mines_placed, ring_opened, tile_opened, flag_placed,
## flag_removed, mine_exploded, loss_revealed. Contrato en ARCHITECTURE.md §4 y §5.

@export var tile_scene: PackedScene
## Efecto de la explosión (scenes/vfx/explosion_pof.tscn, T-012). Se configura solo (board.json → vfx).
@export var explosion_scene: PackedScene
## Altura del resaltado sobre la tapa, para que no parpadee con ella (ajuste visual).
@export var highlight_lift_m: float = 0.012

## T-037.15 (M3): nodo que los números 3D esquivan (encogen si está encima). Lo inyecta Main (el topo).
var avoid_target: Node3D
var model: BoardModel
var geometry: BoardGeometry

var _tiles: Dictionary[Vector2i, Tile] = {}
var _target_cell: Vector2i = BoardModel.NO_CELL
var _has_target: bool = false
var _round_over: bool = false
var _quadrant: int = 0
var _flash_left_s: float = 0.0
var _debug_mines_on: bool = false

# Tuning (board.json, se lee en _ready).
var _ring_delay_s: float = 0.03
var _ring_max_delay_s: float = 0.45
var _loss_reveal_delay_s: float = 0.5
var _auto_flag_delay_s: float = 0.45
var _auto_flag_stagger_s: float = 0.02
var _covered_top_y: float = 0.05
var _open_top_y: float = 0.0
## T-037.15 fase 2: fill_alpha fijo del contorno (spec V.4, target_spot.outline_fill_*). Sin pulso.
## El color lo pone GoboLight (target_spot.color_*): board.gd ya no escribe el uniform color (B6).
var _fill_covered: float = 0.35
var _fill_open: float = 0.0
var _blocked_flash_s: float = 0.15
## Recorte del foco (spec 2.0 V.4): se desliza de una losa a otra en target_spot.slide_s con ease-out.
## Si llega otro cambio a mitad, sale desde la posición actual.
var _slide_s: float = 0.08
var _slide_from: Vector3 = Vector3.ZERO
var _slide_to: Vector3 = Vector3.ZERO
var _slide_t: float = 1.0
var _spot_placed: bool = false

@onready var _tiles_root: Node3D = $Tiles
@onready var _highlight: MeshInstance3D = $Highlight
@onready var _effects: Node3D = $Effects
@onready var _highlight_material: ShaderMaterial = _highlight.material_override as ShaderMaterial
@onready var _gobo: GoboLight = get_node_or_null(^"Highlight/GoboLight") as GoboLight


func _ready() -> void:
	# Losas, banderas y efectos se animan con tweens y en _process: fuera de la interpolación física (F6).
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	var config: GameConfig = GameState.config
	geometry = config.make_geometry()
	model = config.make_board_model()
	_load_tuning(config)
	_setup_highlight(config)
	_create_tiles(config)
	_setup_flag_masts(config)
	Events.board_reset.connect(_on_board_reset)
	Events.target_changed.connect(_on_target_changed)
	Events.camera_quadrant_changed.connect(_on_camera_quadrant_changed)
	Events.action_blocked.connect(_on_action_blocked)
	Events.game_lost.connect(_on_game_lost)
	Events.game_won.connect(_on_game_won)
	_prewarm_explosion()


func _process(delta: float) -> void:
	_flash_left_s = maxf(_flash_left_s - delta, 0.0)
	_slide_t = minf(_slide_t + delta / maxf(_slide_s, 0.001), 1.0)
	_update_highlight()
	_update_glyphs(delta)


## T-037.15 (M7): un único recorrido por frame para los números 3D, con la cámara y el topo calculados una vez.
func _update_glyphs(delta: float) -> void:
	var cam: Camera3D = get_viewport().get_camera_3d()
	var has_cam: bool = cam != null
	var cam_pos: Vector3 = cam.global_position if has_cam else Vector3.ZERO
	var avoid_pos: Vector3 = Vector3(INF, INF, INF)
	if is_instance_valid(avoid_target):
		avoid_pos = avoid_target.global_position
	for tile: Tile in _tiles.values():
		if tile.is_glyph_active():
			tile.update_glyph(delta, cam_pos, has_cam, avoid_pos)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("debug_toggle_mines") and OS.is_debug_build():
		_debug_mines_on = not _debug_mines_on
		_refresh_debug_marks()


## Consulta de solo lectura para que Mole valide al pulsar (spec §5.2).
func get_tile_state(cell: Vector2i) -> BoardModel.CellState:
	return model.get_state(cell)


## Impacto de un sondeo válido (spec §8.1 paso 2 y §5.3). Toda la lógica en este frame;
## la presentación (anillos, revelado, autobanderas) va con GameState.call_later.
func resolve_probe(cell: Vector2i) -> void:
	# T-546.4: derrota o victoria antes del impacto cancelan el sondeo pendiente (sin tile_probed ni minas nuevas).
	if GameState.is_round_over():
		return
	Events.tile_probed.emit(cell)
	var result: ProbeResult = model.probe(cell)
	if result.outcome == ProbeResult.Outcome.IGNORED or result.outcome == ProbeResult.Outcome.BLOCKED:
		return
	if result.was_first_probe:
		Events.mines_placed.emit(cell)
		GameState.start_round()
		_refresh_debug_marks()
	if result.outcome == ProbeResult.Outcome.MINE:
		_explode(cell)
		return
	GameState.set_mines_remaining(model.get_mines_remaining())
	_schedule_rings(result)
	if result.won:
		GameState.win()
		for i: int in result.auto_flagged.size():
			var delay: float = _auto_flag_delay_s + i * _auto_flag_stagger_s
			GameState.call_later(delay, _present_auto_flag.bind(result.auto_flagged[i]))


## Impacto de una bandera válida (spec §8.2 paso 2).
func resolve_flag(cell: Vector2i) -> void:
	if GameState.is_round_over():
		return  # T-546.4: igual que resolve_probe.
	match model.toggle_flag(cell):
		BoardModel.FlagChange.PLACED:
			_tiles[cell].set_flag_visible(true)
			Events.flag_placed.emit(cell, false)
		BoardModel.FlagChange.REMOVED:
			_tiles[cell].set_flag_visible(false)
			Events.flag_removed.emit(cell, false)
		_:
			return
	GameState.set_mines_remaining(model.get_mines_remaining())


# --- Creación ---------------------------------------------------------------------

func _load_tuning(config: GameConfig) -> void:
	_ring_delay_s = config.get_float("timing", "cascade_ring_delay_s", _ring_delay_s)
	_ring_max_delay_s = config.get_float("timing", "cascade_max_delay_s", _ring_max_delay_s)
	_loss_reveal_delay_s = config.get_float("timing", "loss_reveal_delay_s", _loss_reveal_delay_s)
	# T-274 + T-383: con la derrota nueva (Orox de pie o Tento T.4; con Tento solo claves de tiempo), las minas salen en mines_reveal_at_s (orox.json > defeat_eyes).
	var orox_defeat: Dictionary = OroxDefeatSequence.load_timing_config(GameState.orox_active)
	if not orox_defeat.is_empty():
		_loss_reveal_delay_s = float(orox_defeat.get("mines_reveal_at_s", _loss_reveal_delay_s))
	_auto_flag_delay_s = config.get_float("timing", "auto_flag_delay_s", _auto_flag_delay_s)
	_auto_flag_stagger_s = config.get_float("timing", "auto_flag_stagger_s", _auto_flag_stagger_s)
	_covered_top_y = config.get_float("board", "covered_top_y_m", _covered_top_y)
	_open_top_y = config.get_float("board", "open_top_y_m", _open_top_y)
	_blocked_flash_s = config.get_float("target_spot", "blocked_flash_s", _blocked_flash_s)
	_fill_covered = config.get_float("target_spot", "outline_fill_covered", _fill_covered)
	_fill_open = config.get_float("target_spot", "outline_fill_open", _fill_open)
	_slide_s = config.get_float("target_spot", "slide_s", _slide_s)


## El quad del resaltado cubre la losa visible más el contorno (spec §7).
func _setup_highlight(config: GameConfig) -> void:
	var outline_m: float = config.get_float("target_spot", "outline_width_m", 0.08)
	var side_m: float = config.get_float("board", "tile_visual_size_m", 1.9) + outline_m
	var plane := _highlight.mesh as PlaneMesh
	if plane != null:
		plane.size = Vector2(side_m, side_m)
	_highlight_material.set_shader_parameter(&"outline_ratio", outline_m / side_m)
	_highlight.visible = false


## T-037.A14ff: mastiles plantados (MultiMesh). Apagado por datos: sin `flag_mast.enabled` no se crea nada.
## T-037.A14oo: null si flag_mast.enabled es false.
var flag_masts: FlagMasts


func _setup_flag_masts(config: GameConfig) -> void:
	var section: Dictionary = config.get_section("flag_mast")
	if not bool(section.get("enabled", false)):
		return
	var masts := FlagMasts.new()
	masts.name = "FlagMasts"
	add_child(masts)
	masts.setup(geometry, section, config.piece_scale)
	flag_masts = masts
	# T-037.A14ww: el mastil sustituye a la banderita v4 (solo una de las dos visible).
	for tile: Tile in _tiles.values():
		tile.set_flag_model_enabled(false)


func _create_tiles(config: GameConfig) -> void:
	for row: int in geometry.height:
		for col: int in geometry.width:
			var cell := Vector2i(col, row)
			var tile := tile_scene.instantiate() as Tile
			_tiles_root.add_child(tile)
			tile.position = geometry.cell_to_world(cell)
			tile.setup(cell, config)
			_tiles[cell] = tile


# --- Presentación -----------------------------------------------------------------

func _schedule_rings(result: ProbeResult) -> void:
	var unflagged: Dictionary[Vector2i, bool] = {}
	for c: Vector2i in result.unflagged:
		unflagged[c] = true
	var rings: Array[Array] = result.get_rings()
	for ring: int in rings.size():
		var cells: Array[Vector2i] = Array(rings[ring], TYPE_VECTOR2I, &"", null)
		var delay: float = minf(ring * _ring_delay_s, _ring_max_delay_s)
		GameState.call_later(delay, _present_ring.bind(ring, cells, unflagged))


## Un anillo de la cascada empieza a abrirse (spec §5.4, eventos 8, 9 y 12).
func _present_ring(ring: int, cells: Array[Vector2i], unflagged: Dictionary[Vector2i, bool]) -> void:
	Events.ring_opened.emit(ring, cells)
	for c: Vector2i in cells:
		var number: int = model.get_number(c)
		_tiles[c].open(number, GameState.config.number_colors.get(number, Color.BLACK))
		Events.tile_opened.emit(c, number)
		if unflagged.has(c):
			_tiles[c].set_flag_visible(false, true)
			Events.flag_removed.emit(c, true)


func _present_auto_flag(cell: Vector2i) -> void:
	_tiles[cell].set_flag_visible(true)
	Events.flag_placed.emit(cell, true)


## T-138: la primera explosión atascaba ~235 ms (construcción + compilación de shaders en _ready).
## Una instancia diminuta, sin luz y a la vista durante unos fotogramas lo paga al arrancar.
func _prewarm_explosion() -> void:
	if explosion_scene == null:
		return
	var fx := explosion_scene.instantiate() as Node3D
	fx.set("warmup", true)
	fx.scale = Vector3.ONE * 0.001
	_effects.add_child(fx)
	fx.position = Vector3(0.0, _open_top_y, 0.0)
	get_tree().create_timer(0.5).timeout.connect(fx.queue_free)


## Derrota (spec §5.6): explosión y bloqueo en este frame; revelado a loss_reveal_delay_s.
func _explode(cell: Vector2i) -> void:
	_tiles[cell].show_loss_state(Tile.Visual.EXPLODED)
	if explosion_scene != null:
		var fx := explosion_scene.instantiate() as Node3D
		_effects.add_child(fx)
		fx.position = geometry.cell_to_world(cell) + Vector3.UP * _open_top_y
	Events.mine_exploded.emit(cell)
	GameState.lose(cell)
	GameState.call_later(_loss_reveal_delay_s, _present_loss_reveal)


func _present_loss_reveal() -> void:
	var mines: Array[Vector2i] = model.get_unflagged_mine_cells()
	var wrong_flags: Array[Vector2i] = model.get_wrong_flags()
	for c: Vector2i in mines:
		_tiles[c].show_loss_state(Tile.Visual.MINE_REVEALED)
	for c: Vector2i in wrong_flags:
		_tiles[c].show_loss_state(Tile.Visual.FLAG_WRONG)
	Events.loss_revealed.emit(mines, wrong_flags)


## Color, relleno, pulso y destello del resaltado (spec §7). Va en _process: se congela en pausa.
func _update_highlight() -> void:
	var show_highlight: bool = _has_target and not _round_over and model.is_in_bounds(_target_cell)
	_highlight.visible = show_highlight
	if not show_highlight:
		_spot_placed = false
		return
	var state: BoardModel.CellState = model.get_state(_target_cell)
	# Spec V.4: tapada o con baliza → outline_fill_covered; abierta → outline_fill_open; bloqueado → 1,0.
	var fill: float = _fill_open if state == BoardModel.CellState.OPEN else _fill_covered
	if _flash_left_s > 0.0:
		fill = 1.0
	var top_y: float = _open_top_y if state == BoardModel.CellState.OPEN else _covered_top_y
	var target_pos: Vector3 = geometry.cell_to_world(_target_cell) + Vector3.UP * (top_y + highlight_lift_m)
	_highlight.position = _slide_position(target_pos)
	if _gobo != null:
		_gobo.set_spot_state(state == BoardModel.CellState.FLAGGED or _flash_left_s > 0.0)
	_highlight_material.set_shader_parameter(&"fill_alpha", fill)


## Posición del recorte con el deslizamiento de V.4. Al aparecer (sin objetivo antes) se coloca en seco.
func _slide_position(target_pos: Vector3) -> Vector3:
	if not _spot_placed:
		_spot_placed = true
		_slide_from = target_pos
		_slide_to = target_pos
		_slide_t = 1.0
		return target_pos
	if not target_pos.is_equal_approx(_slide_to):
		_slide_from = _highlight.position
		_slide_to = target_pos
		_slide_t = 0.0
	var k: float = 1.0 - pow(1.0 - _slide_t, 3.0)  # ease-out cúbico
	return _slide_from.lerp(_slide_to, k)


func _refresh_debug_marks() -> void:
	var show_marks: bool = _debug_mines_on and model.has_mines_placed()
	for c: Vector2i in _tiles:
		_tiles[c].set_debug_mine_visible(show_marks and model.is_mine(c))


# --- Manejadores ------------------------------------------------------------------

func _on_board_reset() -> void:
	model.reset(GameState.config.debug_seed)
	_round_over = false
	_flash_left_s = 0.0
	for c: Vector2i in _tiles:
		_tiles[c].reset()
		_tiles[c].set_glyph_quadrant(_quadrant)
	for fx: Node in _effects.get_children():
		fx.queue_free()
	_show_initial_open_cells()
	_refresh_debug_marks()


## T-629.5: zona despejada del nivel, abierta y con sus números desde READY. Es decorado de salida: no emite
## eventos de partida ni arranca la ronda (eso sigue siendo del primer sondeo).
func _show_initial_open_cells() -> void:
	for c: Vector2i in model.get_initial_open_cells():
		var number: int = model.get_number(c)
		_tiles[c].open(number, GameState.config.number_colors.get(number, Color.BLACK))


func _on_target_changed(cell: Vector2i, has_target: bool) -> void:
	_target_cell = cell
	_has_target = has_target
	_flash_left_s = 0.0


func _on_camera_quadrant_changed(quadrant: int) -> void:
	_quadrant = quadrant
	for c: Vector2i in _tiles:
		_tiles[c].set_glyph_quadrant(quadrant)


@warning_ignore("unused_parameter")
func _on_action_blocked(cell: Vector2i, action: StringName) -> void:
	_flash_left_s = _blocked_flash_s


@warning_ignore("unused_parameter")
func _on_game_lost(cell: Vector2i) -> void:
	_round_over = true


@warning_ignore("unused_parameter")
func _on_game_won(time_s: float) -> void:
	_round_over = true
