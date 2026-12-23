class_name Hud
extends CanvasLayer
## HUD y paneles (spec T-003 §11-§12): contador de minas, cronómetro (lee GameState.elapsed_s
## cada frame), pista de controles, anillo de «mantén R», paneles de victoria, derrota y pausa.
## Textos por clave desde ui_text.json (T-004). Solo escucha Events y lee GameState;
## nunca cambia el estado del juego. Emite Events.result_panel_shown.
## process_mode = ALWAYS (el panel de pausa se ve con el árbol pausado); sus tweens se crean con
## TWEEN_PAUSE_STOP para que la pausa los congele. Contrato en ARCHITECTURE.md §4.

## Solo para format_time sin config (tests). El tope de juego lo aplica GameState (T-014 F9).
const DEFAULT_TIMER_CAP_S: int = int(GameConfig.DEFAULT_TIMER_CAP_S)

## Escala de partida del rebote del contador (ajuste visual; la duración sale de board.json).
@export var counter_bump_scale: float = 1.25
## Guía v2.1 (HUD de vigilancia, T-037.9): opacidad del negro de los paneles.
@export var surveillance_panel_alpha: float = 0.55
## Distancia del «REC» de «Mirar» bajo el borde superior del cronómetro.
@export var rec_offset_y_px: float = 64.0
## Etiqueta de controles: tamaño de letra como fracción de la altura (26 px a 1080p).
@export var hint_font_ratio: float = 0.024
## Relleno de la etiqueta (px) y distancia al borde inferior.
@export var hint_padding_px: Vector2 = Vector2(28.0, 12.0)
@export var hint_bottom_px: float = 28.0
## Se oculta a estos segundos, con un fundido de hint_label_fade_s.
@export var hint_hide_after_s: float = 10.0
@export var hint_label_fade_s: float = 0.6

## Guía v2.1: tipografía de código de tiempo (monoespaciada del sistema hasta que arte entregue la suya).
const SURVEILLANCE_FONTS: Array[String] = ["Consolas", "DejaVu Sans Mono", "Courier New", "monospace"]
const SURVEILLANCE_TEXT := Color(0.91, 0.89, 0.85)
const REC_COLOR := Color(1.0, 0.23, 0.18)

## T-079b3: etiqueta CRT de controles (arte T-079b2).
const HINT_BG_PATH := "res://assets/ui/controls_label_bg.png"
const HINT_FONT_PATH := "res://assets/ui/fonts/vt323/VT323-Regular.ttf"
const HINT_SEPARATOR := "  ·  "
const HINT_COLOR := Color("#62C79B", 0.88)
const HINT_SLICE_PX: int = 12

var _text: UiText
var _chip_line: String = ""
var _rng := RandomNumberGenerator.new()
var _victory_keys: Array[String] = []
var _defeat_keys: Array[String] = []
var _last_victory: int = -1
var _last_defeat: int = -1
const CHIP_KEY: String = "chip_received_01"

var _shown_time_text: String = ""
var _counter_tween: Tween
var _hint_tween: Tween
var _panel_tween: Tween

# Tuning (board.json, se lee en _ready).
var _negative_sign: String = "−"
var _win_panel_delay_s: float = 0.8
var _loss_panel_delay_s: float = 1.0
var _loss_panel_fade_s: float = -1.0  # < 0: igual que _panel_fade_s
var _panel_fade_s: float = 0.2
## T-343: fundidos del negro de la derrota (orox.json > defeat_eyes); por defecto, cortes secos como antes.
var _blackout_fade := DefeatBlackoutFade.new()
var _reset_frame: int = -1  # frame de la última R: el negro que cae en ese frame no hace fundido
var _hint_fade_s: float = 0.3
var _counter_bump_s: float = 0.1

