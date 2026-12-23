class_name PressureMeter
extends Node
## T-056 (spec T-003 V.13): calcula `pressure` 0..1 a update_hz con PressureCalc. Hijo de Audio (no es
## autoload). Se pausa con el árbol: en pausa la presión queda congelada sin código (T-066a: recargado en el editor).
## Encuentra Board y Mole solo (SceneTree.node_added), así Main no tiene que enlazar nada.
## Solo lee lo visible del tablero: estado, número de las abiertas, vecinas, contadores públicos.

var pressure: float = 0.0
var enabled: bool = true

var _board: Board
var _mole: Mole
var _view: PressureCalc.View

# Tuning (board.json > audio_pressure).
var _update_hz: float = 10.0
var _weights: Dictionary = {}
var _risk_ref_p: float = 0.5
var _floor_factor: float = 0.8
var _number_cap: int = 4
var _hesitate_full_s: float = 24.0
var _progress_exponent: float = 2.0
var _streak_cap: int = 8
var _ready_target: float = 0.05
var _attack_s: float = 1.5
var _release_s: float = 4.0
var _max_rise: float = 0.35
var _max_fall: float = 0.15
var _win_release_s: float = 2.5
var _win_ignore_max_fall: bool = true
var _look_target_scale: float = 0.6
var _look_lowpass_mult: float = 0.5
var _look_transition_s: float = 0.4

# Estado de la ronda.
var _prev_pressure: float = 0.0
var _tick_accum: float = 0.0
var _idle_s: float = 0.0
var _streak: int = 0
var _pending_probe: Vector2i = BoardModel.NO_CELL
var _target_cell: Vector2i = BoardModel.NO_CELL
var _has_target: bool = false
var _frozen: bool = false
var _won: bool = false
## 0 = vista normal, 1 = «Mirar» del todo. Lo mueve un tween de look.transition_s.
var look_mix: float = 0.0
var _look_tween: Tween


func setup(config: GameConfig) -> void:
	var section: Dictionary = config.get_section("audio_pressure")
	enabled = bool(section.get("enabled", true))
	_update_hz = maxf(_num(section, "update_hz", _update_hz), 1.0)
	_weights = section.get("weights", {}) as Dictionary
	_risk_ref_p = _num(section, "risk_ref_p", _risk_ref_p)
	_floor_factor = _num(section, "risk_floor_factor", _floor_factor)
	_number_cap = int(_num(section, "number_here_cap", _number_cap))
	_hesitate_full_s = _num(section, "hesitate_full_s", _hesitate_full_s)
	_progress_exponent = _num(section, "progress_exponent", _progress_exponent)
	_streak_cap = int(_num(section, "streak_cap", _streak_cap))
	_ready_target = _num(section, "ready_target", _ready_target)
	var smoothing: Dictionary = section.get("smoothing", {}) as Dictionary
	_attack_s = _num(smoothing, "attack_s", _attack_s)
	_release_s = _num(smoothing, "release_s", _release_s)
	_max_rise = _num(smoothing, "max_rise_per_s", _max_rise)
	_max_fall = _num(smoothing, "max_fall_per_s", _max_fall)
	var win: Dictionary = section.get("win", {}) as Dictionary
	_win_release_s = _num(win, "release_s", _win_release_s)
	_win_ignore_max_fall = bool(win.get("ignore_max_fall", _win_ignore_max_fall))
	var look: Dictionary = section.get("look", {}) as Dictionary
	_look_target_scale = _num(look, "target_scale", _look_target_scale)
	_look_lowpass_mult = _num(look, "lowpass_mult", _look_lowpass_mult)
	_look_transition_s = _num(look, "transition_s", _look_transition_s)


static func _num(dict: Dictionary, key: String, fallback: float) -> float:
	var value: Variant = dict.get(key, fallback)
	return float(value) if (value is float or value is int) else fallback


func _ready() -> void:
	# Audio es ALWAYS; el meter no: la pausa congela la presión (spec V.13).
	process_mode = Node.PROCESS_MODE_PAUSABLE
	get_tree().node_added.connect(_on_node_added)
	_scan(get_tree().root)
	Events.board_reset.connect(_on_board_reset)
	Events.mines_placed.connect(_on_mines_placed)
	Events.tile_probed.connect(_on_tile_probed)
	Events.tile_opened.connect(_on_tile_opened)
	Events.target_changed.connect(_on_target_changed)
	Events.mine_exploded.connect(_on_mine_exploded)
	Events.game_won.connect(_on_game_won)
	Events.look_view_changed.connect(_on_look_view_changed)


## Presión interpolada entre los dos últimos ticks: sin escalones de 10 Hz en los volúmenes.
func display_pressure() -> float:
	return lerpf(_prev_pressure, pressure, clampf(_tick_accum * _update_hz, 0.0, 1.0))


## Multiplicador del corte por la vista «Mirar» (1 normal, lowpass_mult del todo).
func lowpass_look_mult() -> float:
	return lerpf(1.0, _look_lowpass_mult, look_mix)


