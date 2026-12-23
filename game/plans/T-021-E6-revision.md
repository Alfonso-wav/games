# T-021.E15 — Revisión de código de T-021.E6 (Tento con rig en el juego)

Lead programmer: Junior Isla · 2026-12-14 · Revisión **solo de lectura**: sin editor (Miriam reimporta el glb,
E14b) y sin ejecutar el proyecto. Los arreglos aplicados no están probados: los verifica QA al pasar la suite
(`mole`, `mole_animator_tree`) y las capturas A5.

## Veredicto: **APROBADO CON CAMBIOS**

El patrón es correcto y limpio: el árbol no cambia según lo que traiga el glb, el recurso importado no se
modifica, las longitudes salen de `board.json` (L-011, L-015) y el test
`test_provisional_rig_uses_aliases_and_fallback` cubre alias, suplentes, marcas, la cadena de victoria y el
reset. No hay fugas: la librería nueva y las copias son `RefCounted` y viven lo que viva el player; los tests
liberan todo con `free()` (L-026). Había tres huecos en «los clips reales ganan solos» (R1–R3). Los he
cerrado yo porque eran pequeños. El fallo de `a5_shots.gd` (L-038) también está arreglado.

Alcance: `scripts/mole/mole_animator_tree.gd`, `scenes/mole/mole.tscn`, `scenes/mole/mole_block.tscn`,
`scenes/tests/a5_walk.gd`, `tests/a5/a5_shots.gd`, `tests/mole/test_mole.gd` y `test_mole_animator_tree.gd`,
contrastados con `placeholder_poser.gd`, `mole_animator.gd`, `board.json` (sección `animation`) y
`tools/lib/INDEX.md` § godot.

---

## 1. Comprobaciones pedidas

| Punto | Resultado |
|---|---|
| Copia de la librería y fugas | Bien. `AnimationLibrary.new()` con las mismas `Animation` del glb (compartidas, solo lectura) más copias `duplicate()` para alias y suplentes. El comentario sobre la doble conexión de `changed` es correcto. No hay ciclos de referencias ni nodos huérfanos |
| ¿Se modifica el recurso importado? | No. Solo se cambia la librería `""` de **esa** instancia de `AnimationPlayer`, en juego (el script no es `@tool`, así que la escena del editor no se toca). El test lo comprueba (`library.has_animation(&"idle")` es falso) |
| ¿Se rompe al llegar los clips reales? | Funcionaba en el caso «llegan todos». Tenía tres huecos en los casos intermedios: R1, R2 y R3 (arreglados) |
| Convenciones | Tipado completo y `@export_group` bien usados. Dos cosas de orden (R4) arregladas |
| Duplicación con `studio_lib` | Copiar una librería con alias aparece una sola vez: no se extrae todavía (regla de dos). Hay otra duplicación clara: «primer descendiente de un tipo» (B3) |

## 2. Arreglado por el lead en este encargo (sin ejecutar; QA lo verifica)

| ID | Prio | Fichero:línea | Problema | Arreglo |
|---|---|---|---|---|
| R1 | A | `scripts/mole/mole_animator_tree.gd:322` | Si llega el `idle` propio y el glb deja de traer `idle_grip`, cada clip que aún falte daba `push_error` y se quedaba sin suplente. El árbol apuntaba a clips inexistentes justo en la transición a los clips reales | La pose suplente es `stand_in_clip` y, si falta, `idle` (`stand_in`) |
| R2 | A | `mole_animator_tree.gd:37, 330` | La longitud del suplente se leía de `animation.<clip>_frames`. Para `walk`/`run` la clave es `*_cycle_frames`: un suplente de walk habría durado 1 s, contra la spec §14 | `CLIP_FRAMES_KEYS` (`walk_cycle_frames`, `run_cycle_frames`); el resto sigue con `<clip>_frames` |
| R3 | A | `mole_animator_tree.gd:341` | Con alias o respaldo en la escena, la librería se sustituía siempre, aunque no hiciera falta añadir nada. Con los 9 clips reales y la escena sin limpiar, el player seguía con una librería copiada | `changed`: si no se añade ningún alias ni suplente, el player no se toca y el patrón queda inerte |
| R4 | B | `mole_animator_tree.gd:31-34, 243, 291` | `LOCOMOTION_CLIPS`/`LOOPED_CLIPS` declaradas entre los `@export` y las variables. `get_stubbed_clips()` (público) estaba bajo «Privado». `snap_to_rest` llamaba al respaldo aunque no hubiera suplentes, al revés que `play` | Constantes arriba, con su `##`. La función pasa a «Público para tests». `snap_to_rest` llama al respaldo solo si hay suplentes (mismo criterio que `play`) |
| R5 | A | `tests/a5/a5_shots.gd:48-51, 62-66` | `Input.action_press(&"probe")` no llega a `Mole._unhandled_input`, así que `08_probe` no sondeaba (L-038) | `_send_action(action, pressed)` con `InputEventAction` + `Input.parse_input_event`, para pulsar y para soltar |
| R6 | — | `ARCHITECTURE.md` §4.4, §4.4.1, nueva §4.4.2 | §4.4 decía que `mole.tscn` usaba el placeholder y que `MoleAnimatorTree` «entra en E8» | Al día. Nueva §4.4.2 «Clips provisionales»: alias, suplentes, respaldo, retirada y vuelta atrás |