@onready var _root: Control = $Root
@onready var _margin: MarginContainer = %Margin
@onready var _mine_icon: TextureRect = %MineIcon
@onready var _mines_value: Label = %MinesValue
@onready var _clock_icon: TextureRect = %ClockIcon
@onready var _timer_value: Label = %TimerValue
@onready var _hint: Control = %Hint
@onready var _hint_row_1: Label = %HintRow1
@onready var _hint_row_2: Label = %HintRow2
@onready var _hold_ring: Control = %HoldRing
@onready var _hold_holder: Control = %HoldHolder
@onready var _hold_progress: TextureProgressBar = %HoldProgress
@onready var _hold_label: Label = %HoldLabel
@onready var _result_panel: Control = %ResultPanel
@onready var _victory_ribbon: Control = %VictoryRibbon
@onready var _defeat_ribbon: Control = %DefeatRibbon
@onready var _result_title: Label = %ResultTitle
@onready var _result_time: Label = %ResultTime
@onready var _result_restart: Label = %ResultRestart
@onready var _pause_panel: Control = %PausePanel
@onready var _pause_dim: ColorRect = %PauseDim
@onready var _pause_title: Label = %PauseTitle
@onready var _pause_resume: Label = %PauseResume
@onready var _pause_quit: Label = %PauseQuit

# T-037.9 (spec 2.0 V.5, V.6, V.8 y guía v2.1): piezas creadas por código.
var _blackout: ColorRect
var _defeat_flash: ColorRect
var _rec_box: Control
var _shake_label: Label
var _pulse_label: Label


func _ready() -> void:
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF  # tweens en _process (F6)
	_rng.randomize()
	_text =UiText.load_from_file(UiText.DEFAULT_PATH)
	if _text == null:
		push_error("Hud: no se pudo cargar ui_text.json; se usa un juego de textos vacío.")
		_text = UiText.new()
	_victory_keys = _text.get_variant_keys("victory_")
	_defeat_keys = _text.get_variant_keys("defeat_")
	var config: GameConfig = GameState.config
	_load_tuning(config)
	_apply_layout(config)
	_apply_static_texts(config)
	_ignore_mouse(_root)
	_connect_events()
	_build_v2_overlays()
	_apply_surveillance_style()
	_build_controls_label()
	_reset_view()


func _process(delta: float) -> void:
	_step_blackout(delta)
	var time_text: String = format_time(GameState.elapsed_s)
	if time_text != _shown_time_text:
		_shown_time_text = time_text
		_timer_value.text = time_text


## Formato del cronómetro (spec §11): 75 -> «01:15». Tope «99:59».
static func format_time(seconds: float, cap_s: int = DEFAULT_TIMER_CAP_S) -> String:
	var s: int = clampi(floori(seconds), 0, cap_s)
	@warning_ignore("integer_division")
	return "%02d:%02d" % [s / 60, s % 60]


## Formato del contador (spec §11): −2 -> «−2» con U+2212 (hud.negative_sign).
static func format_mines(value: int, negative_sign: String = "−") -> String:
	return ("%s%d" % [negative_sign, absi(value)]) if value < 0 else str(value)


# --- Montaje ------------------------------------------------------------------------

func _load_tuning(config: GameConfig) -> void:
	_win_panel_delay_s = config.get_float("timing", "win_panel_delay_s", _win_panel_delay_s)
	_loss_panel_delay_s = config.get_float("timing", "loss_panel_delay_s", _loss_panel_delay_s)
	# T-274 + T-383: con la derrota nueva (solo claves de tiempo con Tento), el mensaje entra en message_at_s (orox.json > defeat_eyes).
	var orox_defeat: Dictionary = OroxDefeatSequence.load_timing_config(GameState.orox_active)
	if not orox_defeat.is_empty():
		_loss_panel_delay_s = float(orox_defeat.get("message_at_s", _loss_panel_delay_s))
		_blackout_fade = DefeatBlackoutFade.from_config(orox_defeat)
		_loss_panel_fade_s = float(orox_defeat.get("message_fade_in_s", -1.0))
	_panel_fade_s = config.get_float("timing", "panel_fade_in_s", _panel_fade_s)
	_hint_fade_s = config.get_float("timing", "hint_fade_out_s", _hint_fade_s)
	_counter_bump_s = config.get_float("timing", "counter_bump_s", _counter_bump_s)
	# Signo «−» (U+2212) si la fuente lo tiene; si no, el de reserva (spec §11).
	_negative_sign = String(config.get_section("hud").get("negative_sign", "−"))
	var font: Font = _mines_value.get_theme_font(&"font")
	if font != null and not _negative_sign.is_empty() and not font.has_char(_negative_sign.unicode_at(0)):
		_negative_sign = String(config.get_section("hud").get("negative_sign_fallback", "-"))


