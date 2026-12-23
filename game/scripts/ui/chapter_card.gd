class_name ChapterCard
extends CanvasLayer
## T-049i (plan §2.2, guía §B10): tarjeta de capítulo a pantalla completa. Entra y sale a corte seco
## (sin Tween). El reloj va en _process para que board_reset o cancel() la quiten en el mismo frame.
## Estilos: chapter (hueso, estarcido), stamp (tampón rojo, giro alterno y golpe 108 % → 100 %),
## pencil (lápiz del Contable). Tamaños de la guía pensados a 1080 px de alto: escalan con la ventana.

signal card_finished

const STYLE_CHAPTER: StringName = &"chapter"
const STYLE_STAMP: StringName = &"stamp"
const STYLE_PENCIL: StringName = &"pencil"

## Alto de pantalla para el que están los tamaños del tema (card_chapter.tres).
@export var reference_height: float = 1080.0
@export var line1_size: int = 46
@export var line2_size: int = 139
@export var bone_color: Color = Color(0.847, 0.824, 0.769)
@export var stamp_color: Color = Color(0.659, 0.208, 0.165)  # #A8352A
@export_range(0.0, 4.0) var stamp_tilt_deg: float = 1.5
@export_range(1.0, 1.3) var stamp_punch_scale: float = 1.08
@export_range(1, 6) var stamp_punch_frames: int = 2
## Ancho de la raya bajo la línea 2, en fracción de su ancho (B10).
@export_range(0.0, 1.0) var rule_ratio: float = 0.3
## Un board_reset quita la tarjeta (R nunca espera a una tarjeta).
@export var cancel_on_reset: bool = true  # La apertura lo pone a false.
## Ninguna línea pasa de esta fracción del ancho de pantalla (subtítulos largos de 22–25 caracteres).
@export_range(0.3, 1.0) var max_width_ratio: float = 0.88

var is_showing: bool = false
var _time_left: float = 0.0
var _punch_frames_left: int = 0
var _tilt_sign: float = 1.0

@onready var _root: Control = $Root
@onready var _bg: ColorRect = $Root/Bg
@onready var _box: VBoxContainer = $Root/Box
@onready var _line1: Label = $Root/Box/Line1
@onready var _line2: Label = $Root/Box/Line2
@onready var _rule: ColorRect = $Root/Box/Rule


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	visible = false
	set_process(false)
	get_viewport().size_changed.connect(_apply_scale)
	if cancel_on_reset:
		Events.board_reset.connect(cancel)


## Muestra la tarjeta dur_s segundos. bg_black = fondo negro (dy_void) o sobre la imagen.
func show_card(line1: String, line2: String, dur_s: float, bg_black: bool = true, style: StringName = STYLE_CHAPTER) -> void:
	_line1.text = line1
	_line1.visible = not line1.is_empty()
	_line2.text = line2
	_line2.visible = not line2.is_empty()
	_bg.visible = bg_black
	_apply_style(style)
	_apply_scale()
	_time_left = dur_s
	is_showing = true
	visible = true
	set_process(true)


## Quita la tarjeta al instante sin emitir card_finished.
func cancel() -> void:
	if not is_showing:
		return
	_hide()


func _process(delta: float) -> void:
	if _punch_frames_left > 0:
		_punch_frames_left -= 1
		_box.scale = Vector2.ONE * (1.0 if _punch_frames_left == 0 else stamp_punch_scale)
	_time_left -= delta
	if _time_left <= 0.0:
		_hide()
		card_finished.emit()


func _hide() -> void:
	is_showing = false
	visible = false
	set_process(false)
	_box.scale = Vector2.ONE
	_box.rotation = 0.0


func _apply_style(style: StringName) -> void:
	var color: Color = bone_color
	_box.rotation = 0.0
	_box.scale = Vector2.ONE
	_punch_frames_left = 0
	match style:
		STYLE_STAMP:
			color = stamp_color
			_line1.add_theme_font_override("font", CardFonts.stamp())
			_line2.add_theme_font_override("font", CardFonts.stamp())
			_tilt_sign = -_tilt_sign
			_box.rotation = deg_to_rad(stamp_tilt_deg * _tilt_sign)
			_box.scale = Vector2.ONE * stamp_punch_scale
			_punch_frames_left = stamp_punch_frames
		STYLE_PENCIL:
			_line1.add_theme_font_override("font", CardFonts.pencil())
			_line2.add_theme_font_override("font", CardFonts.pencil())
		_:
			_line1.add_theme_font_override("font", CardFonts.chapter_line1())
			_line2.add_theme_font_override("font", CardFonts.chapter_line2())
	_line1.add_theme_color_override("font_color", Color(color, 0.85))
	_line2.add_theme_color_override("font_color", color)
	_rule.color = color


func _apply_scale() -> void:
	if _root == null:
		return
	var k: float = get_viewport().get_visible_rect().size.y / reference_height
	_line1.add_theme_font_size_override("font_size", maxi(8, roundi(line1_size * k)))
	_line2.add_theme_font_size_override("font_size", maxi(8, roundi(line2_size * k)))
	var max_w: float = get_viewport().get_visible_rect().size.x * max_width_ratio
	for label: Label in [_line1, _line2]:
		var w_now: float = label.get_minimum_size().x
		if label.visible and w_now > max_w:
			var fs: int = label.get_theme_font_size("font_size")
			label.add_theme_font_size_override("font_size", maxi(8, floori(fs * max_w / w_now)))
	var w: float = _line2.get_minimum_size().x if _line2.visible else _line1.get_minimum_size().x
	_rule.custom_minimum_size = Vector2(w * rule_ratio, maxf(2.0, 4.0 * k))
	_box.pivot_offset = _box.size * 0.5
