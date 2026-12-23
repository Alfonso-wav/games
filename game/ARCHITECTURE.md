# Arquitectura — «Sondeo» (MVP, hito M2)

T-006 · Lead programmer · Godot 4.8 / GDScript · Proyecto en `game/` (`res://`)

**Fuentes:** `design/gdd/minesweeper3d/gdd.md` (GDD), `design/specs/minesweeper3d/T-003-core.md` (spec),
`design/data/minesweeper3d/board.json` v3 (datos) y `design/narrative/minesweeper3d/ui_text.json` (textos).
Si este documento contradice la spec en **reglas, valores o nombres de señales**, manda la spec.
Este documento decide **dónde** vive cada cosa y **cómo** se comunica.

Convenciones de código: [`CONVENTIONS.md`](CONVENTIONS.md). Resumen en §10.

---

## 1. Principios

1. **Las reglas son puras.** Todo el buscaminas (minas, números, cascada, victoria, derrota)
   está en `BoardModel`, una clase `RefCounted` sin nodos y con tests. Las escenas solo presentan.
2. **Una autoridad por estado.** `BoardModel` manda en las losas. `GameState` manda en la fase,
   el cronómetro y el contador. Nadie más guarda copias.
3. **Hechos por `Events` y peticiones por señales locales.** Lo que interesa a varios sistemas
   (audio, VFX, HUD, cámara) se emite en el bus `Events` con los nombres de la spec §13. Lo que
   un nodo le pide a un hermano va por una señal local que conecta `Main`.
4. **El reinicio es el arranque.** No se recarga la escena. `GameState.new_round()` emite
   `board_reset` y cada nodo vuelve a su estado inicial en el mismo frame (pilar 4: menos de 1 s).
5. **Lo retrasado se cancela solo.** Todo lo que la spec programa con retardo (impactos,
   anillos, revelados, paneles) pasa por `GameState.call_later()`. Este método se congela en
   pausa y descarta la llamada si hubo un reinicio entretanto (la `generation` de la spec §2).
6. **Datos fuera del código.** Ningún número de tuning se escribe en un script. Todos se leen de
   `board.json` a través de `GameConfig`.

---

## 2. Estructura de carpetas

```
game/
├── project.godot              autoloads, InputMap, ventana. Solo lo toca ingeniería
├── ARCHITECTURE.md            este documento
├── CONVENTIONS.md             estilo de GDScript
├── addons/godot_ai/           plugin MCP. NO SE TOCA
├── addons/studio_lib/         GDScript reutilizable entre juegos (dueño: gameplay-programmer;
│   │                          catálogo en tools/lib/INDEX.md § godot). Sin plugin.cfg: se usa
│   │                          por class_name, no hace falta activarlo
│   ├── core/json_file.gd      JsonFile: cargador de JSON de datos con errores que nombran la ruta
│   ├── core/studio_tween.gd   StudioTween: kill(tween), MIN_SCALE, instancias de MultiMesh ocultas
│   ├── anim/anim_metrics.gd   AnimMetrics (T-019 §5)
│   ├── anim/humanoid_retarget_tools.gd   retarget a SkeletonProfileHumanoid (solo editor, T-021.E4b)
│   └── testing/run_headless.gd   runner de tests sin editor (§9)
├── assets/                    importados por el tech-artist (T-012)
│   ├── models/<categoria>/    .glb  (mole.glb, probe_rod.glb, tile.glb, mine.glb, flag.glb…)
│   ├── textures/              <nombre>_albedo/_normal/_rough.png
│   ├── sprites/  ui/          PNG (glifos 1-8, iconos, paneles, anillo de R)
│   ├── shaders/               .gdshader (resaltado, etc.)
│   ├── audio/sfx/  audio/music/   .ogg (solo el sound-designer escribe aquí)
│   ├── animations/            AnimationLibrary compartidas. tento_ual_library.tres es PROVISIONAL
│   │                          (T-021.E4b, clips UAL); quaternius_ual/ = glb fuente + mapas de huesos
│   └── vfx/                   escenas de partículas (explosión, polvillo)
├── data/minesweeper3d/        COPIAS de los datos de diseño (§7). No se editan a mano
│   ├── board.json            nivel por defecto (jardín, 10x10, losa de 2 m)
│   ├── levels/house_hall.json solo las diferencias sobre board.json (T-629.5; §7 «Niveles»)
│   └── ui_text.json
├── scenes/                    .tscn, una carpeta por feature
│   ├── main/main.tscn         escena principal (application/run/main_scene)
│   ├── board/board.tscn, tile.tscn
│   ├── mole/mole.tscn
│   ├── camera/camera_rig.tscn
│   ├── environment/dark_room.tscn  sala + luz (lighting.tscn eliminado, T-624.4)
│   ├── vfx/explosion_pof.tscn, tile_dust.tscn
│   ├── ui/hud.tscn
│   └── levels/blockout/       SOLO el game-designer (arena en blockout)
├── scripts/                   .gd, mismas carpetas que scenes/
│   ├── autoload/              events.gd, game_state.gd, audio.gd
│   ├── core/                  lógica pura SIN nodos: board_model.gd, probe_result.gd,
│   │                          board_geometry.gd, game_config.gd, mole_motion.gd, ui_text.gd
│   ├── main/  board/  mole/  camera/  ui/  vfx/
└── tests/                     test_*.gd (McpTestSuite): core/ (lógica pura), mole/ (MoleAnimatorTree),
                               animations/ (bibliotecas), studio_lib/ (addon)
                               (§9). qa_tools/ = ayudantes de QA para game_eval (no son suites)
```

Reglas:
- Escena y script van en carpetas paralelas: `scenes/board/tile.tscn` ↔ `scripts/board/tile.gd`.
- `scripts/core/` no puede usar `Node`, `get_tree()`, `Input` ni autoloads. Si una clase lo
  necesita, no es de `core/`.
- Las rutas de assets solo se usan en las escenas (`.tscn`) o en `@export`, nunca como
  cadenas dentro de los scripts.

---

## 3. Árbol de escenas

```
Main (Node3D) main.gd                          process_mode = ALWAYS
├── World (Node3D)                             process_mode = PAUSABLE (se congela en pausa)
│   ├── Lighting (dark_room.tscn)              WorldEnvironment + FocusCone (SpotLight3D)
│   ├── Arena (Node3D)
│   │   └── ArenaBlockout (arena_blockout.tscn) suelo de colisión en y=0,05, muros invisibles,
│   │                                          bordillo con abertura y plataforma (game-designer)
│   ├── Board (Node3D) board.gd  [%Board]
│   │   ├── Tiles (Node3D)                     100 × Tile (tile.tscn), creadas por Board en _ready
│   │   ├── Highlight (MeshInstance3D)         resaltado de la losa objetivo
│   │   └── Effects (Node3D)                   explosión (ExplosionPof); Board la vacía en board_reset
│   ├── TileDust (tile_dust.tscn) TileDust     polvillo y destello de la vara (escucha Events)
│   ├── Mole (CharacterBody3D) mole.gd [%Mole]
│   │   ├── CollisionShape (cápsula de board.json character.capsule_*: r 0,3 · h 1,4, base en y=0)
│   │   └── Visual (Node3D)                    rota con facing
│   │       ├── Pivot (Node3D) → Model (mole_v2_block.glb, girado 180°: mira a −Z)
│   │       └── Animator (MolePlaceholderPoser, mueve Pivot)   provisional: en T-021.E8 este
│   │                                          mismo nodo pasa a MoleAnimatorTree y Model a mole.glb
│   └── CameraRig (Node3D) camera_rig.gd [%CameraRig]   NO es hija del topo
│       └── Yaw (Node3D) → Pitch (Node3D) → Camera (Camera3D, current, fov 60)
├── Vignette (CanvasLayer, layer 0) vignette.tscn   viñeta de pantalla (T-027): ColorRect full_rect, mouse_filter = IGNORE, shader screen_vignette
└── HUD (CanvasLayer, layer 1) hud.gd [%HUD]            process_mode = ALWAYS (panel de pausa)
    └── Root (Control, full_rect, mouse_filter = IGNORE)
```

- `GameState` y `Events` son autoloads; no aparecen en el árbol de la escena.
- `Arena` es un `Node3D` vacío. El game-designer entrega `scenes/levels/blockout/arena_blockout.tscn`
  (T-011) y el gameplay-programmer la instancia como hija de `Arena`. Cuando el arte final esté
  listo, se cambia la instancia y el código no se toca.
- La plataforma de salida y el suelo de colisión cumplen la spec §1. Hay **un único**
  `StaticBody3D` plano con la parte de arriba en y = 0,05. Las losas no tienen colisión.

---

## 4. Componentes y contratos

Los stubs de las escenas ya existen con su API pública. Los cuerpos marcados `# T-013` los implementa el
gameplay-programmer **sin cambiar las firmas**. Si una firma tiene que cambiar, avisa al lead.

### 4.1 Lógica pura (`scripts/core/`) — implementada y con tests

