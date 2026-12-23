extends Node3D
## Contenido de las 5 pantallas CRT de la pared norte (narrativa §4.3, guía v2.1 §B7, L3).
## Look-dev T-037.11 (Ximena): cada pantalla es un SubViewport de 320 × 240 con textos de ui_text.json
## (claves crt_*) que se pinta con el shader dy_crt. Estado fijo «ronda en curso»: el cambio de estado
## (duda, victoria, derrota) lo conecta T-037.13 a Events (spec V.12, board.json > house).
## Solo visual: escucha Events y no modifica el estado del juego ni emite nada.
## T-049i (plan §3): ticker al azar sin repetir, rótulos crt_cam_* y parpadeo crt_fail_* en M2, tarjetas
## T4 (M1) y T5 (M5), y API para el cine: show_card, show_ledger, set_power, show_text_only, restore.
## Pantallas por id: M1 cuotas, M2 vigilancia, M3 libro, M4 nieve, M5 avisos.

const CRT_SHADER: Shader = preload("res://shaders/fx/dy_crt.gdshader")
const VP_SIZE := Vector2i(320, 240)

## Texto suelto de una pantalla (plano 11, M5): tamaño de partida, mínimo y margen por lado (fracción).
@export var text_only_font_size: int = 29  # ~15 % menos que el 34 original (T-049r).
@export var text_only_min_font_size: int = 16
@export_range(0.0, 0.3) var text_only_margin: float = 0.1
const FONTS: Array[String] = ["Consolas", "DejaVu Sans Mono", "Courier New", "monospace"]
## Fósforo P1 (verde) y P4 frío (blanco azulado), como los placeholders verde/azul.
const PHOSPHOR_GREEN := Color(0.49, 1.0, 0.75)
const PHOSPHOR_COLD := Color(0.72, 0.86, 1.0)
const REC_RED := Color(1.0, 0.18, 0.12)

## Qué pantalla hace qué (nodo hijo → monitor de narrativa §4.3).
@export var odds_screen: NodePath = ^"PLACEHOLDER_Crt1/Screen"     # M1 cuotas (centro, la que más se lee)
@export var cam_screen: NodePath = ^"PLACEHOLDER_Crt3/Screen"      # M2 vigilancia
@export var ledger_screen: NodePath = ^"PLACEHOLDER_Crt0/Screen"   # M3 libro
@export var snow_screen: NodePath = ^"PLACEHOLDER_Crt4/Screen"     # M4 nieve
@export var ticker_screen: NodePath = ^"PLACEHOLDER_Crt2/Screen"   # M5 avisos

var _text: UiText
var _font: SystemFont
var _timecode: Label
var _no_signal: Label
var _ticker: Label
var _ticker_keys: Array[String] = []
var _ticker_last: int = -1
var _ticker_override: String = ""
var _rng := RandomNumberGenerator.new()
var _odds_box: VBoxContainer
var _t: float = 0.0
const LEDGER_WIN_INTEREST_AT_S: float = 1.4
var _ledger_win_left: float = -1.0  # T-384: <0 = sin corte pendiente.
var _ledger_win_line: String = ""
var _ledger_win_debt: int = 0
## Spec V.12 (board.json > house). Cuota de M1: SALE a:b. Cada duda sube b hasta odds_max_b.
var _odds_a: int = 1
var _odds_b: int = 4
var _odds_start_b: int = 4
var _odds_step: int = 1
var _odds_max_b: int = 9
var _hesitate_s: float = 8.0
## T-037.15 (A3): deuda del libro (M3) y pago de la victoria (M1), de board.json > house (claves opcionales, L-082).
@export var debt_start_default: int = 3112
@export var payout_win_default: int = 40
var _debt_start: int = 3112
var _payout_win: int = 40
var _idle_s: float = 0.0
var _hesitate_flash_s: float = 0.0
var _state: String = "round"

## T-049i: parpadeo de fallo de M2 (crt_fail_*). Segundos entre fallos y duración, al azar en el rango.
@export var cam_fail_every_min_s: float = 25.0
@export var cam_fail_every_max_s: float = 60.0
@export var cam_fail_min_s: float = 0.6
@export var cam_fail_max_s: float = 1.2
@export var cam_snow: float = 0.12
@export var cam_fail_snow: float = 0.8
## T-049i: tarjetas en CRT (T4/T5). Cadencia de la 2.ª línea a máquina y tamaños en el SubViewport.
@export var card_type_ms: float = 30.0
@export var card_title_size: int = 50
@export var card_line_size: int = 30
@export var card_snow: float = 0.9

