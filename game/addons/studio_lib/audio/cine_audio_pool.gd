class_name CineAudioPool
extends Node
## T-078b (M-1, M-2 de la revisión T-078): audio de una secuencia de cine sin repetir código entre
## directores. Un pool de AudioStreamPlayer para los disparos, bucles con fundido por Tween y nivel
## propio por SFX (dict nombre -> dB absoluto, que sustituye a default_db). Los streams se cachean:
## no hay load() por disparo. Sin dependencias del juego: el bus y la carpeta se pasan en setup().
##
## Uso: var pool := CineAudioPool.new(); add_child(pool); pool.setup(&"SFX", "res://sfx/", 6, -5.0, niveles)
## pool.play("hinge_rust"); pool.loop("crowd_murmur_loop", -10.0, 1.0); pool.stop_all(0.1)

## Prefijo de los avisos (quién usa el pool).
@export var label: String = "CineAudioPool"
## Volumen de partida de un bucle con subida y destino de su fundido de salida.
@export var silent_db: float = -60.0

var bus: StringName = &"Master"
var dir: String = ""
var default_db: float = 0.0
var levels: Dictionary = {}  # sfx -> dB absoluto
var _pool: Array[AudioStreamPlayer] = []
var _next: int = 0  # Turno rotatorio: el siguiente candidato y, con el pool lleno, el más antiguo.
var _by_name: Dictionary = {}  # sfx -> AudioStreamPlayer que lo suena (para stop(nombre))
var _loops: Dictionary = {}  # bucle -> AudioStreamPlayer
var _loop_tweens: Dictionary = {}  # bucle -> Tween
var _streams: Dictionary = {}  # ruta -> AudioStream


## Crea el pool. sfx_levels admite claves «_note» o no numéricas: se ignoran (ver set_levels).
func setup(sfx_bus: StringName, sfx_dir: String, size: int, sfx_default_db: float, sfx_levels: Dictionary = {}) -> void:
	bus = sfx_bus
	dir = sfx_dir
	default_db = sfx_default_db
	set_levels(sfx_levels)
	for p in _pool:
		p.queue_free()
	_pool.clear()
	_next = 0
	for i in maxi(size, 1):
		var p := AudioStreamPlayer.new()
		p.name = "Sfx%d" % i
		p.bus = bus
		p.volume_db = default_db
		add_child(p)
		_pool.append(p)


## Niveles por SFX desde datos: descarta claves que empiezan por «_» y valores no numéricos.
func set_levels(raw: Dictionary) -> void:
	levels = level_table(raw)


static func level_table(raw: Dictionary) -> Dictionary:
	var out: Dictionary = {}
	for k: Variant in raw:
		var v: Variant = raw[k]
		if String(k).begins_with("_") or not (v is float or v is int):
			continue
		out[String(k)] = float(v)
	return out


## Nivel con el que sonará sfx_name.
func level_of(sfx_name: String) -> float:
	return float(levels.get(sfx_name, default_db))


## Sin dispositivo de audio (headless, driver Dummy) no se crean ni se arrancan reproductores.
static func has_output() -> bool:
	return AudioServer.get_driver_name() != "Dummy"


func path_of(sfx_name: String) -> String:
	return dir + sfx_name + ".ogg"


## Dispara sfx_name en un reproductor libre (turno rotatorio) o, con el pool lleno, en el más antiguo.
## tail_window_s > 0: arranca a esa distancia del final del clip. Devuelve el reproductor o null.
func play(sfx_name: String, tail_window_s: float = -1.0) -> AudioStreamPlayer:
	var stream: AudioStream = _stream(sfx_name)
	if stream == null or not has_output():
		return null
	var player: AudioStreamPlayer = pick_player()
	if player.playing:  # Robado: los nombres que apuntaban a él ya no suenan.
		for k: Variant in _by_name.keys():
			if _by_name[k] == player:
				_by_name.erase(k)
	player.stream = stream
	player.volume_db = level_of(sfx_name)
	var from: float = maxf(stream.get_length() - tail_window_s, 0.0) if tail_window_s > 0.0 else 0.0
	player.play(from)
	_by_name[sfx_name] = player
	return player


## Libre desde el turno; si todos suenan, el del turno (el más antiguo). Avanza el turno.
func pick_player() -> AudioStreamPlayer:
	var player: AudioStreamPlayer = null
	for k in _pool.size():
		var cand: AudioStreamPlayer = _pool[(_next + k) % _pool.size()]
		if not cand.playing:
			player = cand
			break
	if player == null:
		player = _pool[_next % _pool.size()]
	_next = (_pool.find(player) + 1) % _pool.size()
	return player


## Corta el último disparo de sfx_name, si sigue siendo suyo.
func stop(sfx_name: String) -> void:
	var p: AudioStreamPlayer = _by_name.get(sfx_name)
	if p != null and is_instance_valid(p):
		p.stop()
	_by_name.erase(sfx_name)


## Corta todos los disparos y apaga los bucles con un fundido de loop_fade_s.
func stop_all(loop_fade_s: float) -> void:
	for p in _pool:
		p.stop()
	_by_name.clear()
	stop_loops(loop_fade_s)


## Arranca el bucle (desde silent_db con subida de fade_in_s) o, si ya suena, lo lleva a db en
## retune_s (por defecto, el mismo fade_in_s).
func loop(loop_name: String, db: float, fade_in_s: float, retune_s: float = -1.0) -> void:
	var p: AudioStreamPlayer = _loops.get(loop_name)
	if p != null:
		fade_loop(loop_name, db, retune_s if retune_s >= 0.0 else fade_in_s)
		return
	var stream: AudioStream = _stream(loop_name)
	if stream == null or not has_output():
		return
	p = AudioStreamPlayer.new()
	p.name = "Loop_" + loop_name
	p.bus = bus
	p.stream = stream
	p.volume_db = silent_db if fade_in_s > 0.0 else db
	add_child(p)
	p.play()
	_loops[loop_name] = p
	fade_loop(loop_name, db, fade_in_s)


func has_loop(loop_name: String) -> bool:
	return _loops.has(loop_name)


func loop_names() -> Array:
	return _loops.keys()


func fade_loop(loop_name: String, db: float, secs: float, then_free: bool = false) -> void:
	var p: AudioStreamPlayer = _loops.get(loop_name)
	if p == null:
		return
	StudioTween.kill(_loop_tweens.get(loop_name))
	_loop_tweens.erase(loop_name)
	if not is_inside_tree():  # Fuera del árbol (el dueño se libera): sin Tween, corte seco.
		p.volume_db = db
		if then_free:
			_loops.erase(loop_name)
			p.queue_free()
		return
	var tw := create_tween()
	tw.tween_property(p, "volume_db", db, maxf(secs, 0.01))
	if then_free:
		_loops.erase(loop_name)
		tw.tween_callback(p.queue_free)
		_loop_tweens.erase(loop_name)
	else:
		_loop_tweens[loop_name] = tw


func stop_loop(loop_name: String, secs: float) -> void:
	fade_loop(loop_name, silent_db, secs, true)


func stop_loops(secs: float) -> void:
	for loop_name: String in _loops.keys():
		stop_loop(loop_name, secs)


## Stream cacheado; si falta el fichero, aviso con el prefijo y null.
func _stream(sfx_name: String) -> AudioStream:
	var path: String = path_of(sfx_name)
	if _streams.has(path):
		return _streams[path]
	if not ResourceLoader.exists(path):
		push_warning("%s: falta %s" % [label, path])
		return null
	var s: AudioStream = load(path)
	_streams[path] = s
	return s
