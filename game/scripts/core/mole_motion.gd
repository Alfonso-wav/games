class_name MoleMotion
extends RefCounted
## Cuentas puras del movimiento del topo (spec T-003 §6.1, §6.3 y §6.4). Sin nodos ni Input:
## Mole le pasa los valores leídos y aplica el resultado. Rumbos en grados, horario desde el norte.

## Margen de magnitud_for_ratio sobre la zona muerta y el umbral de solo girar (no es un ajuste).
const MAGNITUDE_EPSILON: float = 0.0001


## Dirección en el mundo (plano XZ, sin normalizar) relativa a la cámara (spec §6.1).
## input: x = derecha, y = adelante. camera_yaw_deg: rumbo de la cámara.
static func move_direction(input: Vector2, camera_yaw_deg: float) -> Vector3:
	var r: float = deg_to_rad(camera_yaw_deg)
	var forward := Vector3(sin(r), 0.0, -cos(r))
	var right := Vector3(cos(r), 0.0, sin(r))
	return forward * input.y + right * input.x


## Fracción de la velocidad máxima según la magnitud de la entrada (spec §6.4).
## Teclado (m = 1) -> 1. Mando: ≤ deadzone -> 0; ≤ turn_only_max -> 0 (solo gira);
## por encima, lerp(min_walk_ratio, 1, (m − turn_only_max) / (1 − turn_only_max)).
static func speed_ratio(magnitude: float, deadzone: float, turn_only_max: float, min_walk_ratio: float) -> float:
	if magnitude <= deadzone or magnitude <= turn_only_max:
		return 0.0
	var span: float = maxf(1.0 - turn_only_max, 0.0001)
	return lerpf(min_walk_ratio, 1.0, clampf((magnitude - turn_only_max) / span, 0.0, 1.0))


## Inversa de speed_ratio (revisión T-021.E15 B4): magnitud del mando que da ratio. ratio ≤ 0 -> 0.
## Como speed_ratio devuelve 0 en m = turn_only_max (y en la zona muerta), la magnitud se queda
## MAGNITUDE_EPSILON por encima de los dos límites; el error de ratio es de ese orden.
static func magnitude_for_ratio(ratio: float, deadzone: float, turn_only_max: float, min_walk_ratio: float) -> float:
	if ratio <= 0.0:
		return 0.0
	var t: float = (clampf(ratio, min_walk_ratio, 1.0) - min_walk_ratio) / maxf(1.0 - min_walk_ratio, 0.0001)
	var magnitude: float = turn_only_max + t * (1.0 - turn_only_max)
	return clampf(maxf(magnitude, maxf(deadzone, turn_only_max) + MAGNITUDE_EPSILON), 0.0, 1.0)


## Acerca la velocidad horizontal a la objetivo: acelera hacia una objetivo no nula y frena
## con la deceleración cuando la objetivo es cero (spec §6.4).
static func approach_velocity(current: Vector2, target: Vector2, acceleration: float, deceleration: float, delta: float) -> Vector2:
	var rate: float = acceleration if target.length_squared() > 0.0 else deceleration
	return current.move_toward(target, rate * delta)


## Gira current hacia target por el camino más corto, como mucho max_step grados (spec §6.3).
## Devuelve un rumbo en [0, 360).
static func turn_toward_deg(current: float, target: float, max_step: float) -> float:
	var diff: float = angle_difference_deg(current, target)
	if absf(diff) <= max_step:
		return fposmod(target, 360.0)
	return fposmod(current + signf(diff) * max_step, 360.0)


## Diferencia envuelta a [−180, 180] de from a to, en grados.
static func angle_difference_deg(from: float, to: float) -> float:
	return rad_to_deg(angle_difference(deg_to_rad(from), deg_to_rad(to)))