const SCREEN_IDS: Array[StringName] = [&"M1", &"M2", &"M3", &"M4", &"M5"]
## id → {"vp": SubViewport, "mat": ShaderMaterial, "energy": float}
var _screens: Dictionary = {}
var _overlays: Dictionary = {}       # id → ColorRect (capa de tarjeta / texto fijo)
var _cards: Dictionary = {}          # id → {"left": float, "full": String, "label": Label, "typed": float, "snow_frames": int}
var _ledger_box: VBoxContainer
var _cam_grid: Control
var _cam_label: Label
var _cam_fail_label: Label
var _cam_keys: Array[String] = []
var _cam_last: int = -1
var _fail_keys: Array[String] = []
var _fail_last: int = -1
var _fail_in_s: float = 30.0
var _fail_left_s: float = 0.0
var _sub_keys: Array[String] = []
var _sub_bag: Array[int] = []
var _flag_card_shown: bool = false
var _chapter_offset: int = 2


func _ready() -> void:
	_text = UiText.load_from_file()
	_font = SystemFont.new()
	_font.font_names = PackedStringArray(FONTS)
	_rng.randomize()
	if _text != null:
		_ticker_keys = _text.get_variant_keys("crt_ticker_")
		_cam_keys = _text.get_variant_keys("crt_cam_")
		_fail_keys = _text.get_variant_keys("crt_fail_")
		_sub_keys = _text.get_variant_keys("round_title_sub_")
	_fail_in_s = _rng.randf_range(cam_fail_every_min_s, cam_fail_every_max_s)
	_read_house()
	_build_odds()
	_build_cam()
	_build_ledger()
	_build_snow()
	_build_ticker()
	Events.board_reset.connect(_on_board_reset)
	Events.timer_started.connect(_reset_idle)
	Events.probe_started.connect(_on_probe)
	Events.game_won.connect(_on_won)
	Events.game_lost.connect(_on_lost)
	Events.round_card_requested.connect(_on_round_card_requested)
	Events.flag_placed.connect(_on_flag_placed)


func _read_house() -> void:
	_debt_start = debt_start_default
	_payout_win = payout_win_default
	var cfg: GameConfig = GameState.config
	if cfg == null:
		return
	var o: Variant = cfg.get_section("house").get("odds_start", [1, 4])
	if o is Array and o.size() >= 2:
		_odds_a = int(o[0])
		_odds_start_b = int(o[1])
	_odds_b = _odds_start_b
	_odds_step = cfg.get_int("house", "odds_step_on_hesitate", _odds_step)
	_odds_max_b = cfg.get_int("house", "odds_max_b", _odds_max_b)  # T-037.15 fase 2 (A2).
	_hesitate_s = cfg.get_float("house", "odds_hesitate_s", _hesitate_s)
	var house: Dictionary = cfg.get_section("house")
	_debt_start = int(house.get("debt_start", debt_start_default))
	_payout_win = int(house.get("payout_win", payout_win_default))
	_chapter_offset = int(house.get("chapter_number_offset", _chapter_offset))


func _on_board_reset() -> void:
	_odds_b = _odds_start_b
	_idle_s = 0.0
	restore()
	show_state("round")


func _reset_idle(_cell: Vector2i = Vector2i.ZERO) -> void:
	_idle_s = 0.0


func _on_probe(_cell: Vector2i) -> void:
	_idle_s = 0.0
	if _state == "hesitate":
		show_state("round")


func _on_won(_time_s: float) -> void:
	show_state("win")
	_set_ticker_override(_tx("crt_win_ticker", "SALE"))


func _on_lost(_cell: Vector2i) -> void:
	show_state("loss")
	_set_ticker_override(_tx("crt_loss_ticker", "NO SALE"))


func _set_ticker_override(line: String) -> void:
	_ticker_override = line
	if _ticker != null:
		_next_ticker()


