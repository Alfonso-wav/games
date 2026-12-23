class_name FlagThrowMath
extends RefCounted
## T-392.1 (spec T-003 §T.8): matemática pura del lanzamiento de bandera. Sin nodos, testeable.
## Arco balístico con tiempo de vuelo fijado por la distancia y gravedad que da la altura de vértice pedida.


## Vuelo según la distancia: min_s hasta near_m, max_s desde far_m, lineal entre medias (spec T.8).
static func flight_time(dist_m: float, near_m: float, far_m: float, min_s: float, max_s: float) -> float:
	if far_m <= near_m:
		return min_s
	return lerpf(min_s, max_s, clampf(inverse_lerp(near_m, far_m, dist_m), 0.0, 1.0))


## Gravedad para que el vértice quede apex_m sobre la salida y el arco caiga dy metros en t_s.
## Sale de vy0 = dy/T + g·T/2 y vy0² = 2·g·h: raíz mayor (vértice después de soltar).
static func gravity_for_apex(dy: float, apex_m: float, t_s: float) -> float:
	var t: float = maxf(t_s, 0.01)
	var h: float = maxf(apex_m, 0.01)
	var b: float = 2.0 * h - dy
	var disc: float = maxf(b * b - dy * dy, 0.0)
	return (b + sqrt(disc)) / (t * t * 0.5)


## Velocidad inicial para ir de a a b en t_s con gravedad g (eje Y arriba).
static func launch_velocity(a: Vector3, b: Vector3, g: float, t_s: float) -> Vector3:
	var t: float = maxf(t_s, 0.001)
	var d: Vector3 = b - a
	return Vector3(d.x / t, (d.y + 0.5 * g * t * t) / t, d.z / t)


static func point(a: Vector3, v0: Vector3, g: float, t: float) -> Vector3:
	return a + v0 * t + Vector3(0.0, -0.5 * g * t * t, 0.0)


static func velocity(v0: Vector3, g: float, t: float) -> Vector3:
	return v0 + Vector3(0.0, -g * t, 0.0)


## Orientación en vuelo: punta (base del mástil, -Y local) por delante según la velocidad; giro spin_rad
## sobre el eje largo. Pivote del proyectil = base del mástil.
static func flight_basis(vel: Vector3, spin_rad: float) -> Basis:
	if vel.length_squared() < 1e-8:
		return Basis.IDENTITY
	var y: Vector3 = -vel.normalized()
	var ref: Vector3 = Vector3.RIGHT if absf(y.dot(Vector3.RIGHT)) < 0.95 else Vector3.FORWARD
	var x: Vector3 = y.cross(ref).normalized()
	var z: Vector3 = x.cross(y).normalized()
	return Basis(x, y, z).orthonormalized() * Basis(Vector3.UP, spin_rad)


## Vibración amortiguada (en grados): amp·e^(-ζωt)·cos(ω√(1-ζ²)t), con ω = 2π·hz. Tras dur_s vale 0.
static func wobble_deg(t: float, amp_deg: float, hz: float, zeta: float, dur_s: float) -> float:
	if t < 0.0 or t >= dur_s:
		return 0.0
	var w: float = TAU * hz
	var z: float = clampf(zeta, 0.0, 0.99)
	var env: float = exp(-z * w * t) * (1.0 - smoothstep(dur_s * 0.75, dur_s, t))
	return amp_deg * env * cos(w * sqrt(1.0 - z * z) * t)


## Hundimiento en la losa tras el impacto (0 → sink_m en sink_s, suave).
static func sink(t: float, sink_m: float, sink_s: float) -> float:
	if sink_s <= 0.0:
		return sink_m
	return sink_m * smoothstep(0.0, 1.0, clampf(t / sink_s, 0.0, 1.0))


## Pose de la bandera clavada: inclinada (rest + vibración) sobre el eje horizontal perpendicular al tiro.
## tilt_deg > 0 = punta hacia Tento (lado de procedencia, -throw_dir); rotar +θ sobre UP×dir llevaba Y hacia dir (T-514).
static func planted_basis(throw_dir: Vector3, tilt_deg: float) -> Basis:
	var flat := Vector3(throw_dir.x, 0.0, throw_dir.z)
	if flat.length_squared() < 1e-8:
		return Basis.IDENTITY
	var axis: Vector3 = Vector3.UP.cross(flat.normalized()).normalized()
	return Basis(axis, -deg_to_rad(tilt_deg))


## Punto de clavado: centro de la losa con un desvío determinista por casilla (imperfección, ≤ jitter_m).
static func landing(center: Vector3, cell: Vector2i, jitter_m: float) -> Vector3:
	if jitter_m <= 0.0:
		return center
	var h: int = absi(hash(cell))
	var ang: float = float(h % 360) * PI / 180.0
	var r: float = jitter_m * float((h / 360) % 100) / 100.0
	return center + Vector3(cos(ang) * r, 0.0, sin(ang) * r)
