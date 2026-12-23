# T-066 Revisión ligera en bloque — Junior (lead-programmer)

Tests: `tools/godot/run_tests_headless.ps1` -> `RESULT passed=139 failed=0 skipped=0 load_fail=0`.
Los ERROR de consola son push_error esperados de tests de rechazo (json_file, free_tracked en dummy renderer).

**Veredicto: Aprobado.** Sin bloqueantes. 0 críticos, 2 medios, 6 bajos.

## T-056i — Presión
Comprobaciones pedidas:
- **No lee minas: OK.** `pressure_calc.gd` solo recibe `View` (state_of, number_of, neighbors_of, all_cells, mine_count). `pressure_meter.gd:129-145`: `number_of` devuelve 0 si la losa no está OPEN (`:138`) y `here_n` solo se lee con OPEN (`:189`). `mine_count` es dato público. Test `test_sources_never_read_hidden_mines` (`test_pressure_calc.gd:87`) escanea calc y meter, pero NO `audio.gd` (sección Presión, que no toca el modelo; sin riesgo hoy).
- **Enlace por `node_added`: OK.** `_ready` conecta y hace `_scan` de root (`pressure_meter.gd:84-85`); Board invalida `_view` (`:121`). El modelo se crea una vez (`board.gd:63`) y `reset` es in situ, así que una View cacheada no queda obsoleta. `is_bound()` usa `is_instance_valid`.
- **PLAYING sin sondear = 0,24: OK en código, sin test directo.** `PressureCalc.target` toma `max(suma, risk*0,8)` (`pressure_calc.gd:125-127`): con risk 0,3 da 0,24 y 0,11 es solo la suma. Ver M-2.

Hallazgos:
- **M-1 (medio)** `pressure_meter.gd:202-213` `_on_board_reset` no reinicia `_has_target`/`_target_cell`. Tras R, hasta el primer `target_changed` el riesgo se calcula sobre la celda de la ronda anterior. Efecto: salto breve de presión en la primera pasada de PLAYING. Fix: `_has_target = false; _target_cell = BoardModel.NO_CELL` en el reset.
- **M-2 (medio)** `tests/core/test_pressure_calc.gd:207-208`: el caso «inicio» solo afirma `weighted_sum ≈ 0,11`. Añadir `_near(PressureCalc.target(_inputs(0.3,0,0.0,0,0), weights, floor_factor), 0.24, 0.01, "inicio (objetivo)")`. Es el valor que la spec V.13 aclaró en T-056d; hoy una regresión del suelo no se detectaría en ese caso (sí en el test del suelo, `:200`).
- **B-1 (bajo)** `audio.gd` `_apply_pressure_mix` corre cada frame y hace por capa 3 `PressureMeter._num` (diccionarios) + `linear_to_db`. Son 4 capas: coste despreciable, pero precalcular fade_from/to/level en `_build_pressure` lo deja en cero. Opcional.
- **B-2 (bajo)** `pressure_meter.gd:84` `node_added` se dispara con cada nodo del árbol (tiles, VFX). Dos `is` por nodo: aceptable. Si crece el árbol, filtrar por grupo.
- **B-3 (bajo)** `audio.gd` `_pressure_on_defeat`: `GameState.call_later(_defeat_silence_s, _play_tinnitus)` no se cancela si R llega dentro de 0,1 s. Ventana ínfima.
- Tweens: `_look_tween` y los de Audio usan `StudioTween.kill` antes de recrear. Sin fugas. Trabajo por frame: meter 10 Hz, bien.

## T-049i.5 fase A
- **§14 se cumple.** Sin `await`/`Timer`; único Tween = volumen de bucles, que se mata al cambiar de plano (`_fade_loop:294`). Tarjetas sin Tween. Claves leídas con `.get` y defecto (L-081/L-082 OK en `cine_director.gd`, `cine_timeline.gd:84-108`).
- `cine_director.gd`: pool de sfx correcto (`:337-355`, reutiliza libre o roba el siguiente), `sfx_at_s` bien con tirón (`:120-122` + `:143`), `_enter_shot` tras salto limpia `_pending_sfx` (`:135`). Sin fugas de reproductores: los bucles se liberan por `tween_callback(queue_free)`.
- **B-4 (bajo)** `cine_director.gd:78-81` `_exit_tree` suelta a Tento pero no hace `GameState.set_cine(false)`. Si el director muere en PLAYING queda `is_cine=true` (R y pausa bloqueados). Solo ocurre al cambiar de escena a medias.
- **B-5 (bajo)** `cine_director.gd:116-118` al llegar a `total_s` se sale sin `_fire_due_sfx` del último plano; un sfx del final del plano 12 podría no sonar. Llamar `_fire_due_sfx(dur)` antes de `_end_opening`.
- **B-6 (bajo)** `cine_director.gd:333-334` `_restore_room` llama a `_crt.restore()` en cada plano sin crt (no por frame; correcto, pero rehace el libro cada vez).
- `cine_cam_overlay.gd`: `_process` solo con overlay visible, bien. El shader se compila al primer `show_overlay` (plano 6): posible tirón. Mitigar con una pasada invisible al crear (o esperar al shader de lookdev, ya anotado PLACEHOLDER). `:62` y `:51` textos de respaldo en el código («CAM 2 · REC», «●»): contradice «todo texto por clave» de §14.4 solo como fallback; aceptable. `:105` `(s / 3600)` división entera: sin aviso porque el proyecto lo tolera (los tests pasan).
- `mole.gd:87-117` `set_cine_control`/`cine_pose`: idempotente, limpia `_pending_*`, `snap_to_rest` al soltar. OK.
- `crt_screens.gd:402-418` `show_text_only`: bucle de encogido ≤13 iteraciones, `_clear_overlay` libera hijos con `remove_child + queue_free` (sin fugas). OK. Si la pantalla no existe, vuelve en silencio.
- `cine_timeline.gd:91` `sort_custom` no es estable: dos sfx en el mismo segundo pueden cambiar de orden. Sin consecuencia audible hoy.

## Prioridad sugerida
1. M-1 y M-2 (5 líneas, gameplay-programmer). 2. B-4/B-5. El resto, opcional.
