class_name RoundEndCard
extends CanvasLayer
## T-049i.5 (plan §4.2): tarjeta de fin de ronda encima del panel del HUD. Presentación pura: escucha
## Events.result_panel_shown(won), no cambia fases y nunca retrasa R (board_reset la quita en el mismo
## frame). Sello rojo «FIN DEL CAPÍTULO n» + el mensaje que ya eligió el HUD (no elige otro) + firma del
## Contable a máquina; en derrota, remate defeat_final si board.json cine.defeat_final_enabled.
## Sonido: sello alterno, lápiz con la firma y el bloque audio_t056c de cine_shots.json
## (derrota_plano_1, victoria_plano_2). El acúfeno de derrota ya lo da Audio: aquí no se dobla.
## Main la crea solo si hay cine (should_create): headless y --no-cine no crean nada (test_round_end_card).

@export var layer_index: int = 31
@export var total_s: float = 3.5  # B10.3: nunca más de 3,5 s.
@export var signature_delay_s: float = 0.4
@export var final_gap_s: float = 0.2
@export var bg_alpha: float = 0.95  # Tapa el panel del HUD, que sigue debajo.
@export var reference_height: float = 1080.0
@export var stamp_size: int = 64
@export var message_size: int = 54
@export var signature_size: int = 40
@export var final_size: int = 36
@export var stamp_color: Color = Color(0.659, 0.208, 0.165)  # #A8352A
@export var bone_color: Color = Color(0.847, 0.824, 0.769)
@export var pencil_color: Color = Color(0.62, 0.6, 0.56)
@export_range(0.0, 4.0) var stamp_tilt_deg: float = 1.5
@export_range(1.0, 1.3) var stamp_punch_scale: float = 1.08
@export_range(1, 6) var stamp_punch_frames: int = 2
@export var sfx_dir: String = "res://assets/audio/sfx/"
@export var stamp_sfx: PackedStringArray = ["stamp_house_01", "stamp_house_02"]
@export var pencil_sfx: String = "pencil_sign"
@export var sfx_volume_db: float = 3.0  # tinnitus (sin nivelar): conserva el efectivo antiguo
## T-134b: nivel por clip (tabla 2 de T-134-nivelado); el resto usa sfx_volume_db.
@export var sfx_db: Dictionary[String, float] = {"stamp_house_01": -4.2, "stamp_house_02": -2.7, "pencil_sign": 2.3}
## Separador del remate en dos líneas («La casa cobra. Vuelve cuando quieras.»).
@export var final_split: String = ". "

var hud: Node
## T-049y: con CineEndDirector la tarjeta es el último plano del final y la lanza él (show_for con
## with_sfx=false: los sonidos van en la tabla); result_panel_shown ya no la saca sola.
var deferred: bool = false
var _with_sfx: bool = true
var is_showing: bool = false
var won: bool = false
var _t: float = 0.0
var _generation: int = -1
var _stamp_n: int = 0
var _punch_left: int = 0
var _final_at: float = -1.0
var _sig_started: bool = false
var _pending: Array = []  # [[segundo, nombre], ...]
var _text: UiText
var _audio_block: Dictionary = {}
var _players: Array[AudioStreamPlayer] = []

var _root: Control
var _bg: ColorRect
var _box: VBoxContainer
var _stamp: Label
var _message: Label
var _signature: TypewriterLabel
var _final: TypewriterLabel


## Plan §1.3: mismo criterio que la apertura. --cine-force siempre; headless o --no-cine, nunca.
static func should_create(args: PackedStringArray, display_name: String) -> bool:
	if args.has("--cine-force") or args.has("--cine-force=opening") or CineDirector.cine_force_kind(args) != "":
		return true
	return display_name != "headless" and not args.has("--no-cine")


## Crea la tarjeta bajo parent si hay cine; si no, no crea nada y devuelve null.
static func attach_to(parent: Node, hud_node: Node, args: PackedStringArray, display_name: String) -> RoundEndCard:
	if not should_create(args, display_name):
		return null
	var card := RoundEndCard.new()
	card.name = "RoundEndCard"
	card.hud = hud_node
	parent.add_child(card)
	return card


func _ready() -> void:
	layer = layer_index
	process_mode = Node.PROCESS_MODE_ALWAYS
	visible = false
	set_process(false)
	_text = UiText.load_from_file()
	var timeline: CineTimeline = CineTimeline.load_from_file()
	_audio_block = timeline.audio if timeline != null else {}
	_build()
	if Audio.has_audio_output():
		for i in 3:
			var p := AudioStreamPlayer.new()
			p.name = "Sfx%d" % i
			p.bus = Audio.BUS_SFX
			p.volume_db = sfx_volume_db
			add_child(p)
			_players.append(p)
	Events.result_panel_shown.connect(_on_result_panel_shown)
	Events.board_reset.connect(cancel)
	get_viewport().size_changed.connect(_apply_scale)


func _on_result_panel_shown(did_win: bool) -> void:
	if not deferred:
		show_for(did_win)


