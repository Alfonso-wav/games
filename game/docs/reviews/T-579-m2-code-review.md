# T-579 — Revisión de código en bloque, hito M2

Revisor: Fernando (gameplay-programmer). Solo lectura. Resultado de `tools/godot/run_tests_headless.ps1`: `passed=441 failed=0 skipped=0 load_fail=0`.

**Veredicto: Aprobado con cambios menores.** Sin bloqueantes. Una importante (set_cine_control) recomendable antes de cerrar M2.

| Sev. | fichero:línea | Problema | Arreglo propuesto | Puesto |
|---|---|---|---|---|
| importante | game/scripts/mole/mole.gd:286-312 (`set_cine_control`, `cine_pose`) | Al soltar el cine no se llama a `_reset_accel_lean()` ni se resetea el movimiento secundario. `_accel_prev_fwd_mps` queda viejo: el primer frame crea una falsa deceleración grande, un salto de inclinación y posible SFX de frenado espurio. `cine_pose` teletransporta sin resetear. | Llamar `_reset_accel_lean()` y `_secondary.reset()` al activar y al soltar el cine y en `cine_pose`. Añadir test que simule soltar el cine y compruebe `tento_brake_plays` sin cambio. | gameplay-programmer (sonnet) |
| menor | game/scripts/mole/mole.gd:45,48 | `accel_lean_deadzone_deg` y `accel_lean_cap_factor` solo son `@export`; no se cargan de `board.json` (regla: valores en datos). Los otros parámetros de la capa sí. | Añadir ambas claves a `board.json` (las dos copias) y a `_load_tuning`. | gameplay-programmer (sonnet) |
| menor | game/scripts/mole/mole_secondary_motion.gd:62 + head_lean_modifier.gd:55 | `head_lean_axis_x = 0` da vector cero; `.normalized()` devuelve cero y `Basis(axis, rad)` falla. | Si `pitch_axis.length() < 0.001`, usar `Vector3.RIGHT` y `push_warning`. | gameplay-programmer (sonnet) |
| menor | game/scripts/mole/mole_secondary_motion.gd:43-47 | `apply_tuning` llama `set_setting_count` cada vez; puede reiniciar las cadenas de bigotes si se re-aplica en marcha. | Llamar solo si `simulator.setting_count != WHISKER_BONES.size()`. | gameplay-programmer (sonnet) |
| menor | game/scripts/mole/mole_secondary_motion.gd:72 | `var _reset_tick` declarada entre funciones; CONVENTIONS pide miembros arriba. | Moverla a la cabecera. | gameplay-programmer (sonnet) |
| menor | game/scripts/mole/mole_secondary_motion.gd:87-100 | `_hook_reset_again` no hace nada si el simulador no está en el árbol; el reset diferido se pierde en silencio. `setup()` fija `modifier_callback_mode_process` antes de validar huesos. | Validar huesos primero; si no está en el árbol, esperar `tree_entered` con CONNECT_ONE_SHOT. | gameplay-programmer (sonnet) |
| menor | game/scripts/autoload/audio.gd:800-808 | `play_tento_brake` suma `tento_brake_plays` aunque el player sea nulo o el stream sea null (silencio sin aviso). Sin guarda para `_brake_db_min > _brake_db_max`. | Contar solo si suena; `push_warning` si falta el stream; ordenar min/max con `minf/maxf`. | gameplay-programmer (sonnet) |
| menor | game/scripts/core/mole_gears.gd (from_config) | Tras `push_error` por par fast/slow o histéresis inválidos devuelve igualmente un objeto con valores inválidos. | Caer a los valores por defecto válidos tras el error. | gameplay-programmer (sonnet) |
| menor | game/tests/core/test_t529_brake_sfx.gd | Depende de contadores globales de `Audio` y de `main.tscn` completo (pesado, frágil si otro test deja estado). | Restar el contador inicial (ya se hace en parte) y resetear `Audio.tento_brake_plays` en `suite_setup`. | gameplay-programmer (sonnet) |
| menor | game/tests/core/test_t529_brake_sfx.gd, game/tests/core/test_t551_spawn_clearance.gd | Sin sidecar `.uid` (el resto de tests sí lo tiene). | Abrir el editor una vez para generar los `.uid`, o `filesystem_manage scan`. | gameplay-programmer |
| menor | game/tests/core/test_t551_spawn_clearance.gd:7 | Comentario dice que `design/` lo cubre `test_smoke`, pero `PATHS` solo lee la copia de `game/`. Las dos copias de `board.json` hoy son idénticas (diff vacío). | Añadir la copia de `design/` o un test de igualdad de ambas copias. | gameplay-programmer (sonnet) |
| menor | game/tests/mole/test_mole_v31_clips.gd | Sin `suite_name()`: sale como suite `unnamed`. | Añadir `suite_name()`. | gameplay-programmer (sonnet) |
| menor | game/assets/models/characters/orox_block_rig.glb | Aviso repetido en los tests: `invalid UID 'uid://cen1owq6wn4rd'` (apunta a `materials/characters/orox_eye_L.tres`). Visto en test_orox_poser:30, test_t525_secondary_motion:14, test_smoke:33. | Reimportar el .glb y reasignar el material del ojo. | tech-artist |
| menor | game/tests/mole/t525_frames.gd | El backlog pedía limpiar este script de SceneTree (tooling de T-525). No revisado a fondo. | Decidir: mover a `tools/godot/` o borrar si ya no se usa. | gameplay-programmer |

## Revisado y sin hallazgos
- `game/addons/studio_lib/core/spring_1d.gd`: las ramas ζ=1, ζ<1 y ζ>1 son matemáticamente correctas. `omega <= 0` ignora el objetivo (documentado). HeadLean protege los NaN.
- `mole.gd` `_step_lean`, `_step_accel_lean`, `_step_brake_sfx`, `_reset_accel_lean`: lógica coherente; los resets en reinicio, derrota y victoria están (l.778, 813, 836).
- `board.json`: las dos copias son idénticas y contienen las claves de freno, aceleración, bigotes y head_lean.

## Límites de esta revisión
Presupuesto de llamadas agotado antes de leer a fondo `board.gd`, `tools/godot/spring_fps_test.gd`, `test_t505_accel_lean.gd` y `test_spring_1d.gd` (pasan en la suite). No se ha abierto el editor (lo tiene QA, T-546.3b).

## Para el Productor
Sin bloqueantes: nada que separar en T-546.4 por obligación. Propongo un encargo único en Sonnet que funda la importante y los menores de `mole.gd`, `mole_secondary_motion.gd`, `audio.gd`, `mole_gears.gd` y los tests (todos del mismo puesto, D-044).