func _process(delta: float) -> void:
	_t += delta
	# V.12: sin sondear _hesitate_s en PLAYING, la cuota da un paso hacia NO SALE y el contador se reinicia.
	if GameState.phase == GameState.Phase.PLAYING and not GameState.is_paused:
		_idle_s += delta
		if _idle_s >= _hesitate_s:
			_idle_s = 0.0
			_odds_b = mini(_odds_b + _odds_step, _odds_max_b)
			_hesitate_flash_s = 2.0
			Events.hesitated.emit()
			show_state("hesitate")
		elif _hesitate_flash_s > 0.0:
			_hesitate_flash_s -= delta
			if _hesitate_flash_s <= 0.0 and _state == "hesitate":
				show_state("round")
	if _timecode != null:
		var s: int = int(_t)
		_timecode.text = "%02d:%02d:%02d:%02d" % [s / 3600, (s / 60) % 60, s % 60, int(fmod(_t, 1.0) * 25.0)]
	if _no_signal != null:
		_no_signal.visible = fmod(_t, 3.2) < 1.1
	if _ticker != null:
		_ticker.position.x -= delta * 70.0
		if _ticker.position.x < -_ticker.size.x:
			_next_ticker()
	_update_cam_fail(delta)
	_update_cards(delta)
	_update_t5(delta)
	if _ledger_win_left >= 0.0:
		_ledger_win_left -= delta
		if _ledger_win_left < 0.0:
			_fill_ledger(_ledger_win_line, _ledger_win_debt, "")


## Gancho para ingeniería: «round», «hesitate», «win», «loss». Hoy solo «round» tiene contenido propio.
func show_state(state: String) -> void:
	if _odds_box == null:
		return
	_state = state
	for c in _odds_box.get_children():
		c.queue_free()
	match state:
		"win":
			_add_label(_odds_box, _tx("crt_win_big", "SALE"), 64)
			_add_label(_odds_box, _tx("crt_pay", "PAGA {n} FICHAS", {"n": _payout_win}), 26)
		"loss":
			_add_label(_odds_box, _tx("crt_loss_big", "NO SALE"), 56)
			_add_label(_odds_box, _tx("crt_new_odds", "CUOTAS NUEVAS"), 26)
		"hesitate":
			_add_label(_odds_box, _tx("crt_hesitate", "EL BICHO DUDA"), 30)
			_add_label(_odds_box, _tx("crt_odds_drop", "LA CUOTA BAJA"), 26)
		_:
			_add_label(_odds_box, _tx("crt_odds_title", "¿SALE?"), 46)
			_add_label(_odds_box, _tx("crt_odds_out", "SALE  {a} A {b}", {"a": _odds_a, "b": _odds_b}), 28)
			_add_label(_odds_box, _tx("crt_odds_stays", "NO SALE  {a} A {b}", {"a": 3, "b": 1}), 28)


# --- Construcción -------------------------------------------------------------------------

func _tx(key: String, fallback: String, params: Dictionary = {}) -> String:
	if _text != null and _text.has_key(key):
		return _text.get_text(key, params)
	return fallback.format(params)


func _make_viewport(screen_path: NodePath, phosphor: Color, seed_v: float, extra: Dictionary = {}) -> SubViewport:
	var screen := get_node_or_null(screen_path) as MeshInstance3D
	if screen == null:
		push_warning("CrtScreens: no está la pantalla %s" % screen_path)
		return null
	var vp := SubViewport.new()
	vp.size = VP_SIZE
	vp.disable_3d = true
	vp.transparent_bg = false
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	vp.name = "Content_" + str(screen.get_parent().name)
	add_child(vp)
	var bg := ColorRect.new()
	bg.color = Color.BLACK
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	vp.add_child(bg)
	var mat := ShaderMaterial.new()
	mat.shader = CRT_SHADER
	mat.set_shader_parameter("content", vp.get_texture())
	mat.set_shader_parameter("phosphor", phosphor)
	mat.set_shader_parameter("seed", seed_v)
	for k in extra:
		mat.set_shader_parameter(k, extra[k])
	screen.material_override = mat
	var id: StringName = _screen_id(screen_path)
	if id != &"":
		_screens[id] = {"vp": vp, "mat": mat, "energy": float(extra.get("energy", 1.0)), "snow": float(extra.get("snow", 0.0))}
	return vp


