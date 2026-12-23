# T-014 — Revisión de código: MVP + ingeniería de T-021 (E2, E7a, E7b, E4b)

Lead programmer: Junior Isla · 2026-12-14 · Sin editor (lo tiene QA). Lectura de código y tests en headless
sobre una copia aislada del proyecto (`addons/studio_lib/testing/run_headless.gd`).

## Veredicto: **APROBADO CON CAMBIOS**

No hay nada que rompa el juego hoy: la escena principal arranca 180 frames en headless sin errores y la suite
da **62 tests, 61 verdes + 1 saltado** (el de la fuente de diseño, que en la copia no ve `design/`; en el
editor pasa). La arquitectura se respeta: lógica pura en `core/`, un único dueño por señal y por estado,
todo lo retrasado pasa por `GameState.call_later`, `Mole` solo habla con `MoleAnimator` y los datos v3 se
validan al cargarlos. El código de Fernando (E2/E7a/E7b) es limpio y está bien probado; L-015 está aplicada
tal cual (idle fuera del BlendSpace, marcas desde datos, consumo del OneShot con `advance(0)`).

Los cambios pendientes son de **deuda antes de E8**: tres de prioridad alta, en el mismo lote que E7c/E8.
Ningún «provisional» se ha colado como definitivo (inventario al final). Hay un riesgo latente: el
interruptor de pasos de `mole.gd` (F2).

Alcance revisado: `scripts/**` (20 ficheros), `addons/studio_lib/`, `assets/animations/tools/` y
`tento_ual_library.tres`, `tests/**`. No he revisado `tests/qa_tools/qa_driver.gd`: es de Chema (T-015),
lo creó a las 12:05 y lo está usando ahora.

---

## 1. Arreglado por el lead en este encargo (trivial, sin cambio de comportamiento)