func show_for(did_win: bool, with_sfx: bool = true) -> void:
	won = did_win
	_generation = GameState.generation
	var offset: int = int(_house().get("chapter_number_offset", 0))
	_stamp.text = _tx("round_end_chapter", "FIN DEL CAPÍTULO {n}", {"n": GameState.round_index + offset})
	_message.text = _hud_message()
	_message.visible = not _message.text.is_empty()
	_signature.stop()
	_final.stop()
	_final.visible = false
	_final_at = -1.0
	_sig_started = false
	_apply_scale()
	_stamp.rotation = deg_to_rad(stamp_tilt_deg * (1.0 if _stamp_n % 2 == 0 else -1.0))
	_stamp.scale = Vector2.ONE * stamp_punch_scale
	_punch_left = stamp_punch_frames
	_pending.clear()
	_with_sfx = with_sfx
	if with_sfx and not stamp_sfx.is_empty():
		_pending.append([0.0, stamp_sfx[_stamp_n % stamp_sfx.size()]])
	_stamp_n += 1
	if with_sfx:
		_queue_block_sfx(did_win)
	_t = 0.0
	is_showing = true
	visible = true
	set_process(true)
	_fire_due()


## Quita la tarjeta en el mismo frame (R, board_reset).
func cancel() -> void:
	if not is_showing:
		return
	is_showing = false
	visible = false
	set_process(false)
	_signature.stop()
	_final.stop()
	_pending.clear()
	for p in _players:
		p.stop()


func _process(delta: float) -> void:
	if GameState.generation != _generation:
		cancel()
		return
	_t += delta
	if _punch_left > 0:
		_punch_left -= 1
		if _punch_left == 0:
			_stamp.scale = Vector2.ONE
	if not _sig_started and _t >= signature_delay_s:
		_sig_started = true
		_signature.start(_tx("cine_signature", "— el Contable"))
		if _with_sfx:
			_pending.append([_t, pencil_sfx])
	if _final_at >= 0.0 and _t >= _final_at:
		_final_at = -1.0
		_final.visible = true
		_final.start(_tx("defeat_final", "").replace(final_split, final_split.strip_edges() + "\n"))
	_fire_due()
	if _t >= total_s:
		cancel()


func _on_signature_done() -> void:
	if is_showing and not won and _defeat_final_enabled():
		_final_at = _t + final_gap_s


func _queue_block_sfx(did_win: bool) -> void:
	var entry: Dictionary = _audio_block.get("victoria_plano_2" if did_win else "derrota_plano_1", {}) as Dictionary
	var at: float = float(entry.get("at_s", 0.0))
	for sfx: Variant in entry.get("sfx", []):
		if not did_win and Audio.plays_defeat_tinnitus() and String(sfx).begins_with("tinnitus"):
			continue  # Audio ya lo da en la derrota (T-056i).
		_pending.append([at, String(sfx)])


func _fire_due() -> void:
	for i in range(_pending.size() - 1, -1, -1):
		if _t >= float(_pending[i][0]):
			_play(String(_pending[i][1]))
			_pending.remove_at(i)


func _play(sfx_name: String) -> void:
	if _players.is_empty():
		return
	var path: String = sfx_dir + sfx_name + ".ogg"
	if not ResourceLoader.exists(path):
		push_warning("RoundEndCard: falta %s" % path)
		return
	for p in _players:
		if not p.playing:
			p.stream = load(path)
			p.volume_db = float(sfx_db.get(sfx_name, sfx_volume_db))
			p.play()
			return
	_players[0].stream = load(path)
	_players[0].volume_db = float(sfx_db.get(sfx_name, sfx_volume_db))
	_players[0].play()


func _hud_message() -> String:
	if hud != null and hud.has_method("get_last_message"):
		return String(hud.call("get_last_message"))
	return ""


func _defeat_final_enabled() -> bool:
	if GameState.config == null:
		return true
	return bool(GameState.config.get_section("cine").get("defeat_final_enabled", true))


func _house() -> Dictionary:
	return GameState.config.get_section("house") if GameState.config != null else {}


func _tx(key: String, fallback: String, params: Dictionary = {}) -> String:
	if _text == null or not _text.has_key(key):
		return fallback.format(params)
	return _text.get_text(key, params)


func _build() -> void:
	_root = Control.new()
	_root.name = "Root"
	_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_root)
	_bg = ColorRect.new()
	_bg.name = "Bg"
	_bg.color = Color(0.0, 0.0, 0.0, bg_alpha)
	_bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	_bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(_bg)
	_box = VBoxContainer.new()
	_box.name = "Box"
	_box.set_anchors_preset(Control.PRESET_FULL_RECT)
	_box.alignment = BoxContainer.ALIGNMENT_CENTER
	_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(_box)
	_stamp = _label("Stamp", CardFonts.stamp(), stamp_color)
	_message = _label("Message", CardFonts.chapter_line1(), bone_color)
	_signature = TypewriterLabel.new()
	_final = TypewriterLabel.new()
	for pair: Array in [[_signature, "Signature"], [_final, "Final"]]:
		var tl: TypewriterLabel = pair[0]
		tl.name = pair[1]
		tl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		tl.add_theme_font_override("font", CardFonts.pencil())
		tl.add_theme_color_override("font_color", pencil_color)
		_box.add_child(tl)
	_signature.typing_finished.connect(_on_signature_done)


func _label(node_name: String, font: Font, color: Color) -> Label:
	var l := Label.new()
	l.name = node_name
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.add_theme_font_override("font", font)
	l.add_theme_color_override("font_color", color)
	_box.add_child(l)
	return l


func _apply_scale() -> void:
	if _box == null:
		return
	var k: float = get_viewport().get_visible_rect().size.y / reference_height
	for pair: Array in [[_stamp, stamp_size], [_message, message_size], [_signature, signature_size], [_final, final_size]]:
		(pair[0] as Label).add_theme_font_size_override("font_size", maxi(8, roundi(int(pair[1]) * k)))
	_box.add_theme_constant_override("separation", roundi(18.0 * k))
	_stamp.pivot_offset = _stamp.get_minimum_size() * 0.5