func _screen_id(screen_path: NodePath) -> StringName:
	var paths: Array[NodePath] = [odds_screen, cam_screen, ledger_screen, snow_screen, ticker_screen]
	var i: int = paths.find(screen_path)
	return SCREEN_IDS[i] if i >= 0 else &""


func _add_label(parent: Node, text: String, size: int, color: Color = Color.WHITE) -> Label:
	var l := Label.new()
	l.text = text
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.add_theme_font_override("font", _font)
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	parent.add_child(l)
	return l


func _centered_box(vp: SubViewport) -> VBoxContainer:
	var box := VBoxContainer.new()
	box.set_anchors_preset(Control.PRESET_FULL_RECT)
	box.alignment = BoxContainer.ALIGNMENT_CENTER
	box.add_theme_constant_override("separation", 6)
	vp.add_child(box)
	return box


func _build_odds() -> void:
	var vp := _make_viewport(odds_screen, PHOSPHOR_GREEN, 3.0, {"energy": 1.6})
	if vp == null:
		return
	_odds_box = _centered_box(vp)
	show_state("round")


func _build_cam() -> void:
	var vp := _make_viewport(cam_screen, PHOSPHOR_COLD, 17.0, {"snow": cam_snow, "energy": 1.2})
	if vp == null:
		return
	# Plano cenital del tablero (10 × 10) como rejilla apagada: no hay segunda cámara (coste cero).
	var grid := Control.new()
	grid.set_anchors_preset(Control.PRESET_FULL_RECT)
	grid.draw.connect(func() -> void:
		var o := Vector2(90, 40)
		var cell := 15.0
		for i in 11:
			grid.draw_line(o + Vector2(i * cell, 0), o + Vector2(i * cell, 10 * cell), Color(1, 1, 1, 0.22), 1.0)
			grid.draw_line(o + Vector2(0, i * cell), o + Vector2(10 * cell, i * cell), Color(1, 1, 1, 0.22), 1.0)
		grid.draw_rect(Rect2(o + Vector2(4, 9) * cell, Vector2(cell, cell)), Color(1, 1, 1, 0.55)))
	vp.add_child(grid)
	_cam_grid = grid
	# T-049i: arranca en CAM 2 (sótano); rota a otra crt_cam_* tras cada fallo.
	var start_key: String = "crt_cam_2" if _cam_keys.has("crt_cam_2") else "crt_cam"
	_cam_last = _cam_keys.find(start_key)
	_cam_label = _add_label(vp, "● " + _tx(start_key, "CAM 2 · REC"), 20, REC_RED)
	_cam_label.position = Vector2(10, 8)
	_timecode = _add_label(vp, "00:00:00:00", 20)
	_timecode.position = Vector2(150, 205)
	_cam_fail_label = _add_label(vp, "", 26)
	_cam_fail_label.set_anchors_preset(Control.PRESET_FULL_RECT)
	_cam_fail_label.visible = false


func _build_ledger() -> void:
	var vp := _make_viewport(ledger_screen, PHOSPHOR_COLD, 41.0, {"energy": 1.3})
	if vp == null:
		return
	_ledger_box = _centered_box(vp)
	_fill_ledger(_tx("crt_debt_lot", "LOTE 0417"), _debt_start, "· · ·")


func _fill_ledger(top: String, debt: int, bottom: String) -> void:
	_ledger_win_left = -1.0  # T-384: cualquier relleno nuevo cancela el corte pendiente.
	if _ledger_box == null:
		return
	for c in _ledger_box.get_children():
		c.queue_free()
	_add_label(_ledger_box, top, 34 if top.length() <= 12 else 22)
	_add_label(_ledger_box, _tx("crt_debt", "DEBE {n}", {"n": format_thousands(debt)}), 40)
	if not bottom.is_empty():
		_add_label(_ledger_box, bottom, 20)


func _build_snow() -> void:
	var vp := _make_viewport(snow_screen, PHOSPHOR_GREEN, 63.0, {"snow": 0.85, "flicker": 0.15, "energy": 1.1})
	if vp == null:
		return
	var box := _centered_box(vp)
	_no_signal = _add_label(box, _tx("crt_no_signal", "SIN SEÑAL"), 38)


