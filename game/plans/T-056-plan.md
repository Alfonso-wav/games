# T-056 — Plan técnico: presión adaptativa del sonido

Autor: Junior (lead-programmer). Fecha 2026-12-14. Sin editor: todo lo de abajo lo implementa Fernando.
Spec: `design/specs/minesweeper3d/T-003-core.md` §V.13. Datos: `design/data/minesweeper3d/board.json:399` (`audio_pressure`).

## 0. Hallazgos que bloquean si se ignoran

1. **`game/data/minesweeper3d/board.json` NO tiene `audio_pressure`** (grep -c = 0). Difiere de la fuente en `design/data/`. Primer paso: copiar la fuente entera a `game/data/minesweeper3d/board.json` (ARCHITECTURE §7: copia exacta). Antes, `diff` por si el juego tiene cambios propios.
2. **Los 5 clips no existen aún** (`amb_pressure_l0..l3` en `assets/audio/music/`, `tinnitus_loss.ogg` en `assets/audio/sfx/`). Dependen del sound-designer. El código debe degradar: clip ausente = `push_warning`, capa muda, sin crash.
3. **`default_bus_layout.tres` solo tiene buses 1..4** (`Music`, `SFX`, `UI`, `Ambience`; líneas 4-27). `AmbientPressure` no existe.

## 1. Versión de Godot

- `game/project.godot:15` → `config/features=PackedStringArray("4.8", "Forward Plus")`. Editor 4.8.
- `AudioStreamSynchronized` existe desde 4.3 → disponible. API: `stream_count`, `set_sync_stream(i, stream)`, `set_sync_stream_volume(i, db)`.
- Fernando: confirmar en el editor con `api_manage get_class AudioStreamSynchronized` (1 llamada). Sin ella (no esperable), alternativa: 4 `AudioStreamPlayer` con `play()` en el mismo frame y `seek()` periódico para corregir deriva. No implementar salvo que falte.
- Los `.ogg` deben tener `loop = true` en su `.import` (los 4 con 768000 muestras exactas). El loop del `AudioStreamSynchronized` lo hereda de cada sub-stream; comprobar que los 4 reimportan sin padding (si Vorbis añade padding, la deriva se nota tras minutos: probar 10 min).

## 2. Dónde vive el cálculo

Decisión: **tres piezas**, para testear sin escena (L-084 / patrón `mole_gait`).

| Pieza | Fichero nuevo | Tipo | Responsabilidad |
|---|---|---|---|
| `PressureCalc` | `game/scripts/core/pressure_calc.gd` | `RefCounted`, `class_name`, solo `static`/puro | Fórmulas: riesgo, entradas, pesos, objetivo, suavizado, tramos de capas, Hz del filtro. Sin Nodes, sin Events, sin AudioServer |
| `PressureMeter` | `game/scripts/autoload/pressure_meter.gd` | Nodo, **hijo creado por `Audio`** (no autoload nuevo) | Escucha Events, recoge estado visible, llama a `PressureCalc` a 10 Hz, guarda `pressure` |
| Mezcla | en `audio.gd` (nueva sección «Presión») | — | Players, `AudioStreamSynchronized`, bus, eventos de derrota/pausa/victoria |

Por qué no meter todo en `Audio`: `audio.gd` ya pesa mucho (reproduce ~15 clips); las fórmulas puras necesitan test. Por qué no autoload: `Audio` ya se registra tras `GameState` y todo depende de ella; un hijo `PressureMeter` con `Audio.add_child()` en `_ready` evita tocar `project.godot [autoload]`.

### Entradas del meter (solo visible)

`PressureMeter` necesita una vista del tablero, que no es autoload. Dos opciones; **elegida la 1**:

1. `Audio` no conoce `Board`. `PressureMeter` obtiene `Board` y `Mole` por **`@export var board: Board` y `@export var mole: Mole` asignados desde `main.gd`** (patrón T-037.24: `@export` en vez de nombres). Como el meter es hijo de un autoload, `main.gd` hace `Audio.bind_pressure(board, mole)` en su `_ready` (nuevo método, ~4 líneas). Sin bind → meter inactivo, pressure = 0, L0 fija.
2. (Descartada) grupo `board` + `get_first_node_in_group`: frágil.

