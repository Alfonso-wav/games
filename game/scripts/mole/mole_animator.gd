class_name MoleAnimator
extends Node3D
## Interfaz de animación del topo (T-021.E2). Mole solo habla con este nodo: le pide animaciones
## por nombre (los de spec T-003 §14), le pasa la velocidad horizontal y escucha sus marcadores.
## Cada implementación (cuerpo provisional con tweens, AnimationTree del modelo real) hereda de
## esta clase y sobrescribe los métodos. Cambiar de una a otra es cambiar el nodo en mole.tscn.
## Esta base no anima nada: es un animador nulo válido (útil en tests).

## Momento clave de una animación: &"impact" (vara en la losa), &"plant" (bandera clavada),
## &"step_l" / &"step_r" (pie en el suelo). Los tiempos de juego siguen en board.json (spec manda,
## L-006): Mole puede usar los marcadores para sonido o efectos, no para resolver reglas.
@warning_ignore("unused_signal")
signal marker_reached(marker: StringName)
## T-045h: cambia el estado de la máquina (Locomotion, victory, victory_loop, defeat, defeat_loop). Mole lo retransmite a Events.
@warning_ignore("unused_signal")
signal state_changed(state: StringName)

# Nombres de clip de la spec §14 (vinculantes, T-019 §3). Única copia (T-014 F1): Mole y las
# implementaciones los leen de aquí. GDScript no deja redeclararlos en una clase hija.
const ANIM_IDLE: StringName = &"idle"
const ANIM_WALK: StringName = &"walk"
const ANIM_RUN: StringName = &"run"
const ANIM_PROBE: StringName = &"probe"
const ANIM_FLAG: StringName = &"flag"
## T-037.A14oo: gesto del mastil telescopico (12 f) y su recogida (15 f). Solo con mole.flag_v5_enabled; fuera de REQUIRED_CLIPS (sin clip, fallback a flag).
const ANIM_FLAG_V5: StringName = &"flag_v5"
## T-392.1: lanzamiento de bandera (16 f, marcas grab f3 y release f7; spec T-003 v2.7). Fuera de REQUIRED_CLIPS: sin clip, anticipacion procedural.
const ANIM_FLAG_THROW: StringName = &"flag_throw"
const ANIM_UNFLAG: StringName = &"unflag"
## victory → victory_loop y defeat → defeat_loop los encadena el animador (spec §14).
const ANIM_VICTORY: StringName = &"victory"
const ANIM_VICTORY_LOOP: StringName = &"victory_loop"
const ANIM_DEFEAT: StringName = &"defeat"
const ANIM_DEFEAT_LOOP: StringName = &"defeat_loop"
## T-606: asentamiento al frenar (aditivo sobre la locomocion, spec T-599). Fuera de REQUIRED_CLIPS: sin clip no se lanza.
const ANIM_SETTLE: StringName = &"settle"
## Clips que necesita una implementación con clips reales (blink y el olfateo aditivos aparte).
const REQUIRED_CLIPS: Array[StringName] = [ANIM_IDLE, ANIM_WALK, ANIM_RUN, ANIM_PROBE, ANIM_FLAG,
		ANIM_VICTORY, ANIM_VICTORY_LOOP, ANIM_DEFEAT, ANIM_DEFEAT_LOOP]

const MARKER_IMPACT: StringName = &"impact"
const MARKER_PLANT: StringName = &"plant"
## T-037.A14oo: marcas de flag_v5 (collar f2, banner f3, plant f4, release f5) y unflag (grab f3, stow f13). Van a Events.mole_marker.
const MARKER_COLLAR: StringName = &"collar"
const MARKER_BANNER: StringName = &"banner"
const MARKER_RELEASE: StringName = &"release"
const MARKER_GRAB: StringName = &"grab"
const MARKER_STOW: StringName = &"stow"
const MARKER_STEP_L: StringName = &"step_l"
const MARKER_STEP_R: StringName = &"step_r"
## Spec 2.0 V.3: la pierna mala empieza a arrastrar (animation.<clip>_drag_start_frame). No es paso.
const MARKER_DRAG: StringName = &"drag"
## T-037.A6g: la vara apoya (animation.<clip>_stick_plant_frame). Mole emite footstep(&"cane"). No es paso.
const MARKER_STICK_PLANT: StringName = &"stick_plant"
## T-037.A14r: golpe de vara del clip victory (animation.victory_hit_frames). El animador lo retransmite en Events.mole_marker.
const MARKER_VICTORY_HIT: StringName = &"victory_hit"

## Raíz visual que anima esta implementación: en mole.tscn, Visual/Pivot (padre del modelo). Vive en la
## base para que cambiar de implementación en E8 sea solo cambiar el script del nodo: el placeholder
## mueve este nodo y MoleAnimatorTree busca debajo el AnimationPlayer del modelo (T-014b).
@export var target: Node3D


## Reproduce la animación por nombre desde el principio. Mole la llama solo al cambiar de
## animación o al repetir una acción (probe, flag).
func play(_anim: StringName) -> void:
	pass


## Duración en segundos de la animación (0 si es de bucle o no existe).
func get_length(_anim: StringName) -> float:
	return 0.0


## T-284: play() y congelado en la marca. El respaldo sin árbol no tiene pose que congelar: solo reproduce.
func play_frozen(anim: StringName, _marker: StringName) -> void:
	play(anim)


## T-274: congela la pose visible tal cual está (Orox no cae al perder). play() o snap_to_rest() la sueltan.
func freeze_pose() -> void:
	pass


## Pose de reposo (board_reset). Con animation.reset_xfade_s = 0 (spec §14), sin transición.
func snap_to_rest() -> void:
	pass


## Velocidad horizontal real del topo en m/s, cada frame de física (0 en reposo). La
## implementación decide cómo convertirla en ritmo de animación.
func set_locomotion_speed(_speed_mps: float) -> void:
	pass


## T-049p2: true si la implementación puede reproducir este clip (los de la spec siempre). Los clips de
## cine que no son de la spec (cine_lying) solo existen si el glb los trae; el director lo pregunta aquí
## antes de caer a clip_fallback.
func has_clip(anim: StringName) -> bool:
	return anim in REQUIRED_CLIPS


## true si emite marker_reached(step_l / step_r) desde sus clips (T-014 F2). Si no, Mole da los
## pasos con su respaldo por distancia (spec §6.5). Lo declara cada implementación: no hay
## interruptor en la escena que se pueda olvidar.
func emits_step_markers() -> bool:
	return false


## true si emite marker_reached(stick_plant): entonces el golpe de la vara sale en ese frame y no
## junto a step_bad (T-037.A6g).
func emits_cane_marker() -> bool:
	return false


## T-606: lanza el asentamiento con peso w. true si lo lanzo. La base no anima: false.
func play_settle(_weight: float) -> bool:
	return false


## T-606: cancela el asentamiento con fundido (FADE_OUT).
func cancel_settle() -> void:
	pass


func is_settle_active() -> bool:
	return false


static func is_step_marker(marker: StringName) -> bool:
	return marker == MARKER_STEP_L or marker == MARKER_STEP_R