## Márgenes, tamaños de fuente e iconos y posición del anillo, todo desde board.json → hud.
func _apply_layout(config: GameConfig) -> void:
	var margin: int = config.get_int("hud", "margin_px", 32)
	for side: String in ["left", "top", "right", "bottom"]:
		_margin.add_theme_constant_override("margin_" + side, margin)
	var icon_px: float = config.get_float("hud", "icon_size_px", 48.0)
	_mine_icon.custom_minimum_size = Vector2(icon_px, icon_px)
	_clock_icon.custom_minimum_size = Vector2(icon_px, icon_px)
	_set_font_size([_mines_value], config.get_int("hud", "counter_font_px", 48))
	_set_font_size([_timer_value], config.get_int("hud", "timer_font_px", 48))
	var hint_px: int = config.get_int("hud", "hint_font_px", 24)
	_set_font_size([_hint_row_1, _hint_row_2, _hold_label], hint_px)
	var title_px: int = config.get_int("hud", "panel_title_font_px", 64)
	_set_font_size([_result_title, _pause_title], title_px)
	var body_px: int = config.get_int("hud", "panel_body_font_px", 32)
	_set_font_size([_result_time, _result_restart, _pause_resume, _pause_quit], body_px)
	# La barra radial dibuja la textura a su tamaño real: se escala para que mida ring_px.
	var ring_px: float = config.get_float("hud", "hold_bar_diameter_px", 64.0)
	_hold_holder.custom_minimum_size = Vector2(ring_px, ring_px)
	if _hold_progress.texture_progress != null:
		_hold_progress.scale = Vector2.ONE * ring_px / float(_hold_progress.texture_progress.get_width())
	# El anillo cuelga del centro de la pantalla, hold_bar_offset_y_px más abajo.
	_hold_ring.position.y += config.get_float("hud", "hold_bar_offset_y_px", 80.0)
	_pause_dim.color = Color(0.0, 0.0, 0.0, config.get_float("hud", "pause_dim_alpha", 0.5))


func _apply_static_texts(config: GameConfig) -> void:
	var separator: String = String(config.get_section("hud").get("hint_separator", " · "))
	var rows: Variant = config.get_section("hud").get("hint_rows", [])
	var labels: Array[Label] = [_hint_row_1, _hint_row_2]
	for i: int in labels.size():
		var parts: PackedStringArray = []
		if rows is Array and i < (rows as Array).size():
			for key: Variant in (rows as Array)[i]:
				parts.append(_text.get_text(String(key)))
		labels[i].text = separator.join(parts)
	_hold_label.text = _text.get_text("restart_hold")
	_result_restart.text = _text.get_text("restart_press")
	_pause_title.text = _text.get_text("pause_title")
	_pause_resume.text = _text.get_text("pause_resume")
	_pause_quit.text = _text.get_text("pause_quit")


func _set_font_size(labels: Array[Label], size_px: int) -> void:
	for label: Label in labels:
		label.add_theme_font_size_override(&"font_size", size_px)


## El HUD nunca se queda con los clics: el ratón va capturado en el centro de la pantalla.
func _ignore_mouse(node: Node) -> void:
	if node is Control:
		(node as Control).mouse_filter = Control.MOUSE_FILTER_IGNORE
	for child: Node in node.get_children():
		_ignore_mouse(child)