| Clase | Qué es | API principal |
|---|---|---|
| `BoardModel` | Reglas del tablero (spec §2, §4, §5) | `reset(seed)`, `probe(cell) -> ProbeResult`, `toggle_flag(cell) -> FlagChange`, `get_state`, `get_number`, `is_mine`, `get_mines_remaining`, `get_exploded_cell`, `get_unflagged_mine_cells`, `get_wrong_flags`, `place_mines_at` (tests/depuración). Por nivel (T-629.5): `configure_level(...)` fija repartos y zona despejada, `get_initial_open_cells()` y `get_layout_index()` los leen tras `reset()` |
| `ProbeResult` | Resultado de un sondeo | `outcome` (IGNORED/BLOCKED/OPENED/MINE), `was_first_probe`, `opened` + `rings` (BFS), `get_rings()`, `unflagged`, `won`, `auto_flagged` |
| `BoardGeometry` | Rejilla ↔ mundo, sectores y cuadrantes | `cell_to_world`, `world_to_cell`, `target_cell(cell, sector)`, `is_in_bounds`, `sector_from_heading(h, actual, histéresis)`, `sector_to_heading(s)`, `quadrant_from_heading(...)`, `heading_deg(dir)`, `heading_to_direction`, `heading_to_rotation_y` |
| `GameConfig` | `board.json` tipado | campos de `board`, de `character` (velocidades y pasos) y `number_colors`. `get_float/int/bool/color/value(seccion, clave)`, `make_geometry()`, `make_board_model()`. Por nivel (T-629.5): `load_level(path)`, `merge_level(base, level)`, `piece_scale` (= `tile_size_m` / 2), `layouts`, `cleared_cells` |
| `MoleMotion` | Cuentas del movimiento del topo (spec §6.1-§6.4) | `move_direction`, `speed_ratio`, `approach_velocity`, `turn_toward_deg`, `angle_difference_deg` |
| `UiText` | `ui_text.json` por clave | `load_from_file()`, `get_text(clave, params)`, `get_variant_keys(prefijo)`, `pick_variant()` |

`BoardModel.probe()` hace **toda** la lógica en la misma llamada, como pide la spec §5.4:
coloca las minas si es el primer sondeo, abre la cascada, quita banderas y comprueba la victoria.
Si se gana, pone también las autobanderas (`result.auto_flagged`). Lo que se retrasa es solo
la presentación, y de eso se encarga Board.

### 4.2 Autoloads

**`Events`** (`scripts/autoload/events.gd`): solo declara señales; la tabla completa está en §5.

**`GameState`** (`scripts/autoload/game_state.gd`): implementado.

| Miembro | Uso |
|---|---|
| `config: GameConfig` | Se carga en `_ready` desde `res://data/minesweeper3d/board.json`; `load_level` la sustituye |
| `load_level(path = board.json, quiet = false) -> bool` | T-629.5: cambia los datos del nivel y vuelve a `READY`. Antes del `_ready` de la escena (§7 «Niveles»). Si el fichero no vale devuelve `false` y conserva el nivel anterior |
| `phase: Phase` | `READY`, `PLAYING`, `WON`, `LOST` (spec §3) |
| `is_paused`, `elapsed_s`, `mines_remaining`, `generation`, `hint_seen_probe` | Estado de partida (spec §2). `elapsed_s` ya sale limitado a `config.timer_cap_s`: GameState es la única autoridad del tope (T-014 F9); el Hud solo formatea |
| `new_round()` | `board_reset`. Lo llama Main al arrancar y al reiniciar |
| `start_round()` | READY → PLAYING. Emite `timer_started` |
| `set_mines_remaining(v)` | Emite `mine_counter_changed` si cambia |
| `is_looking`, `is_blackout`, `camera_shake_enabled` | Estado v2 (§13). Solo se escriben con sus setters |
| `set_looking(b)` / `set_blackout(b)` / `set_camera_shake(b)` | Cambian el estado y emiten `look_view_changed` / `defeat_blackout_changed` / `camera_shake_toggled`. Único emisor (M1) |
| `lose(cell)` / `win()` | Emiten `game_lost` / `game_won` |
| `set_paused(b)` | `get_tree().paused` + `game_paused` / `game_resumed` |
| `accepts_mole_input()` | READY o PLAYING, y sin pausa |
| `call_later(delay_s, callable)` | Retardo de juego que se congela en pausa y se cancela con el reinicio |

### 4.3 Nodos (stubs; los cuerpos son de T-013)

| Nodo | Responsabilidad | Contrato fijado |
|---|---|---|
| `Main` | Composición: inyecta `mole.board`, `mole.camera_rig` y `camera_rig.target`, conecta `mole.probe_impacted → board.resolve_probe` y `mole.flag_impacted → board.resolve_flag`, y llama a `GameState.new_round()`. **Flujo global de entrada** (§6.5): pausa, salir, R mantenido o instantáneo, pausa al perder el foco y recaptura del ratón | Hecho (composición). Flujo: T-013 |
| `Board` | Tablero = «Board» + «BoardView» de la spec. Tiene un `BoardModel` que reutiliza. Crea una `Tile` por celda (ancho × alto del nivel) y el resaltado de la losa objetivo. Tras `board_reset` muestra abierta la zona despejada, sin eventos de partida ni `start_round()`. Resuelve en el impacto y presenta los anillos | `get_tile_state(cell)`, `resolve_probe(cell)`, `resolve_flag(cell)`, escucha `board_reset`, `target_changed`, `camera_quadrant_changed` |
| `Tile` | Vista de una losa. Sin reglas. `GameConfig.piece_scale` escala lo que viene de modelos o medidas fijas (tapa, bandera, mina, marcas, charco, alcance del piloto); número, cruz y alturas de la tapa salen de datos | `reset()`, `open(number, color)`, `set_flag_visible(visible, by_cascade)`, `show_loss_state(Visual)`, `set_glyph_quadrant(q)` |
| `Mole` | Movimiento (§6), orientación con histéresis, losa objetivo (§7), validación al pulsar y bloqueos (§8). Las animaciones (§14) las pide por nombre a su `animator` (§4.4) | Señales locales `probe_impacted(cell)` y `flag_impacted(cell)`. Lee `board.get_tile_state()`. Emite en Events `target_changed`, `footstep`, `probe_started`, `flag_started` y `action_blocked`. `@export var animator: MoleAnimator` |
| `CameraRig` | Cámara orbital (§9): yaw, pitch, zoom, sacudida y cuadrante de glifos. Vista fija y ocultado de techo por datos de nivel (T-629.6, §7) | `target`, `yaw_deg`, `get_yaw_deg()`. Emite `camera_quadrant_changed` |
| `Hud` | Contador, cronómetro (lee `GameState.elapsed_s` cada frame), pista, anillo de R y paneles. Textos por clave de `ui_text.json` | `format_time()` y `format_mines()` (hechos). Emite `result_panel_shown` |

**Validación y resolución (spec §5.2):** Mole valida **al pulsar** y lee el estado con
`board.get_tile_state()`. Si la acción está bloqueada, Mole emite `action_blocked`. Si es válida,
emite `probe_started` o `flag_started`, aplica el bloqueo y programa el impacto con `GameState.call_later`. En el
impacto, Mole emite su señal local y Board resuelve. **Mole nunca modifica el tablero.**

### 4.4 Animación del topo: `MoleAnimator` (T-021.E2)

`Mole` no conoce ni el `AnimationPlayer`, ni el `AnimationTree`, ni el cuerpo provisional. Solo habla
con un nodo `MoleAnimator` (`scripts/mole/mole_animator.gd`) que recibe por
`@export var animator: MoleAnimator` (en `mole.tscn` apunta a `Visual/Animator`).

| Miembro | Contrato |
|---|---|
| `play(anim: StringName)` | Reproduce desde el principio. Nombres de la spec §14 (`idle`, `walk`, `run`, `probe`, `flag`, `victory`, `defeat`…). Mole solo la llama al cambiar de animación o al repetir una acción |
| `get_length(anim) -> float` | Duración en s (0 si es de bucle o no existe) |
| `snap_to_rest()` | Pose de reposo sin transición (`board_reset`) |
| `set_locomotion_speed(speed_mps)` | Velocidad horizontal real, cada frame de física. La implementación la traduce a mezcla y ritmo (`TimeScale` = v_real / v_autor) |
| señal `marker_reached(marker)` | `&"impact"`, `&"plant"`, `&"step_l"`, `&"step_r"`. Solo para sonido y efectos |

- **Los tiempos de juego mandan** (L-006): `probe_impact_delay_s` y `flag_move_lock_s` siguen en
  `board.json`; las reglas se resuelven con `GameState.call_later`, nunca con un marcador de animación.
- La base no anima nada: es un animador nulo válido (tests, o un topo sin modelo).
- `@export var target: Node3D` está en la **base** (T-014b): la raíz visual que anima la implementación
  (`Visual/Pivot` en `mole.tscn`). Así sobrevive al cambio de script de E8 sin tocar la escena.
- **Implementaciones:**
  - `MoleAnimatorTree` (`scripts/mole/mole_animator_tree.gd`, T-021.E7b): la que usa `mole.tscn` desde
    T-021.E6, con el modelo con esqueleto `mole_v2_rig.glb`. Ver §4.4.1 y, mientras falten clips, §4.4.2.
  - `MolePlaceholderPoser` (`scripts/mole/placeholder_poser.gd`): **provisional**. Mueve con tweens
    su `target` (`Visual/Pivot`). No emite marcas (Mole usa el respaldo de pasos por distancia). Hoy
    hace dos papeles: respaldo de gestos dentro de `MoleAnimatorTree` (`Visual/Animator/Fallback`) y
    animador único de `mole_block.tscn` (topo sin rig). Se borra en T-021.E8.

#### 4.4.1 `MoleAnimatorTree`

