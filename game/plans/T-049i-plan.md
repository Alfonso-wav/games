# T-049i — Plan técnico de implementación: apertura en frío, tarjetas, CRT y finales

Autor: Junior (lead-programmer) · 2026-12-14 · modo desarrollo · sin editor (lo tiene Ximena).
Lo programa Fernando (`gameplay-programmer`). Lo montado en editor (marcadores, escena) lo hace quien tenga el editor.
Entradas: `design/narrative/minesweeper3d/T-049-cine.md` (aprobado T-049a), `art/style-guide/minesweeper3d/style-guide.md` §B10, `audio/briefs/T-045-audio.md` «Cine (T-049s)».

## 0. Hallazgos que bloquean o cambian el encargo (leer primero)

1. **`game/data/minesweeper3d/ui_text.json` está en v2.1; la fuente `design/narrative/minesweeper3d/ui_text.json` está en v2.2.** La copia de juego NO tiene `crt_ticker_06..19`, `crt_cam_1..4`, `crt_cam_shot7_sub` ni `crt_fail_01..04` (solo hay `crt_ticker_01..05` y `crt_cam`). Primer paso de Fernando: copiar v2.2 a `game/data/` (ARCHITECTURE §7: la fuente manda; `test_smoke.gd:12-15` ya compara ambas copias). Sin esto el pool de ticker sigue en 5 mensajes y los rótulos de cámara caen al `fallback`.
2. **Numeración de planos.** El brief de la tarea habla de «planos 7 y 12»; la tabla vigente de `T-049-cine.md` §2 (tras cortar el plano 3) usa **plano 6 = CAM 2, plano 7 = cartel C3, plano 11 = CRT M5 sola, plano 12 = T1**. Este plan usa esa tabla (coincide con el brief de audio). El `Para Fernando` de §Aprobación usa la numeración antigua: ignorarlo.
3. **Fuentes (D-004, resuelta A):** ya están en `game/assets/ui/fonts/big_shoulders_stencil/BigShouldersStencil.ttf`, `vt323/VT323-Regular.ttf`, `reenie_beanie/ReenieBeanie.ttf` (con `OFL.txt`). No hace falta suplente real; solo respaldo de seguridad (§2.4). `Fredoka.ttf` no se usa (B10, cabecera).
4. **CRT ya son dinámicas** (`crt_screens.gd:49-65`, SubViewport 320×240 con `UPDATE_ALWAYS` y Labels), pero **solo en un sentido fijo**: ver §3.4 para lo que falta.
5. `board.json` ya tiene `house.chapter_number_offset: 2` (`board.json:249`), `cine.{opening_skippable_after_first_run, opening_total_s}` (`board.json:254-258`) y `round_title.{enabled:true, show_s:1.2}` (`board.json:231-235`). No hay `round_index` en `GameState` todavía.
6. Las **CRT no ven la sala**: `_build_cam` pinta una rejilla 10×10 (`crt_screens.gd:223-241`), no una segunda cámara. El plano 6 (CAM 2 con Tento bajando) se resuelve sin segunda cámara (§1.5).

## 1. Secuenciador de la apertura

### 1.1 Decisión: script con tabla de planos desde datos (no AnimationPlayer)

Motivos:
- La apertura es **corte seco puro**: 12 planos, cero interpolación. Un `AnimationPlayer` es bueno para curvas; aquí sería una lista de «a t=X cambia cámara, texto, sonido».
- Un `.tscn` con pistas se edita solo en el editor (Ximena lo tiene ocupado), no se diffa y no se puede revisar por texto. Una tabla JSON la edita cualquiera y la revisa el lead.
- Narrativa ajusta duraciones (la regla de §B10.3: «3,0 s mínimo, 4,0 s la más larga») y eso son números: dato, no escena.
- Una tabla permite el salto (§1.3) y el test unitario sin escena (§5): se calcula la línea de tiempo en una función pura.
- Lo único que sí exige editor son los **marcadores de cámara** y la pose de Tento (`Marker3D`), no el guion.

### 1.2 Arquitectura

```
CineDirector (Node, scripts/cine/cine_director.gd)      # hijo de Main, process_mode ALWAYS
 ├─ CineCamera (Camera3D)                               # activa solo durante la apertura
 ├─ Shots (Node3D)                                       # Marker3D: Shot02_Floor, Shot05_Hatch, Shot06_Cam2, Shot07_Sign, Shot08_Tag, Shot09_Slab, Shot10_Probe, Shot11_Crt5
 ├─ CardLayer  (instancia de scenes/ui/chapter_card.tscn)
 ├─ CamOverlay (Control en CanvasLayer 15, scenes/ui/cine_cam_overlay.tscn)   # plano 6
 └─ Sfx (3 AudioStreamPlayer: cut, stamp, misc)
```

Datos: **`game/data/minesweeper3d/cine_shots.json`** (fuente en `design/data/minesweeper3d/cine_shots.json`, dueño `game-designer`; se añade a `SYNCED_DATA` del smoke test). Se carga con una clase pura `CineTimeline` (`scripts/cine/cine_timeline.gd`, `RefCounted`, sin nodos). Esquema por plano:

```json
{ "id": "s04_t2", "dur_s": 3.0,
  "camera": "",                       // nombre de Marker3D en Shots, "" = sin 3D (pantalla negra)
  "card":   "T2",                     // "", "T1", "T2", "T3"
  "crt":    {"M3": "ledger_loss"},    // acciones de CRT (§3.4)
  "mole":   {"marker": "Shot02_Floor", "clip": "defeat_loop"},
  "lights": true,                      // false = sala a oscuras (plano 11)
  "sfx":    ["chapter_cut_02"],        // nombres de assets/audio/sfx/ (sin .ogg)
  "cam_overlay": false }
```

Los 12 planos con sus duraciones de §2 (4,5,3,3,4,4,3,4,3,1,2,3 = 39 s; el plano 4 pasa a 3 s por B10.3). Suma = `cine.opening_total_s` (39): **el test (§5) comprueba que `sum(dur_s) == opening_total_s`**.

Mapa de plano → qué hace (tabla vigente §2):