Lecturas de `board.model: BoardModel` (ya público, `board.gd:19`), **solo** estas: `get_state(cell)`, `get_number(cell)` **únicamente si el estado es OPEN**, `get_neighbors(cell)`, `get_safe_cell_count()`, `get_open_safe_count()`, y el conteo de banderas por `get_state == FLAGGED`. **Prohibido**: `is_mine`, `get_mine_cells`, `get_unflagged_mine_cells`, `get_wrong_flags`. `get_number` de una losa tapada devuelve el número real: no se llama.

`get_open_safe_count()` cuenta losas seguras abiertas: es información visible (cada abierta lo es). Para «15 − balizas»: `mine_count` viene de config/`GameState.mines_remaining` (ya contado con balizas; usar `model.mine_count` si es público, si no, `config` `board.mines`). El tamaño del tablero (85 seguras) sale de `get_safe_cell_count()`: es constante de reglas, no leak.

Objetivo y Tento: `Events.target_changed(cell, has_target)` → guardar `_target_cell/_has_target`. Celda bajo Tento: `board.geometry.world_to_cell(mole.global_position)` en cada tick (es lo mismo que hace `mole.gd:179`); sin target tapado → risk 0.

### Contrato de `PressureCalc` (todo `static`, pureza total)

```
static func risk_for_cell(view: PressureView, cell: Vector2i) -> float   # p sin normalizar 0..1
static func risk_norm(p: float, ref_p: float) -> float
static func number_here(n: int, cap: int) -> float
static func hesitate(idle_s: float, full_s: float) -> float
static func progress(open_safe: int, safe_total: int, exponent: float) -> float
static func streak(count: int, cap: int) -> float
static func target(inputs: Dictionary, weights: Dictionary, floor_factor: float) -> float
static func smooth(current: float, target: float, dt: float, attack_s: float, release_s: float, max_rise: float, max_fall: float) -> float
static func layer_db(pressure: float, fade_from: float, fade_to: float, level_db: float, mute_db: float) -> float
static func lowpass_hz(pressure: float, min_hz: float, max_hz: float) -> float
static func weights_sum(weights: Dictionary) -> float
```

`PressureView`: clase pequeña (en el mismo fichero o `pressure_view.gd`) con `Callable state_of(cell)->int` (0 tapada, 1 abierta, 2 baliza), `Callable number_of(cell)->int`, `Callable neighbors_of(cell)->Array[Vector2i]`, `all_cells`, `mine_count`. Así `risk_for_cell` **no tiene acceso a las minas por construcción** y el test es trivial (ver §5). El meter construye la vista con lambdas sobre `BoardModel`.

Fórmula de riesgo (spec): para cada vecina abierta k de la losa objetivo: `p_k = (n_k − balizas_k) / tapadas_sin_baliza_k` (vecinas de k, tapadas sin baliza; si 0 → p_k = 0); `p = max p_k` clamp 0..1. Sin vecinas abiertas: `(mine_count − balizas_totales) / tapadas_sin_baliza_totales` (0 si denominador 0). `risk = clamp(p / 0,5)`. Ojo: la losa objetivo debe estar tapada **y sin baliza**; con baliza, 0 (no hay sondeo posible; decisión mía, spec no lo dice; la anoto como supuesto).

Hesitación: `PressureMeter` lleva **su propio** `_idle_s` (reset en `tile_probed`, `board_reset`; avanza solo en PLAYING). **No** leer `crt_screens._idle_s` (es privado y se reinicia solo al llegar a `odds_hesitate_s`=8 s, lo que rompería la rampa a 24 s). La spec dice «mismo contador»; en la práctica son dos contadores con los mismos eventos de reset, y el de CRT no se toca. Nota para Kenji en «Pendiente».