`@export var animation_player: AnimationPlayer` (el del glb: solo aporta los clips). Vacío = el primero
que haya bajo `target` (`find_animation_player`, T-014b). En `_ready` (o a
mano en los tests con `setup(config, player)`) crea un `AnimationTree` hijo **por código** a partir de
`GameState.config`; no hay `.tres` del árbol ni tiempos en el script.

```
StateMachine: Start → Locomotion; Locomotion → victory/defeat (end_state_xfade_s, inmediata);
              victory → victory_loop, defeat → defeat_loop (At End, sin fundido)
Locomotion (BlendTree):
  idle ─────────────────────────────────────────┐
  Gait (BlendSpace1D walk/run, SYNC_MODE_CYCLIC_MUTABLE) → GaitScale (TimeScale) ─ Move (Blend2) ─ action (OneShot) → output
  probe / flag → ActionSelect (Transition) ──────────────────────────────────────────┘ (entrada shot)
```

| Miembro | Contrato |
|---|---|
| `setup(config, player)` | Monta el árbol, `callback_mode_process = MANUAL` y lo deja en reposo |
| `advance(delta)` | Avanza el árbol y emite las marcas cruzadas en el mismo frame. Lo llama `_process` (pausable) |
| `static build_tree_root(config)` | Árbol completo desde datos (inspección, Q3) |
| `static marker_table(config)` | Marcas por clip: `animation.<clip>_footstep_frames` → `step_l`/`step_r`; `impact` y `plant` en `round(*_impact_delay_s × fps)` |
| `get_gait() -> MoleGait` | Cuentas de la mezcla (`scripts/core/mole_gait.gd`): `blend_position`, `move_amount`, `time_scale` (v_real / v_dibujada con el ciclo real del motor, L-015, y la velocidad de autor separada del punto, L-017) |
| `emits_step_markers()` | `true`: Mole no usa el respaldo por distancia (la base y el placeholder devuelven `false`) |
| `walk/run_author_speed_override_mps` | Solo para bibliotecas provisionales (UAL: 0,33 / 1,95). 0 = `character.walk/run_clip_author_speed_mps` de los datos (opcionales; si faltan, = los puntos) |
| `get_current_state()`, `is_action_active()`, `get_animation_tree()` | Consultas para tests y depuración |

Reglas (L-015):
- **idle fuera del BlendSpace1D.** Con `CYCLIC_MUTABLE`, el motor sincroniza todas las entradas a la media
  ponderada de longitudes; idle (3 s) dentro frenaría walk. Va por el `Blend2` `Move`.
- **Marcas desde datos, no pistas de método.** Se detectan por el cabezal (`current_position`) de cada
  clip. Solo emite el clip dominante (walk si `v < walk_run_threshold_mps`, run si no) y la acción en curso.
- Pasos: el animador declara `emits_step_markers()`; Mole usa el respaldo por distancia solo si es
  `false` (T-014 F2). No hay interruptor en la escena.
- Velocidad de autor ≠ punto del BlendSpace (L-017, T-021.E7c): los puntos son `walk/run_anim_speed_mps`;
  el `TimeScale` usa la de autor (`MoleGait`). Con los clips propios coinciden.
- `animation.reset_xfade_s` (T-014 F3): 0 = `snap_to_rest` instantáneo (spec); > 0 = fundido por las
  transiciones `victory*/defeat* → Locomotion` (solo `travel`). `locomotion_max_transition_s`: la mezcla
  no suaviza, así que la cota la marca la aceleración de Mole (`MoleGait.full_transition_s`, con test).
- `snap_to_rest` con fundido: el `play(idle)` que Mole hace justo después viaja (`travel`) en vez de
  `start`, que cortaría el fundido (revisión E7c, con test).
- El cambio de script de `Visual/Animator` a `MoleAnimatorTree` ya se hizo en T-021.E6. En E8 queda
  sustituir `Visual/Pivot/Model` por el glb final y retirar los clips provisionales (§4.4.2). `target`
  (`../Pivot`) ya está en la escena y el árbol busca debajo el `AnimationPlayer`; `mole.gd` no se toca.
  Lo vigilan `mole::test_mole_scene_animator_is_swappable_node` y `test_mole_scene_uses_rig_with_fallback`.
- **Medida de calidad:** `AnimMetrics` (`addons/studio_lib/anim/anim_metrics.gd`) muestrea el
  `Skeleton3D` y devuelve el JSON de los criterios Q1, Q2, Q4, Q5 y Q8 de T-019 §5 (lo usa la escena
  de prueba de T-021.E6).

#### 4.4.2 Clips provisionales (T-021.E6, revisado en T-021.E15)

El glb provisional `mole_v2_rig.glb` solo trae `walk`, `run` e `idle_grip`. Para no tener un árbol
distinto por cada exportación, `MoleAnimatorTree` completa en `setup` (`_prepare_clips`) la librería
que ve el árbol con tres piezas, todas en el grupo «Clips provisionales» del inspector:

| Pieza | Qué hace | En `mole.tscn` hoy |
|---|---|---|
| `clip_aliases: Dictionary[StringName, StringName]` | Clip de la spec → clip del glb que lo sustituye. Solo se aplica si el glb **no** trae ya el nombre de la spec | `{idle: idle_grip}` |
| `fallback_animator: MoleAnimator` | Respaldo que hace el gesto en el pivote mientras el cuerpo está quieto. Recibe `play` de los suplentes y de `idle/walk/run` (para volver al reposo al moverse) y `snap_to_rest` | `Visual/Animator/Fallback` (`MolePlaceholderPoser`, `target = Visual/Pivot`) |
| `stand_in_clip: StringName` | Pose del cuerpo para cada **suplente**. Si el glb ya no la trae, se usa `idle` | `idle_grip` (valor por defecto) |

Suplente = copia (`duplicate()`) de `stand_in_clip` con la longitud de la spec
(`animation.<clip>_frames`, o `walk/run_cycle_frames`, entre `animation.fps`) y el bucle de la spec
(`LOOPED_CLIPS`). El cuerpo no se mueve, pero el clip tiene pistas, así que su cabezal avanza y las marcas
`impact`/`plant` y las cadenas `victory → victory_loop` funcionan igual que con el clip real (L-015).
La longitud se copia también al `<clip>_length_s` del respaldo, para que el gesto dure lo mismo que
`get_length`. `get_stubbed_clips()` dice cuáles son suplentes (tests y depuración).

Reglas:
- **El recurso importado no se toca.** Se crea una `AnimationLibrary` nueva con las mismas `Animation` del
  glb (compartidas, solo lectura), más los alias y suplentes como copias, y se sustituye la librería `""`
  **solo en ese `AnimationPlayer`** (instancia en juego; el script no es `@tool`). Si no hace falta añadir
  nada, el player no se toca.
- **Gana el clip real, sin tocar la escena.** Cada alias y suplente se crea solo si el nombre de la spec
  falta en el glb. Al reimportar con un clip propio (`probe`, por ejemplo), ese clip entra en el árbol, deja
  de ser suplente y el respaldo deja de recibir su `play`.
- No hay pistas de método ni nada que reimportar: longitudes y marcas salen de `board.json`.

**Retirada** (cuando el glb traiga los 9 clips de `REQUIRED_CLIPS`; lo hace `gameplay-programmer` en E8):
1. Comprobar que `get_stubbed_clips()` está vacío con el glb nuevo. Con todo real, el patrón ya es inerte.
2. En `mole.tscn`, borrar `Visual/Animator/Fallback` y vaciar `clip_aliases`.
3. Borrar `mole_block.tscn`, `placeholder_poser.gd` y el test `mole::test_mole_scene_uses_rig_with_fallback`
   (o reescribirlo para el glb final).
4. Borrar el grupo «Clips provisionales» y `_prepare_clips` si ningún otro personaje lo usa (si lo usa,
   se extrae a `studio_lib/anim/`).

**Vuelta atrás:** `scenes/mole/mole_block.tscn` es el topo anterior (modelo sin rig `mole_v2_block.glb`
+ `MolePlaceholderPoser` como animador único), con el mismo árbol de nodos y los mismos `unique_id`. Si
el rig falla en una prueba, se cambia la instancia `World/Mole` de `main.tscn` a esa escena; `mole.gd` no
cambia.

### 4.5 Ojos neón de Orox v3: `OroxEyeController` + `OroxEyeTic` (T-240, spec `orox_v3_eyes.md`)

Dos nodos hermanos, hijos de `Mole`. El cableado en `mole.tscn` lo hace T-209.5.

| Nodo | Script | Papel |
|---|---|---|
| `OroxEyeTic` | `scripts/mole/orox_eye_tic.gd` | Copia local de los materiales L/R, reposo de uniforms y luces, y el tic. **Solo el ojo L y su luz** (D-019). Con `external_driver = true` deja de escribir energía y solo mueve el blend shape `eye_tic`; el controlador lee `current_factor()` |
| `OroxEyeController` | `scripts/mole/orox_eye_controller.gd` | Lee `res://data/orox/orox_eyes.json` (copia de `design/data`, sincronizada por `test_smoke`) y escribe `iris_energy`, `core_energy`, `core_scale` y `light_energy` cada fotograma: `reposo × estado × distancia × presión × pico × derrota × respiración`, con límites, × tic solo en el L |

- **Fuentes de estado (solo reales):** `MoleAnimator.state_changed` (estado) y `marker_reached`
  (picos `impact`/`plant`), y en `Events` `board_reset`, `game_paused`/`game_resumed`, `look_view_changed`,
  `defeat_blackout_changed`, `cine_state_changed` y `mine_exploded`. Un estado que no está en el JSON se ignora.
