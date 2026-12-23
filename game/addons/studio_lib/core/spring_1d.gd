class_name Spring1D
extends RefCounted
## Muelle amortiguado 1D en forma cerrada (T-517, receta R2 de T-506; idea de Ryan Juckett,
## https://www.ryanjuckett.com/damped-springs/, derivación propia). En cada paso resuelve la
## ecuación x'' = -2ζω x' - ω² (x - target) de forma exacta para el delta dado: el resultado
## no depende del framerate y no explota con deltas grandes (a diferencia de Euler).
## ζ = 1 críticamente amortiguado (llega sin pasarse), ζ < 1 rebota, ζ > 1 llega más lento.
##
## Uso: var s := Spring1D.new(0.0, 20.0, 1.0); s.target = deg; rotation.x = deg_to_rad(s.step(delta))
## Reentrada: reset(valor) en el mismo frame que el teletransporte o reinicio.

## Margen alrededor de ζ = 1 en el que se usa la fórmula crítica (evita dividir por ~0).
const CRITICAL_EPSILON: float = 1e-4

## Valor al que tiende el muelle.
var target: float = 0.0
## ω en rad/s (rigidez). 15–25 para un cabeceo con peso; mayor = más rápido.
var angular_frequency: float = 20.0
## ζ (amortiguamiento). 1 = crítico; se recorta a >= 0.
var damping_ratio: float = 1.0
## Posición actual (lectura; para fijarla usa reset()).
var value: float = 0.0
## Velocidad actual en unidades/s.
var velocity: float = 0.0


func _init(initial_value: float = 0.0, omega: float = 20.0, zeta: float = 1.0) -> void:
	angular_frequency = omega
	damping_ratio = zeta
	target = initial_value
	value = initial_value
	velocity = 0.0


## Avanza delta segundos y devuelve el valor nuevo. delta <= 0 no cambia nada.
func step(delta: float) -> float:
	if delta <= 0.0:
		return value
	var omega: float = angular_frequency
	if omega <= 0.0:
		value += velocity * delta
		return value
	var zeta: float = maxf(damping_ratio, 0.0)
	var p: float = value - target
	var v: float = velocity
	var t: float = delta
	if absf(zeta - 1.0) < CRITICAL_EPSILON:
		# x(t) = (p + (v + ωp) t) e^(-ωt)
		var e: float = exp(-omega * t)
		value = (p + (v + omega * p) * t) * e + target
		velocity = (v - omega * t * (v + omega * p)) * e
	elif zeta < 1.0:
		var wd: float = omega * sqrt(1.0 - zeta * zeta)
		var a: float = exp(-omega * zeta * t)
		var c2: float = (v + omega * zeta * p) / wd
		var cs: float = cos(wd * t)
		var sn: float = sin(wd * t)
		value = a * (p * cs + c2 * sn) + target
		velocity = a * ((c2 * wd - omega * zeta * p) * cs - (p * wd + omega * zeta * c2) * sn)
	else:
		var root: float = omega * sqrt(zeta * zeta - 1.0)
		var z1: float = -omega * zeta - root
		var z2: float = -omega * zeta + root
		var e1: float = exp(z1 * t)
		var e2: float = exp(z2 * t)
		var c1: float = (v - p * z2) / (z1 - z2)
		var c2: float = p - c1
		value = c1 * e1 + c2 * e2 + target
		velocity = c1 * z1 * e1 + c2 * z2 * e2
	return value


## Fija posición y velocidad (reentrada sin saltos). No toca target, ω ni ζ.
func reset(new_value: float, new_velocity: float = 0.0) -> void:
	value = new_value
	velocity = new_velocity