Racha: `_streak` sube en `Events.tile_opened`... no: la cascada abre muchas. Regla: en `tile_probed(cell)` marcar `_pending_probe=cell`; el primer `tile_opened(c, n)` con `c == _pending_probe` decide: `n >= 1` → `_streak += 1`; `n == 0` (cascada) → sin cambio; los `tile_opened` posteriores del mismo sondeo se ignoran. Mina (`mine_exploded`) no cuenta. `flag_placed`/`flag_removed` no tocan racha ni idle. Orden de señales: `tile_probed` se emite antes de `model.probe` (`board.gd:109`), `tile_opened` va retrasado por `call_later` (`board.gd:200`, anillos): el ring 0 con la celda sondeada llega primero. Verificar en `_schedule_rings` que `ring 0` contiene `cell` y se emite el primero; si no, usar `ProbeResult` vía otra señal (decisión de Fernando).

### Ciclo y suavizado

`_process(delta)` acumula; cada `1/update_hz` s (10 Hz) calcula `target` si `GameState.phase == PLAYING` y no pausado. `_process` del meter se pausa solo con el árbol (`process_mode` por defecto), así la pausa congela sin código. En READY: target = `ready_target` (0,05). Suavizado cada tick con `dt = 0,1`:

1. `exp = current + (target − current) × (1 − exp(−dt / tau))`, `tau = attack_s` si sube, `release_s` si baja.
2. `slope = clamp(exp, current − max_fall×dt, current + max_rise×dt)`.
3. Se aplican los dos; devuelve el más cercano a `current` (el más lento). Test: `smooth(0,1,…)` acotado por `max_rise × dt`.

Win: `release_s` y target 0 usan `win.release_s` (2,5): el meter lleva `_release_s_override`. El límite de pendiente de caída se mantiene (0,15/s ⇒ de 1 a 0 son 6,7 s, más lento que 2,5 s): **conflicto de la spec**: «caída con win.release_s 2,5 s» vs `max_fall_per_s` 0,15. Propuesta: en victoria la caída solo usa la exponencial (pendiente libre). Anotado en riesgos para Kenji.

Mirar: `Events.look_view_changed(active)` → `_look_mix` hace tween 0,4 s a 1/0; `target *= lerp(1, look.target_scale, _look_mix)` y `hz *= lerp(1, look.lowpass_mult, _look_mix)`. `pressure` interno no se toca (tras salir vuelve sola).

## 3. Mezcla

### Buses

`default_bus_layout.tres`: añadir tras el bus 4 (línea 27):
```
bus/5/name = &"AmbientPressure"
bus/5/solo = false
bus/5/mute = false
bus/5/bypass_fx = false
bus/5/volume_db = -3.0
bus/5/send = &"Master"
bus/5/effect/0/effect = SubResource("AudioEffectLowPassFilter_pressure")
bus/5/effect/0/enabled = true
```
con `[sub_resource type="AudioEffectLowPassFilter" id="..."]`, `cutoff_hz = 600.0`, `resonance = 0.7`. Preferible que Fernando lo cree en el editor (`Audio` panel) y guarde, para que el `.tres` salga bien formado; el texto anterior es la forma esperada. `volume_db = -3` = el margen que pide la spec para 4 capas llenas.

### Relación con `Ambience` y `RoomAudio` (T-045i)

- `Ambience` (bus 4) lleva `room_ambience.ogg`, neón y CRT 3D de `RoomAudio` (`room_audio.gd:33,48`). **No se toca ni se enruta a través del filtro**: el filtro es solo de las capas de presión, y el neón/CRT son posicionales y de diseño de sala.
- Riesgo de solape: L0 `room` (nueva) y `room_ambience.ogg` son ambos «sala vacía». Suma +3 dB aprox. y enturbia. Decisión: mantener ambos de inicio (spec: «L0 siempre»); exponer `@export var room_ambience_db` ya existente (`room_audio.gd:12`) y, si suena duplicado en revisión, bajar `room_ambience_db` de −6 a ≈ −14. Es ajuste de oído, no de código. Con `audio_pressure.enabled = false` se queda `RoomAudio` como estaba y solo L0 a −8 dB fijo.
- `AmbientPressure` y `Ambience` son hermanos hacia `Master`; no hay envío entre ellos.
- `_check_buses()` (`audio.gd:109-112`): añadir `BUS_PRESSURE` a la lista.