- **Reposo capturado una vez** en `bind()` (idempotente); nunca se multiplica sobre el valor actual.
- **Transiciones** smoothstep (`Glide`) desde el valor visible; **reloj de fase único** que no se
  reinicia (solo se congela en pausa). `board_reset`: idle en el mismo fotograma (secuencia, picos y
  arranque de reserva cancelados); el zumbido se desliza 0,3 s.
- **v2 (StandardMaterial3D):** el controlador no conduce nada y el tic sigue con su propio
  comportamiento.
- Zumbido: `hum_player`/`hum_layer_player` opcionales (si faltan, solo se calculan los dB). Distancia de
  cámara en vivo; `distance_override_m` fija para tests y cine. `pressure_source: Callable` (por defecto
  `PressureMeter`).
- Tests: `tests/mole/test_orox_eye_controller.gd` (criterios 1–8 y 10) y `tests/mole/test_orox_eye_tic.gd`.

---

## 5. Señales globales (`Events`)

Los nombres y parámetros son los de la spec §13, que son **vinculantes**. Solo emite el dueño; los demás escuchan.
Celdas: `Vector2i(col, row)`.

| # | Señal | Emisor | Oyentes típicos |
|---|---|---|---|
| 1 | `board_reset()` | GameState | Board, Mole, CameraRig, Hud, Audio |
| 2 | `target_changed(cell, has_target)` | Mole | Board (resaltado) |
| 3 | `footstep()` | Mole | Audio |
| 4 | `probe_started(cell)` | Mole | (animación local), Audio |
| 5 | `tile_probed(cell)` | Board | Audio, VFX de la vara |
| 6 | `mines_placed(first_cell)` | Board | Depuración (F1) |
| 7 | `timer_started()` | GameState | Hud (oculta la pista) |
| 8 | `ring_opened(ring, cells)` | Board | Audio (tono por anillo) |
| 9 | `tile_opened(cell, number)` | Board | VFX de polvillo |
| 10 | `flag_started(cell, placing)` | Mole | (animación local) |
| 11 | `flag_placed(cell, auto)` | Board | Audio (solo si no es `auto`) |
| 12 | `flag_removed(cell, by_cascade)` | Board | Audio (por cascada, una vez) |
| 13 | `mine_counter_changed(value)` | GameState | Hud |
| 14 | `action_blocked(cell, action)` | Mole | Board (destello), Audio |
| 15 | `mine_exploded(cell)` | Board | VFX, CameraRig (sacudida), Mole (caída), Audio |
| 16 | `game_lost(cell)` | GameState | Hud, Main (cancela R), Audio (ducking) |
| 17 | `loss_revealed(mine_cells, wrong_flag_cells)` | Board | Audio (`sting_lose`) |
| 18 | `game_won(time_s)` | GameState | Mole (celebración), Hud, Main, Audio |
| 19 | `result_panel_shown(won)` | Hud | — |
| 20 | `restart_hold_progress(ratio)` | Main | Hud |
| 21 | `restart_hold_cancelled()` | Main | Hud |
| 22 | `game_paused()` / `game_resumed()` | GameState | Hud, Main (ratón), Audio |
| v2 | `look_view_changed(active)` | GameState (`set_looking`) | PostFx, Hud («REC») |
| v2 | `defeat_blackout_changed(active)` | GameState (`set_blackout`) | Hud |
| v2 | `camera_shake_toggled(enabled)` | GameState (`set_camera_shake`) | Hud |
| — | `camera_quadrant_changed(quadrant)` | CameraRig | Board → Tiles. *Extra de ingeniería, no está en la spec* |

Notas:
- `restart_hold_progress` no va en pasado, pero la spec manda sobre la convención.
- En «Emisor», la spec sugería «Game» para R y pausa. Aquí R lo emite Main, porque es quien lee la
  entrada, y la pausa la emite GameState, que es el dueño del estado.
- **Audio:** cuando llegue el audio (T-010), se crea el autoload `Audio`
  (`scripts/autoload/audio.gd`, registrado después de `GameState`). Escuchará `Events` y nunca
  emitirá eventos de partida. Los nodos de juego no reproducen sonidos de UI ni de partida: solo emiten.

---

## 6. Flujos

### 6.1 Arranque y reinicio (spec §3, `board_reset`)
`Main._ready` → conecta → `GameState.new_round()`: `generation += 1`, `phase = READY` y
cronómetro a 0 → `Events.board_reset` → Board (`model.reset(debug.seed)`, Tiles al instante), Mole
(posición inicial y sector 0), CameraRig (yaw = 0, conserva pitch y distancia), Hud (paneles fuera)
→ `Events.mine_counter_changed(15)`. Todo pasa en el mismo frame.

### 6.2 Sondeo
```
Mole (is_action_just_pressed "probe", accepts_mole_input, sin bloqueo, con objetivo)
  ├─ get_tile_state(t) ≠ COVERED → Events.action_blocked(t, &"probe")
  └─ COVERED → Events.probe_started(t); bloqueo 0,15 s;
       GameState.call_later(probe_impact_delay_s, → probe_impacted.emit(t))
Board.resolve_probe(t)
  Events.tile_probed(t)
  r = model.probe(t)
  si r.was_first_probe: Events.mines_placed(t); GameState.start_round()   → timer_started
  si r.outcome == MINE: Events.mine_exploded(t); GameState.lose(t)        → game_lost
       call_later(loss_reveal_delay_s → Tiles + Events.loss_revealed(...))
  si OPENED: GameState.set_mines_remaining(model.get_mines_remaining())
       por anillo d: call_later(min(d·ring_delay, max_delay) →
           Events.ring_opened(d, celdas); por celda Tile.open() + Events.tile_opened;
           banderas quitadas de ese anillo → Events.flag_removed(c, true))
       si r.won: GameState.win() → game_won;
           call_later(auto_flag_delay_s + i·stagger → Tile + Events.flag_placed(c, true))
```
Si el resultado es `BLOCKED` o `IGNORED` en el impacto (por ejemplo, porque cambió entre la
pulsación y el impacto), Board no hace nada más.

### 6.3 Bandera
Es igual que el sondeo, con `flag_started(t, placing)`, `flag_impact_delay_s` y `Board.resolve_flag(t)`:
`model.toggle_flag(t)` → `Events.flag_placed(t, false)` o `flag_removed(t, false)` → `GameState.set_mines_remaining`.

### 6.4 Victoria y derrota
La lógica pasa en el frame del impacto (§6.2). Las secuencias de presentación (revelado a 0,5 s,
paneles a 0,8 o 1,0 s, autobanderas) son `call_later`, así que R las cancela al instante.

### 6.5 Flujo global de entrada (Main)
- `pause` → `GameState.set_paused(!is_paused)`. Ratón libre en pausa y capturado fuera de ella.
- `quit` solo en pausa → `get_tree().quit()`.
- `restart`: en READY o PLAYING se mantiene `restart_hold_s` y se emite `restart_hold_progress`
  cada frame. Al llegar a 1 → `new_round()`. Al soltar → `restart_hold_cancelled`. En WON o LOST
  → `new_round()` con `just_pressed`. En pausa se ignora. Ver los casos límite de la spec §8.4 y §15.10.
- `NOTIFICATION_APPLICATION_FOCUS_OUT` → pausa (spec §12).
- Un clic con el cursor sin capturar solo recaptura el ratón; Main marca el evento como manejado (spec §9.3).

### 6.6 Pausa
`get_tree().paused = true`. `World` es PAUSABLE, así que se congelan el topo, la cámara, las
animaciones y los tweens de las Tiles. Los tweens deben crearse con `create_tween()` desde el
nodo, que hereda la pausa. Los `call_later` usan `create_timer(..., process_always = false)`.
`GameState` hereda PAUSABLE, así que el cronómetro se para. `Main` y `HUD` son ALWAYS.

---

## 7. Datos

- **Fuente:** `design/data/minesweeper3d/board.json` (diseño) y `design/narrative/minesweeper3d/ui_text.json`
  (director-creativo). Ingeniería nunca los edita.
- **Copia del juego:** `game/data/minesweeper3d/` (`res://data/...`). El juego exportado no puede leer
  fuera de `res://`, por eso se copian.
- **Sincronizar** (lo hace ingeniería cuando diseño avisa de un cambio, desde la raíz del repo):
  ```
  cp design/data/minesweeper3d/board.json game/data/minesweeper3d/board.json
  cp design/narrative/minesweeper3d/ui_text.json game/data/minesweeper3d/ui_text.json
  ```
  El test `smoke::test_game_data_matches_design_source` falla si las copias no coinciden con la fuente.
- **Versión:** `GameConfig.SUPPORTED_VERSION = 3`. Si diseño sube `version`, la carga falla con un
  error claro hasta que alguien revise la spec y actualice `GameConfig`. Así no se juega con datos
  que el código no entiende. Además, `GameConfig.REQUIRED_V3_KEYS` lista las claves que v3 añadió o
  renombró (`character`, `animation`, `vfx`): si falta una, el fichero se rechaza entero con su nombre.
  Un cambio de versión o de claves va en el mismo lote que su adaptación en ingeniería (L-011).
- **Carga:** en `GameState._ready`, mediante `GameConfig.load_from_file()`, y otra vez solo si se cambia de
  nivel con `GameState.load_level()`. Los demás leen `GameState.config`. Las claves que empiezan por `_` son comentarios y se ignoran.
