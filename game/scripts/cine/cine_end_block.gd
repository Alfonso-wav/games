class_name CineEndBlock
extends RefCounted
## T-049y: bloque de planos de un final (cine_shots.json > «defeat» o «victory», T-049-cine.md §3, §4
## y §4b aprobada en T-049x). Puro, sin nodos: CineEndDirector lo recorre y los tests lo consultan.
## Corte seco como la apertura: un plano empieza donde acaba el anterior.
##
## Sonido J/L en tiempo absoluto del bloque (schedule):
## - sfx_at_s negativo = J: suena antes de que empiece el plano.
## - tail_s = L: el sonido sigue esos segundos sobre el negro y se corta. El negro empieza al inicio del
##   plano si el plano es negro (camera ""), o al final si no lo es (cut "to_black").
## - Un sonido «_loop» listado también en el plano siguiente sigue sonando (no se redispara); si no, se
##   corta en el corte.
## - sfx_alternate: uno de «files» sin repetir el de la vez anterior. Esos ficheros NO salen por «sfx»
##   aunque estén listados ahí.
## - «loop» es el ambiente del plano (crowd_murmur_loop): sale como evento loop, nunca como sfx suelto.

const LOOP_MARK: String = "_loop"
const STAMP_PREFIX: String = "stamp_"

var id: String = ""
var shots: Array[Dictionary] = []
var starts: Array[float] = []
var total_s: float = 0.0
var declared_total_s: float = 0.0


static func from_dict(block_id: String, data: Variant) -> CineEndBlock:
	if not data is Dictionary or not (data as Dictionary).get("shots") is Array:
		return null
	var block := CineEndBlock.new()
	block.id = block_id
	for item: Variant in (data as Dictionary)["shots"]:
		if not item is Dictionary:
			push_error("CineEndBlock: plano que no es un objeto en «%s»" % block_id)
			return null
		block.starts.append(block.total_s)
		block.total_s += float((item as Dictionary).get("dur_s", 0.0))
		block.shots.append(item)
	if block.shots.is_empty():
		return null
	block.declared_total_s = float((data as Dictionary).get("total_s", block.total_s))
	return block


## Índice (0-based) del plano en pantalla en el segundo t; -1 fuera del bloque.
func shot_at(t: float) -> int:
	if t < 0.0 or t >= total_s:
		return -1
	for i in range(starts.size() - 1, -1, -1):
		if t >= starts[i]:
			return i
	return -1


## Ficheros que solo suenan por sfx_alternate en ese plano.
static func alternate_files(shot: Dictionary) -> Array[String]:
	var out: Array[String] = []
	var alt: Variant = shot.get("sfx_alternate")
	if alt is Dictionary:
		for f: Variant in (alt as Dictionary).get("files", []):
			out.append(String(f))
	return out


## Sonidos sueltos del plano (sin el ambiente «loop» ni los de sfx_alternate).
static func plain_sfx(shot: Dictionary) -> Array[String]:
	var skip: Array[String] = alternate_files(shot)
	var loop_name: String = String(shot.get("loop", ""))
	var out: Array[String] = []
	for s: Variant in shot.get("sfx", []):
		var sfx_name := String(s)
		if sfx_name in skip or sfx_name == loop_name:
			continue
		out.append(sfx_name)
	return out