| # | dur | cámara / contenido | CRT | Tento | SFX |
|---|---|---|---|---|---|
| 1 | 4 | negro, sin 3D | — | — | ruido de oído: no hay asset (ver §6 R6) |
| 2 | 5 | `Shot02_Floor` bajo, a ras | — | `defeat_loop` | — |
| 3 | 3 | `Shot03_Ledger` | M3 `ledger_loss` (`crt_new_odds`… `DEBE 3.172`) | — | — |
| 4 | 3 | negro + tarjeta T2 | — | — | `chapter_cut_02` (+ corta ambiente 0,1 s) |
| 5 | 4 | `Shot05_Hatch` contraluz | — | pata y férula | — |
| 6 | 4 | `Shot06_Cam2` + `CamOverlay` | — | `walk`, baja cojeando | — |
| 7 | 3 | `Shot07_Sign` | — | `walk`/olfateo | — |
| 8 | 4 | `Shot08_Tag` primer plano etiqueta | — | — | — |
| 9 | 3 | `Shot09_Slab` | — | `probe` alzar vara | — |
| 10 | 1 | `Shot10_Probe` | — | `probe` impacto | toc: ya existe SFX de sondeo |
| 11 | 2 | `Shot11_Crt5`, sala a oscuras | M5 sola `APUESTAS ABIERTAS` | — | `crt_power_on` |
| 12 | 3 | negro + T1 | — | — | `chapter_cut_01` |

(Los números de los planos 1–3 de 4/5/3 s están tal cual en la tabla; B10.3 pide 3 s mínimo solo a tarjetas a negro.)

### 1.3 Ejecución, salto y bloqueo

Máquina de estados en `CineDirector`: `IDLE → PLAYING(shot_i) → SKIPPING → T1_T3 → DONE`. Un único `_process(delta)` acumula `_t` y compara con los acumulados de `CineTimeline.starts[]`; sin `await` ni `create_timer` (la secuencia es saltable y debe poder abortarse en seco; `GameState.call_later` se descarta con `generation`, no sirve aquí). El cambio de plano es una función `_enter_shot(i)` idempotente.

- **Cuándo se reproduce.** Lo decide `CineDirector.should_play_opening() -> bool`:
  `false` si `DisplayServer.get_name() == "headless"` o `--no-cine` en `OS.get_cmdline_user_args()` (tests y `qa_driver.gd`); `true` si `--cine-force`; si no, `true` siempre en el primer arranque (`cine_seen == false`) y saltable en los demás (`cine.opening_skippable_after_first_run`).
- **Salto.** Solo si `cine_seen == true`. En `_input(event)`: `InputEventKey` / `InputEventMouseButton` / `InputEventJoypadButton` con `is_pressed()` y `not echo`. Salta al **plano 12 (T1)**, no al final: T1 sigue «una vez por sesión» (§1 de cine). La tarjeta T1 + T3 (≈ 3,7 s) no se salta. `get_viewport().set_input_as_handled()`. En el primer arranque, la entrada se consume sin efecto (obligatoria).
- **`cine_seen`.** Clase estática nueva **`UserPrefs`** (`scripts/core/user_prefs.gd`): `ConfigFile` en `user://prefs.cfg`, sección `cine`, clave `seen`. `UserPrefs.get_bool(section, key, default)` / `set_bool(...)`. Se escribe `true` **al terminar el plano 12 o al saltar**, nunca antes (si se cierra el juego a medias en el primer arranque, la próxima vez vuelve a ser obligatoria). **No toca `GameState`** ni `board.json`: la casa sigue sin guardado de partida (`house.persist: false`). Antes de escribir, comprobar `studio_lib` por un helper de preferencias de usuario (L-089: reutilizar); si no existe, `UserPrefs` nace en el juego y se extrae a `studio_lib` cuando haya segundo uso.
- **Bloqueo de entrada.** Setter nuevo `GameState.set_cine(active: bool)` (patrón L-084 de `set_looking`, `game_state.gd:42-47`) con `var is_cine: bool` y señal `Events.cine_state_changed(active: bool)`. Puntos exactos:
  - `game_state.gd:133` `accepts_mole_input()`: añadir `and not is_cine` (Tento no actúa; `mole.gd:93` ya lo lee).
  - `camera_rig.gd:101` `_unhandled_input`: `if GameState.is_cine: return` (no gira la cámara del jugador; ojo, la cámara activa es `CineCamera`, pero el movimiento de ratón acumulado deriva la CameraRig al salir).
  - `main.gd:54` `_input`: durante `is_cine` ignorar `pause` y `restart` (R). `quit` con pausa no aplica. Condición: `if GameState.is_cine: return` al principio; el `CineDirector` va antes en el árbol y marca la entrada como manejada, por eso `main.gd` solo necesita el `return` defensivo. `main.gd:42` `_process`: no hace falta (ya pasa por `is_round_over`/`_update_restart_hold`; añadir `or GameState.is_cine` junto a `is_paused` en `main.gd:45`).
  - `crt_screens.gd:114` el contador de duda solo corre con `Phase.PLAYING`: la apertura ocurre en `READY`, no cambia.
- **Quién llama.** `main.gd:39` hoy hace `GameState.new_round()` al final de `_ready`. Se mantiene (el tablero se repone detrás de la apertura) y justo después: `if _cine.should_play_opening(): _cine.play_opening()`. `play_opening()` hace `GameState.set_cine(true)`, activa `CineCamera.current = true`, oculta el HUD (`Events.cine_state_changed` → `Hud` pone `_root.visible = false`, **nuevo** en `hud.gd:185` `_connect_events`) y arranca el reloj. Al terminar: `CineCamera.current = false` (la `Camera3D` de `CameraRig` vuelve a ser la actual: confirmar con `get_viewport().get_camera_3d()` en el test de humo), `Mole` vuelve a su marca de inicio (`Mole.reset_to_start()`, ya lo hace `board_reset`: **volver a emitir `GameState.new_round()` al terminar el plano 12 es la vía más segura** para restaurar posición y animación de Tento tras la apertura; `round_index` se mantiene 1, ver §2.2), `set_cine(false)`.
- **Audio de la apertura.** Un `AudioStreamPlayer` por tipo (`Sfx`), bus `SFX` (verificar nombre en `audio.gd:109 _check_buses`). Sin música (§2 notas de montaje). Corte del ambiente al entrar cada tarjeta: método nuevo `Audio.cut_ambience(seconds: float)` en `audio.gd` que baja el bus de ambiente 0,1 s (el brief de audio: «el ambiente se para en el propio golpe, sin fundido»). Alternar `chapter_cut_01/02` sin repetir dos seguidos (`UiText.pick_variant`, `ui_text.gd:70`).