func _connect_events() -> void:
	Events.board_reset.connect(_on_board_reset)
	Events.mine_counter_changed.connect(_on_mine_counter_changed)
	Events.timer_started.connect(_on_timer_started)
	Events.restart_hold_progress.connect(_on_restart_hold_progress)
	Events.restart_hold_cancelled.connect(_on_restart_hold_cancelled)
	Events.game_won.connect(_on_game_won)
	Events.chip_line_ready.connect(_on_chip_line_ready)
	Events.game_lost.connect(_on_game_lost)
	Events.game_paused.connect(_on_game_paused)
	Events.game_resumed.connect(_on_game_resumed)
	Events.look_view_changed.connect(_on_look_view_changed)
	Events.defeat_blackout_changed.connect(_on_defeat_blackout_changed)
	Events.defeat_flash_changed.connect(_on_defeat_flash_changed)
	Events.camera_shake_toggled.connect(_on_camera_shake_toggled)
	Events.eye_pulse_toggled.connect(_on_eye_pulse_toggled)
	Events.cine_state_changed.connect(_on_cine_state_changed)


## T-049i: el HUD no sale en el cine.
func _on_cine_state_changed(active: bool) -> void:
	_root.visible = not active


# --- Presentación -------------------------------------------------------------------

## Estado inicial (board_reset, spec §3 paso 3): paneles y anillo fuera; la pista según la sesión.
func _reset_view() -> void:
	StudioTween.kill(_counter_tween)  # T-546.4: R durante el rebote no deja un valor viejo.
	StudioTween.kill(_panel_tween)
	StudioTween.kill(_hint_tween)
	_result_panel.visible = false
	_hold_ring.visible = false
	_hold_progress.value = 0.0
	_pause_panel.visible = GameState.is_paused
	_hint.visible = not GameState.hint_seen_probe
	_hint.modulate.a = 1.0
	if _hint.visible:
		_hint_tween = _new_tween()
		_hint_tween.tween_interval(hint_hide_after_s)
		_hint_tween.tween_property(_hint, "modulate:a", 0.0, hint_label_fade_s)
		_hint_tween.tween_callback(_hint.hide)
	_blackout_fade.cancel()
	if GameState.is_blackout:
		_blackout_fade.start_black()
	_apply_blackout()
	_defeat_flash.visible = GameState.is_defeat_flash
	_rec_box.visible = GameState.is_looking
	_update_shake_label()
	_update_pulse_label()
	_mines_value.text = format_mines(GameState.mines_remaining, _negative_sign)
	_shown_time_text = ""


## T-049i.5: RoundEndCard rotula el mismo mensaje  que ya eligió el HUD (no elige dos veces).
func get_last_message() -> String:
	return _result_title.text


func _show_result_panel(won: bool, time_s: float) -> void:
	# T-037.15 (A1): las cintas v1 de victoria y derrota las oculta _apply_surveillance_style(): no se reactivan aquí.
	if won:
		_last_victory = UiText.pick_variant(_victory_keys.size(), _last_victory, _rng)
		_result_title.text = _text.get_text(_variant_key(_victory_keys, _last_victory))
		_result_time.text = _text.get_text("victory_time", {"time": format_time(time_s)})
		# T-273.4b: la linea del chip ya no se consume aqui; la entrega la emite al encajar el chip (Events.chip_line_ready).
		if _chip_line != "":
			_result_time.text += "\n" + _chip_line
	else:
		_last_defeat = UiText.pick_variant(_defeat_keys.size(), _last_defeat, _rng)
		_result_title.text = _text.get_text(_variant_key(_defeat_keys, _last_defeat))
	_result_time.visible = won
	_result_panel.visible = true
	_result_panel.modulate.a = 0.0
	StudioTween.kill(_panel_tween)
	var fade_s: float = _panel_fade_s if won or _loss_panel_fade_s < 0.0 else _loss_panel_fade_s
	if fade_s <= 0.0:
		_panel_tween = null  # T-380: un Tween sin tweeners da «started with no Tweeners».
		_result_panel.modulate.a = 1.0
	else:
		_panel_tween = _new_tween()
		_panel_tween.tween_property(_result_panel, "modulate:a", 1.0, fade_s)
	Events.result_panel_shown.emit(won)