- **Niveles (T-629.5):** un nivel es `board.json` más `levels/<nivel>.json` con **solo las diferencias**
  (`GameConfig.merge_level`: funde diccionarios clave a clave y sustituye las listas enteras).
  - Orden: `GameState.load_level(path)` en el `_enter_tree` de la raíz de la escena, antes de que Board, Mole,
    cámara y Hud hagan `_ready` (leen la configuración una vez). Cambiar de nivel = cargar datos y volver a
    instanciar la escena. Sin argumentos vuelve a `board.json`.
  - Claves opcionales de `board`: `layouts` (lista de repartos de `{row, col}`, cada uno con `mines` minas; sale
    uno por ronda sin repetir el anterior) y `cleared_cells` (losas abiertas al empezar). El error de validación
    nombra el fichero.
  - Escala: `piece_scale` = `tile_size_m` / 2. La aplican `Tile` y `FlagMasts` (mástil plantado y bandera
    lanzada). Las cachés estáticas de `Tile` (mallas y materiales del número) llevan las medidas en la clave.
  - No cubierto: `Audio` es autoload y lee `audio` y `mole` al arrancar, así que un nivel no puede sobrescribir
    esas secciones para el sonido.
  - Copia: `cp design/data/minesweeper3d/levels/*.json game/data/minesweeper3d/levels/` (DATACHECK la compara).
- **Cámara por nivel (T-629.6):** la sección `camera` del nivel elige la vista. Sin estas claves, todo sigue como
  en `board.json`.
  - `mode`: `orbit` (por defecto, la cámara del jugador) o el nombre de una vista de `fixed_views`. En el
    recibidor hay dos, `fixed_high` y `dollhouse`: la elección del CEO (T-629.9) es cambiar esa palabra en las dos
    copias del JSON. Un nombre inexistente o una vista incompleta da `push_error` y deja la orbital.
  - `fixed_views.<nombre>`: `position_m`, `target_m` (metros, §8), `fov_deg` y `hide_groups`. La vista no sigue al
    topo, no gira ni hace zoom, no usa el brazo con muelle ni el plano de derrota. Su rumbo gobierna el movimiento y
    los glifos. La sacudida, el golpe y el temblor siguen.
  - `look_position_m`, `look_target_m`, `look_fov_deg` y `look_hide_groups`: lo mismo para «Mirar».
  - Ocultado: `hide_groups` son **grupos de nodos**. Se ocultan el nodo y todas las mallas que cuelgan de él, y
    conservan su sombra (`SHADOWS_ONLY`), así que la luz del cuarto no cambia. Se reponen al salir de la vista, si
    manda otra cámara (cine) y al salir la cámara del árbol. Se recogen al cambiar de vista: un nodo que entre
    después en el grupo no se oculta hasta el cambio siguiente.
  - **Lo que debe hacer la escena de la casa (T-629.8):**
    1. `GameState.load_level("res://data/minesweeper3d/levels/house_hall.json")` en el `_enter_tree` de la raíz.
    2. Grupo `camera_hide_above`: techo del recibidor, planta alta, tejado, vigas y lámparas o muebles que queden
       entre la cámara (y = 5,5–6 m) y el suelo. Basta con el nodo raíz de cada bloque.
    3. Grupo `camera_hide_south`: la pared sur, con su cara exterior y lo que cuelgue de ella (solo `dollhouse`).
    4. Los grupos, puestos en la escena o en `_ready`: antes del primer `_process`.
    5. No instanciar las cinemáticas de la sala grande: sus cámaras están a la escala de 20 × 18 m.
  - **Hecho (T-629.8):** `scenes/levels/house_hall/house_hall.tscn` + `scripts/levels/house_hall.gd` (`HouseHall extends Main`).
    Carga el nivel en `_enter_tree` y lo restaura en `_exit_tree`; casa real movida (+2,49; -0,6; -3,90); oculta la hoja
    `Door_Main`; asigna `camera_hide_above` por nombre (techos, planta alta, tejado) en `_ready`; `camera_hide_south` vacío
    (T-629.10); choques `HallCollision` (8 cajas, sin la malla real); luz provisional. Sin cinemáticas de la sala grande
    (RoundEndCard y CineEndDirector usan `get_node_or_null`). `glyph_3d.fixed_tilt_deg` (datos, solo vistas fijas) inclina los
    números hacia la cámara con rumbo fijo al sur. Test: `tests/core/test_house_hall_scene.gd` (las consultas físicas no ven
    cuerpos recién creados: los choques se comprueban con AABB).
  - **Plano de la boca del túnel (T-629.17a):** `scenes/levels/house_hall/burrow_intro.tscn` + `scripts/levels/burrow_intro.gd`
    (`BurrowIntro`), instanciado en el punto de la boca. `HouseHall` lo lanza al final de `_ready` si
    `CineDirector.should_play_opening()` (nunca en headless ni con `--no-cine`). Una vez por sesión:
    `BurrowIntro.seen_this_session` (estática, se pierde al cerrar el juego). Un único final, `finish()`, para verlo entero,
    saltarlo, reiniciar a mitad o salir de la escena. Avanza con `advance(delta)`, sin tweens ni await.
    `Main._wants_opening()` es virtual: `HouseHall` devuelve `false` y no reproduce la apertura de la sala grande.
    Test: `tests/core/test_burrow_intro.gd`.
  - Encuadre comprobado a 16:9 (`tests/core/test_level_camera.gd`). En pantallas más estrechas (16:10) no.
- **Textos:** el Hud los lee por clave de `ui_text.json` (locale `es`) con `UiText`
  (`scripts/core/ui_text.gd`), el mismo patrón que `GameConfig`.
- **Exportación:** el preset de Windows debe incluir `data/*.json` en «Filtros para exportar
  archivos no recursos». Sin eso, el juego exportado no encuentra los datos.

## 8. Coordenadas (spec §1)

- Origen en la esquina **suroeste** del tablero, en y = 0. +X = este, −Z = norte.
- `Vector2i(x = col, y = row)`. La spec escribe `(row, col)`, así que **(−1, 4) de la spec es
  `Vector2i(4, -1)`**. Es el error más fácil de cometer. Usad siempre `BoardGeometry` y no hagáis
  la cuenta a mano.
- Rumbos en grados, en sentido horario desde el norte (topo y cámara). En Godot,
  `rotation.y = -deg_to_rad(rumbo)` (`BoardGeometry.heading_to_rotation_y`).
- Sector 0..7 = N, NE, E, SE, S, SO, O, NO. Cuadrante de cámara 0..3 = N, E, S, O.

---

## 9. Tests

- **Framework:** el runner de Godot AI (`McpTestSuite`). Los ficheros `tests/**/test_*.gd` se
  ejecutan con `test_run` en el editor. **No usamos GUT**, así nos ahorramos un addon más y el MCP ya
  los ejecuta y devuelve el resultado.
- Cada suite empieza con `@tool`, `extends McpTestSuite` y un `suite_name()` único. Los métodos
  `test_*` son síncronos y hacen al menos un `assert_*`.
- Qué se prueba:
  - `tests/core/`: la lógica pura (`BoardModel`, `BoardGeometry`). Aquí van los casos de la spec §15.
  - `tests/test_smoke.gd`: escena principal, autoloads, InputMap, datos y su sincronía.
  - `tests/test_hud_format.gd`: formatos del HUD.
  - `tests/studio_lib/`: el addon `studio_lib` (`AnimMetrics` sobre un esqueleto sintético, `JsonFile`,
    `StudioTween`).
- Los tests corren en el editor: los autoloads **no** existen ahí y los scripts sin `@tool` de las
  escenas no ejecutan `_ready`. Por eso la lógica que se prueba va en `core/`.
- **Humo en ejecución:** `project_run` + `logs_read(source="game")` + `logs_read(source="editor")`
  sin errores. Se puede comprobar el estado con `game_eval`, por ejemplo con `GameState.generation`.
- Regla de revisión: un cambio en `scripts/core/` sin test que lo cubra es **Cambios requeridos**.
- **Sin editor (T-059): `tools/godot/run_tests_headless.ps1`.** Es la vía normal cuando el editor lo
  tiene otro agente, y se puede usar con el editor abierto.
  - Uso: `powershell -NoProfile -ExecutionPolicy Bypass -File tools/godot/run_tests_headless.ps1 [-Suite <suite_name>] [-Test <subcadena>] [-Exclude a,b] [-Verbose]`.
    Humo de la escena principal: `-Run -Frames 300`. Salida: 0 verde, 1 fallos, 2 el filtro no casa, 3 fallo de la herramienta.
  - Cómo funciona: espeja `game/`, `design/data` y `design/narrative` en `%TEMP%\dy_godot_headless\<ranura>`
    con `robocopy /MIR` (incremental) y ejecuta `res://addons/studio_lib/testing/run_headless.gd` en la copia.
    Como `design/` va al lado, el test de sincronía de datos se ejecuta de verdad y no sale saltado.
  - Caché `.godot/`: el editor y la consola **no** comparten caché. La copia tiene la suya. `game/.godot` solo
    se lee, nunca se escribe (comprobado en T-059). Si hay un `class_name` nuevo que la caché de la copia no
    conoce, el script reimporta **solo la copia** (`--editor --import`, ~10 s), y con `-Import` se fuerza.
    Lo que nunca se hace es `--import` o `--headless` sobre `game/` con el editor abierto.
  - Ventaja frente a `test_run`: los scripts se leen del disco, así que lo editado por disco entra fresco (no hay L-084).
    Límite: los assets que el editor aún no ha reimportado (glb/png nuevos) se importan en la copia, pero el
    editor seguirá viéndolos viejos hasta que se reimporten allí.
  - Concurrencia: cada ranura lleva un cerrojo. Si dos agentes lo lanzan a la vez, el segundo usa una copia `pid_<PID>`.
  - `--check-only -s <script>` sigue sin servir con autoloads; para validar sintaxis, este script basta.
  `--check-only -s <script>` no sirve para scripts que usan autoloads (da «Identifier not found: GameState»).