### 1.4 Tento en la apertura

La apertura necesita a Tento en poses concretas. Plan:
- `CineDirector` no mueve a Tento a mano: coloca `mole.global_transform = marker.global_transform` y llama `mole.animator.play(clip)` (`MoleAnimator.play`, `mole_animator.gd:46`; clips ya definidos: `idle`, `walk`, `run`, `probe`, `defeat`, `defeat_loop`). Plano 2 usa `defeat_loop` (cine §2 notas: «usar el clip de derrota existente, es exactamente eso»). Plano 6 `walk` con `set_locomotion_speed`.
- `Mole` necesita `set_cine_control(active: bool)` (**nuevo**): apaga `_physics_process` y `_unhandled_input` mientras dura, para que el motor de locomoción no pelee con la pose. Riesgo en §6.
- Los marcadores de pose (`Shot06_Cam2` etc.) los coloca quien tenga editor.

### 1.5 Plano 6 (CAM 2) sin segunda cámara

Plan B de Julia (§7.3), mejorado: no se renderiza dentro de la CRT; el plano se hace a pantalla completa con `CineCamera` en picado desde la esquina (`Shot06_Cam2`) y un **overlay de cámara de vigilancia** (`scenes/ui/cine_cam_overlay.tscn`, `CanvasLayer` capa 15): texto `●` `crt_cam_2` en rojo `REC` (esquina superior izquierda), código de tiempo `20:00:03` en VT323 (`MM:SS` avanzando por `_process`), barrido de líneas con un `ColorRect` + shader de CRT simple `shaders/fx/dy_cam_overlay.gdshader` (scanlines, viñeta, aberración ≤ 2 px). Coste de render cero extra. El pitido de cámara cada segundo es SFX nuevo (§6 R6). `crt_cam_shot7_sub` (`LOTE 0417 · BAJANDO`) va como subtítulo del overlay en el plano 6.

## 2. Tarjetas T1–T5

### 2.1 Qué dispara cada una

| T | Disparador | Código |
|---|---|---|
| T1 | `CineDirector` entra al plano 12 (o salta a él). Una vez por sesión | `CineDirector._enter_shot` (propio) |
| T2 | `CineDirector` entra al plano 4 | idem |
| T3 | Fin del plano 12, **en la misma secuencia**, antes de devolver el control: `round_index == 1` | `CineDirector` (`T1 2,5 s → corte → T3 1,2 s`) |
| T4 | Cada ronda siguiente (`round_index > 1`) | `Events.round_card_requested` → `CrtScreens.show_chapter_card` (en M1) |
| T5 | Primera baliza de la sesión (`Events.flag_placed(cell, auto=false)` la primera vez) | `CrtScreens` (M5) |

Notas:
- T3 va a negro **dentro de la apertura** (bloquea los ~1,2 s de T3 mientras `is_cine` sigue activo): es la única tarjeta de ronda que bloquea entrada, porque forma parte del hilo T1→T3. «No bloquea nada» (cine §1) se respeta para T4 y T5. Alternativa si Johannes prefiere no bloquear: T3 como overlay sobre la sala, sin negro: cambiar `soporte` en el JSON de `cine_shots.json` (`"bg": "black"|"none"`), sin tocar código.
- T4/T5 salen por CRT (no overlay): ya hay SubViewport en M1 y M5; el overlay opcional «si se quiere» queda como `round_title.overlay` (clave nueva en `board.json`, defecto `false`; pedir a Kenji).
- Respeta `round_title.enabled` (`board.json:233`): si `false`, T3/T4/T5 no salen; T1 y T2 (apertura) no dependen de él (dependen de `cine`).
- `{n}` = `GameState.round_index + house.chapter_number_offset` (`board.json:249`; dato, nunca el 2 en código). `round_index` (**nuevo** en `game_state.gd:~28`): `var round_index: int = 0`, se incrementa en `new_round()` (`game_state.gd:75`) **excepto** si `suppress_round_count` (el `new_round()` extra tras la apertura reutiliza el mismo índice: `GameState.new_round(false)`, parámetro `advance: bool = true`). R (reinicio manual) cuenta como ronda nueva.
- Subtítulos: T3 `round_title_sub_first` (`ui_text.json`; ya existe), T4 `round_title_sub_01..12` sin repetir hasta agotar (usa `UiText.pick_variant` con barajado: «sin repetir hasta agotarlo», narrativa §5 L173: mantener un `Array[int]` barajado, no solo «distinto del último»), T5 `round_title_sub_flag`. Línea 1: `round_title_chapter` (`CAPÍTULO {n}`).

### 2.2 Escena de la tarjeta

`game/scenes/ui/chapter_card.tscn` + `game/scripts/ui/chapter_card.gd` (`class_name ChapterCard`), raíz `CanvasLayer` **layer = 30** (encima del HUD y del negro de derrota; ver `hud.gd:303` donde `_blackout` va al fondo del HUD):

```
ChapterCard (CanvasLayer, layer 30, process_mode ALWAYS)
 └─ Root (Control, full rect, mouse_filter IGNORE)
     ├─ Bg (ColorRect, #07080A dy_void, visible solo con bg black)
     ├─ Box (VBoxContainer centrada)
     │   ├─ Line1 (Label)
     │   ├─ Line2 (Label)
     │   └─ Rule (ColorRect 4 px, ancho 30 % de Line2)
     └─ Overlay (ColorRect, shader dy_card.gdshader: grano + viñeta; opcional)
```