### Players y capas en `audio.gd`

- Constante nueva junto a `audio.gd:11-13`: `const BUS_PRESSURE: StringName = &"AmbientPressure"`.
- Nueva sección «Presión» tras «Música» (después de `audio.gd:229-239`): `_build_pressure(config)` llamada desde `_build_players` (`audio.gd:122-141`, al final).
- Un solo `AudioStreamPlayer "AmbientPressure"` con `AudioStreamSynchronized` de `stream_count = 4`, `bus = BUS_PRESSURE`, `process_mode = PAUSABLE`? **No**: debe sonar en pausa con corte a 400 Hz (spec). `PROCESS_MODE_ALWAYS` heredado de `Audio` (`audio.gd:79`); el estado congelado lo da el meter (se pausa) y el corte lo pone `Audio` en `_on_game_paused`.
- Volúmenes por capa cada tick del meter: `stream.set_sync_stream_volume(i, PressureCalc.layer_db(...))`. Por debajo de `mute_db`+0,5 dB poner −80 (mudo real). L0: `fade_from == fade_to == 0` ⇒ siempre a `level_db` (la función debe tratarlo como escalón, sin dividir por cero).
- `has_audio_output()` (`audio.gd:93`): si es Dummy, no crear/arrancar el player (mismo motivo que el comentario existente).
- Filtro: `var fx := AudioServer.get_bus_effect(AudioServer.get_bus_index(BUS_PRESSURE), 0) as AudioEffectLowPassFilter`; en cada tick `fx.cutoff_hz = hz_final`. `hz_final = lowpass_hz(pressure) × look_mult`, o `pause.lowpass_hz` (400) en pausa, o `win.lowpass_hz` (3000) tras victoria. Suavizar con el mismo meter: el meter publica `pressure` y `Audio` calcula el Hz; el cambio de pausa/victoria se hace con un tween de 0,3 s (`_duck_fade_s`, `audio.gd` ya lo usa) para no dar clic. `resonance = q` (0,7) se asigna una vez.
- `cutoff_hz` max permitido 22050; 12000 ok.

## 4. Eventos

| Evento | Señal | Acción |
|---|---|---|
| Mirar | `Events.look_view_changed(active)` | Meter: `_look_mix` tween 0,4 s. Sin tocar capas directo |
| Pausa | `game_paused` / `game_resumed` | Meter se congela solo (árbol pausado). `Audio`: tween Hz→400 y de vuelta al valor calculado. El duck de música de §13 sigue en `_music_target_db` |
| Derrota | `mine_exploded(cell)` (fogonazo, no `game_lost`) | Meter: `_frozen = true`. `Audio`: `create_tween` 0,03 s `set_sync_stream_volume` a −80 en las 4 (tween custom con `tween_method`) y `player.stop()` al acabar; **sin tocar el bus** (cola de filtro = ninguna al parar). `GameState.call_later(0.1, ...)` o `get_tree().create_timer(0.1)` → `tinnitus_loss` (player en `SFX`) a −24 dB, fade-out 2,5 s (`volume_db` → −80). Ojo: `call_later` está en `GameState` y se cancela por `generation` (`game_state.gd:28,161`); usar ese para que `R` lo anule |
| Reinicio | `board_reset` | Meter: `pressure = 0`, racha 0, idle 0, `_frozen = false`, `_look_mix` a 0. `Audio`: parar tinnitus con fade 0,1 s; poner capas a −80, `play()` si estaba parado, subir a valores calculados con fade 1,0 s (`restart_fade_in_s`); filtro a 600 Hz. Importante: `board_reset` existe ya en `_on_board_reset` de `audio.gd:~250`; añadir la llamada ahí |
| Victoria | `game_won(time_s)` | Meter: objetivo 0, `release_s` 2,5 s, sin límite de pendiente. `Audio`: Hz →3000 con tween. Solo L0 sobrevive porque `layer_db` con presión →0 deja L1-L3 en −60. `win_jingle` y duck de §13 sin cambios |
| Primer sondeo | `mines_placed` | Phase pasa a PLAYING; idle y racha a 0 |