func _build_ticker() -> void:
	var vp := _make_viewport(ticker_screen, PHOSPHOR_GREEN, 88.0, {"energy": 1.4})
	if vp == null:
		return
	_ticker = _add_label(vp, "", 40)
	_ticker.position.y = 96
	_next_ticker()


func _next_ticker() -> void:
	var line := "LA CASA NO FÍA"
	if not _ticker_override.is_empty():
		line = _ticker_override
	elif not _ticker_keys.is_empty():
		# T-049i §3.2: al azar sin repetir el anterior.
		_ticker_last = UiText.pick_variant(_ticker_keys.size(), _ticker_last, _rng)
		line = _tx(_ticker_keys[_ticker_last], line)
	_ticker.text = line
	_ticker.reset_size()
	_ticker.position.x = float(VP_SIZE.x)


# --- T-049i: API para cine y tarjetas (plan §3.4) ---------------------------------------

## Tarjeta en una pantalla: un fotograma de nieve, título de golpe y 2.ª línea a máquina. Tapa el
## contenido de la pantalla dur_s segundos y lo deja como estaba al acabar (no toca _state).
func show_card(screen: StringName, line1: String, line2: String, dur_s: float) -> void:
	var overlay: ColorRect = _overlay(screen)
	if overlay == null:
		return
	var box := _clear_overlay(overlay)
	# T-049y-z: en la M5 (320 px) «LA PRIMERA BALIZA» salía cortada. Cada línea se encoge hasta caber
	# con text_only_margin por lado (la 2.ª se mide entera aunque se teclee a máquina) y, si ni al
	# mínimo cabe, parte por palabras.
	var avail: float = VP_SIZE.x * (1.0 - 2.0 * text_only_margin)
	var title_font: Font = CardFonts.crt_title()
	var line_font: Font = CardFonts.crt()
	var title_size: int = fit_font_size(title_font, line1, card_title_size, text_only_min_font_size, avail)
	var title := _add_label(box, line1, title_size)
	title.add_theme_font_override("font", title_font)
	_wrap_if_needed(title, title_font, line1, title_size, avail)
	var line_size: int = fit_font_size(line_font, line2, card_line_size, text_only_min_font_size, avail)
	var line := _add_label(box, "", line_size)
	line.add_theme_font_override("font", line_font)
	_wrap_if_needed(line, line_font, line2, line_size, avail)
	_cards[screen] = {"left": dur_s, "full": line2, "label": line, "typed": 0.0, "snow_frames": 1}
	_set_snow(screen, card_snow)
	overlay.visible = true


## M3 (plano 3 y victoria): una línea encima de DEBE {debt} y otra opcional debajo. La deuda la calcula
## quien llama (ledger_debt).
func show_ledger(debt: int, line: String, bottom: String = "") -> void:
	_fill_ledger(line, debt, bottom)


## T-049y: nombres de estado de cine_shots.json («crt»: {pantalla: estado}) → los de esta clase.
## M1 usa show_state («loss»/«win»); M3 el libro (ledger_*). «text_only» lo pinta CineDirector.
const CINE_STATES: Dictionary = {
	"loss_big": "loss",
	"win_big": "win",
	"ledger_loss": "ledger_loss",
	"ledger_win": "ledger_win",
}


## Deuda del libro tras el final (board.json > house; la deuda nunca baja).
## ledger_loss: debt_start + reload_fee_loss (3.172). ledger_win: debt_start + interest_win - payout_win (3.124).
static func ledger_debt(state: String, house: Dictionary) -> int:
	var debt: int = int(house.get("debt_start", 0))
	match state:
		"ledger_loss":
			return debt + int(house.get("reload_fee_loss", 0))
		"ledger_win":
			return debt + int(house.get("interest_win", 0)) - int(house.get("payout_win", 0))
	return debt


## T-384: deuda del primer golpe de ledger_win, con el pago ya apuntado y sin intereses (3.112 - 40 = 3.072).
static func ledger_win_paid_debt(house: Dictionary) -> int:
	return int(house.get("debt_start", 0)) - int(house.get("payout_win", 0))