- Estado actual (T-059, headless): 18 suites, 110 tests; 109 en verde y 1 fallo real (`smoke::test_game_data_matches_design_source`: `board.json` de `game/data` va por detrás de `design/data`).
- **Fugas al salir:** el runner y el humo headless deben acabar sin «ObjectDB instances were leaked» ni
  «resources still in use». Con el driver de audio `Dummy` (headless) `Audio` no arranca la música: con
  ese driver, una reproducción viva al salir no se libera nunca (T-014b).

## 10. Convenciones (resumen; el detalle está en `CONVENTIONS.md`)

- Tipado estático siempre: variables, parámetros, retornos y bucles (`for c: Vector2i in ...`).
- `snake_case` para ficheros, funciones y variables. `PascalCase` para `class_name` y nodos.
  `UPPER_SNAKE` para constantes. Lo privado empieza por `_`.
- Una clase por script. `class_name` en todo lo que no sea autoload (los autoloads no la llevan,
  porque chocaría con el nombre del singleton).
- Señales en pasado (`flag_placed`, `probe_impacted`). Las de la spec §13 se usan tal cual.
- Nada de rutas mágicas: `%NombreUnico` o `@onready var _x: T = $Hijo` dentro de la propia escena.
  Nada de `get_node("../..")` ni de `/root/...`.
- Valores ajustables: `board.json` mediante `GameConfig`. `@export` solo para referencias de
  escena o recursos (`tile_scene`, materiales) y para ajustes puramente visuales del editor.

## 11. Decisiones técnicas

| Tema | Decisión |
|---|---|
| Renderer | Forward+ (por defecto). Low-poly: no hacen falta GI ni efectos caros |
| Luz y cámara (T-027, revisado en T-032) | Viñeta en `CanvasLayer` 0 bajo el HUD: un solo `ColorRect` con shader de 4 operaciones por píxel (coste despreciable) y sin tocar el ratón. `pal_board_joint` usa emisión (= albedo, 0,95) como falso rebote de luz en las juntas: es un material, no un sistema. `tile_highlight` aplica `frame_gain`/`frame_tint` para compensar el Filmic. El DOF lejano de `camera_rig.tscn` se recalcula en `camera_rig.gd` (T-034) como la profundidad del borde lejano del tablero con bordillo, `(punto − cámara)·adelante`, más `dof_edge_margin_m` (0,5 m): vale con cualquier zoom y ángulo |
| Ventana | 1920 × 1080, stretch `canvas_items` y aspecto `expand` (spec §11) |
| Física | Un `StaticBody3D` de suelo y muros invisibles. `CharacterBody3D` con `move_and_slide` y snap 0,2 m. Sin RigidBodies |
| Rendimiento | 100 Tiles con nodos sencillos. Si las draw calls superan las ~500, se pasa la base de las losas a `MultiMeshInstance3D` (las tapas y los glifos siguen siendo nodos). VFX en MultiMesh (explosión 3 draw calls, polvillo 1 + destello 1) con tope de 30 ráfagas a la vez (datos) |
| Interpolación de física (T-014 F6) | `physics/common/physics_interpolation = true`: el topo se mueve a 60 Hz de física y se dibuja interpolado a cualquier refresco. Reglas: (1) lo que se mueve en `_process` o con tweens de idle va con `physics_interpolation_mode = OFF` en su `_ready` (`Board` con losas y efectos, `TileDust`, `CameraRig`, `Hud`); (2) lo que cuelga de un nodo interpolado se anima en el paso de física (tweens del placeholder con `TWEEN_PROCESS_PHYSICS`); (3) la cámara sigue `target.get_global_transform_interpolated()`; (4) todo teletransporte llama a `reset_physics_interpolation()` (Mole en `board_reset`). El esqueleto de E8 se avanza en `_process` y no necesita nada |
| Guardado | No hay en el MVP (GDD §9). Cuando lo haya: `user://` con `ConfigFile` |
| Input | Acciones de la spec §10 creadas en `project.godot`. El ratón (cámara) se lee como `InputEventMouseMotion`. Mando opcional |
| Exportación | Windows Desktop x86_64. Incluir `data/*.json`. `debug_toggle_mines` solo funciona si `OS.is_debug_build()` |
| Depuración | Con `debug.seed ≥ 0` el tablero es reproducible. F1 muestra las minas (T-013, solo en debug) |

## 12. Reparto

- **gameplay-programmer (T-013):** cuerpos `# T-013` de Main (flujo §6.5), Board, Tile, Mole,
  CameraRig y Hud, el loader de textos, la instancia de la arena y los tests de lo que añada.
  No toca `scripts/core/` sin avisar: si una regla parece mal, es un bug del lead con un test que lo demuestre.
- **tech-artist (T-012):** assets en `game/assets/…`. `mole.glb` con AnimationPlayer y las animaciones
  de la spec §14, con nombres exactos y una pista de método `footstep` en `walk`. El material de resaltado
  (`assets/shaders/`), VFX como escenas en `assets/vfx/` y glifos con la parte de arriba hacia −Z.
- **game-designer (T-011):** `scenes/levels/blockout/arena_blockout.tscn` con suelo de colisión,
  muros, bordillo con abertura y plataforma según la spec §1. Debe usar el origen SO.
- **lead (T-014):** revisión de código con esta arquitectura como referencia.

---

## 13. v2 (T-037)

Cambios de la v2 «casa de apuestas» sobre la base del MVP. Spec: `design/specs/.../` 2.0.

- **Setters de GameState.** `is_looking`, `is_blackout` y `camera_shake_enabled` viven en GameState y
  se cambian solo con `set_looking()`, `set_blackout()` y `set_camera_shake()`, que emiten la señal
  (§5, filas v2). CameraRig y Main llaman al setter y ya no emiten. En `events.gd` las tres están
  en el bloque «v2 (emisor: GameState)».
- **Glifos 3D: un recorrido por frame.** `Board._process` recorre las losas con glifo activo una vez
  y llama a `Tile.update_glyph(delta, cam_pos, has_cam, avoid_pos)`. `Tile` ya no tiene `_process`:
  solo conserva estado y los `static var` compartidos (meshes y materiales de glifos y de la explosión).
- **`avoid_target` inyectado.** `Board.avoid_target: Node3D` lo asigna Main (`_board.avoid_target = _mole`).
  Los números 3D cercanos a ese nodo encogen y se transparentan. Board no busca al topo por ruta.
- **`post_fx` por señal.** `vfx/post_fx.gd` (nodo de `dark_room.tscn`) escucha
  `Events.look_view_changed` y no consulta nada por frame.
- **`GoboLight` lee `target_spot`.** `vfx/gobo_light.gd` toma color, energía y deslizamiento de
  `board.json › target_spot`; `board.gd` le pasa el estado con `set_spot_state()` y ya no escribe el
  uniform `color`. `board.tscn` no fija la energía.
- **CRT conectado a Events y `house`.** `vfx/crt_screens.gd` solo escucha (`board_reset`,
  `timer_started`, `probe_started`, `game_won`, `game_lost`) y no emite ni toca el estado. Cuotas,
  deuda y pago salen de `board.json › house` (spec V.12).
- **Regla de claves opcionales (L-082).** Una clave nueva y opcional de `board.json` se lee con
  `config.get_section(...).get(clave, defecto)`. `get_*` registra un error si falta. Diseño cambia
  `design/data` y ingeniería sincroniza `game/data` en la tarea siguiente; si solo cambia un lado,
  falla `test_game_data_matches_design_source`. En `game_eval` no se usa `await`.
- **Regla de recarga del editor (L-084).** Un script o escena editado por disco con el editor abierto
  no se recarga. Tras editar: `script_patch` mínimo en cada `.gd` tocado y `scene_open` con
  `force_reload` en cada `.tscn`. Antes de cerrar un hito, se reinicia el editor una vez.
- **Audio de pasos y sala (T-045i).** `Audio` (autoload) escucha `Events.footstep(kind)` y lo mapea con
  `STEP_KIND_FAMILY` a cuatro familias (`good`, `bad`, `drag`, `cane`): un `AudioStreamPlayer` por familia
  con `AudioStreamRandomizer` (sin repetir, tono ±`step_pitch_random`, nivel ±`step_random_volume_db`).
  `Mole` emite `step_bad`/`step_good` desde las marcas del clip y `drag` desde `MARKER_DRAG`
  (`animation.<clip>_drag_start_frame`, clave opcional, L-082). Con `cane_on_bad_step`, cada `step_bad` emite
  además `footstep(&"cane")`: el golpe de la vara es un evento propio y apagable. Cualquier nuevo oyente de
  `footstep` debe ignorar los tipos que no conozca. `RoomAudio` (`World/RoomAudio`, bus `Ambience`) pone el
  fondo de sala y dos bucles 3D anclados por nombre bajo `room_root` (`PLACEHOLDER_VentNeon`, `Monitors`); si
  look-dev los renombra, hay que cambiar `neon_node_name`/`monitors_node_name` (solo avisa con `push_warning`).
  Sin salida de audio (driver Dummy) no se crea ningún bucle.