## Empujón de raíz de probe/flag (T-037.A14i). Avance acumulado en [0, 1] con ease-out cuadrático.
static func push_progress(elapsed_s: float, duration_s: float) -> float:
	if duration_s <= 0.0:
		return 1.0
	var t: float = clampf(elapsed_s / duration_s, 0.0, 1.0)
	return 1.0 - (1.0 - t) * (1.0 - t)


## Distancia que cabe avanzar desde pos (XZ) en dir (XZ, unitaria) sin salir de la casilla de centro
## cell_center y lado tile. margin_m deja un respiro al borde para que world_to_cell no cambie.
static func cell_room(pos: Vector2, dir: Vector2, cell_center: Vector2, tile: float, margin_m: float = 0.01) -> float:
	var room: float = INF
	var half: float = tile * 0.5 - margin_m
	for axis in 2:
		var d: float = dir[axis]
		if absf(d) < MAGNITUDE_EPSILON:
			continue
		var offset: float = pos[axis] - cell_center[axis]
		var limit: float = (half - offset) / d if d > 0.0 else (-half - offset) / d
		room = minf(room, limit)
	return maxf(room, 0.0)


## Distancia de la punta a la casilla actual que fija el empujón (spec V.9: 1,05 m de borde + 0,05 m).
const PUSH_TIP_TARGET_M: float = 1.10


## Sectores diagonales (NE, SE, SW, NW): impares (T-037.A14n).
static func is_diagonal_sector(sector: int) -> bool:
	return posmod(sector, 2) == 1


## Empujón dinámico (T-037.A14i): lo que falta para que la punta (along + reach) llegue a margin_m dentro
## de la losa cuyo borde cercano está a near_m del centro de la casilla. Entre min_m y max_m.
static func dynamic_push(along_m: float, reach_m: float, near_m: float, margin_m: float, min_m: float, max_m: float) -> float:
	return clampf(near_m + margin_m - reach_m - along_m, min_m, maxf(max_m, min_m))


## Duración del empujón: la base para el mínimo, más larga en proporción, hasta max_s.
static func push_duration(push_m: float, min_m: float, base_s: float, max_s: float) -> float:
	if min_m <= 0.0:
		return base_s
	return clampf(base_s * push_m / min_m, base_s, maxf(max_s, base_s))


# --- Flag v5 (T-037.A14mm, plan A14kk opcion B) -------------------------------------------

## Frente final del giro en sitio: f = (d.z, -d.x) en XZ (Vector2 x=X, y=Z). La losa d queda a la derecha.
static func flag_front(d: Vector2) -> Vector2:
	return Vector2(d.y, -d.x)


## Base del mastil: raiz + derecha * lateral + frente * forward. La derecha de Tento es d.
static func flag_mast_pos(root: Vector2, d: Vector2, lateral_m: float, forward_m: float) -> Vector2:
	return root + d * lateral_m + flag_front(d) * forward_m


## Punto de pie para plantar: stand_dist antes del centro de la losa marcada.
static func flag_stand_point(target_center: Vector2, d: Vector2, stand_dist_m: float) -> Vector2:
	return target_center - d * stand_dist_m


## Punto de pie para recoger: el mastil guardado cae a lateral/forward de la raiz.
static func flag_stand_from_mast(mast: Vector2, d: Vector2, lateral_m: float, forward_m: float) -> Vector2:
	return mast - d * lateral_m - flag_front(d) * forward_m


## Empuje hacia stand a lo largo de d: 0 si ya esta (o pasado) o falta menos de min_m; tope max_m.
static func flag_push_m(pos: Vector2, stand: Vector2, d: Vector2, max_m: float, min_m: float = 0.10) -> float:
	var need: float = (stand - pos).dot(d)
	if need < min_m:
		return 0.0
	return minf(need, max_m)


## Duracion proporcional: max_s para max_m.
static func flag_push_duration(push_m: float, max_m: float, max_s: float) -> float:
	if max_m <= 0.0 or push_m <= 0.0:
		return 0.0
	return max_s * clampf(push_m / max_m, 0.0, 1.0)