## Aplica un estado de cine a una pantalla. Devuelve false si el nombre no es de CINE_STATES.
func show_cine_state(screen: StringName, cine_state: String) -> bool:
	var own: String = String(CINE_STATES.get(cine_state, ""))
	if own.is_empty():
		return false
	var house: Dictionary = GameState.config.get_section("house") if GameState.config != null else {}
	match own:
		"loss", "win":
			show_state(own)
		"ledger_loss":
			var fee: int = int(house.get("reload_fee_loss", 0))
			show_ledger(ledger_debt(own, house), _tx("crt_debt_charge", "REPOSICIÓN DE CARGA +{n}", {"n": fee}))
		"ledger_win":
			# T-384 (D-054a): dos golpes. Primero PAGA +40 / DEBE 3.072; a ledger_win_interest_at_s corte seco a
			# INTERESES +52 / DEBE 3.124. Sin Timer: _process descuenta _ledger_win_left y cualquier otro
			# _fill_ledger (restore, otro estado, R) lo cancela, así que la reentrada no deja nada vivo.
			var pay_n: int = int(house.get("payout_win", _payout_win))
			var interest: int = int(house.get("interest_win", 0))
			show_ledger(ledger_win_paid_debt(house), _tx("crt_debt_pay", "PAGA +{n}", {"n": pay_n}))
			_ledger_win_left = float(house.get("ledger_win_interest_at_s", LEDGER_WIN_INTEREST_AT_S))
			_ledger_win_line = _tx("crt_debt_interest", "INTERESES +{m}", {"m": interest, "n": interest})
			_ledger_win_debt = ledger_debt(own, house)
	return true


## Enciende solo las pantallas de la máscara (energy 0 en las demás). restore() las vuelve a su valor.
func set_power(mask: Array[StringName]) -> void:
	for id: StringName in _screens:
		var info: Dictionary = _screens[id]
		(info["mat"] as ShaderMaterial).set_shader_parameter("energy", info["energy"] if mask.has(id) else 0.0)


## Texto fijo, sin scroll ni temporizador, hasta restore() (plano 11: M5 «APUESTAS ABIERTAS»).
func show_text_only(screen: StringName, text: String) -> void:
	var overlay: ColorRect = _overlay(screen)
	if overlay == null:
		return
	var box := _clear_overlay(overlay)
	# T-049r (Carla): «APUESTAS ABIERTAS» se salía del panel. Una línea, encogida hasta caber con
	# text_only_margin por lado; si ni al mínimo cabe, parte por palabras.
	var avail: float = VP_SIZE.x * (1.0 - 2.0 * text_only_margin)
	var size: int = fit_font_size(_font, text, text_only_font_size, text_only_min_font_size, avail)
	var l := _add_label(box, text, size)
	_wrap_if_needed(l, _font, text, size, avail)
	_cards.erase(screen)
	overlay.visible = true


## Mayor tamaño entre min_size y start_size con el que text cabe en una línea de avail px.
static func fit_font_size(font: Font, text: String, start_size: int, min_size: int, avail: float) -> int:
	var size: int = start_size
	if font == null:
		return size
	while size > min_size and font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x > avail:
		size -= 1
	return size


## Fija el ancho de la etiqueta y, si el texto no cabe ni al tamaño ya puesto, parte por palabras.
func _wrap_if_needed(l: Label, font: Font, text: String, size: int, avail: float) -> void:
	l.custom_minimum_size.x = avail
	if font != null and font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x > avail:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART


## Todo a su estado normal: energía, tarjetas y textos fijos fuera, libro y ticker de serie.
func restore() -> void:
	_end_t5_insert()
	for id: StringName in _screens:
		var info: Dictionary = _screens[id]
		(info["mat"] as ShaderMaterial).set_shader_parameter("energy", info["energy"])
		_set_snow(id, info["snow"])
	for id: StringName in _overlays:
		(_overlays[id] as ColorRect).visible = false
	_cards.clear()
	_end_cam_fail()
	_fill_ledger(_tx("crt_debt_lot", "LOTE 0417"), _debt_start, "· · ·")
	if not _ticker_override.is_empty():
		_ticker_override = ""
		if _ticker != null:
			_next_ticker()


## T4: cada ronda que no es la primera, en M1.
func _on_round_card_requested(round_index: int) -> void:
	if not _round_title_enabled():
		return
	var sub: String = ""
	if not _sub_keys.is_empty():
		sub = _tx(_sub_keys[next_from_bag(_sub_bag, _sub_keys.size(), _rng)], "")
	show_card(&"M1", _chapter_text(round_index), sub, _round_title_s())