## Eventos del bloque ordenados por tiempo: {t, kind, name, ...}. kind:
## play (name), stop (name), alternate (files), loop (name, db, fade_s), loop_stop (name, fade_s).
## audio = bloque audio_t056c (nivel y subida del murmullo); cut_s = corte seco de un bucle.
func schedule(audio: Dictionary = {}, cut_s: float = 0.1) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	var loop_on: Dictionary = {}  # bucles de ambiente que suenan
	for k in shots.size():
		var shot: Dictionary = shots[k]
		var s0: float = starts[k]
		var dur: float = float(shot.get("dur_s", 0.0))
		var black_at: float = s0 if String(shot.get("camera", "")).is_empty() else s0 + dur
		var at: Dictionary = shot.get("sfx_at_s", {})
		var tails: Dictionary = shot.get("tail_s", {})
		var prev: Array[String] = []
		var next: Array[String] = []
		if k > 0:
			prev = plain_sfx(shots[k - 1])
		if k + 1 < shots.size():
			next = plain_sfx(shots[k + 1])
		for sfx_name: String in plain_sfx(shot):
			var held: bool = sfx_name.contains(LOOP_MARK) and sfx_name in prev
			if not held:
				var when: Variant = at.get(sfx_name, 0.0)
				for w: Variant in (when if when is Array else [when]):
					var ev: Dictionary = {"t": s0 + float(w), "kind": "play", "name": sfx_name}
					# sfx_trim (v04): solo la cola del clip, la que cabe hasta el corte del tail_s.
					if shot.has("sfx_trim") and tails.has(sfx_name):
						ev["tail_window_s"] = black_at + float(tails[sfx_name]) - float(ev["t"])
					out.append(ev)
			if tails.has(sfx_name):
				out.append({"t": black_at + float(tails[sfx_name]), "kind": "stop", "name": sfx_name})
			elif sfx_name.contains(LOOP_MARK) and not sfx_name in next:
				out.append({"t": s0 + dur, "kind": "stop", "name": sfx_name})
		var alt: Variant = shot.get("sfx_alternate")
		if alt is Dictionary:
			out.append({"t": s0 + float((alt as Dictionary).get("at_s", 0.0)), "kind": "alternate",
					"files": alternate_files(shot), "no_repeat": bool((alt as Dictionary).get("no_repeat", true))})
		# Ambiente del plano.
		var loop_name: String = String(shot.get("loop", ""))
		if not loop_name.is_empty():
			var cfg: Dictionary = audio.get(loop_name, {}) if audio.get(loop_name) is Dictionary else {}
			var db: float = float(shot.get("loop_level_db", cfg.get("level_db", 0.0)))
			var fade_in: float = float(cfg.get("fade_in_s", 0.0)) if not loop_on.has(loop_name) else 0.2
			if shot.has("loop_fade_out_s"):  # Suena desde el corte y baja a cero durante el plano.
				out.append({"t": s0, "kind": "loop", "name": loop_name, "db": db, "fade_s": 0.0})
				out.append({"t": s0, "kind": "loop_stop", "name": loop_name, "fade_s": float(shot["loop_fade_out_s"])})
				loop_on.erase(loop_name)
			else:
				out.append({"t": s0, "kind": "loop", "name": loop_name, "db": db, "fade_s": fade_in})
				loop_on[loop_name] = true
		var stops: Variant = shot.get("loop_stop", {})
		if stops is Dictionary:
			for n: String in stops:
				out.append({"t": s0 + float(stops[n]), "kind": "loop_stop", "name": n, "fade_s": cut_s})
				loop_on.erase(n)
	# sort_custom no es estable: se desempata por orden de inserción (loop antes que loop_stop con el mismo t).
	for i in out.size():
		out[i]["_i"] = i
	out.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		var ta: float = float(a["t"])
		var tb: float = float(b["t"])
		return ta < tb or (ta == tb and int(a["_i"]) < int(b["_i"])))
	for e: Dictionary in out:
		e.erase("_i")
	return out


## Segundo (relativo al plano) en que aparece el tampón: el primer stamp_* de sfx_at_s; 0 si no hay.
static func stamp_at(shot: Dictionary) -> float:
	var at: Dictionary = shot.get("sfx_at_s", {})
	var best: float = -1.0
	for s: Variant in shot.get("sfx", []):
		if String(s).begins_with(STAMP_PREFIX):
			var t: float = float(at.get(String(s), 0.0))
			best = t if best < 0.0 else minf(best, t)
	return maxf(best, 0.0)


## Elige uno de count ficheros sin repetir last (no_repeat). Con uno solo, siempre ese.
static func pick_alternate(count: int, last: int, rng: RandomNumberGenerator, no_repeat: bool = true) -> int:
	if count <= 1:
		return 0
	if not no_repeat or last < 0 or last >= count:
		return rng.randi_range(0, count - 1)
	var i: int = rng.randi_range(0, count - 2)
	return i + 1 if i >= last else i


## Marcador a usar: el pedido si existe; si no, el primero de fallbacks[nombre] (cadena) que exista;
## si ninguno, "" = cámara de juego. exists: Callable(String) -> bool.
static func resolve_marker(marker_name: String, exists: Callable, fallbacks: Dictionary = {}) -> String:
	var seen: Dictionary = {}
	var current: String = marker_name
	while not current.is_empty() and not seen.has(current):
		if exists.call(current):
			return current
		seen[current] = true
		current = String(fallbacks.get(current, ""))
	return ""


## Dolly de A a B (sin zoom): posición lineal y giro por slerp. u en [0, 1].
static func dolly(a: Transform3D, b: Transform3D, u: float) -> Transform3D:
	var k: float = clampf(u, 0.0, 1.0)
	var q: Quaternion = a.basis.get_rotation_quaternion().slerp(b.basis.get_rotation_quaternion(), k)
	return Transform3D(Basis(q), a.origin.lerp(b.origin, k))


## Duración del dolly: dolly_len_m / dolly_speed_mps si vienen; si no, el plano entero.
static func dolly_s(shot: Dictionary) -> float:
	var speed: float = float(shot.get("dolly_speed_mps", 0.0))
	var length: float = float(shot.get("dolly_len_m", 0.0))
	var dur: float = float(shot.get("dur_s", 0.0))
	return minf(length / speed, dur) if speed > 0.0 and length > 0.0 else dur