## T-300 (spec T-003 Parte O): texto «chip_received_01» solo en la primera victoria (flag en UserPrefs).
## Devuelve "" si ya se mostró o si la clave no existe; si la devuelve, marca el flag.
static func consume_chip_received_line(text: UiText) -> String:
	if text == null or not text.has_key(CHIP_KEY):
		return ""
	if UserPrefs.get_bool(UserPrefs.SECTION_PROGRESS, UserPrefs.KEY_CHIP_SHOWN, false):
		return ""
	UserPrefs.set_bool(UserPrefs.SECTION_PROGRESS, UserPrefs.KEY_CHIP_SHOWN, true)
	return text.get_text(CHIP_KEY)


func _on_chip_line_ready(line: String) -> void:
	_chip_line = line
	if _result_time != null and line != "" and _result_panel != null:
		_result_time.text += "\n" + line


func _variant_key(keys: Array[String], index: int) -> String:
	return keys[index] if index >= 0 and index < keys.size() else ""


func _new_tween() -> Tween:
	return create_tween().set_pause_mode(Tween.TWEEN_PAUSE_STOP)


# --- Manejadores ----------------------------------------------------------------------

func _on_board_reset() -> void:
	_reset_frame = Engine.get_process_frames()
	_chip_line = ""
	_reset_view()


func _on_mine_counter_changed(value: int) -> void:
	_mines_value.text = format_mines(value, _negative_sign)
	_mines_value.pivot_offset = _mines_value.size * 0.5
	StudioTween.kill(_counter_tween)
	_mines_value.scale = Vector2.ONE * counter_bump_scale
	_counter_tween = _new_tween()
	_counter_tween.tween_property(_mines_value, "scale", Vector2.ONE, _counter_bump_s)


## Primer sondeo válido: la pista se desvanece (solo la primera vez en la sesión).
func _on_timer_started() -> void:
	if not _hint.visible:
		return
	StudioTween.kill(_hint_tween)
	_hint_tween = _new_tween()
	_hint_tween.tween_property(_hint, "modulate:a", 0.0, _hint_fade_s)
	_hint_tween.tween_callback(_hint.hide)


func _on_restart_hold_progress(ratio: float) -> void:
	_hold_ring.visible = true
	_hold_progress.value = ratio


func _on_restart_hold_cancelled() -> void:
	_hold_ring.visible = false
	_hold_progress.value = 0.0


func _on_game_won(time_s: float) -> void:
	GameState.call_later(_win_panel_delay_s, _show_result_panel.bind(true, time_s))


@warning_ignore("unused_parameter")
func _on_game_lost(cell: Vector2i) -> void:
	_hold_ring.visible = false
	GameState.call_later(_loss_panel_delay_s, _show_result_panel.bind(false, 0.0))


func _on_game_paused() -> void:
	_pause_panel.visible = true


func _on_game_resumed() -> void:
	_pause_panel.visible = false


# --- v2: vigilancia, «Mirar», negro y temblor (T-037.9) ----------------------------------