- **Presión: sonido adaptativo (T-056, spec V.13).** Tres piezas. `PressureCalc` (`scripts/core/`, `RefCounted`
  puro y `static`): riesgo, entradas, objetivo, suavizado, tramos de capa y corte; el riesgo se calcula sobre una
  `PressureCalc.View` (estado visible, número de abiertas, vecinas) que no da acceso a las minas por
  construcción (`tests/core/test_pressure_calc.gd` lo comprueba también en el código fuente). `PressureMeter`
  (`scripts/autoload/pressure_meter.gd`, hijo de `Audio`, **no** autoload, `PAUSABLE`): encuentra `Board` y `Mole`
  solo con `SceneTree.node_added` (Main no enlaza nada), escucha `Events` y recalcula `pressure` a `update_hz`;
  la pausa lo congela sin código. `Audio` (sección «Presión»): un `AudioStreamPlayer` con
  `AudioStreamSynchronized` de las 4 capas en el bus `AmbientPressure` (paso bajo en el efecto 0), volúmenes y
  corte cada frame desde `display_pressure()`; pausa y victoria fuerzan el corte (400/3000 Hz) con un fundido
  geométrico; derrota = ganancia común a 0 en `cut_s`, parada y `tinnitus_loss` a los `silence_s` con
  `GameState.call_later` (R lo anula); `board_reset` reentra las capas en `restart_fade_in_s`. Clip ausente =
  `push_warning` y capa muda.
- **Fades del glifo 3D (T-037.19).** Dos atenuaciones independientes en `Tile`: `_near_opacity` (cámara cerca)
  y `_tento_opacity` (Tento a menos de `tento_fade_radius_m`, histéresis hasta `tento_fade_exit_m`). Manda la
  menor (`Tile.glyph_opacity`, nunca el producto). Ambas rampan con `move_toward` y se escriben solo si
  cambian: `transparency` en las dos caras y los instance uniforms `power` (parpadeo de encendido, 2 apagones
  en `appear_flicker_s`) y `gas_loss` (ruido del disuelto de `dy_emissive_glyph`) por losa, porque los
  materiales se comparten. Las reglas puras son `static` (`appear_power`, `tento_fade_state`, `glyph_opacity`)
  y las cubre `tests/core/test_glyph_fades.gd`. Pendiente de confirmar a ojo: el shader no escribe `ALPHA`,
  así que `transparency` podría no notarse (ver `plans/T-037.23-revision.md`, hallazgo 1).
- **Clips de otra escena (T-037.A6i).** `MoleAnimatorTree.clip_source` (PackedScene con el mismo esqueleto) y
  `clip_overrides` (clip de la spec → clip de la fuente) sustituyen clips del glb en una copia de la librería;
  se aplican antes de leer longitudes, y los de bucle quedan en `LOOP_LINEAR`.

## 14. Cine (T-049)

Apertura en frío, tarjetas de capítulo y CRT con tarjetas. Es presentación pura: no añade fases a `GameState`
ni retrasa `R`. Plan completo en `plans/T-049i-plan.md`. Estado: fase 1 hecha (apertura con tarjetas T1/T3,
CRT, flags); fase B hecha (T-049i.5: Tento en cine, CAM 2, audio de la tabla, `RoundEndCard`, `TypewriterLabel`); finales con cámara hechos (T-049y: `CineEndBlock` + `CineEndDirector`, §14.2). Revisión: `plans/T-072-revision.md`.

### 14.1 Estado y señales

- `UserPrefs` (`scripts/core/user_prefs.gd`, `RefCounted` estático): `ConfigFile` en `user://prefs.cfg`. No es
  guardado de partida (`house.persist` sigue `false`). API: `get_bool`, `set_bool`, `cine_seen()`,
  `set_cine_seen()`. La ruta (`UserPrefs.path`) es inyectable para tests.
- `GameState` (`scripts/autoload/game_state.gd`):
  - `is_cine: bool` y `set_cine(active)`: única vía de cambio; emite `Events.cine_state_changed(active)` solo
    si cambia (patrón de `set_looking`). `can_act` (línea 154) ya incluye `not is_cine`.
  - `round_index: int`: rondas de la sesión (1 = la primera). Capítulo visible = `round_index + house.chapter_number_offset`.
  - `new_round(advance: bool = true)`: `advance=false` repone tablero sin contar ronda (lo usa el cine al acabar).
    Con `advance` y `round_index > 1` emite `Events.round_card_requested(round_index)`, salvo R a media ronda si
    `round_title.on_restart` es `false` (el índice sube igual).
- `Events`: `cine_state_changed(active: bool)` (lo oyen HUD, `CameraRig`, `Main`) y `round_card_requested(round_index: int)`
  (lo oye `CrtScreens`, tarjeta T4 en M1).

### 14.2 Clases (`scripts/cine/`, `scripts/ui/`)

- `CardFonts` (`scripts/ui/card_fonts.gd`, estático): `chapter_line1/line2`, `crt_title`, `crt`, `pencil`, `stamp`.
  Carga los `.tres` de `assets/ui/themes/`; si faltan cae a `SystemFont` con un solo aviso por fuente. Caché estática.
- `ChapterCard` (`scripts/ui/chapter_card.gd`, `CanvasLayer`): `show_card(line1, line2, dur_s, bg_black=true, style=&"chapter")`,
  `cancel()` (sin emitir), señal `card_finished`, `is_showing`. Estilos `chapter`, `stamp`, `pencil`. Corte seco, sin
  `Tween` ni `await`: el reloj va en `_process`. `cancel_on_reset` (defecto `true`) la quita con `board_reset`; la
  apertura lo pone a `false`. Escala los tamaños por `alto / reference_height` y reduce la fuente si una línea pasa de `max_width_ratio`.
- `CineTimeline` (`scripts/cine/cine_timeline.gd`, `RefCounted`, sin nodos): lee `data/minesweeper3d/cine_shots.json`
  (copia de `design/data/`). `shots`, `post_opening`, `starts[]`, `total_s`, `declared_total_s`; `shot_at(t)`,
  `find_shot(id)`, `find_card("T1")`. Corte seco: `starts[i]` = suma de `dur_s` anteriores.
  T-049i.5: `audio` (bloque `audio_t056c`), `sfx_schedule(shot)` (estática: `[[segundo, nombre]]` desde `sfx` +
  `sfx_at_s`, número o lista) y `loops_at(i)` (`{bucle: level_db}` según `<bucle>.shots` y `level_db_shot<n>`).
- Claves de `cine_shots.json` y quién las consume: `camera`, `card`, `text`, `crt`, `lights`, `sfx`, `sfx_at_s`,
  `mole` (`{marker, clip}`), `cam_overlay`, `loop` + `loop_fade_out_s` → `CineDirector`; `audio_t056c.<bucle>`
  (`shots`, `silent_shots`, `level_db`, `level_db_shot<n>`, `fade_in_s`) → `CineTimeline.loops_at` + `CineDirector._update_loops`;
  `audio_t056c.derrota_plano_1` / `victoria_plano_2` → `RoundEndCard._queue_block_sfx` (T-049i.5 fase B).
  `mole.clip_fallback` → `CineDirector.resolve_clip`. `board.json cine.defeat_final_enabled` → `RoundEndCard`.
- `CineDirector` (`scripts/cine/cine_director.gd`, `Node`, hijo de `Main`; `main.gd` lo crea si falta): estados
  `IDLE, PLAYING, POST, DONE`. Un único `_process` recorre la tabla. Por plano: coloca `CineCamera` en el `Marker3D`
  de `Shots/<camera>` (sin marcador: plano a negro), aplica `crt`, apaga `room_lights` si `lights=false` y dispara `sfx`.
  Al acabar: `UserPrefs.set_cine_seen`, `restore()` del CRT, repone cámara, `GameState.new_round(false)` y la tarjeta
  T3 de `post_opening`. `_input` consume la entrada; con apertura ya vista salta a T1 con cualquier tecla.
  T-049i.5: pool de `sfx_pool_size` reproductores (los sfx de un plano no se cortan); `sfx_at_s` con el reloj del
  director (`_fire_due_sfx`), y con un tirón de frames entra en cada plano intermedio. Bucles: arrancan con `fade_in_s`,
  cambian de nivel en 0,2 s y se apagan con `loop_fade_out_s` (plano 9) o `loop_cut_s` (0,1 s). Tento: `Mole.set_cine_control(true)`
  al empezar, `false` al acabar, en `_finish` y en `_exit_tree`; pose por plano con `Mole.cine_pose(clip, at)`, donde
  `at` = `Shots/<marker>_Tento` si existe (si no, Tento no se mueve). `cam_overlay: true` → `CineCamOverlay` y FOV
  acercado `cam_overlay_zoom` (1,15). En `POST` con `is_cine=false`, `_input` deja pasar la entrada.
- `CineCamOverlay` (`scripts/cine/cine_cam_overlay.gd`, `CanvasLayer` capa 15, en código): «● `crt_cam`» en rojo con el punto
  al segundo, código de tiempo `HH:MM:SS` desde `timecode_start_s` (20:00:03), viñeta, grano y scanlines con un shader
  en línea (PLACEHOLDER hasta el del tech-artist). `timecode(s)` estática.
- `CineDirector.resolve_clip(spec, known)` (estática, pura): `mole.clip` si Tento lo tiene en `known`; si no, `clip_fallback`
  (p. ej. `cine_lying` -> `defeat_loop`); si tampoco, `idle` con `push_warning`. Nunca deja a Tento en T-pose (T-049v).