`enabled = false`: `Audio` crea el player con solo L0 fija a −8 dB, no instancia el meter, no suscribe nada de lo anterior.

## 5. Tests puros

Fichero nuevo `game/tests/core/test_pressure_calc.gd` (suite `pressure_calc`, estilo `test_mole_gait.gd`: `extends McpTestSuite`, `suite_name()`, `setup()` carga `GameConfig.load_from_file(GameConfig.DEFAULT_PATH)`). Necesita la copia de `board.json` del §0.1.

1. **Solo lo visible.** Dos `BoardModel` (o dos `PressureView` fabricadas a mano) con mismo estado visible y minas distintas ⇒ `risk_for_cell` idéntico. Con vista a mano sin acceso a minas es tautológico; añadir test de **código**: leer `res://scripts/core/pressure_calc.gd` y `pressure_meter.gd` con `FileAccess` y `assert_false(src.contains("is_mine"))`, igual para `get_mine_cells`, `get_unflagged_mine_cells`, `get_wrong_flags`. También comprobar que el meter no lee `get_number` de tapadas (la vista lanza error en test si `number_of` se llama con una tapada).
2. **Riesgo.** Casos de la spec: inicio vacío → 15/100 = 0,15 → norm 0,3. Objetivo junto a un 2 con 1 baliza y 3 tapadas → p = 1/3, norm 0,67. Sin tapadas sin baliza → 0. `p_k` con denominador 0 no divide por cero. Vecinas con valores distintos → manda el máximo.
3. **Pesos.** `weights_sum(config.get_section("audio_pressure").weights)` ≈ 1,0 (ignorar claves `_note`; filtrar claves que empiecen por `_` y no sean float).
4. **Objetivo.** Piso: con `risk=1`, resto 0: `target = max(0,35, 0,8) = 0,8`. Las tres situaciones de la tabla de la spec: ≈ 0,11, 0,53, 0,83 (tolerancia 0,02).
5. **Suavizado.** (a) subida de 0 a 1: tras 2,8 s simulados (28 ticks de 0,1) `< 1,0`; tras 2,9–3,0 s llega ≥ 0,99; (b) bajada de 1 a 0 tarda ≥ 6,7 s; (c) paso por tick nunca supera `max_rise×dt` ni `max_fall×dt`; (d) con target alternando 0 y 1 cada tick no hay saltos > pendiente (caso límite «losas objetivo seguidas»); (e) sin nueva entrada, converge sin oscilar.
6. **Tramos de capas.** `layer_db`: L1 a 0,15 → `mute_db`; a 0,45 → −10; a 0,30 → punto medio lineal en dB (−35); L2 0,35/0,65; L3 0,60/0,90; L0 siempre −8 con pressure 0; L3 a pressure 0,5 → mute. `fade_from == fade_to` no da NaN.
7. **Filtro.** `lowpass_hz(0)` = 600, `(1)` = 12000, `(0,5)` ≈ 2683 (tolerancia 1).
8. **Datos.** `audio_pressure` existe, `enabled` es bool, las 4 rutas `files` existen como `String` con prefijo `res://` (la existencia en disco la valida QA cuando lleguen los clips; test con `assert_true(ResourceLoader.exists(...))` marcado como bloqueado hasta entonces, o excluir con `skip` si no existe).

Prueba de arranque (modo desarrollo): juego arranca, 0 errores en el log con los clips ausentes (warnings), `test_run` pasa.

## 6. Ficheros y riesgos

### Ficheros

Nuevos:
- `game/scripts/core/pressure_calc.gd` (+`.uid` lo genera el editor)
- `game/scripts/core/pressure_view.gd` (opcional: puede vivir en el mismo fichero)
- `game/scripts/autoload/pressure_meter.gd`
- `game/tests/core/test_pressure_calc.gd`