API: `show_card(line1: String, line2: String, dur_s: float, bg_black: bool = true, style: StringName = &"chapter")`; señal `card_finished`. Entrada y salida **corte seco** (`visible`, sin `Tween`). El temporizador se hace con `_process` (no `await`) para que lo cancele un `board_reset`. Estilos (B10.2): `chapter` (hueso `#D8D2C4`, Big Shoulders Stencil 700/900), `stamp` (`#A8352A`, giro ±1–2° alternando signo, golpe a escala 108 % → 100 % en 2 fotogramas), `pencil` (Reenie Beanie 80 %). **Línea del Contable**: `TypewriterLabel` (hijo de `ChapterCard`, mismo script o `scripts/ui/typewriter_label.gd`): 1 carácter cada 45 ms, `typewriter_key_short_01..04` al azar sin repetir, `typewriter_return.ogg` al terminar la línea (sin escucha: validar antes, brief audio); espera 0,4 s tras la tarjeta.

Tamaños como % de pantalla (B10.2): `font_size = viewport_height * pct / cap_height_ratio` calculado en `_ready` y en `get_viewport().size_changed`. Tracking con `FontVariation.spacing_glyph` (px = em × font_size). Pesos con `FontVariation.variation_opentype = {"weight": 900}` sobre `BigShouldersStencil.ttf` (variable, `wght` 100–900).

### 2.3 Tipografía y suplentes

Nuevo `game/scripts/ui/card_fonts.gd` (`class_name CardFonts`, `RefCounted`, estático): `chapter(weight) -> Font`, `crt() -> Font`, `pencil() -> Font`. Cada uno: `ResourceLoader.exists(path)` → `load()` → `FontVariation`; si no existe (fuente no importada aún, exportación, headless sin importar): `SystemFont` con `font_names = ["Impact","Arial Narrow","Bahnschrift Condensed","sans-serif"]` (estarcido), `["Consolas","DejaVu Sans Mono","Courier New","monospace"]` (CRT; mismos de `crt_screens.gd:10`), `["Segoe Print","Bradley Hand","Comic Sans MS","cursive"]` (lápiz). `push_warning` una vez por fuente que cae. Esto es solo red de seguridad: las `.ttf` ya están en el repo (D-004 A). Tras `filesystem_manage reimport` por si los `.import` no se han generado en CI.

### 2.4 `crt_screens.gd` también usa la fuente nueva

`crt_screens.gd:10 FONTS` y `crt_screens.gd:194-203 _add_label` pasan a `CardFonts.crt()` (VT323): la CRT con fuente de fósforo real. Tamaños de `_add_label` están pensados para fuente del sistema: VT323 es más alta y estrecha: reajustar (`size × 1.0..1.15`) con una captura. Es opcional en modo desarrollo.

## 3. Controlador de CRT (`crt_screens.gd`)

### 3.1 Estado actual (dinámico)

- Contenido por SubViewport + shader `dy_crt`: M1 cuotas (`:215 _build_odds`), M2 vigilancia (`:223 _build_cam`), M3 libro (`:244 _build_ledger`), M4 nieve (`:254 _build_snow`), M5 ticker (`:262 _build_ticker`).
- M1 cambia de estado con `show_state("round"|"hesitate"|"win"|"loss")` (`:137`), conectado a `Events.board_reset/probe_started/game_won/game_lost` (`:61-65`).
- Ticker M5: `_next_ticker()` (`:271`) recorre `_ticker_keys` **en orden** (`_ticker_i % size`) y se reinicia al salir por la izquierda.
- M2: etiqueta fija `crt_cam` (`:238`); código de tiempo `_timecode` = reloj de ejecución (`:125-127`), no controlable.
- M3 (libro) es estático: `LOTE 0417 / DEBE {debt_start} / · · ·` (`:244-251`).

### 3.2 Pool de ticker al azar sin repetir el anterior

Cambiar `_next_ticker` (`:271-278`):

```gdscript
var _rng := RandomNumberGenerator.new()
var _ticker_last: int = -1
func _next_ticker() -> void:
    var line := "LA CASA NO FÍA"
    if not _ticker_keys.is_empty():
        _ticker_last = UiText.pick_variant(_ticker_keys.size(), _ticker_last, _rng)
        line = _tx(_ticker_keys[_ticker_last], line)
    ...
```

- `_rng.randomize()` en `_ready`. `UiText.pick_variant` (`ui_text.gd:70`) ya garantiza distinto del último; con v2.2 `get_variant_keys("crt_ticker_")` (`ui_text.gd:60`) devuelve 19 claves (valida `is_valid_int` sobre `01..19`; `crt_win_ticker` y `crt_loss_ticker` no empiezan por `crt_ticker_`, no entran).
- Quitar `_ticker_i` (`:29`). Test: `test_crt_ticker_pool.gd` (§5).
- Estados `win`/`loss` de M5: `crt_win_ticker` / `crt_loss_ticker` ya existen; hoy **no se usan** (grep `crt_win_ticker` en `scripts/` da 0). Se enganchan en `_on_won/_on_lost` (`:103-108`): fijar `_ticker_override` y reiniciar el scroll (`_ticker.position.x = VP_SIZE.x`).

### 3.3 Rótulos de cámara y parpadeo de fallo (M2)

- Rótulo: sustituir el `Label` fijo `rec` (`:238`) por variable `_cam_label` (miembro). Rotación: cada vez que el parpadeo (siguiente punto) termina, elegir al azar `crt_cam_1..4` sin repetir (`get_variant_keys("crt_cam_")` + `pick_variant`); arranque en `crt_cam_2` (sótano, la de la rejilla). `crt_cam_shot7_sub` no rota: solo lo lee el cine.
- Parpadeo con `crt_fail_*`: temporizador `_fail_in_s` (aleatorio 25–60 s entre fallos, `@export` mín/máx) y duración 0,6–1,2 s. Mientras dura: ocultar la rejilla y el timecode, mostrar un `Label` central `crt_fail_01..04` (sin repetir) y subir el shader `snow` de 0,12 a 0,8 (`mat.set_shader_parameter("snow", …)`; guardar `ShaderMaterial` en miembro `_cam_mat`, hoy es local de `_make_viewport` `:183`: **devolverlo** o leer `screen.material_override`). Al terminar: restaurar y rotar rótulo. No parpadea mientras el cine usa la CRT M2 (plano 6 no la usa, §1.5) ni durante `game_won/lost`.
- Solo visual, no emite señales (cabecera de `crt_screens.gd:5`).