Los tests de E6 deberían seguir verdes sin tocarlos. El orden de `get_stubbed_clips()` no cambia; con
suplentes, `snaps == 1`; sin suplentes, la librería es la del `setup` normal. **Pendiente de comprobar por
QA**: los tests no cubren R1 ni R3 (ver B1).

## 3. Pendiente para Fernando (gameplay-programmer)

| ID | Prio | Fichero:línea | Qué hacer |
|---|---|---|---|
| B1 | A | `tests/mole/test_mole_animator_tree.gd` (tras la línea 463) | Dos tests para los arreglos R1 y R3. (a) glb con `idle` propio y sin `idle_grip`: los suplentes salen de `idle` y no hay `push_error`. (b) Biblioteca completa + `clip_aliases` + respaldo: `get_stubbed_clips()` está vacío y `player.get_animation_library(&"")` es **la misma** librería de antes (`is_same`). Es lo que garantiza «ganan solos» |
| B2 | B | `mole_animator_tree.gd:214-217` | `play` llama al respaldo antes de mirar el estado. `probe` o `flag` fuera de `Locomotion` (en victoria) los ignora el árbol, pero el respaldo hace el gesto. Hoy Mole no lo pide, pero conviene avisar al respaldo solo si el árbol acepta la acción (o comprobar `get_current_state()` antes) |
| B3 | B | `mole_animator_tree.gd:105`, `scenes/tests/a5_walk.gd:58`, `scenes/tests/rig_check.gd:56,62`, `tests/animations/test_tento_ual_library.gd:30-31`, `addons/studio_lib/anim/humanoid_retarget_tools.gd:103`, `tools/lib/pipeline/probe_rig_anims.gd:9,11` | «Primer descendiente de tipo X» (`find_children("*", T, true, false)[0]`) repetido 8 veces, varias sin comprobar el array vacío. Lo extraigo yo a `studio_lib` (`core/node_find.gd`, `first_of_type`) en un encargo con editor: una `class_name` nueva pide escanear el sistema de ficheros, y hoy no puedo. Después, Fernando cambia las llamadas de sus ficheros |
| B4 | B | `scenes/tests/a5_walk.gd:66-75` | `stick_for_speed` es la inversa de `MoleMotion.speed_ratio` escrita a mano en la escena de prueba. Si cambia la curva del mando, la prueba A5 mide otra velocidad sin avisar. Pasarla a `MoleMotion` como `static func magnitude_for_ratio(...)`, con un test de ida y vuelta |
| B5 | B | `tests/a5/a5_shots.gd:39` | Escribe `cam._target_distance_m` (privado) para fijar el zoom. Mejor un método público de `CameraRig` (`set_distance_now(m)`) o lanzar las acciones `zoom_in` con `_send_action` |
| B6 | B | `scenes/mole/mole_block.tscn:1` | Cabecera sin `uid`: Godot le asigna uno al abrirla en el editor y la escena aparece como modificada. Abrirla y guardarla una vez, cuando el editor esté libre |
| B7 | B | `scenes/tests/a5_walk.gd:84-92` | El movimiento usa `Input.action_press`. Funciona porque Mole lee el movimiento por sondeo (`Input.get_vector`), no por eventos. Dejarlo así, pero con un comentario que remita a L-038 para que nadie lo copie para acciones de evento |

## 4. Inventario de lo provisional (para E8)

`mole.tscn`: `clip_aliases = {idle: idle_grip}` y el nodo `Visual/Animator/Fallback`. Además,
`mole_block.tscn`, `placeholder_poser.gd` y `test_mole_scene_uses_rig_with_fallback`. Están todos en
`ARCHITECTURE.md` §4.4.2, con el procedimiento de retirada en 4 pasos. Nada provisional se ha colado como
definitivo.