Existentes a tocar:
- `game/data/minesweeper3d/board.json` — copiar de `design/data/...` (§0.1).
- `game/default_bus_layout.tres:27` — añadir bus 5 y subrecurso LowPass (§3).
- `game/scripts/autoload/audio.gd`:
  - const `BUS_PRESSURE` junto a `:11-13`.
  - `_check_buses` `:109-112` añadir el bus.
  - `_load_tuning` `:99-106` leer `audio_pressure` (o dejar que lo lea `PressureMeter` con su propio `_load_tuning`; **preferido**: cada pieza lee su sección).
  - `_build_players` `:122-141` llamar a `_build_pressure(config)`.
  - `_connect_events` `:212-226` añadir `look_view_changed`.
  - `_on_mine_exploded`, `_on_game_won`, `_on_game_paused/_resumed`, `_on_board_reset` (sus cuerpos: ver `audio.gd` tras la línea 240) añaden la llamada de presión; no reordenar lo que ya hacen.
  - método público `bind_pressure(board, mole)`.
- `game/scripts/main/main.gd` — una línea en `_ready`: `Audio.bind_pressure(board, mole)` (con refs `@export`, ver CONVENTIONS).
- `game/scripts/main/room_audio.gd:12` — solo si en oído suena doble: bajar `room_ambience_db`. Sin cambio de código por defecto.
- `game/ARCHITECTURE.md` — sección §5 (Audio): documentar `PressureMeter`, `PressureCalc`, bus `AmbientPressure` y el flujo de eventos. Obligatorio por regla («cambia la arquitectura, actualiza»).
- `tools/lib/INDEX.md`: nada, salvo que la curva «lineal en dB» se reutilice (regla de dos).

### Riesgos

1. **Datos desincronizados** (§0.1). Sin la copia, `get_section("audio_pressure")` queda `{}`; todo con valores por defecto 0 y el audio mudo. Hacer `diff` y copiar primero.
2. **Clips inexistentes**: depende del sound-designer. El código debe correr sin ellos.
3. **Deriva entre capas** si el ogg lleva padding: 768000 muestras exactas, importar sin cambios de loop.
4. **Contador de duda duplicado** (`crt_screens._idle_s` vs `PressureMeter._idle_s`): ambos se reinician con los mismos eventos pero el de CRT se resetea a las 8 s. Si Kenji quiere uno solo, hay que exponer un getter en CRT y reiniciarlo distinto. Pido confirmación; por defecto, dos contadores.
5. **Conflicto spec** en victoria (`win.release_s` 2,5 s vs `max_fall_per_s` 0,15). Propuesta en §2.
6. **Orden de señales de racha** (§2): depende de que el ring 0 abra primero la celda sondeada. Verificar en `board.gd:183-205`; si no, el test de racha en vivo falla.
7. **Doble ambiente** (L0 + `room_ambience`): ajustar a oído.
8. **Pausa**: `Audio` es `ALWAYS`; el meter debe quedar `PAUSABLE`. Si Fernando lo hace `ALWAYS` sin querer, la presión seguirá moviéndose en pausa.
9. **Rendimiento**: 10 Hz × (vecinas ≤ 8 × vecinas de vecina ≤ 8) = trivial. Para el caso «sin vecinas abiertas» (todo el tablero 100 celdas) también trivial; no hace falta caché.
10. **Derrota**: tween de 0,03 s a 60 fps ≈ 2 frames. Si el frame es largo se cuela un clic; alternativa: `player.stop()` directo con rampa 1 frame. Comprobar a oído.
11. **Mutación con depurador de minas** (`debug_toggle_mines`, `board.gd:28,269`): no debe leerlo el meter; cubierto por el test de código.

### Orden de trabajo para Fernando

1. Copiar `board.json`. 2. `pressure_calc.gd` + `test_pressure_calc.gd` (todo el §5 verde sin escena). 3. Bus en el editor. 4. `pressure_meter.gd`. 5. Sección de presión en `audio.gd` + `bind_pressure` en `main.gd`. 6. Eventos §4. 7. ARCHITECTURE. 8. Con los clips presentes: oír las tres situaciones de la spec y afinar `room_ambience_db`.
