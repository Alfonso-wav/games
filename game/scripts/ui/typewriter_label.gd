class_name TypewriterLabel
extends Label
## T-049i.5 (plan §9.2): rótulo que se escribe carácter a carácter. Cada carácter visible suena con una
## tecla corta de la bolsa (sin repetir) y cada fin de línea con el retorno de carro. Reloj en _process
## (sin await) para poder cortarlo en el mismo frame. Sin salida de audio no crea reproductores.

signal typing_finished

@export var char_s: float = 0.045
@export var sfx_dir: String = "res://assets/audio/sfx/"
@export var key_prefix: String = "typewriter_key_short_"
@export_range(1, 16) var key_count: int = 4
@export var return_sfx: String = "typewriter_return"
@export var sfx_volume_db: float = 0.5
## T-134b: la vuelta de carro (typewriter_return) lleva su propio nivel.
@export var return_volume_db: float = -5.2
@export_range(1, 8) var voices: int = 3

var is_typing: bool = false
var _t: float = 0.0
var _shown: int = 0
var _keys: Array[AudioStream] = []
var _return: AudioStream
var _bag: ShuffleBag
var _players: Array[AudioStreamPlayer] = []
var _next_player: int = 0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	set_process(false)
	visible_characters_behavior = TextServer.VC_CHARS_BEFORE_SHAPING
	visible_characters = 0
	_load_sfx()


## Empieza a escribir text desde cero.
func start(new_text: String) -> void:
	text = new_text
	_t = 0.0
	_shown = 0
	visible_characters = 0
	is_typing = not new_text.is_empty()
	set_process(is_typing)
	if not is_typing:
		typing_finished.emit()


## Corta en seco y deja el texto vacio. Contrato (T-616 #12): typing_finished lo emiten solo el final natural y start("") vacio; stop() nunca
## lo emite, porque cancelar no debe encadenar el paso siguiente (RoundEndCard.cancel depende de ello).
func stop() -> void:
	is_typing = false
	set_process(false)
	visible_characters = 0


func _process(delta: float) -> void:
	_t += delta
	var target: int = mini(text.length(), int(_t / maxf(char_s, 0.001)) + 1)
	while _shown < target:
		var ch: String = text[_shown]
		_shown += 1
		if ch == "\n":
			_play(_return)
		elif ch != " ":
			_play(_next_key())
	visible_characters = _shown
	if _shown >= text.length():
		_play(_return)
		is_typing = false
		set_process(false)
		typing_finished.emit()


func _next_key() -> AudioStream:
	if _keys.is_empty():
		return null
	return _keys[_bag.next()]


func _load_sfx() -> void:
	if not Audio.has_audio_output():
		return
	for i in key_count:
		var p: String = "%s%s%02d.ogg" % [sfx_dir, key_prefix, i + 1]
		if ResourceLoader.exists(p):
			_keys.append(load(p))
	_bag = ShuffleBag.new(_keys.size())
	var rp: String = sfx_dir + return_sfx + ".ogg"
	_return = load(rp) if ResourceLoader.exists(rp) else null
	for i in voices:
		var player := AudioStreamPlayer.new()
		player.name = "Key%d" % i
		player.bus = Audio.BUS_SFX
		player.volume_db = sfx_volume_db
		add_child(player)
		_players.append(player)


func _play(stream: AudioStream) -> void:
	if stream == null or _players.is_empty():
		return
	var player: AudioStreamPlayer = _players[_next_player]
	_next_player = (_next_player + 1) % _players.size()
	player.stream = stream
	player.volume_db = return_volume_db if stream == _return else sfx_volume_db
	player.play()