## T5: la primera baliza puesta a mano de la sesión, en M5.
func _on_flag_placed(_cell: Vector2i, auto: bool) -> void:
	if auto or _flag_card_shown or not _round_title_enabled():
		return
	_flag_card_shown = true
	show_card(&"M5", _chapter_text(GameState.round_index), _tx("round_title_sub_flag", "LA PRIMERA BALIZA"), _round_title_s())
	_start_t5_insert()


# --- T-049y: inserto cenital de T5 dentro de la M5 (cine_shots.json > t5_insert, T-049x) -------------

## Marcador del cenital (cine_stage.tscn, lo coloca Ximena). Sin él, T5 se queda como estaba.
@export var t5_marker_name: String = "T5_TopDown"
var _t5_cam: Camera3D
var _t5_left: float = 0.0
var _t5_hidden: Array[CanvasItem] = []


## Solo si la M5 es dinámica (SubViewport propio), el bloque está activo, hay marcador y la ronda sigue
## (nunca en derrota ni victoria). No bloquea la entrada: solo pinta en la pantalla.
static func t5_insert_allowed(insert: Dictionary, m5_dynamic: bool, has_marker: bool, round_over: bool) -> bool:
	if insert.is_empty() or not m5_dynamic or not has_marker or round_over:
		return false
	return bool(insert.get("enabled_if_crt_dynamic", false)) and float(insert.get("dur_s", 0.0)) > 0.0


func _start_t5_insert() -> void:
	var timeline: CineTimeline = CineTimeline.load_from_file()
	var insert: Dictionary = timeline.t5_insert if timeline != null else {}
	var scene: Node = get_tree().current_scene
	var marker: Node3D = scene.find_child(String(insert.get("camera", t5_marker_name)), true, false) as Node3D if scene != null else null
	if not t5_insert_allowed(insert, _screens.has(&"M5"), marker != null, GameState.is_round_over()):
		return
	var vp: SubViewport = _screens[&"M5"]["vp"]
	vp.disable_3d = false
	if _t5_cam == null:
		_t5_cam = Camera3D.new()
		_t5_cam.name = "T5Camera"
		vp.add_child(_t5_cam)
	_t5_cam.global_transform = marker.global_transform
	_t5_cam.fov = float(insert.get("fov", _t5_cam.fov))
	_t5_cam.current = true
	# El cenital se ve a través del estarcido: fondo, ticker y negro de la tarjeta fuera mientras dura.
	_t5_hidden.clear()
	for c: Node in vp.get_children():
		if c is CanvasItem and c != _overlays.get(&"M5") and (c as CanvasItem).visible:
			(c as CanvasItem).visible = false
			_t5_hidden.append(c)
	(_overlays[&"M5"] as ColorRect).color = Color(0.0, 0.0, 0.0, 0.0)
	_t5_left = float(insert.get("dur_s", 1.2))


func _update_t5(delta: float) -> void:
	if _t5_left <= 0.0:
		return
	_t5_left -= delta
	if _t5_left <= 0.0 or GameState.is_round_over():
		_end_t5_insert()


func _end_t5_insert() -> void:
	_t5_left = 0.0
	if _screens.has(&"M5"):
		(_screens[&"M5"]["vp"] as SubViewport).disable_3d = true
	if _t5_cam != null:
		_t5_cam.current = false
	for c in _t5_hidden:
		if is_instance_valid(c):
			c.visible = true
	_t5_hidden.clear()
	if _overlays.has(&"M5"):
		(_overlays[&"M5"] as ColorRect).color = Color.BLACK


func _chapter_text(round_index: int) -> String:
	return _tx("round_title_chapter", "CAPÍTULO {n}", {"n": round_index + _chapter_offset})


func _round_title_enabled() -> bool:
	return GameState.config == null or bool(GameState.config.get_section("round_title").get("enabled", true))


func _round_title_s() -> float:
	if GameState.config == null:
		return 1.2
	return float(GameState.config.get_section("round_title").get("show_s", 1.2))


## Bolsa barajada: devuelve índices en [0, count) sin repetir hasta agotarla (narrativa §5).
static func next_from_bag(bag: Array[int], count: int, rng: RandomNumberGenerator) -> int:
	return ShuffleBag.next_from(bag, count, rng)  # T-049i.5: extraída a studio_lib (ShuffleBag).