### 3.4 Qué falta para los planos 3, 6 y 11 (y las tarjetas T4/T5)

Hoy hay un único gancho `show_state`. Hay que añadir una **API pública pequeña** para que `CineDirector` y las tarjetas manden contenido, sin que CrtScreens sepa de cine:

| Método nuevo en `crt_screens.gd` | Para qué | Plano |
|---|---|---|
| `show_card(screen: StringName, line1: String, line2: String, dur_s: float)` | Tarjeta en M1 o M5: un fotograma de nieve + título de golpe + 2.ª línea a máquina (30 ms/car), vuelve al estado anterior al acabar (guardar `_state` y repintar con `show_state`) | T4 (M1), T5 (M5) |
| `show_ledger(debt: int, line: String)` | M3: `crt_debt_charge` / `crt_loss_big` + `DEBE {format_thousands(debt)}`. En el plano 3: `REPOSICIÓN DE CARGA +60` y `DEBE 3.172` (= `debt_start + reload_fee_loss`, **calculado de `board.json`**, no escrito) | 3 |
| `set_power(mask: Array[StringName])` | Pone `energy` a 0 en las pantallas que no estén en la máscara (shader `dy_crt`, parámetro `energy` ya usado en `:216`) y las vuelve a su valor al restaurar. Con `["M5"]`: M5 sola | 11 |
| `show_text_only(screen: StringName, text: String)` | M5 muestra `crt_ticker_03` (`APUESTAS ABIERTAS`) fijo, sin scroll | 11 |
| `restore()` | Devuelve todo al estado normal (llamado al terminar la apertura y en `board_reset`) | 3, 11 |

Plano 11 además pide la sala **a oscuras**: `CineDirector` apaga el grupo `room_lights` (`Light3D.visible = false`) y baja `WorldEnvironment.environment.ambient_light_energy`. Los nodos y el nombre del grupo los fija Ximena (lookdev) en el editor; si el grupo no existe el plano sigue y solo se enciende M5 (bajar a «CRT con la sala encendida»). Dato en JSON: `"lights": false`.

**Conclusión:** las CRT ya son dinámicas (SubViewports vivos), pero faltan los cinco métodos de arriba y el estado de energía por pantalla; el plano 6 NO necesita CRT dinámica (§1.5) y el plano 11 sí necesita `set_power` + `show_text_only`.

## 4. Finales de derrota y victoria

### 4.1 Encaje con lo que existe

Hoy:
- Derrota: `Events.game_lost` (`game_state.gd:105`) → `Main._on_game_lost` (`main.gd:113-119`): `call_later(flash_s, set_blackout(true))`, `call_later(flash_s + black_s, set_blackout(false))`; `Hud._on_game_lost` (`hud.gd:285-287`): `call_later(_loss_panel_delay_s, _show_result_panel(false))`; `CrtScreens._on_lost` (`:107`): M1 «NO SALE».
- Victoria: `Events.game_won` → `Hud._on_game_won` (`hud.gd:280-281`), `CrtScreens._on_won`.
- Panel: `_show_result_panel` (`hud.gd:219-234`): título `defeat_01..03`/`victory_01..03` sin repetir, fade de `ResultPanel`, emite `Events.result_panel_shown(won)`.
- Estados: `GameState.Phase.WON/LOST` (`game_state.gd:9-14`); `R` reinicia (`main.gd:42-52`). Nada de esto se rompe.

### 4.2 Plan: capa de cine **encima**, sin cambiar fases

**Sin fase nueva ni espera en `GameState`.** El final de cine es presentación pura que se monta sobre `result_panel_shown` y no retrasa `R` (regla del GDD: reinicio instantáneo; cine nunca bloquea). Nuevo `scripts/cine/round_end_card.gd` (`class_name RoundEndCard`, hijo de `ChapterCard` o nodo propio), que escucha **`Events.result_panel_shown(won)`** (`events.gd:74`, la emite el HUD al mostrar el panel; ya sincroniza con el negro de derrota):

- Derrota (guion §3, plano 5) y victoria (§4, plano 5), mismo flujo:
  1. `ChapterCard.show_card(...)` en estilo `stamp`: `round_end_chapter` (`FIN DEL CAPÍTULO {n}`, `{n}` = `round_index + offset`) en tampón rojo `#A8352A`, giro ±1–2° alternando, golpe de 108 %→100 % en 2 fotogramas, SFX `stamp_house_01/02` alterno en el fotograma 0.
  2. Debajo, el mensaje de la casa: **el mismo texto** que ya eligió el HUD (`_result_title.text`, `hud.gd:222,225`): pasarlo vía parámetro de señal nuevo o leer `Hud.get_last_message()` (**nuevo**, 1 línea) para no elegir dos veces ni repetir. El HUD sigue eligiendo, `RoundEndCard` solo rotula.
  3. Línea del Contable (`cine_signature`) a lápiz con `TypewriterLabel` a 45 ms/car, `pencil_sign.ogg` junto al texto. En derrota, remate opcional `defeat_final` en dos líneas (flag `cine.defeat_final_enabled`, defecto `true`, pedir a Kenji).
  4. Duración ≤ 3,5 s (B10.3). **Cualquier `restart`/`board_reset` cancela y oculta la tarjeta en el mismo fotograma** (`ChapterCard.cancel()`).
- Derrota: `defeat_drain.ogg` (`audio/briefs T-045`) con el fogonazo: engancharlo en `Audio._on_game_lost` (`audio.gd:316`), no en cine. Nada más cambia (el fundido a negro de GDD §6.4 ya existe).
- Victoria: sin cambios de fase. Los CRT ya pasan a «SALE» (`:103`); añadir M3 `show_ledger(debt + 12)` con la deuda neta (`payout_win 40 − interest_win 52`, leer ambos de `board.json > house`, nunca escribir 12). **La deuda nunca baja** (`house.debt_never_decreases: true`): `CrtScreens` calcula `_debt_shown = _debt_start + Σ delta` durante la sesión (no se guarda).
- Los planos de imagen de §3/§4 de cine (Tento de espaldas, puerta que se entreabre, bombilla quieta) usan clips y marcadores **existentes**; no se implementan en T-049i-1 (modo desarrollo: solo tarjetas + CRT). Quedan como `T-049i.7` para después.

