class_name PressureCalc
extends RefCounted
## T-056 (spec T-003 V.13): fórmulas puras de la presión del sonido adaptativo. Sin Nodes, sin Events,
## sin AudioServer: todo entra por parámetro y se prueba sin escena (tests/core/test_pressure_calc.gd).
## Datos: board.json > audio_pressure. Lo usa PressureMeter (hijo de Audio).
##
## Regla de oro: solo información que el jugador ya ve. El riesgo se calcula sobre una View que no da
## acceso a las minas por construcción: estado visible, número de las abiertas y vecinas.

## Estados visibles de una losa en la View (no son los de BoardModel.CellState).
const COVERED: int = 0
const OPEN: int = 1
const FLAGGED: int = 2


## Vista de solo lo visible del tablero. Quien la construye decide de dónde sale cada dato; las
## fórmulas solo pueden preguntar esto.
class View:
	extends RefCounted
	## func(cell: Vector2i) -> int: COVERED, OPEN o FLAGGED.
	var state_of: Callable
	## func(cell: Vector2i) -> int. Solo se llama con losas OPEN.
	var number_of: Callable
	## func(cell: Vector2i) -> Array[Vector2i]: vecinas dentro del tablero.
	var neighbors_of: Callable
	## Todas las celdas del tablero.
	var all_cells: Array[Vector2i] = []
	## Minas totales de las reglas (15): dato público, no dice dónde están.
	var mine_count: int = 0


## Probabilidad local (sin normalizar, 0..1) de que la losa objetivo sea mina, solo con lo visible.
## Objetivo abierto o con baliza: 0. Para cada vecina abierta k: (n_k − balizas_k) / tapadas_sin_baliza_k;
## manda el máximo. Sin vecinas abiertas: (minas − balizas) / tapadas_sin_baliza de todo el tablero.
static func risk_for_cell(view: View, cell: Vector2i) -> float:
	if int(view.state_of.call(cell)) != COVERED:
		return 0.0
	var best: float = 0.0
	var any_open: bool = false
	for k: Vector2i in view.neighbors_of.call(cell):
		if int(view.state_of.call(k)) != OPEN:
			continue
		any_open = true
		var flags: int = 0
		var covered: int = 0
		for j: Vector2i in view.neighbors_of.call(k):
			match int(view.state_of.call(j)):
				FLAGGED:
					flags += 1
				COVERED:
					covered += 1
		if covered <= 0:
			continue
		best = maxf(best, float(int(view.number_of.call(k)) - flags) / float(covered))
	if not any_open:
		var total_flags: int = 0
		var total_covered: int = 0
		for c: Vector2i in view.all_cells:
			match int(view.state_of.call(c)):
				FLAGGED:
					total_flags += 1
				COVERED:
					total_covered += 1
		if total_covered <= 0:
			return 0.0
		best = float(view.mine_count - total_flags) / float(total_covered)
	return clampf(best, 0.0, 1.0)


static func risk_norm(p: float, ref_p: float) -> float:
	if ref_p <= 0.0:
		return 0.0
	return clampf(p / ref_p, 0.0, 1.0)


## Número de la losa abierta bajo Tento (0 si no hay número): min(n, cap) / cap.
static func number_here(n: int, cap: int) -> float:
	if cap <= 0:
		return 0.0
	return clampf(float(mini(n, cap)) / float(cap), 0.0, 1.0)


static func hesitate(idle_s: float, full_s: float) -> float:
	if full_s <= 0.0:
		return 0.0
	return clampf(idle_s / full_s, 0.0, 1.0)


## (abiertas / seguras) ^ exponent: crece despacio y aprieta al final.
static func progress(open_safe: int, safe_total: int, exponent: float) -> float:
	if safe_total <= 0:
		return 0.0
	return pow(clampf(float(open_safe) / float(safe_total), 0.0, 1.0), exponent)


static func streak(count: int, cap: int) -> float:
	if cap <= 0:
		return 0.0
	return clampf(float(mini(count, cap)) / float(cap), 0.0, 1.0)


## Suma de los pesos numéricos; ignora las claves de nota («_note»).
static func weights_sum(weights: Dictionary) -> float:
	var total: float = 0.0
	for key: Variant in weights:
		if String(key).begins_with("_"):
			continue
		var value: Variant = weights[key]
		if value is float or value is int:
			total += float(value)
	return total


## Σ peso × entrada, con suelo risk × floor_factor. inputs y weights comparten claves
## (risk, number_here, hesitate, progress, streak); las que falten valen 0.
static func weighted_sum(inputs: Dictionary, weights: Dictionary) -> float:
	var total: float = 0.0
	for key: Variant in inputs:
		var w: Variant = weights.get(key, 0.0)
		if w is float or w is int:
			total += float(w) * float(inputs[key])
	return total


static func target(inputs: Dictionary, weights: Dictionary, floor_factor: float) -> float:
	var risk: float = float(inputs.get("risk", 0.0))
	return clampf(maxf(weighted_sum(inputs, weights), risk * floor_factor), 0.0, 1.0)


## Un paso de suavizado (dt s): exponencial (attack_s al subir, release_s al bajar) y límite de pendiente
## (max_rise / max_fall por segundo). Manda el más lento. max_fall <= 0 = sin límite de caída (victoria).
static func smooth(current: float, goal: float, dt: float, attack_s: float, release_s: float,
		max_rise: float, max_fall: float) -> float:
	var tau: float = attack_s if goal > current else release_s
	var expo: float = goal
	if tau > 0.0:
		expo = current + (goal - current) * (1.0 - exp(-dt / tau))
	var low: float = current - max_fall * dt if max_fall > 0.0 else -INF
	var high: float = current + max_rise * dt if max_rise > 0.0 else INF
	return clampf(clampf(expo, low, high), 0.0, 1.0)


## Ganancia de una capa: mute_db por debajo de fade_from, level_db desde fade_to, lineal en dB entre medias.
## fade_from == fade_to es un escalón (L0: siempre a su nivel).
static func layer_db(pressure: float, fade_from: float, fade_to: float, level_db: float, mute_db: float) -> float:
	if fade_to <= fade_from:
		return level_db if pressure >= fade_to else mute_db
	var t: float = clampf((pressure - fade_from) / (fade_to - fade_from), 0.0, 1.0)
	return lerpf(mute_db, level_db, t)


## Corte del paso bajo: min_hz × (max_hz / min_hz) ^ pressure.
static func lowpass_hz(pressure: float, min_hz: float, max_hz: float) -> float:
	if min_hz <= 0.0:
		return max_hz
	return min_hz * pow(max_hz / min_hz, clampf(pressure, 0.0, 1.0))