func _overlay(screen: StringName) -> ColorRect:
	if _overlays.has(screen):
		return _overlays[screen]
	if not _screens.has(screen):
		return null
	var vp: SubViewport = _screens[screen]["vp"]
	var o := ColorRect.new()
	o.color = Color.BLACK
	o.set_anchors_preset(Control.PRESET_FULL_RECT)
	o.visible = false
	vp.add_child(o)
	_overlays[screen] = o
	return o


func _clear_overlay(overlay: ColorRect) -> VBoxContainer:
	for c in overlay.get_children():
		overlay.remove_child(c)
		c.queue_free()
	var box := VBoxContainer.new()
	box.set_anchors_preset(Control.PRESET_FULL_RECT)
	box.alignment = BoxContainer.ALIGNMENT_CENTER
	box.add_theme_constant_override("separation", 4)
	overlay.add_child(box)
	return box


func _set_snow(screen: StringName, value: float) -> void:
	if _screens.has(screen):
		(_screens[screen]["mat"] as ShaderMaterial).set_shader_parameter("snow", value)


func _update_cards(delta: float) -> void:
	for id: StringName in _cards.keys():
		var c: Dictionary = _cards[id]
		if int(c["snow_frames"]) > 0:
			c["snow_frames"] = int(c["snow_frames"]) - 1
			if int(c["snow_frames"]) == 0:
				_set_snow(id, _screens[id]["snow"])
		c["typed"] = float(c["typed"]) + delta
		var full: String = c["full"]
		var n: int = mini(full.length(), int(float(c["typed"]) * 1000.0 / maxf(card_type_ms, 1.0)))
		(c["label"] as Label).text = full.substr(0, n)
		c["left"] = float(c["left"]) - delta
		if float(c["left"]) <= 0.0:
			_cards.erase(id)
			(_overlays[id] as ColorRect).visible = false
			_set_snow(id, _screens[id]["snow"])


## M2: cada 25–60 s la señal se pierde 0,6–1,2 s (crt_fail_*); al volver, otra cámara (crt_cam_*).
func _update_cam_fail(delta: float) -> void:
	if _cam_label == null:
		return
	if _fail_left_s > 0.0:
		_fail_left_s -= delta
		if _fail_left_s <= 0.0:
			_end_cam_fail()
			_rotate_cam_label()
		return
	if GameState.is_round_over() or GameState.is_cine:
		return
	_fail_in_s -= delta
	if _fail_in_s <= 0.0:
		_start_cam_fail()


func _start_cam_fail() -> void:
	_fail_left_s = _rng.randf_range(cam_fail_min_s, cam_fail_max_s)
	var text := "SEÑAL PERDIDA"
	if not _fail_keys.is_empty():
		_fail_last = UiText.pick_variant(_fail_keys.size(), _fail_last, _rng)
		text = _tx(_fail_keys[_fail_last], text)
	_cam_fail_label.text = text
	_cam_fail_label.visible = true
	_cam_grid.visible = false
	_timecode.visible = false
	_cam_label.visible = false
	_set_snow(&"M2", cam_fail_snow)


func _end_cam_fail() -> void:
	_fail_left_s = 0.0
	_fail_in_s = _rng.randf_range(cam_fail_every_min_s, cam_fail_every_max_s)
	if _cam_label == null:
		return
	_cam_fail_label.visible = false
	_cam_grid.visible = true
	_timecode.visible = true
	_cam_label.visible = true
	_set_snow(&"M2", cam_snow)


func _rotate_cam_label() -> void:
	if _cam_keys.is_empty():
		return
	_cam_last = UiText.pick_variant(_cam_keys.size(), _cam_last, _rng)
	_cam_label.text = "● " + _tx(_cam_keys[_cam_last], "CAM 2 · REC")


## Separador de miles con punto (3112 → «3.112»), como en el texto de narrativa §4.3.
static func format_thousands(value: int, separator: String = ".") -> String:
	var digits: String = str(absi(value))
	var out: String = ""
	while digits.length() > 3:
		out = separator + digits.substr(digits.length() - 3) + out
		digits = digits.substr(0, digits.length() - 3)
	return ("-" if value < 0 else "") + digits + out