### 4.3 Estados y orden de eventos (para que no haya carreras)

```
game_lost → [main] flash → negro → vuelve imagen (0,5 s)
         → [hud] result_panel_shown(false) ──► RoundEndCard.show (sello + firma)
R pulsada en cualquier momento → board_reset ──► RoundEndCard.cancel(), ChapterCard.cancel(), CrtScreens.restore()
```

`RoundEndCard` escucha `board_reset` para cancelar y guarda `GameState.generation` al iniciar (patrón `call_later`, `game_state.gd:141-146`) para descartar callbacks de una ronda anterior.

## 5. Ficheros nuevos y cambios

### 5.1 Nuevos

| Fichero | Contenido | Dueño |
|---|---|---|
| `game/scripts/cine/cine_timeline.gd` | `class_name CineTimeline`, `RefCounted`, parsea `cine_shots.json`, `starts[]`, `total_s`, `shot_at(t)`, `find_shot(id)` | Fernando |
| `game/scripts/cine/cine_director.gd` | Secuenciador (§1) | Fernando |
| `game/scripts/cine/round_end_card.gd` | Finales (§4) | Fernando |
| `game/scripts/core/user_prefs.gd` | `ConfigFile` `user://prefs.cfg`, `cine/seen` | Fernando |
| `game/scripts/ui/chapter_card.gd` + `game/scenes/ui/chapter_card.tscn` | Tarjeta (§2.2) | Fernando (escena: editor) |
| `game/scripts/ui/typewriter_label.gd` | Texto a máquina 45 ms, SFX | Fernando |
| `game/scripts/ui/card_fonts.gd` | Fuentes con respaldo (§2.3) | Fernando |
| `game/scenes/ui/cine_cam_overlay.tscn` + script | Overlay CAM 2 (§1.5) | Fernando + Ximena (shader) |
| `game/shaders/fx/dy_card.gdshader`, `dy_cam_overlay.gdshader` | Grano, viñeta, scanlines | `lookdev-artist` |
| `game/data/minesweeper3d/cine_shots.json` (+ fuente `design/data/minesweeper3d/cine_shots.json`) | Tabla de planos (§1.2) | `game-designer` (Kenji) escribe; Fernando lo valida |
| `game/scenes/main/cine_stage.tscn` (instancia en `main.tscn`) | `CineDirector`, `CineCamera`, `Shots`, marcadores | editor (Ximena / `level-designer`) |
| `game/tests/core/test_cine_timeline.gd`, `test_crt_ticker_pool.gd`, `test_user_prefs.gd`, `test_cine_data.gd` | §5.3 | Fernando |

### 5.2 Cambios en lo existente

| Fichero:línea | Cambio |
|---|---|
| `game/data/minesweeper3d/ui_text.json` (copia) | Sincronizar v2.2 desde `design/narrative/minesweeper3d/ui_text.json` (§0.1) |
| `game/data/minesweeper3d/board.json` (+ `design/data/...`) | Claves nuevas pedidas a Kenji: `cine.defeat_final_enabled`, `round_title.overlay`, `cine.skip_after_first_run` (la actual `opening_skippable_after_first_run` ya vale). No inventar valores: leer con fallback (`GameConfig.get_*`; L-082) |
| `game_state.gd:~28` | `var round_index: int = 0`, `var is_cine: bool = false` |
| `game_state.gd:42-56` (zona de setters) | `set_cine(active)` con emisión en `Events` |
| `game_state.gd:75` `new_round()` | `new_round(advance: bool = true)`: `round_index += 1` si `advance` |
| `game_state.gd:133` `accepts_mole_input` | `and not is_cine` |
| `events.gd:32-34` (bloque v2) | `signal cine_state_changed(active: bool)`; `signal round_card_requested(round_index: int)` (emisor: GameState tras `board_reset`; solo si `round_index > 1`) |
| `main.gd:39` (fin de `_ready`) | Instanciar/obtener `CineDirector`, `if should_play_opening(): play_opening()` |
| `main.gd:45` y `:54` | `or GameState.is_cine` junto a `is_paused`; `return` defensivo al principio de `_input` si `is_cine` |
| `camera_rig.gd:101` | `if GameState.is_cine: return` al inicio de `_unhandled_input` |
| `mole.gd` (+`set_cine_control`) | Apagar `_physics_process` / `_unhandled_input` en cine (§1.4) |
| `hud.gd:185` `_connect_events` | Conectar `cine_state_changed` → ocultar `_root`; añadir `get_last_message()` |
| `audio.gd` (nuevo método, ~`:250`) | `cut_ambience(seconds)`; enganchar `defeat_drain` en `:316` |
| `crt_screens.gd:271-278` | Pool al azar (§3.2); quitar `_ticker_i` (`:29`) |
| `crt_screens.gd:223-241,238` | `_cam_label` miembro, parpadeo `crt_fail_*`, rotación `crt_cam_*` (§3.3) |
| `crt_screens.gd:61-65` | Conectar `Events.round_card_requested` y `Events.flag_placed` (T5, una vez por sesión) |
| `crt_screens.gd` (nuevos métodos) | `show_card`, `show_ledger`, `set_power`, `show_text_only`, `restore` (§3.4) |
| `crt_screens.gd:10,194-203` | Fuente VT323 vía `CardFonts.crt()` (opcional) |
| `game/tests/test_smoke.gd:12-15` | Añadir `cine_shots.json` a `SYNCED_DATA` |
| `game/ARCHITECTURE.md` | Nueva sección `## 14. Cine (T-049)`: autoload ninguno (el `CineDirector` es hijo de Main), nuevas señales en §5, `UserPrefs`, `round_index`, flujo de §4.3. En el mismo encargo que la implementación |

## 6. Tests que añadir (`McpTestSuite`, como `test_smoke.gd`)

