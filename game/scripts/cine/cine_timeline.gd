class_name CineTimeline
extends RefCounted
## T-049i (plan §1.2): tabla de planos de la apertura (data/minesweeper3d/cine_shots.json, fuente en
## design/data/). Pura, sin nodos: CineDirector y los tests la consultan. Corte seco: un plano empieza
## donde acaba el anterior (starts[i] = suma de dur_s de los anteriores).

const DEFAULT_PATH: String = "res://data/minesweeper3d/cine_shots.json"  # Copia de design/data (L-090).

var shots: Array[Dictionary] = []
var post_opening: Array[Dictionary] = []
var starts: Array[float] = []
var total_s: float = 0.0
## total_s declarado en el JSON (debe coincidir con la suma y con board.json cine.opening_total_s).
var declared_total_s: float = 0.0
## Bloque «audio_t056c» del JSON (T-056c): bucles por plano. Lo consume CineDirector._update_loops:
## <bucle>.shots / silent_shots (n de plano, 1-based), level_db, level_db_shot<n>, fade_in_s.
## Las entradas sin «shots» (derrota_plano_1, victoria_plano_2) son de otros nodos.
var audio: Dictionary = {}
## T-078b: audio_t056c.sfx_level_db (sfx -> dB absoluto) sin «_note»; lo aplican los dos directores.
var sfx_level_db: Dictionary = {}
## T-049y: bloques de los finales tal cual del JSON («defeat», «victory»; los lee CineEndBlock) y el
## inserto cenital de T5 («t5_insert», lo usa CrtScreens solo si la M5 es dinámica).
var end_blocks: Dictionary = {}
var t5_insert: Dictionary = {}


static func load_from_file(path: String = DEFAULT_PATH) -> CineTimeline:
	var parsed: Variant = JsonFile.load_dictionary(path, "CineTimeline")
	if parsed == null:
		return null
	var timeline := CineTimeline.new()
	if not timeline.apply(parsed as Dictionary):
		return null
	return timeline


func apply(data: Dictionary) -> bool:
	var raw: Variant = data.get("shots")
	if not raw is Array or (raw as Array).is_empty():
		push_error("CineTimeline: falta la lista «shots»")
		return false
	shots.clear()
	starts.clear()
	total_s = 0.0
	for item: Variant in raw:
		if not item is Dictionary:
			push_error("CineTimeline: plano que no es un objeto")
			return false
		var shot: Dictionary = item
		starts.append(total_s)
		total_s += float(shot.get("dur_s", 0.0))
		shots.append(shot)
	post_opening.clear()
	for item: Variant in data.get("post_opening", []):
		if item is Dictionary:
			post_opening.append(item)
	declared_total_s = float(data.get("total_s", total_s))
	var raw_audio: Variant = data.get("audio_t056c", {})
	audio = raw_audio if raw_audio is Dictionary else {}
	var raw_levels: Variant = audio.get("sfx_level_db", {})
	sfx_level_db = CineAudioPool.level_table(raw_levels if raw_levels is Dictionary else {})
	end_blocks.clear()
	for key: String in ["defeat", "victory"]:
		if data.get(key) is Dictionary:
			end_blocks[key] = data[key]
	var raw_t5: Variant = data.get("t5_insert", {})
	t5_insert = raw_t5 if raw_t5 is Dictionary else {}
	return true


## Índice (0-based) del plano que está en pantalla en el segundo t. -1 si t está fuera.
func shot_at(t: float) -> int:
	if t < 0.0 or t >= total_s:
		return -1
	for i in range(starts.size() - 1, -1, -1):
		if t >= starts[i]:
			return i
	return -1


func find_shot(id: String) -> int:
	for i in shots.size():
		if String(shots[i].get("id", "")) == id:
			return i
	return -1


## Índice del primer plano con esa tarjeta ("T1", "T2"...). -1 si no hay.
func find_card(card: String) -> int:
	for i in shots.size():
		if String(shots[i].get("card", "")) == card:
			return i
	return -1


## T-049i.5. Disparos de sonido de un plano: [[segundo, nombre], ...] ordenados. Sin sfx_at_s, todos en 0.
static func sfx_schedule(shot: Dictionary) -> Array:
	var at: Dictionary = shot.get("sfx_at_s", {})
	var out: Array = []
	for sfx: Variant in shot.get("sfx", []):
		var when: Variant = at.get(String(sfx), 0.0)
		var times: Array = when if when is Array else [when]
		for t: Variant in times:
			out.append([float(t), String(sfx)])
	out.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	return out


## Bucles que deben sonar en el plano i (0-based): {nombre: level_db}.
func loops_at(i: int) -> Dictionary:
	var n: int = int(shots[i].get("n", i + 1))
	var out: Dictionary = {}
	for loop_name: String in audio:
		var cfg: Variant = audio[loop_name]
		if not cfg is Dictionary or not (cfg as Dictionary).has("shots"):
			continue
		if n in (cfg["shots"] as Array).map(func(x: Variant) -> int: return int(x)):
			out[loop_name] = float(cfg.get("level_db_shot%d" % n, cfg.get("level_db", 0.0)))
	var own: String = String(shots[i].get("loop", ""))
	if not own.is_empty() and not audio.has(own) and not shots[i].has("loop_fade_out_s"):
		out[own] = 0.0
	return out