func is_bound() -> bool:
	return is_instance_valid(_board) and is_instance_valid(_mole)


# --- Enlace con Board y Mole --------------------------------------------------------

func _scan(node: Node) -> void:
	_on_node_added(node)
	for child: Node in node.get_children():
		_scan(child)


func _on_node_added(node: Node) -> void:
	if node is Board:
		_board = node as Board
		_view = null
	elif node is Mole:
		_mole = node as Mole


func _make_view() -> PressureCalc.View:
	var model: BoardModel = _board.model
	var view := PressureCalc.View.new()
	view.state_of = func(cell: Vector2i) -> int:
		match model.get_state(cell):
			BoardModel.CellState.OPEN:
				return PressureCalc.OPEN
			BoardModel.CellState.FLAGGED:
				return PressureCalc.FLAGGED
		return PressureCalc.COVERED
	view.number_of = func(cell: Vector2i) -> int:
		# Solo se publica el número de una losa abierta: es lo que el jugador ve.
		return model.get_number(cell) if model.get_state(cell) == BoardModel.CellState.OPEN else 0
	view.neighbors_of = func(cell: Vector2i) -> Array[Vector2i]:
		return model.get_neighbors(cell)
	for row: int in model.height:
		for col: int in model.width:
			view.all_cells.append(Vector2i(col, row))
	view.mine_count = model.mine_count
	return view


# --- Ciclo ------------------------------------------------------------------------

func _process(delta: float) -> void:
	if not enabled or _frozen:
		return
	if GameState.phase == GameState.Phase.PLAYING:
		_idle_s += delta
	_tick_accum += delta
	var tick: float = 1.0 / _update_hz
	while _tick_accum >= tick:
		_tick_accum -= tick
		_step(tick)


func _step(dt: float) -> void:
	_prev_pressure = pressure
	var goal: float = _goal()
	goal *= lerpf(1.0, _look_target_scale, look_mix)
	var release: float = _win_release_s if _won else _release_s
	var max_fall: float = 0.0 if (_won and _win_ignore_max_fall) else _max_fall
	pressure = PressureCalc.smooth(pressure, goal, dt, _attack_s, release, _max_rise, max_fall)


func _goal() -> float:
	match GameState.phase:
		GameState.Phase.READY:
			return _ready_target
		GameState.Phase.PLAYING:
			return PressureCalc.target(_inputs(), _weights, _floor_factor) if is_bound() else 0.0
	return 0.0


func _inputs() -> Dictionary:
	if _view == null:
		_view = _make_view()
	var model: BoardModel = _board.model
	var risk: float = 0.0
	if _has_target and model.is_in_bounds(_target_cell):
		risk = PressureCalc.risk_norm(PressureCalc.risk_for_cell(_view, _target_cell), _risk_ref_p)
	var here_n: int = 0
	var here: Vector2i = _board.geometry.world_to_cell(_mole.global_position)
	if model.is_in_bounds(here) and model.get_state(here) == BoardModel.CellState.OPEN:
		here_n = model.get_number(here)
	return {
		"risk": risk,
		"number_here": PressureCalc.number_here(here_n, _number_cap),
		"hesitate": PressureCalc.hesitate(_idle_s, _hesitate_full_s),
		"progress": PressureCalc.progress(model.get_open_safe_count(), model.get_safe_cell_count(), _progress_exponent),
		"streak": PressureCalc.streak(_streak, _streak_cap),
	}


# --- Eventos ----------------------------------------------------------------------

func _on_board_reset() -> void:
	pressure = 0.0
	_prev_pressure = 0.0
	_tick_accum = 0.0
	_idle_s = 0.0
	_streak = 0
	_pending_probe = BoardModel.NO_CELL
	_has_target = false
	_target_cell = BoardModel.NO_CELL
	_frozen = false
	_won = false
	StudioTween.kill(_look_tween)
	look_mix = 0.0


func _on_mines_placed(_first_cell: Vector2i) -> void:
	_idle_s = 0.0
	_streak = 0


func _on_tile_probed(cell: Vector2i) -> void:
	_idle_s = 0.0
	_pending_probe = cell


## La racha se decide en el primer tile_opened de la losa sondeada: n ≥ 1 suma; 0 (cascada) ni suma ni corta.
func _on_tile_opened(cell: Vector2i, number: int) -> void:
	if cell != _pending_probe:
		return
	_pending_probe = BoardModel.NO_CELL
	if number >= 1:
		_streak += 1


func _on_target_changed(cell: Vector2i, has_target: bool) -> void:
	_target_cell = cell
	_has_target = has_target


func _on_mine_exploded(_cell: Vector2i) -> void:
	_frozen = true
	_prev_pressure = pressure
	_pending_probe = BoardModel.NO_CELL


func _on_game_won(_time_s: float) -> void:
	_won = true


func _on_look_view_changed(active: bool) -> void:
	StudioTween.kill(_look_tween)
	_look_tween = create_tween()
	_look_tween.tween_property(self, "look_mix", 1.0 if active else 0.0, _look_transition_s)
