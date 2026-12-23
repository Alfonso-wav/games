class_name MoleGait
extends RefCounted
## Cuentas puras de la mezcla de locomoción del topo (spec T-003 §6.5, L-015, L-017). Sin nodos:
## MoleAnimatorTree la rellena desde board.json y las longitudes reales de los clips, y aplica el
## resultado a su AnimationTree. Velocidades en m/s, longitudes en s.
##
## Dos datos distintos por clip (L-017):
## - punto del BlendSpace1D (walk_point / run_point): velocidad de juego en que el clip pesa 1;
## - velocidad de autor (walk_author / run_author): la que lleva dibujada el clip (paso / ciclo).
## Con los clips propios de la spec coinciden (1,2 y 3,0). Con clips de librería no: UAL provisional
## walk ≈ 0,33 y Jog_Fwd ≈ 1,95 (A12a §7).

const MIN_SPAN_MPS: float = 0.001

## Por debajo, reposo (idle puro, escala 1).
var rest_speed: float = 0.1
## T-624.3 (S2): a partir de esta velocidad el peso de la marcha frente a idle es 1 (entre rest_speed y aqui, lineal).
## Antes era v / walk_point: el pie apoyado salia a ~v^2/walk_point y patinaba entre 0,2 y 0,5 m/s.
var move_full_speed: float = 0.15
var walk_point: float = 1.2
var run_point: float = 3.0
var walk_author: float = 1.2
var run_author: float = 3.0
## Longitud real de cada clip (el ciclo que usa el motor, L-015).
var walk_length: float = 0.600
var run_length: float = 0.333


## Desde board.json. Las longitudes se ponen después con las de los clips reales.
static func from_config(config: GameConfig) -> MoleGait:
	var gait := MoleGait.new()
	gait.rest_speed = config.get_float("character", "rest_speed_threshold_mps", gait.rest_speed)
	gait.walk_point = config.walk_anim_speed_mps
	gait.run_point = config.run_anim_speed_mps
	gait.walk_author = config.walk_clip_author_speed_mps
	gait.run_author = config.run_clip_author_speed_mps
	var fps: float = float(config.get_int("animation", "fps", 30))
	gait.walk_length = float(config.get_int("animation", "walk_cycle_frames", 18)) / fps
	gait.run_length = float(config.get_int("animation", "run_cycle_frames", 10)) / fps
	return gait


## Posición en el BlendSpace1D: la velocidad, limitada a [walk_point, run_point].
func blend_position(speed: float) -> float:
	return clampf(speed, walk_point, run_point)


## Peso de run en la mezcla walk/run (0 = walk puro, 1 = run puro). Protegido si diseño iguala los
## dos puntos (T-014 F4).
func run_weight(speed: float) -> float:
	return clampf((speed - walk_point) / maxf(run_point - walk_point, MIN_SPAN_MPS), 0.0, 1.0)


## Peso de la marcha frente a idle (Blend2): 0 en reposo, lineal hasta move_full_speed y 1 desde ahi
## (con TimeScale = v / walk_author el pie apoyado sigue a v; T-624.3).
func move_amount(speed: float) -> float:
	if speed <= rest_speed:
		return 0.0
	var full: float = clampf(move_full_speed, rest_speed + MIN_SPAN_MPS, maxf(walk_point, rest_speed + MIN_SPAN_MPS))
	return clampf((speed - rest_speed) / (full - rest_speed), 0.0, 1.0)


## Escala de tiempo de walk/run para que los pies no patinen: v_real / v_dibujada, con
## v_dibujada = distancia por ciclo de la mezcla / ciclo de la mezcla. El ciclo es el que usa el motor
## con CYCLIC_MUTABLE (media de longitudes ponderada); la distancia por ciclo, la media ponderada de
## v_autor × longitud. Por debajo de walk_point: v / walk_author. En reposo: 1.
func time_scale(speed: float) -> float:
	if speed <= rest_speed:
		return 1.0
	if speed < walk_point:
		return speed / maxf(walk_author, MIN_SPAN_MPS)
	var weight: float = run_weight(speed)
	var cycle: float = lerpf(walk_length, run_length, weight)
	var distance: float = lerpf(walk_author * walk_length, run_author * run_length, weight)
	return speed * cycle / maxf(distance, MIN_SPAN_MPS)


## Segundos que tarda la mezcla en cruzar de reposo a run puro (y de vuelta) con la aceleración y la
## deceleración de Mole. El animador no suaviza nada: la mezcla sigue a la velocidad en el mismo frame,
## así que la transición más larga dentro de Locomotion es la de la velocidad (spec §14: ≤ 0,15 s).
static func full_transition_s(config: GameConfig) -> float:
	var accel: float = config.get_float("character", "acceleration_mps2", 20.0)
	var decel: float = config.get_float("character", "deceleration_mps2", 30.0)
	return config.run_anim_speed_mps / maxf(minf(accel, decel), MIN_SPAN_MPS)