- `TypewriterLabel` (`scripts/ui/typewriter_label.gd`, `Label`): `start(text)`, `stop()` (corta y vacía), `is_typing`,
  señal `typing_finished`. Reloj en `_process` (`char_s` 0,045), sin `await`. Tecla corta por carácter (`ShuffleBag` de
  `key_count` sonidos, sin repetir; `voices` reproductores) y `return_sfx` al fin de línea. Sin salida de audio no crea reproductores.
- `RoundEndCard` (`scripts/cine/round_end_card.gd`, `CanvasLayer` capa 31): oye `Events.result_panel_shown(won)` y
  `board_reset` (`cancel()`, mismo frame; no retrasa R). Sello «FIN DEL CAPÍTULO n» (`round_end_chapter`, con `chapter_number_offset`),
  el mensaje que ya eligió el HUD (`Hud.get_last_message()`, no elige otro), firma del Contable con `TypewriterLabel` y, en derrota,
  remate `defeat_final` en dos líneas si `defeat_final_enabled`. Máximo `total_s` 3,5 s. `RoundEndCard.attach_to(Main, HUD, args, display)`
  solo crea el nodo si `should_create` (cine activo: mismo criterio que la apertura). Es presentación pura: sin fases.
  Audio: sello alterno (`stamp_house_01/02`), lápiz y bloque `audio_t056c`. El acúfeno de derrota lo da `Audio`.
- `Hud.get_last_message()`: texto del título del panel de resultado (el mensaje elegido).
- `Audio.plays_defeat_tinnitus()`: `true` si el acúfeno de derrota tiene stream. Token B-3: `Audio._tinnitus_token = GameState.generation`
  al programar el acúfeno en la derrota; `_play_tinnitus` no suena si el token ya no es la generación actual o la fase no es `LOST`
  (un R entre medias lo anula).
- `Tile` (T-049i.5, fase B): `glyph_weight_override: Dictionary` (número -> eje `wght`; `{8: 540}`: a `font_size` 64 el «8» de Fredoka
  con wght >= 560 rompe el TextMesh) y `glyph_sdf_skip: Array[int]` (números sin SDF de trazo válido, `[8]`: usan el trazo analítico).
- `Mole` (T-049i.5): `set_cine_control(active)` apaga física y `_unhandled_input`; `cine_pose(clip, at=null)`.
- `CrtScreens` (`scripts/vfx/crt_screens.gd`), API para cine y tarjetas:
  - `show_card(screen, line1, line2, dur_s)`: nieve de 1 fotograma, título de golpe, línea 2 a máquina; no toca `_state`.
  - `show_ledger(debt, line)`: libro en M3 con una línea sobre `DEBE {debt}`.
  - `set_power(mask: Array[StringName])`: solo esas pantallas con energía; el resto a 0.
  - `show_text_only(screen, text)`: texto fijo hasta `restore()`. Una línea encogida desde `text_only_font_size` hasta
    caber con `text_only_margin` (10 %) por lado; solo parte por palabras si ni al mínimo cabe (T-049r).
  - `restore()`: energía, nieve, overlays, tarjetas, fallo de CAM, libro y ticker de serie.
  - `next_from_bag(bag, count, rng)` (estática): bolsa barajada sin repetir hasta agotar; pool de subtítulos y ticker.
  - Dispara solo: T4 en M1 (`round_card_requested`) y T5 en M5 (primera baliza manual de la sesión).

- `CineEndBlock` (`scripts/cine/cine_end_block.gd`, `RefCounted`, puro): bloque «defeat» o «victory» de `cine_shots.json`
  (`CineTimeline.end_blocks`). `from_dict(id, data)` (null si no hay `shots`), `shots`, `starts[]`, `total_s`, `shot_at(t)`.
  `schedule(audio, cut_s)` devuelve los eventos ordenados por tiempo `{t, kind, name...}` con `kind` = `play` (`tail_window_s` si hay
  `sfx_trim`), `stop`, `alternate` (`files`, `no_repeat`), `loop` (`db`, `fade_s`), `loop_stop`. Sonido J/L: `sfx_at_s` negativo
  suena antes del plano; `tail_s` mantiene el sonido sobre el negro. Un `*_loop` repetido en el plano siguiente no se redispara.
  Estáticas: `plain_sfx`, `alternate_files`, `stamp_at(shot)`, `pick_alternate`, `resolve_marker(name, exists, fallbacks)`, `dolly`, `dolly_s`.
- `CineEndDirector` (`scripts/cine/end_director.gd`, `Node`, hermano de `CineDirector`; `main.gd` lo crea con `attach_to` solo si
  `RoundEndCard.should_create`, tras la tarjeta): oye `game_lost`/`game_won` y reproduce el bloque con un único `_process`
  (sin `await` ni timers). Hijos: `EndCamera`, pool `sfx_pool_size` (6) de `AudioStreamPlayer`, `EndOverlay` (capa 30: `Black`, `Flash`)
  y un reproductor `Loop_<nombre>` por ambiente. `play(won)`: `GameState.set_cine(true)`, `Mole.set_cine_control(true)`, guarda la
  cámara de juego. Por plano: marcador `Shots/<camera>` (respaldo `marker_fallbacks`, y si no, cámara de juego), dolly A->B,
  `crt` (`show_cine_state`), `mole` (`cine_pose`, marcador `<marker>_Tento`), `flash_frames`. El último plano lanza `RoundEndCard.show_for(won, false)`
  en `stamp_at`: con este director la tarjeta va `deferred = true` (no sale con `result_panel_shown`) y sin sonidos propios (los pone la tabla).
  El acúfeno de derrota no se dobla (`Audio.plays_defeat_tinnitus()`). Cualquier tecla salta al tampón; `R` aborta sin consumir el evento
  (Main reinicia en el mismo frame). `abort()` (también con `board_reset`), `_finish()` y `_exit_tree` pasan por `_release()`, que devuelve
  `is_cine=false`, CRT, Tento y cámara. Única excepción a «sin Tween»: el volumen de los bucles (`_fade`, `loop_cut_s` al soltar).
  Claves que consume: `camera`, `camera_to`, `fov`, `move`, `dolly_len_m`, `dolly_speed_mps`, `crt`, `mole`, `flash_frames`, `sfx`, `sfx_at_s`,
  `tail_s`, `sfx_trim`, `sfx_alternate`, `loop`, `loop_level_db`, `loop_fade_out_s`, `loop_stop`, `dur_s`. No consume (informativas): `lights`, `text`,
  `text_pick`, `card`, `cut`, `lens_mm`, `_note`.

### 14.3 Flags de línea de comandos

`CineDirector.should_play_opening()`: `--cine-force` siempre reproduce (gana a headless); si no, nunca en `headless`
ni con `--no-cine`; si no, siempre. Tests y QA usan `--no-cine`. Se pasan tras `--` (`OS.get_cmdline_user_args`).

### 14.4 Reglas

- Tarjetas y apertura no usan `Tween` ni `await` (se cancelan en el mismo frame). Única excepción: el volumen de los
  bucles de la apertura (`_fade_loop`), que se mata al cambiar de plano, saltar o acabar. Igual en los finales (`CineEndDirector._fade`).
- Todo texto sale de `ui_text.json` por clave; sin claves en el código.
- `R` y pausa están bloqueados en `is_cine` (`main.gd` `_input`/`_process`); `CineDirector._input` consume la entrada antes.

## 15. Paseo de Tento (T-628.4a, v2 en T-628.4c; cinemática suelta)

`scenes/cinematics/house_walk.tscn` es una escena autónoma: no usa autoloads, ni `main.tscn`, ni los scripts del topo del
buscaminas, porque se copia al proyecto del fork con path tracing. Nada del juego la carga.

- `data/cinematics/house_walk.json`: tiempos, recorrido, cámara, puerta y luces, en coordenadas de Blender. Guion v2: 77 s,
  4 planos (`1_arrival` 0, `2_house` 13, `4_bedroom` 52.5, `5_closing` 68), objetivo 24 mm. Tento llega de fuera (y -20), entra y cambia
  de cuarto a la vista (recibidor, estudio, pasillo, dormitorio).
- `house_walk_timeline.gd`: línea de tiempo pura. Mismo segundo, mismo resultado; por eso se repite sin restaurar nada.
  La fase del paso sale de la distancia recorrida, no del reloj: los pies no patinan aunque cambie la velocidad.
- `house_walk.gd`: director. Señales `shot_changed`, `cue_reached` (gancho del sonido), `finished` y `restarted`.
- `tento_actor.gd`: muestrea los clips de `tento_v31.glb` y monta el pelo.
- `house_greybox.gd/.json`: huecos de 1,25 m, hoja de la puerta principal animada (`Door_Main`) y hojas interiores fijas a 95 grados
  (`fixed_leaves`, sólidos para el test).
- `house_greybox.tscn`: casa en cajas. La casa real la sustituye si trae los nodos `Door_Main` y `Source_<id>`.
- Grabar: `--write-movie <salida> --fixed-fps 30 res://scenes/cinematics/house_walk.tscn -- --once [--preroll=N] [--from=S] [--shells=N]`.
- Tests: suite `house_walk` (distancia a cámara >= 2,1 m, Tento <= 85 % del alto, holgura de cámara, Tento sin cruzar muebles ni jambas,
  cuerpo y hueco en cuadro en los cruces de puerta, repetición sin estado roto, pies sin deslizar <= 5 % en tramos rectos).