1. **`test_cine_timeline.gd`** (puro, sin escena): `sum(dur_s) == cine.opening_total_s (39)`; `shot_at(0)==1`, `shot_at(38.9)==12`; los acumulados crecen estrictamente; ningún `card` fuera de `T1/T2/T3`; las tarjetas a negro `≥ 3.0 s` salvo T3 (B10.3, T1 2,5 s por decisión de cine, anotado); todo `sfx` nombrado existe en `res://assets/audio/sfx/<n>.ogg`; todo `camera` existe como marcador o `""`.
2. **`test_crt_ticker_pool.gd`**: con `UiText` v2.2, `get_variant_keys("crt_ticker_").size() == 19`; 500 llamadas a `pick_variant` con el mismo `last` nunca devuelven `last`; `get_variant_keys("crt_cam_")==4` y `crt_fail_` ==4. Falla si la copia de `game/data` quedó en v2.1 (§0.1).
3. **`test_user_prefs.gd`**: escribe/lee `cine/seen` en un `user://` temporal (ruta inyectable); sin fichero devuelve el defecto; **no existe ninguna clave de cine en `GameState`/partida**.
4. **`test_cine_data.gd`**: `board.json` cumple `house.chapter_number_offset == 2`, `payout_win - interest_win == -12` (la deuda sube 12), `debt_never_decreases == true`; todas las claves `cine_*`, `round_title_*`, `round_end_chapter`, `defeat_final` existen en ES y EN y respetan `max_chars` tras rellenar `{n}` (22/25 de B10).
5. **Humo (`test_smoke.gd`)**: `Main` instancia con `--no-cine`; tras `_ready`, `GameState.is_cine == false` y `get_viewport().get_camera_3d()` es la `CameraRig`. Con `--cine-force` (modo no headless, lo corre Ximena/QA con `project_run`): `is_cine == true` durante la apertura, `logs_read` sin errores.
6. **Manual (QA modo desarrollo):** primer arranque no se salta; segundo, cualquier tecla; `R` durante la tarjeta final la corta; capturas de T3, T4 y la derrota a cámara de juego (1–3).

## 7. Riesgos

| # | Riesgo | Mitigación |
|---|---|---|
| R1 | `ui_text.json` de juego en v2.1 (§0.1): faltan 14 tickers, 5 cams y 4 fails | Primer paso: sincronizar; `test_crt_ticker_pool` lo detecta |
| R2 | Poses de Tento en cine (tumbado, cojeando, olfateo, vara) dependen de clips que no he verificado: `MoleAnimator` tiene `defeat_loop`, `walk`, `probe` (`mole_animator.gd:25-28`); «olfateo» y «pata con férula» pueden no existir | Plan de reducción: plano 7 usa `walk` lento; plano 5 solo ve la compuerta sin Tento; los clips nuevos los pediría al `animador`, no entran en T-049i |
| R3 | `Mole` pelea con la pose (`_physics_process`) | `set_cine_control` (§1.4); si da guerra, fijar `process_mode = DISABLED` durante cine |
| R4 | `CameraRig` y `CineCamera` a la vez: la `Camera3D` actual se cambia con `current`; el ratón sigue capturado | `is_cine` corta `_unhandled_input` (§1.3); `Input.mouse_mode` no se toca |
| R5 | Apertura de 39 s en el arranque de los tests/CI cuelga la partida | `should_play_opening()` falso en headless y con `--no-cine`; **QA y `qa_driver.gd` usan `--no-cine`** |
| R6 | Faltan SFX: pitido de oído (plano 1), pitido de cámara (plano 6), toc (plano 10), murmullo de arriba y bisagra. El brief de audio solo da `chapter_cut_01/02`, `stamp_house_*`, `typewriter_*`, `crt_power_on`, `pencil_sign`, `defeat_drain` | Se reutiliza lo que existe (toc = impacto de sondeo; resto en silencio hasta que `sound-designer` los entregue); `cine_shots.json` lista `sfx: []` y no falla si el fichero no existe (`push_warning`). Pedir a `sound-designer`: `ear_ring`, `cam_beep`, `crowd_murmur` |
| R7 | `typewriter_return.ogg` sin escucha (brief de audio) | Fernando lo oye antes de enganchar; si suena mal, desactivar con constante, no borrar |
| R8 | T3 sobre negro bloquea ~1,2 s al arrancar | Decisión de Johannes; reversible por datos (§2.1) |
| R9 | `round_index` salta con `R`: la tarjeta T4 aparece también al reiniciar | Es intencionado (cada ronda nueva = capítulo). Si molesta, `board.json round_title.on_restart: false` |
| R10 | Sombras y luces de la sala apagadas en el plano 11 requieren grupo `room_lights` y editor | Marcado a Ximena; el plano degrada a «M5 sola con sala encendida» |
| R11 | Rendimiento: grano y viñeta a pantalla completa con `hint_screen_texture` | Solo en tarjetas y overlay, no en juego; shader mínimo; no hay segunda cámara ni segundo `World3D` |

## 8. Orden de trabajo recomendado (cascada, modo desarrollo)

1. **T-049i.1** (sin editor, lo hace Fernando): sync `ui_text.json` v2.2; `UserPrefs`; `GameState.round_index/is_cine`; señales; `CardFonts`; `ChapterCard` script+escena de texto; tests 1–4.
2. **T-049i.2** (sin editor): `crt_screens.gd` ticker/cam/fail + API §3.4; test del pool.
3. **T-049i.3** (editor, Ximena): `cine_stage.tscn` con marcadores y grupo `room_lights`; `chapter_card.tscn` si Fernando no puede por MCP.
4. **T-049i.4**: `CineTimeline` + `CineDirector` + `cine_shots.json` (T2 y T1/T3 primero: tarjetas negras; luego 5–11).
5. **T-049i.5**: tarjetas de ronda T3/T4/T5 + `RoundEndCard`.
6. **T-049i.6**: audio (`cut_ambience`, `defeat_drain`, sellos, máquina).
7. **T-049i.7** (después): planos de imagen de derrota y victoria (§4.2 último punto), shaders de grano/viñeta/scanlines con `lookdev-artist`.

