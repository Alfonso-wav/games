@tool
extends McpTestSuite
## Spring1D (studio_lib, T-517): receta R2 de T-506. Valida la derivación de ζ = 1 contra la
## solución analítica, que no se pasa del objetivo, que no depende del framerate (60 frente a
## 144 Hz), que aguanta deltas grandes y que reset() deja el muelle como recién creado.

const OMEGA := 20.0
const TARGET := 10.0
const FRAMERATE_TOL := 1e-6


func suite_name() -> String:
	return "spring_1d"


func _run(spring: Spring1D, hz: float, seconds: float) -> void:
	var n: int = roundi(hz * seconds)
	for i: int in n:
		spring.step(1.0 / hz)


func test_critical_converges_without_overshoot() -> void:
	var s := Spring1D.new(0.0, OMEGA, 1.0)
	s.target = TARGET
	var prev: float = s.value
	for i: int in 120:  # 2 s a 60 Hz
		var x: float = s.step(1.0 / 60.0)
		assert_true(x >= prev - 1e-12, "monótono: frame %d %f < %f" % [i, x, prev])
		assert_true(x <= TARGET + 1e-9, "sin sobrepasar: frame %d x=%f" % [i, x])
		prev = x
	assert_true(absf(s.value - TARGET) < 1e-3, "converge: x=%f" % s.value)
	assert_true(absf(s.velocity) < 1e-2, "se para: v=%f" % s.velocity)


func test_critical_matches_analytic_solution() -> void:
	# Desde x0 = 0, v0 = 0 hacia T: x(t) = T - T(1 + ωt)e^(-ωt), v(t) = T ω² t e^(-ωt).
	var s := Spring1D.new(0.0, OMEGA, 1.0)
	s.target = TARGET
	var t: float = 0.0
	for i: int in 60:
		s.step(1.0 / 60.0)
		t += 1.0 / 60.0
		var e: float = exp(-OMEGA * t)
		var x_ref: float = TARGET - TARGET * (1.0 + OMEGA * t) * e
		var v_ref: float = TARGET * OMEGA * OMEGA * t * e
		assert_true(absf(s.value - x_ref) < 1e-9, "x(%f)=%f ref %f" % [t, s.value, x_ref])
		assert_true(absf(s.velocity - v_ref) < 1e-7, "v(%f)=%f ref %f" % [t, s.velocity, v_ref])


func test_framerate_independent_all_regimes() -> void:
	for zeta: float in [1.0, 0.4, 2.5]:
		var a := Spring1D.new(-3.0, OMEGA, zeta)
		var b := Spring1D.new(-3.0, OMEGA, zeta)
		a.reset(-3.0, 15.0)
		b.reset(-3.0, 15.0)
		a.target = TARGET
		b.target = TARGET
		_run(a, 60.0, 0.5)
		_run(b, 144.0, 0.5)
		assert_true(absf(a.value - b.value) < FRAMERATE_TOL, "ζ=%f x 0,5 s: %f vs %f" % [zeta, a.value, b.value])
		assert_true(absf(a.velocity - b.velocity) < FRAMERATE_TOL * 100.0, "ζ=%f v 0,5 s" % zeta)
		# Cambio de objetivo a mitad (como el cabeceo al frenar) y otro medio segundo.
		a.target = -TARGET
		b.target = -TARGET
		_run(a, 60.0, 0.5)
		_run(b, 144.0, 0.5)
		assert_true(absf(a.value - b.value) < FRAMERATE_TOL, "ζ=%f x 1 s: %f vs %f" % [zeta, a.value, b.value])


func test_large_delta_is_stable() -> void:
	for zeta: float in [1.0, 0.4, 2.5]:
		var s := Spring1D.new(0.0, OMEGA, zeta)
		s.target = TARGET
		var x: float = s.step(10.0)
		assert_true(is_finite(x) and is_finite(s.velocity), "ζ=%f finito tras 10 s" % zeta)
		assert_true(absf(x - TARGET) < 1e-6, "ζ=%f asentado tras 10 s: %f" % [zeta, x])
		s.step(1e6)
		assert_true(is_finite(s.value) and is_finite(s.velocity), "ζ=%f finito tras 1e6 s" % zeta)
	# Un paso de 0,5 s equivale a 30 de 1/60 (la forma cerrada encadena exacta).
	var one := Spring1D.new(0.0, OMEGA, 1.0)
	var many := Spring1D.new(0.0, OMEGA, 1.0)
	one.target = TARGET
	many.target = TARGET
	one.step(0.5)
	_run(many, 60.0, 0.5)
	assert_true(absf(one.value - many.value) < FRAMERATE_TOL, "1 paso vs 30: %f vs %f" % [one.value, many.value])


func test_regimes_behave() -> void:
	var under := Spring1D.new(0.0, OMEGA, 0.4)
	var over := Spring1D.new(0.0, OMEGA, 2.5)
	var crit := Spring1D.new(0.0, OMEGA, 1.0)
	var peak: float = 0.0
	for s: Spring1D in [under, over, crit]:
		s.target = TARGET
	for i: int in 60:
		peak = maxf(peak, under.step(1.0 / 60.0))
		assert_true(over.step(1.0 / 60.0) <= TARGET + 1e-9, "ζ>1 no se pasa")
		crit.step(1.0 / 60.0)
		assert_true(over.value <= crit.value + 1e-9, "ζ>1 va por detrás del crítico")
	assert_true(peak > TARGET, "ζ<1 rebota: pico %f" % peak)


func test_reset_is_reentrant() -> void:
	var s := Spring1D.new(0.0, OMEGA, 1.0)
	for round_i: int in 3:
		var goal: float = TARGET if round_i % 2 == 0 else -TARGET  # cada ronda arranca lejos
		s.target = goal
		_run(s, 60.0, 0.1)  # a medio camino, con velocidad
		assert_true(absf(s.velocity) > 1.0, "ronda %d: en movimiento antes del reset" % round_i)
		s.reset(3.0)
		assert_eq(s.value, 3.0, "reset fija el valor")
		assert_eq(s.velocity, 0.0, "reset anula la velocidad")
		assert_eq(s.target, goal, "reset no toca el objetivo")
		var fresh := Spring1D.new(3.0, OMEGA, 1.0)
		fresh.target = goal
		for i: int in 30:
			s.step(1.0 / 60.0)
			fresh.step(1.0 / 60.0)
		assert_true(absf(s.value - fresh.value) < 1e-12, "ronda %d: igual que uno nuevo" % round_i)
		assert_true(absf(s.velocity - fresh.velocity) < 1e-12, "ronda %d: misma velocidad" % round_i)
	s.reset(-1.0, 4.0)
	assert_eq(s.velocity, 4.0, "reset admite velocidad inicial")


func test_zero_or_negative_delta_is_noop() -> void:
	var s := Spring1D.new(2.0, OMEGA, 1.0)
	s.target = TARGET
	assert_eq(s.step(0.0), 2.0, "delta 0 no mueve")
	assert_eq(s.step(-0.1), 2.0, "delta negativo no mueve")
	assert_eq(s.velocity, 0.0, "ni cambia la velocidad")