## Negro de la derrota (debajo de todo el HUD: el reinicio y los paneles se leen encima), «REC» con el
## rótulo de la cámara para «Mirar» y la línea del temblor en la pausa.
func _build_v2_overlays() -> void:
	_blackout = ColorRect.new()
	_blackout.name = "DefeatBlackout"
	_blackout.color = Color.BLACK
	_blackout.set_anchors_preset(Control.PRESET_FULL_RECT)
	_blackout.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_blackout.visible = false
	_root.add_child(_blackout)
	_root.move_child(_blackout, 0)
	# T-274: fogonazo blanco de la derrota, justo encima del negro y debajo del HUD.
	_defeat_flash = ColorRect.new()
	_defeat_flash.name = "DefeatFlash"
	_defeat_flash.color = Color.WHITE
	_defeat_flash.set_anchors_preset(Control.PRESET_FULL_RECT)
	_defeat_flash.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_defeat_flash.visible = false
	_root.add_child(_defeat_flash)
	_root.move_child(_defeat_flash, 1)
	_rec_box = VBoxContainer.new()
	_rec_box.name = "LookOverlay"
	_rec_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_rec_box.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	_rec_box.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_rec_box.alignment = BoxContainer.ALIGNMENT_END
	_root.add_child(_rec_box)
	var margin: float = float(GameState.config.get_int("hud", "margin_px", 32))
	# Bajo el cronómetro (spec 2.0 V.6). Anclado arriba a la derecha y crece hacia la izquierda.
	_rec_box.offset_left = -margin
	_rec_box.offset_right = -margin
	_rec_box.offset_top = margin + rec_offset_y_px
	var rec := Label.new()
	rec.name = "Rec"
	rec.text = "● " + _text.get_text("look_rec")
	rec.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	rec.add_theme_color_override(&"font_color", REC_COLOR)
	_rec_box.add_child(rec)
	var cam := Label.new()
	cam.name = "CamLabel"
	cam.text = _text.get_text("look_cam_label")
	cam.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_rec_box.add_child(cam)
	_rec_box.visible = false
	_shake_label = Label.new()
	_shake_label.name = "PauseShake"
	_pause_quit.get_parent().add_child(_shake_label)
	_pause_quit.get_parent().move_child(_shake_label, _pause_quit.get_index())
	_shake_label.horizontal_alignment = _pause_quit.horizontal_alignment
	_pulse_label = Label.new()
	_pulse_label.name = "PausePulse"
	_pause_quit.get_parent().add_child(_pulse_label)
	_pause_quit.get_parent().move_child(_pulse_label, _pause_quit.get_index())
	_pulse_label.horizontal_alignment = _pause_quit.horizontal_alignment
	_pulse_label.visible = GameState.orox_active  # T-375: el pulso es de los ojos de Orox; con Tento no hay ajuste.
	_set_font_size([_shake_label, _pulse_label], GameState.config.get_int("hud", "panel_body_font_px", 32))
	_set_font_size([rec, cam], GameState.config.get_int("hud", "hint_font_px", 24))


## Guía v2.1: HUD de vigilancia mínimo. Texto monoespaciado claro, en mayúsculas, sobre negro
## semitransparente y sin esquinas redondeadas; fuera iconos y cintas del HUD de la v1.
func _apply_surveillance_style() -> void:
	var font := SystemFont.new()
	font.font_names = PackedStringArray(SURVEILLANCE_FONTS)
	var box := StyleBoxFlat.new()
	box.bg_color = Color(0.0, 0.0, 0.0, surveillance_panel_alpha)
	box.set_corner_radius_all(0)
	box.set_content_margin_all(10.0)
	box.content_margin_top = 4.0
	box.content_margin_bottom = 4.0
	for node: Node in _root.find_children("*", "", true, false):
		if node is Label:
			var label := node as Label
			label.add_theme_font_override(&"font", font)
			label.uppercase = true
			if not label.has_theme_color_override(&"font_color"):
				label.add_theme_color_override(&"font_color", SURVEILLANCE_TEXT)
			label.add_theme_color_override(&"font_outline_color", Color(0, 0, 0, 0))
			label.add_theme_color_override(&"font_shadow_color", Color(0, 0, 0, 0))
		elif node is PanelContainer:
			(node as PanelContainer).add_theme_stylebox_override(&"panel", box)
	for icon: Control in [_mine_icon, _clock_icon, _victory_ribbon, _defeat_ribbon]:
		icon.visible = false
		icon.custom_minimum_size = Vector2.ZERO