| Fichero:línea | Problema | Arreglo |
|---|---|---|
| `scripts/mole/mole.gd:208, 302` | `facing_sector * 45.0`: número mágico que repite `360 / SECTOR_COUNT` | Nuevo `BoardGeometry.sector_to_heading(sector)` (`core/board_geometry.gd:73`) con su test `test_sector_to_heading_is_inverse_of_sector_from_heading` |
| `scripts/vfx/tile_dust.gd:138-144` | Juntas de las losas a ±0,95 m a mano; el dato ya existe (`board.tile_visual_size_m` = 1,9) | `_half_visual_m` se lee de `board.json` (línea 53). Mismo resultado con 1,9 m y sigue al dato si diseño lo cambia |
| `scripts/vfx/tile_dust.gd:18` | Comentario de la altura de la vara colocado encima de otra constante | Movido a `_on_tile_probed` |
| `scripts/board/board.gd:12` | Decía que `explosion_scene` era un PLACEHOLDER; ya es `ExplosionPof` (T-012) | Comentario al día |
| `scripts/autoload/events.gd:35` | `footstep` documentado como «pista de método de walk», que L-015 descartó | Marcas `step_l`/`step_r` del clip dominante o respaldo por distancia |
| `addons/studio_lib/anim/anim_metrics.gd:390` | Continuación de línea perdida (`\` + salto sustituidos por tabuladores; lo produce el heredoc de Bash) | Partida con `\` |
| `addons/studio_lib/anim/anim_metrics.gd` (16 bucles) | `for x in …` sin tipar (CONVENTIONS §1) | Tipados |
| `audio.gd`, `tile_dust.gd`, `humanoid_retarget_tools.gd` | Finales de línea CRLF (el repo fija `eol=lf`) | Pasados a LF |
| `ARCHITECTURE.md` §2, §3, §4.1, §4.4, §7, §9, §11 | `SUPPORTED_VERSION = 2`, 48 tests, árbol de escena viejo, `MoleAnimatorTree` sin contrato | Al día: v3 + `REQUIRED_V3_KEYS`, 9 suites/62 tests, `Lighting`/`ArenaBlockout`/`TileDust`, `MoleMotion` y `UiText`, nueva §4.4.1 `MoleAnimatorTree`, runner headless |
| `CONVENTIONS.md` §1 | Dos estilos para parámetros sin usar (`_cell` frente a `@warning_ignore`) | Se fija el prefijo `_`; aviso sobre `\` en heredocs |
| — | No había forma de pasar los tests sin el editor | `addons/studio_lib/testing/run_headless.gd` + entrada en `tools/lib/INDEX.md` § godot |

He dejado sin tocar, a propósito, la extracción de utilidades nuevas con `class_name` (L1, L2): un
`class_name` nuevo no entra en la caché global hasta que el editor reescanea, y Chema está jugando con
ese editor. Las hago en cuanto QA lo suelte.

---

## 2. Cambios pendientes

Prioridad: **A** = antes de E8 (meter el modelo real en `mole.tscn`); **M** = este hito; **B** = al tocar el fichero.

### Fernando (gameplay-programmer): con T-021.E7c / E8

| # | Pri. | Fichero:línea | Problema | Arreglo |
|---|---|---|---|---|
| F1 | A | `scripts/mole/mole.gd:16-23`, `scripts/mole/mole_animator_tree.gd:27-38`, `scripts/mole/placeholder_poser.gd:30-48` | Los nombres de clip de la spec §14 se repiten en tres sitios (constantes en Mole y en el árbol, literales en el placeholder) | Constantes `ANIM_*` y `REQUIRED_CLIPS` en la base `MoleAnimator` (`mole_animator.gd`), y que Mole y las implementaciones las hereden o las lean de ahí. Borrar las copias en el **mismo** cambio, porque GDScript no deja redeclarar una constante del padre |
| F2 | A | `scripts/mole/mole.gd:30` | `use_footstep_fallback_timer = true` por defecto en un `@export`. Con `MoleAnimatorTree` hay que acordarse de ponerlo a `false` en `mole.tscn`; si se olvida, los pasos salen por distancia y no del clip dominante, y nadie lo nota hasta que suena raro | Quitar el export. Añadir en `MoleAnimator` `func emits_step_markers() -> bool` (la base y el placeholder devuelven `false`; el árbol, `true`) y que Mole use el respaldo solo si el animador no emite marcas. Test: Mole con `MoleAnimatorTree` no emite pasos por distancia |
| F3 | A | `scripts/core/game_config.gd:18-19`, `scripts/mole/mole_animator_tree.gd:206-214` | `animation.reset_xfade_s` y `locomotion_max_transition_s` son claves **obligatorias** en la carga, pero ningún código las lee. `snap_to_rest` supone `reset_xfade_s = 0` | Leerlas en `_read_tuning`. `reset_xfade_s` en el `start()` del reinicio (si es > 0, fundido; hoy 0 = lo de ahora). `locomotion_max_transition_s` como invariante con test: la mezcla por velocidad no puede tardar más que eso |
| F4 | M | `scripts/mole/mole_animator_tree.gd:167` | `(speed - walk_speed) / (run_speed - walk_speed)` divide por 0 si diseño iguala las dos velocidades. E7c va a separar autor y puntos y lo hace más probable | `maxf(run_speed - walk_speed, 0.001)` o validarlo en `GameConfig` con `push_error` |
| F5 | M | `scripts/mole/mole_animator_tree.gd:44-57` | Rutas `parameters/...` como `String`: cada `_tree.get/set` (6 a 10 por frame) las convierte a `StringName` | Declararlas `StringName` (`&"parameters/..."`). Coste casi nulo, mejora gratis |
| F6 | M | `scripts/camera/camera_rig.gd:140` (+ `project.godot`) | La cámara sigue en `_process` al topo, que se mueve en `_physics_process`: en pantallas de 120/144 Hz tiembla | Activar `physics/common/physics_interpolation` y leer `target.get_global_transform_interpolated().origin`. Antes, que Chema lo mida a 144 Hz. El ajuste de proyecto lo apruebo yo |
| F7 | B | `scripts/board/tile.gd:59-61` | Las 100 losas reescriben `albedo_color` del mismo `Mat_lid_boom` compartido (100 escrituras del mismo valor) | Asignarlo una vez en `Board._create_tiles`, o hacer que la tapa de explosión lea un material `.tres` |
| F8 | B | `scripts/board/board.gd:198-199` | Board conoce la clase concreta `ExplosionPof` para configurarla | Que `ExplosionPof._ready` lea `GameState.config` (como `TileDust`) y quitar el `if fx is ExplosionPof` |
| F9 | B | `scripts/ui/hud.gd:10`, `scripts/autoload/game_state.gd:26` | Tope del cronómetro 5999 por duplicado, y `hud.timer_cap_s` se lee en dos sitios | `GameState` ya limita `elapsed_s`. El Hud puede usar un único valor (`GameState.config`) y dejar el 5999 solo como valor por defecto de `format_time` para los tests |

### Miriam (tech-artist): con la fase 2 de E4b

| # | Pri. | Fichero:línea | Problema | Arreglo |
|---|---|---|---|---|
| R1 | M | `assets/animations/tools/humanoid_retarget_tools.gd:26-33, 128-131` | `load_mapping_json` y `build_library_file` no avisan si el JSON no existe o no se puede leer: devuelven `{}` en silencio y el BoneMap sale vacío | `push_error` con la ruta. Cuando exista la utilidad común de L1, llamarla |
| R2 | M | `assets/animations/tools/humanoid_retarget_tools.gd:83` | `EditorInterface` en un script con `class_name` que se exporta: en una build de release no existe y el script no compila si algo llega a cargarlo | Mover a `addons/studio_lib/anim/` (lo hago yo, L4) y excluir de la exportación las herramientas solo de editor (filtro del preset), o pasar el `EditorFileSystem` por parámetro |
| R3 | M | `assets/animations/tools/humanoid_retarget_tools.gd:118-122` | Los clips de la biblioteca conservan el `resource_name` de UAL (`defeat` se llama «Sitting_Enter», `probe` «Punch_Jab»…). Confunde en el depurador y en los informes de `AnimMetrics` | `animation.resource_name = row["name"]` antes de `add_animation` |
| R4 | M | `assets/animations/tento_ual_library.tres` | 610 KB de texto. Es provisional (ningún `.tscn` la usa, bien), pero el nombre no lo dice | En la fase 2: guardar la definitiva como `.res` binario (carga más rápida) y poner `_provisional` en el nombre de esta o borrarla |
| R5 | B | `tests/_scratch/ual_stage.gd`, `.tscn`, `tests/out/stage_cfg.json` | El escenario de capturas está en `tests/` y su configuración (que es una entrada) vive en `tests/out/` con las salidas | Si se reutiliza en la fase 2 (L-017 dice que el patrón se repite), sacarlo a `addons/studio_lib/anim/capture_stage.gd` con su config al lado. Si no, borrarlo al cerrar E4b. `tests/out/` solo salidas, ignorado en git |
| R6 | B | `tests/animations/test_tento_ual_library.gd:42` | `assert_true(player.is_playing() or …)`: el player no está en el árbol, así que esto no prueba nada | Quitarlo (la resolución de pistas de la línea 39 ya es la prueba de verdad) o meter el nodo en `root` como hace `test_mole_animator_tree` |

### Junior (lead): cuando QA suelte el editor

| # | Pri. | Fichero:línea | Problema | Arreglo |
|---|---|---|---|---|
| L1 | M | `scripts/core/game_config.gd:58-70`, `scripts/core/ui_text.gd:18-30`, `humanoid_retarget_tools.gd:26-33, 128-131` | Cargador de JSON (existe, se parsea, es un objeto, error con la ruta) repetido 4 veces | `addons/studio_lib/core/json_file.gd` → `JsonFile.load_dictionary(path, owner) -> Variant`, con test, y que lo usen los cuatro |
| L2 | M | `tile.gd:175`, `hud.gd:224`, `placeholder_poser.gd:44, 71`, `audio.gd:165` | «Matar el tween si sigue vivo» repetido 5 veces | `StudioTween.kill(t)` en `studio_lib/core/`. De paso, `MIN_SCALE` y la transformación de «oculto» de los MultiMesh (`tile_dust.gd:166, 171`, `explosion_pof.gd:129…`), para que los VFX no dependan de `Tile` |
| L4 | M | `assets/animations/tools/humanoid_retarget_tools.gd` | Herramienta genérica de GDScript fuera de `studio_lib` y apuntada en la sección «pipeline» del índice | Moverla a `addons/studio_lib/anim/`, pasar la entrada a la sección godot y avisar a Miriam antes de su fase 2 |
| L5 | B | 16 líneas de más de 110 columnas (p. ej. `game_config.gd:78`, `mole_animator_tree.gd:12`, `board_model.gd:44`) | CONVENTIONS §10 | Se parten al tocar cada fichero |

---

## 3. Criterios del encargo

| Criterio | Resultado |
|---|---|
| Convenciones de `ARCHITECTURE.md` | Bien. Tipado estático en todo el código de juego, `%Unique`/`@onready`, sin rutas mágicas, conexiones en código, una clase por script. Desvíos menores en `anim_metrics.gd` (arreglados) y en líneas largas (L5) |
| Código duplicado | Cuatro duplicados: nombres de clip (F1), cargador JSON (L1), matar tween (L2), tope del cronómetro (F9). Ninguno es un bug hoy |
| Valores mágicos que deberían estar en `board.json` | El 45° de los sectores y el ±0,95 de las juntas, arreglados. Las constantes de forma de `ExplosionPof`/`TileDust` (radios, número de motas, `RING_S`) son del brief de VFX y no de diseño: aceptadas como están. Los valores por defecto de los `_load_tuning` repiten los del JSON, pero solo cuentan si falta la clave, y en ese caso `get_*` ya hace `push_error`: aceptado |
| Señales y autoloads | Bien. Cada señal la emite solo su dueño (§5). `Audio` solo escucha. `Mole` nunca toca el tablero. El único acoplamiento hacia una clase concreta es F8 |
| Rendimiento | Bien para el MVP. VFX en MultiMesh (3 + 2 draw calls), polvillo con pool fijo de 200 y tope de ráfagas, árbol de animación en modo MANUAL con 4 lecturas de cabezal por frame. Mejoras: F5, F6 (temblor de cámara) y F7 |
| «Provisional» colado como definitivo | Ninguno (ver inventario) |

### Inventario de lo provisional (todo marcado y con tarea de salida)

| Pieza | Dónde | Sale en |
|---|---|---|
| `MolePlaceholderPoser` + cuerpo de cajas | `mole.tscn`, `placeholder_poser.gd` | T-021.E8 |
| `use_footstep_fallback_timer = true` | `mole.gd:30` | F2 (antes de E8) |
| `tento_ual_library.tres` (clips UAL) | `assets/animations/` (no la usa ningún `.tscn`) | E4b fase 2 / A12 |
| `walk/run_anim_speed_mps` como autor y como punto del BlendSpace a la vez | `mole_animator_tree.gd` | T-021.E7c |
| Bandera de primitivas (fundido por escala) | `tile.tscn` Flag, `tile.gd:113` | Arte final de la bandera |
| Escenario de capturas de E4b | `tests/_scratch/` | R5 |

---

## 4. Cómo se verificó

```
cp -r game $TEMP/t014/game          # copia aislada: el editor abierto es de QA
godot --headless --path $TEMP/t014/game -s res://addons/studio_lib/testing/run_headless.gd
  → RESULT passed=61 failed=0 skipped=1 total=62
godot --headless --path $TEMP/t014/game --quit-after 180   → sin errores ni warnings
```

Antes de mis cambios: 60 + 1 saltado de 61. Después: 61 + 1 saltado de 62 (el test nuevo de
`sector_to_heading`). Cuando el editor quede libre, Chema debe pasar `test_run` en el editor para confirmar
el `smoke::test_game_data_matches_design_source` que en la copia sale saltado.

---

## Adenda T-014b — Revisión de E7c y cierre de L1, L2, L4, F6, F8, F9 y la fuga de la música

Lead programmer: Junior Isla · 2026-12-14 · Con el editor (QA en pausa). Tests en el editor y en una copia
headless; partida completa por script en el editor.

### A. Revisión de T-021.E7c (Fernando): **APROBADO**

Dos arreglos míos en el mismo encargo (un bug latente y lo que faltaba para E8); el resto, bien.

| # | Veredicto | Comprobación |
|---|---|---|
| F1 | Bien | `ANIM_*`, `MARKER_*` y `REQUIRED_CLIPS` solo en `mole_animator.gd`. Mole, el árbol y el placeholder los heredan o los leen de ahí; no queda ningún literal de clip. Test `test_clip_names_live_in_base_class` |
| F2 | Bien | Sin `@export` de pasos. `emits_step_markers()` en la base (`false`), el placeholder lo hereda y el árbol devuelve `true`. `Mole.uses_distance_footsteps()` con dos tests (árbol: 0 pasos en 10 m; placeholder: uno cada 0,5 m) |
| F3 | Bien, **con un bug que arreglo** | Las dos claves se leen. `locomotion_max_transition_s` es invariante con test (`MoleGait.full_transition_s` = 0,15 s ≤ 0,15). **Bug:** con `reset_xfade_s > 0`, `snap_to_rest` pide `travel(Locomotion)`, pero el estado no cambia hasta el siguiente avance, y el `play(idle)` que hace `Mole._on_board_reset` justo después entraba por `start()` y cortaba el fundido. El test no lo veía porque no llamaba a `play(idle)` como Mole. Arreglo en `mole_animator_tree.gd:_play_locomotion`: con fundido, `travel` en vez de `start`. Al test le añado el `play(idle)`; sin el arreglo falla (`fundido a medias: 0.000`), con el arreglo pasa. Hoy no se nota, porque la spec pide 0 |
| F4 | Bien | Doble protección: `MoleGait.MIN_SPAN_MPS` en las cuentas (test con los puntos iguales) y `push_error` en `GameConfig.apply`. `_build_gait` tampoco deja un espacio vacío |
| F5 | Bien | Las rutas `P_*` son `StringName` constantes y `P_CLIP_POSITION` es un diccionario tipado |
| F7 | Bien | El material tintado de `Boom` se copia una vez y lo comparten las 100 losas (caché estática por material de origen y color). No deja fugas al salir (comprobado) |
| `MoleGait` | Bien | Lógica pura en `core/` con 5 tests. Separa el punto del BlendSpace de la velocidad de autor (L-017), y el TimeScale usa el ciclo ponderado del motor (L-015). Continuidad comprobada en `walk_point` |
| `mole.tscn` para E8 | **No bastaba; arreglado** | `MoleAnimatorTree` necesitaba `animation_player`, que no está en la escena: con solo cambiar el script, el árbol no se montaba. Arreglo: `target` sube a la base `MoleAnimator` (el placeholder ya lo usaba y la escena ya trae `target = ../Pivot`), y el árbol, si `animation_player` está vacío, busca el primero bajo `target` (`find_animation_player`). **E8 = cambiar el script de `Visual/Animator` y sustituir `Visual/Pivot/Model`. Nada más.** Lo vigilan `test_mole_scene_animator_is_swappable_node` (ampliado) y `test_tree_animator_finds_player_under_target` (nuevo) |

Menores, sin acción: 3 líneas de más de 110 columnas en `mole.gd:113` y `game_config.gd:84, 116` (cadenas de
error; quedan para L5). El inventario de lo provisional pierde «`walk/run_anim_speed_mps` como autor y como
punto», que E7c ha cerrado.

### B. Lo que he hecho

| # | Qué | Dónde |
|---|---|---|
| L1 | `JsonFile.load_dictionary(path, who) -> Variant` (existe, parsea con línea del error, raíz objeto; si no, `push_error` con la ruta y `null`). Lo usan `GameConfig`, `UiText` y los dos lectores de `HumanoidRetargetTools` (de paso queda cerrado R1) | `addons/studio_lib/core/json_file.gd` |
| L2 | `StudioTween.kill(t)`, `MIN_SCALE`, `safe_scale(v)`, `HIDDEN_TRANSFORM` y `hide_instance(mm, i)`. Fuera las 5 copias de «matar tween» (`tile`, `hud`, `placeholder_poser`, `audio`) y `Tile.MIN_SCALE`: los VFX ya no dependen de `Tile` | `addons/studio_lib/core/studio_tween.gd` |
| L4 | `humanoid_retarget_tools.gd` movida con `filesystem_manage move` (UID conservado, 0 referencias rotas; `tento_ual_library.tres` no la referencia, solo la usa el flujo de reconstrucción). Además R2: ya no nombra `EditorInterface` (lo pide a `Engine`), así que compila en una exportación. Entrada del índice pasada de «pipeline» a «godot». **Aviso a Miriam:** nueva ruta para su fase 2; R3, R4, R5 y R6 siguen siendo suyas | `addons/studio_lib/anim/humanoid_retarget_tools.gd`, `tools/lib/INDEX.md`, `plans/T-021-E4b-retarget.md` |
| F6 | **Decisión: activo `physics/common/physics_interpolation`.** Reglas en ARCHITECTURE §11: `physics_interpolation_mode = OFF` en lo que se anima en `_process` o con tweens (`Board`, `TileDust`, `CameraRig`, `Hud`); tweens del placeholder en `TWEEN_PROCESS_PHYSICS`; la cámara sigue `get_global_transform_interpolated()`; `Mole` llama a `reset_physics_interpolation()` al teletransportarse en `board_reset` | `project.godot`, `camera_rig.gd`, `mole.gd`, `placeholder_poser.gd`, `board.gd`, `tile_dust.gd`, `hud.gd` |
| F8 | `ExplosionPof._ready` se configura solo con `GameState.config`. Board ya no conoce la clase | `explosion_pof.gd`, `board.gd` |
| F9 | Un solo literal: `GameConfig.DEFAULT_TIMER_CAP_S` y el campo tipado `timer_cap_s` (clave opcional `hud.timer_cap_s`). GameState limita `elapsed_s` y el Hud solo da formato (`Hud.DEFAULT_TIMER_CAP_S` se deriva de GameConfig, para `format_time` en los tests). Test nuevo | `game_config.gd`, `game_state.gd`, `hud.gd`, `tests/test_hud_format.gd` |
| Fuga | **Causa:** con el driver de audio `Dummy` (todo arranque `--headless`), el AudioServer solo borra una reproducción parada en un frame del bucle principal, y una que sigue viva al salir (la música en bucle) no se libera nunca: `AudioStreamOggVorbis` + `OggPacketSequence` + sus dos *playbacks* = los 4 objetos. Con WASAPI (ventana) no pasa: medido con `--quit-after`. Parar la música en `_exit_tree` no sirve (ya no hay más frames); pararla unos frames antes, sí. **Arreglo:** `Audio.has_audio_output()` y la música no arranca con `Dummy`, donde no hay nada que oír. Los efectos siguen sonando (el registro de sonidos de QA no cambia) | `scripts/autoload/audio.gd` |
| — | Tests nuevos: suite `studio_core` (5), `mole` (+1) y `hud_format` (+1); `mole_animator_tree` ampliado | `tests/studio_lib/test_studio_core.gd`, `tests/mole/test_mole.gd`, `tests/test_hud_format.gd`, `tests/mole/test_mole_animator_tree.gd` |

### C. Verificación

| Prueba | Resultado |
|---|---|
| `test_run` en el editor | **82 de 82 en verde** (12 suites; antes 75). Los 3 errores del registro son los que provoca a propósito `test_json_file_rejects_missing_invalid_and_non_object` |
| Copia headless, `run_headless.gd` con `--verbose` | 81 + 1 saltado (el de `design/`, como siempre). **Sin fugas**; antes salían 4 objetos y 2 recursos |
| Copia headless, `--quit-after 300` | Sin errores ni avisos. **Sin fugas** (antes: los 4 objetos de `music_field_loop.ogg`) |
| Copia con ventana, `--quit-after 240` | Sin errores ni fugas |
| Partida completa en el editor (`qa_driver` sin `await`, L-026): victoria, reinicio, derrota con mina, reinicio | WON → `victory`; READY; LOST → `defeat`; READY con el topo en (9; 0,05; 1). `logs_read` de juego y de editor limpios |

### D. Pendiente

- **Chema (QA):** medir el temblor de cámara a 120/144 Hz con la interpolación activa (aquí no hay pantalla
  de más de 60 Hz) y confirmar que no aparecen avisos de interpolación. En `qa_driver.gd` (`tp`, `tp_xz`),
  después de colocar el topo, conviene llamar a `mole.reset_physics_interpolation()`. Si no, las capturas
  tomadas justo después de un teletransporte muestran un frame a medio camino. Es cosmético y el fichero es suyo.
- **Fernando (E8):** el modelo que entre en `Visual/Pivot/Model` debe traer un `AnimationPlayer` con los 9 clips
  de `REQUIRED_CLIPS` (si falta alguno, `push_error` al montar).
- **Miriam (E4b fase 2):** ruta nueva de `HumanoidRetargetTools`. R3 a R6 siguen pendientes.
- L5 (líneas largas): sigue como B.

### E. Relanzamiento T-014b (sesión cortada a las 13:06): verificación final

Inventario: el trabajo de las secciones B y C estaba completo en disco. No quedan referencias a
`assets/animations/tools/` (la carpeta ya no existe), a `Tile.MIN_SCALE`, a los `_kill_tween` locales ni al
`if fx is ExplosionPof`. `project.godot` tiene `physics_interpolation=true`. 0 parse errors.

| Hallazgo | Estado |
|---|---|
| Revisión E7c (F1-F5, F7, `MoleGait`, `mole.tscn` para E8) | Hecho |
| L1 `JsonFile` · L2 `StudioTween` · L4 mover `HumanoidRetargetTools` (+ R1, R2) | Hecho |
| F6 interpolación de física · F8 `ExplosionPof` autoconfigurada · F9 tope del cronómetro único | Hecho (F6: falta la medida a 144 Hz de QA) |
| Fuga de la música con el driver `Dummy` | Hecho |
| L5 líneas largas · R3-R6 (Miriam) | Pendiente (prioridad B / fase 2 de E4b) |

| Prueba | Resultado |
|---|---|
| `test_run` en el editor | 82/82 en verde, 12 suites. Errores en el registro: solo los 3 provocados por el test de `JsonFile` |
| Copia headless nueva, `run_headless.gd` | 81 + 1 saltado de 82 (el de `design/`). Sin fugas |
| Copia headless, `--quit-after 300` | Sin errores, avisos ni fugas |
| Partida por script en el editor (`game_eval`): victoria, derrota, reinicio | `WON` → `LOST` → `READY`. Registros de juego y editor limpios 25 s después |

Aviso para Chema: `tests/qa_tools/qa_driver.gd:64, 65, 71` da 3 avisos «Integer used when an enum value is
expected» al recargar (`key_press(keycode: int)`; conviene tiparlo `Key`). Es suyo y no afecta al juego.