Verificación final (modo desarrollo): el juego arranca con y sin `--no-cine`, 0 errores en `logs_read`, tests automáticos en verde.

## 9. Estado y fase 2 (actualizado 2026-12-14 por Junior)

### 9.1 Hecho en fase 1 (Fernando)
`UserPrefs`; `GameState.set_cine/is_cine/round_index/new_round(advance)`; señales `cine_state_changed` y
`round_card_requested`; `CardFonts`; `ChapterCard` (script y escena); `CineTimeline`; `CineDirector` (tarjetas, CRT,
luces, sfx de plano, T3 posterior); API de `crt_screens.gd` (T4/T5 incluidas); flags `--no-cine` y `--cine-force`;
`main.gd` crea el director. Descripción real en `ARCHITECTURE.md` §14.

### 9.2 Lista de comprobación de la fase 2 (Fernando)
- [x] **Tento en cine.** (T-049i.5) `Mole.set_cine_control(active)` apaga `_physics_process` y `_unhandled_input`; `CineDirector`
  llama a `set_cine_control(true)` en `play_opening` y `false` en `_finish`/aborto. Por plano lee `mole.marker` y
  `mole.clip` del JSON: `mole.global_transform = marker.global_transform` y `mole.animator.play(clip)`. Plano 2: `defeat_loop`.
  Si falta el marcador, aviso y sigue. Ojo: no dejar a Tento bloqueado si el director se libera a medias (`_exit_tree`).
- [x] **Overlay CAM 2.** (T-049i.5, en código: `CineCamOverlay`; sin subtítulo por T-049r) `scenes/ui/cine_cam_overlay.tscn` (capa 15, ver §1.5): `●`+`crt_cam_2` en rojo, código de tiempo
  `MM:SS` por `_process`, scanlines/viñeta y subtítulo `crt_cam_shot7_sub`. Se muestra solo si el plano trae `cam_overlay: true`
  y se oculta en el plano siguiente y al abortar.
- [x] **Audio de `cine_shots.json`** (T-049i.5) (Kenji ya lo añadió en `design/data/`; copiar a `game/data/` primero y comparar con
  `diff`, L-081/L-082):
  - `sfx_at_s`: diccionario `nombre -> segundo` o `nombre -> [segundos]` relativo al inicio del plano. Programar con el reloj del
    director (`_t - starts[i]`), no con `Timer`/`await`. Hoy `_play_sfx` solo reproduce el último de la lista (ver 9.3 #1): usar un pool de reproductores.
  - `loop` y `loop_fade_out_s`: sonido en bucle que dura el plano y se atenúa los últimos `loop_fade_out_s`; parar al cambiar de
    plano, saltar o abortar. Sin salida de audio (driver Dummy) no crear nada, como `has_audio_output`.
  - bloque `audio_t056c`: leerlo en `CineTimeline` y exponerlo; documentar en `ARCHITECTURE.md` §14 qué claves consume cada nodo.
- [ ] **`RoundEndCard`** (`scripts/cine/round_end_card.gd`): escucha `Events.result_panel_shown(won)`, nunca retrasa `R`
  (se cancela con `board_reset`). Derrota: sello rojo `stamp` + mensaje del HUD (sin elegirlo dos veces) + firma a lápiz
  + remate `defeat_final` si `cine.defeat_final_enabled`. Victoria: sello y firma, libro M3 con `show_ledger`. Ver §4.
- [ ] **`TypewriterLabel`** (`scripts/ui/typewriter_label.gd`): 45 ms por carácter, `typewriter_key_short_01..04` al azar sin
  repetir (usar `CrtScreens.next_from_bag` o extraer la bolsa a `studio_lib`: ya sería la tercera vez, regla de dos),
  `typewriter_return` al acabar la línea, espera 0,4 s tras la tarjeta. Sin audio: no falla.
- [ ] Tests: `sum(dur_s) == total_s == cine.opening_total_s`; `sfx_at_s` dentro de `[0, dur_s]`; `--no-cine` no crea nada.
- [ ] Cierre: arranque con y sin `--no-cine`, 0 errores en `logs_read`, tests en verde.

### 9.3 Hallazgos de revisión de la fase 1 (Junior, lectura de código)
1. **Media.** `cine_director.gd:_play_sfx` (~l.218) usa un solo `AudioStreamPlayer`: un plano con varios `sfx` solo suena el
   último, y un sfx corta al anterior del plano previo. Pool de N reproductores o uno por sfx.
2. **Media.** `cine_director.gd:_input` (~l.100) y `_end_opening` (~l.150): si T3 trae `blocks_input=false`, se hace
   `set_cine(false)` pero el director sigue en `POST` y `_input` continúa consumiendo la entrada hasta `_finish`. Debe
   dejar pasar la entrada cuando `not GameState.is_cine`.
3. **Baja.** `cine_director.gd:_apply_crt` (~l.140): `GameState.config.get_section("house")` sin comprobar `config == null`,
   al contrario que `play_opening` y `_end_opening`.
4. **Baja.** `cine_director.gd:_enter_shot`: con un tirón de frames `shot_at` salta planos y sus `sfx` se pierden. Con
   `sfx_at_s` en fase 2 conviene disparar todo lo vencido entre `_t` anterior y actual.
5. **Baja.** Duplicación: el texto de capítulo se construye en `cine_director.gd:_end_opening` y en
   `crt_screens.gd:_chapter_text` (l.444), cada uno con su offset (`house.chapter_number_offset`; el CRT tiene su copia, defecto 2).
   Extraer a una función de `UiText`/`GameState`.
6. **Baja.** `crt_screens.gd:restore` (l.410) reinicia libro y ticker; `CineDirector._restore_room` lo llama en cada plano sin
   `crt`, lo que borra una tarjeta T4 en curso si la apertura se solapa. Hoy no ocurre (T4 no sale en la apertura); anotar.
7. **Baja.** `cine_timeline.gd`: `declared_total_s` no se valida contra `total_s` en ejecución, solo debería hacerlo un test.
8. **Baja.** `UserPrefs.path` es estático y los tests no lo restauran: restaurar en `after_each`.