## T-079b3: la franja gris de controles pasa a etiqueta CRT (9-slice tile Nearest, VT323 verde, sin
## antialiasing, mayúsculas, 2 líneas centradas). El panel envuelve a Hint y pasa a ser `_hint`.
func _build_controls_label() -> void:
	var panel := PanelContainer.new()
	panel.name = "HintPanel"
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	panel.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	panel.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	panel.grow_horizontal = Control.GROW_DIRECTION_BOTH
	panel.grow_vertical = Control.GROW_DIRECTION_BEGIN
	panel.offset_left = 0.0
	panel.offset_right = 0.0
	# El panel cuelga dentro del MarginContainer: se resta su margen para que el hueco final al borde sea hint_bottom_px.
	var bottom_gap: float = hint_bottom_px - float(_margin.get_theme_constant(&"margin_bottom"))
	panel.offset_bottom = -bottom_gap
	panel.offset_top = -bottom_gap
	var box := StyleBoxTexture.new()
	box.texture = load(HINT_BG_PATH) as Texture2D
	box.set_texture_margin_all(HINT_SLICE_PX)
	box.axis_stretch_horizontal = StyleBoxTexture.AXIS_STRETCH_MODE_TILE
	box.axis_stretch_vertical = StyleBoxTexture.AXIS_STRETCH_MODE_TILE
	box.content_margin_left = hint_padding_px.x
	box.content_margin_right = hint_padding_px.x
	box.content_margin_top = hint_padding_px.y
	box.content_margin_bottom = hint_padding_px.y
	panel.add_theme_stylebox_override(&"panel", box)
	var frame: Node = _hint.get_parent()
	var index: int = _hint.get_index()
	frame.add_child(panel)
	frame.move_child(panel, index)
	_hint.reparent(panel, false)
	_hint.add_theme_constant_override(&"separation", 0)
	var font := load(HINT_FONT_PATH) as FontFile
	if font != null:
		font.antialiasing = TextServer.FONT_ANTIALIASING_NONE
		font.subpixel_positioning = TextServer.SUBPIXEL_POSITIONING_DISABLED
	var rows: Variant = GameState.config.get_section("hud").get("hint_rows", [])
	var labels: Array[Label] = [_hint_row_1, _hint_row_2]
	for i: int in labels.size():
		var parts: PackedStringArray = []
		if rows is Array and i < (rows as Array).size():
			for key: Variant in (rows as Array)[i]:
				parts.append(_text.get_text(String(key)))
		var label: Label = labels[i]
		label.text = HINT_SEPARATOR.join(parts)
		label.uppercase = true
		label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		label.add_theme_font_override(&"font", font)
		label.add_theme_color_override(&"font_color", HINT_COLOR)
	_hint = panel
	_update_hint_font_size()
	if not get_viewport().size_changed.is_connected(_update_hint_font_size):  # T-616 #15
		get_viewport().size_changed.connect(_update_hint_font_size)


func _update_hint_font_size() -> void:
	var px: int = roundi(get_viewport().get_visible_rect().size.y * hint_font_ratio)
	_set_font_size([_hint_row_1, _hint_row_2], maxi(px, 8))


func _update_shake_label() -> void:
	if _shake_label != null:
		_shake_label.text = _text.get_text("pause_shake_on" if GameState.camera_shake_enabled else "pause_shake_off") + "  [T]"


func _update_pulse_label() -> void:
	if _pulse_label != null:
		_pulse_label.text = _text.get_text("pause_pulse_on" if GameState.eye_pulse_enabled else "pause_pulse_off") + "  [O]"


func _on_look_view_changed(active: bool) -> void:
	_rec_box.visible = active


func _on_defeat_blackout_changed(active: bool) -> void:
	if active:
		_blackout_fade.start_black()
	elif Engine.get_process_frames() == _reset_frame:
		_blackout_fade.cancel()  # R: el negro se quita en ese mismo frame
	else:
		_blackout_fade.start_image()
	_apply_blackout()


## T-343: avanza el fundido del negro (también lo llaman los tests a mano).
func _step_blackout(dt: float) -> void:
	if _blackout_fade.is_fading():
		_blackout_fade.step(dt)
		_apply_blackout()


func _apply_blackout() -> void:
	_blackout.color.a = _blackout_fade.alpha()
	_blackout.visible = _blackout_fade.is_visible()


func _on_defeat_flash_changed(active: bool) -> void:
	_defeat_flash.visible = active


@warning_ignore("unused_parameter")
func _on_camera_shake_toggled(enabled: bool) -> void:
	_update_shake_label()


@warning_ignore("unused_parameter")
func _on_eye_pulse_toggled(enabled: bool) -> void:
	_update_pulse_label()
