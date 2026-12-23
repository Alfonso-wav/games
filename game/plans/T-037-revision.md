# T-037.12 — Revisión de código en bloque de T-037

Revisor: Junior Isla (lead-programmer) · 2026-12-14
Alcance: T-037.4 (cámara, número 3D), T-037.9 (integración spec v2), T-037.A3–A5 y T-037.11 (look-dev).
Método: lectura del código y cruce automático de las claves de `board.json` con las lecturas `get_*` del código.
No se abrió el editor ni se ejecutó el juego (Fernando lo estaba usando), así que no hay `logs_read`.

> Aviso: `scripts/vfx/crt_screens.gd` cambió durante la revisión (19:57, T-037.13 en curso).
> Se revisó esa última versión. Las líneas citadas pueden moverse cuando Fernando cierre T-037.13.

## Veredicto

**Aprobado con cambios.** La arquitectura aguanta: bus `Events`, autoloads sin lógica de reglas, inyección
desde `Main`, `class_name` donde hace falta y lectura de datos por `GameConfig`. Antes de cerrar el hito
hay que arreglar los puntos de gravedad **alta** (A1 a A4). Los de gravedad media y baja pueden ir a un
encargo de limpieza después de T-037.13.

### Comprobaciones pedidas

- **Sección `house` de `board.json`: no rompe el cargador.** `GameConfig.apply()` solo valida `board`,
  `character`, `animation` y `vfx` (`REQUIRED_V3_KEYS`). Las demás secciones se leen bajo demanda.
  Las dos copias de `board.json` son idénticas. El único problema es una clave que se lee y no existe (A2).
- **Claves de `glyph_3d` que se leen y no se usan:** `emission_energy` y `emission_lighten`
  (`tile.gd:297-298`). Hay además tres que no lee nadie: `spin_direction`, `appear_flicker_s` y `near_fade_s` (M4).
- **`class_name`:** bien. Lo tienen los scripts que se referencian por tipo: `CameraRig`, `Tile`, `Board`,
  `GoboLight`, `LookdevTento` y `HeroLayer`. No lo tienen `post_fx`, `light_swing`, `light_flicker` ni
  `crt_screens`, y está bien porque nadie los referencia por tipo. Los autoloads tampoco lo tienen, como manda la convención.

## Cambios, por gravedad

### Alta (antes de cerrar el hito)

| # | Fichero:línea | Qué pasa | Qué hacer | Quién |
|---|---|---|---|---|
| A1 | `scripts/ui/hud.gd:220-221` | **Bug visible.** `_apply_surveillance_style()` (`:367`) oculta las cintas de victoria y derrota de la v1, pero `_show_result_panel()` las vuelve a mostrar con `visible = won`. En la v2 la cinta antigua reaparece en el panel de resultado. | Quitar las líneas 220 y 221, o protegerlas con un flag `_v1_ribbons`. Comprobarlo con una captura del panel de victoria y otra del de derrota. | gameplay |
| A2 | `scripts/vfx/crt_screens.gd:73` | Lee `house.odds_max_b`, que **no existe** en `board.json`. `GameConfig._lookup` hace `push_error` en cada arranque, y QA verá un error rojo. | Pedir a diseño que añada `odds_max_b` (con el valor 9 del código) en `design/data/minesweeper3d/board.json` y copiarlo a `game/data/`. Si diseño no lo quiere, quitar la lectura. | game-designer y luego gameplay |
| A3 | `scripts/vfx/crt_screens.gd:101` y `:136` | La deuda (`"3.112"`) y el pago (`{"n": 40}`) están escritos a mano, pero ya existen en `house.debt_start` (3112) y `house.payout_win` (40). Si diseño los cambia, los CRT mienten. | Leer `house.debt_start` y `house.payout_win`, y formatear la deuda con el separador de miles desde el código. `interest_win`, `reload_fee_loss` y `debt_never_decreases` quedan para T-037.13 (decorado). | gameplay (T-037.13) |
| A4 | `scripts/board/board.gd:140`, `:143-149` y `:155`; `scenes/board/board.tscn:48` | **Hay dos fuentes para el recorte del foco.** `board.json` marca `highlight` como obsoleta y dice que la sustituye `target_spot`, pero el código sigue leyendo `highlight.outline_width_m` (0,08 en vez del 0,03 de `target_spot`) y `timing.blocked_flash_s` (está repetida en `target_spot.blocked_flash_s`). `target_spot.energy` (4,0) no la lee nadie, y el `.tscn` fija `light_energy = 9.0`. Tampoco se leen `size_m`, `edge_softness_m` ni `outline_emission_ratio`. | Que `GoboLight._ready()` lea `target_spot.energy` y que `board.gd` lea `target_spot.outline_width_m` y `target_spot.blocked_flash_s`. Luego, pedir a diseño que borre de `highlight` lo que ya no se usa. Si el 9,0 es el valor bueno, que se cambie en el JSON y no en la escena. | gameplay y game-designer |

### Media (arquitectura y datos)

| # | Fichero:línea | Qué pasa | Qué hacer |
|---|---|---|---|
| M1 | `scripts/camera/camera_rig.gd:224` y `scripts/main/main.gd:123-126` | Se cambia el estado global desde fuera de `GameState`: `GameState.is_looking = …` y `GameState.is_blackout = …`, y cada script emite su señal por su cuenta. `set_paused` y `set_camera_shake` ya siguen el patrón correcto. | Añadir `GameState.set_looking(active)` y `GameState.set_blackout(active)`, que cambien el valor solo si es distinto y emitan `look_view_changed` o `defeat_blackout_changed`. CameraRig y Main pasan a llamarlas. |
| M2 | `scripts/autoload/events.gd:37-42` | `look_view_changed`, `defeat_blackout_changed` y `camera_shake_toggled` están bajo la cabecera «Topo (emisor: Mole)», pero los emiten CameraRig, Main y GameState. | Moverlas a un bloque «v2 (emisor: GameState)» cuando esté hecho M1. | HECHO (T-037.17) |
| M3 | `scripts/board/tile.gd:30` y `scripts/main/main.gd:42` | `Main` escribe cada frame un `static var` de `Tile` (`glyph_avoid_position`). Es un global escondido y acopla Main a la vista de las losas. | Que Main inyecte `_board.avoid_target = _mole` y que Board le pase la posición a sus losas (ver M7). Así se quita el `static`. |
| M4 | `scripts/board/tile.gd:65-66`, `:297-298`, `:341` y `:353` | En `glyph_3d`: `emission_energy` y `emission_lighten` se leen y no se usan (el comentario de `:393` lo reconoce). `spin_direction`, `appear_flicker_s` y `near_fade_s` no los lee nadie: el fundido de cerca es un salto (`:353`) en vez de durar `near_fade_s`. | Implementar las tres que faltan, que son baratas: `spin_direction` multiplica en `:341`, `near_fade_s` sustituye el salto por un `move_toward` y `appear_flicker_s` va con el uniform `power` de `dy_emissive_glyph`. Borrar las dos variables muertas y sus lecturas, y pedir a diseño que quite esas dos claves. |
| M5 | `scripts/board/tile.gd:42` y `:395` | `glyph_dim_color` repite `number_colors["8"]`, y el 8 se detecta comparando colores con `is_equal_approx`. Si arte cambia el gris del 8, deja de atenuarse sin avisar. | Pasar `number` a `_glyph_material_for(number, color)` y leer `glyph_3d.dim_numbers` (`[8]`) y `glyph_3d.dim_energy` (1,2) de `board.json` (claves nuevas, para diseño). |
| M6 | `scripts/board/tile.gd:441-485` | **Coste por losa.** Las 100 losas crean cada una su `SphereMesh`, su `StandardMaterial3D`, su `OmniLight3D` y su `Decal` de baliza, aunque solo unas 15 lleguen a tener bandera. Además, el radio (0,035), `omni_range` (1,2) y el tamaño del halo (0,8 m) están escritos a mano. | Crear el piloto en el primer `set_flag_visible(true)`, compartir la malla (con `static`, como `_glyph_meshes`) y pasar el pulso a un `instance uniform` o mantener un material por losa solo si tiene bandera. Los tamaños pasan a `beacon.*` en `board.json`. Valorar si sobra la omni, porque el halo con decal ya hace el rebote (L-076). |
| M7 | `scripts/board/tile.gd:328-355` | Cada losa abierta (hasta 85) tiene su propio `_process` y llama a `get_viewport().get_camera_3d()` en cada frame. | Que Board recorra en su `_process` las losas con número visible, calcule una vez la posición de la cámara y la del topo, y llame a `tile.update_glyph(delta, cam_pos, avoid_pos)`. Es un solo recorrido y además resuelve M3. |
| M8 | `scripts/vfx/post_fx.gd:13-17` | Consulta `GameState.is_looking` cada frame. | Conectarse a `Events.look_view_changed` y poner `crt_amount` solo cuando cambie. |
| M9 | `shaders/post/dy_post.gdshader:123-129` y `scripts/ui/hud.gd:324-329` | **Dos indicadores REC en «Mirar».** El shader pinta un punto arriba a la izquierda y el HUD pinta «● REC» arriba a la derecha, con tres rojos distintos (`dy_post` `rec_color`, `hud.gd:23` y `crt_screens.gd:14`). | Que decida dirección de arte. Recomiendo dejar solo el del HUD (el texto viene de `ui_text`) y borrar ese bloque del shader. |
| M10 | `scripts/ui/hud.gd:21-23` y `scripts/vfx/crt_screens.gd:10` y `:14` | Duplicado: la misma lista de fuentes mono y dos `REC` casi iguales. | Extraer `scripts/ui/surveillance_style.gd` (`class_name SurveillanceStyle`) con `const FONTS`, `const REC_COLOR` y un `static func mono_font() -> SystemFont` que guarde la fuente en caché. Hud y CrtScreens pasan a usarlo. |
| M11 | `scripts/camera/camera_rig.gd:188` y `:195-208` | Con DOF `subject`, el desenfoque usa `distance_m` y no tiene en cuenta que el brazo con muelle acerca la cámara: junto a una pared, Tento sale desenfocado. El muelle vuelve a recalcularse en cada frame, así que la cámara salta de golpe al salir de la pared (el comentario de `:194` promete «se aleja con el zoom»). Ni `collision_return_lerp_speed` ni `collision_probe_radius_m` los lee nadie. | Usar `_camera.position.length()` después de `_apply_spring_arm()` para el DOF. Guardar la distancia segura y devolverla con `collision_return_lerp_speed`, y usar un `ShapeCast` o `intersect_shape` con `collision_probe_radius_m` en vez de un rayo. `follow_vertical_lerp_speed` y `look_trigger_threshold` tampoco se leen: implementarlos o pedir a diseño que los quite. |
| M12 | `scripts/vfx/light_swing.gd:5-8` | Los valores exportados repiten `room.bulb_sway_deg` y `room.bulb_sway_period_s`. `bulb_sway_defeat_deg` y `bulb_sway_defeat_decay_s` (el golpe de la derrota) no están hechos. | Leer `room.*` en `_ready` y añadir el golpe con `Events.mine_exploded`, que decae en `bulb_sway_defeat_decay_s`. |
| M13 | `scripts/vfx/crt_screens.gd:82-87` | La rejilla de la pantalla de vigilancia está fijada en 10×10 y la celda resaltada en (4,9). | Leer `board.width`, `board.height` y `board.start_cell` (o la celda objetivo con `target_changed`). |
| M14 | `ARCHITECTURE.md` | No recoge nada de la v2: las señales nuevas, `GameState.is_looking`, `is_blackout` y `camera_shake_enabled`, los scripts de `vfx/`, la cámara de «Mirar» ni el `static` de Tile. | Me lo quedo yo (lead-programmer) cuando estén hechos M1, M3 y M7. | HECHO (T-037.17) |
### Baja (rendimiento fino y convenciones)

| # | Fichero:línea | Qué hacer |
|---|---|---|
| B1 | `shaders/post/dy_post.gdshader:9` | `hint_screen_texture, filter_linear_mipmap` obliga a generar mipmaps de la pantalla en cada frame y ninguna lectura los usa. Cambiar a `filter_linear`. |
| B2 | `scripts/vfx/crt_screens.gd:99` | Los 5 `SubViewport` van en `UPDATE_ALWAYS`. Cuotas (M1) y libro (M3) son estáticos: ponerlos en `UPDATE_ONCE` y volver a activar la actualización en `show_state()`. |
| B3 | `scripts/vfx/lookdev_tento.gd:73-107` | Hay 32 `ShaderMaterial` (16 capas × 2 superficies) y 16 copias con piel, que son 16 pasadas de skinning. Pasar `shell_t` a `instance uniform` en `dy_fur_shell` (con 2 materiales basta) y medir con `shots/t027_gpu_time.gd` antes y después. Los colores de la barriga (`:79-80`) pasan a `@export`. |
| B4 | `shaders/fx/dy_crt.gdshader:79` | La máscara de apertura usa `FRAGCOORD.x` (píxeles de pantalla) y hace moiré con la distancia. Calcularla en UV (`uv.x * N`) y atenuarla con `fwidth`. |
| B5 | `shaders/surfaces/dy_layered_grime.gdshader` | Son entre 10 y 12 `fbm` de 5 octavas por píxel. Hoy cabe (2,57 ms de GPU a 1080p en T-037.11), pero con las texturas de Miriam hay que apagar la base procedural. El `discard` de `hide_up_faces` (`:217`) es provisional: quitarlo cuando el techo suba a 16 m. |
| B6 | `shaders/fx/ms_gobo_outline.gdshader:11` y `:19`, `scripts/board/board.gd:248` | Los uniforms `color` y `corner_ratio` están muertos, y `board.gd` sigue escribiendo `color` en cada frame. Borrar las dos cosas. |
| B7 | `scripts/board/tile.gd:473-474` | `_make_glyph_pool(0.0).free()` crea un nodo solo para construir la textura. Extraer `static func _ensure_pool_texture()`. |
| B8 | `scripts/board/tile.gd:372` | `load("res://scenes/ui/hud_font.tres")` es una ruta escrita como texto. Pasarla a `const GLYPH_FONT: Font = preload(...)`. |
| B9 | `scripts/vfx/crt_screens.gd:111` y `:131` | Faltan tipos en los bucles (`for k in`, `for c in`): poner `for k: String in` y `for c: Node in`. Falta `crt_screens.gd.uid`: se genera al abrir el editor y se sube con el commit de T-037.13. |
| B10 | `scripts/ui/hud.gd:78` y `:374` | Falta el espacio en `_text =UiText`. `"  [T]"` está escrito a mano: sacar la tecla del InputMap (`toggle_camera_shake`) o de `ui_text`. |
| B11 | `shaders/fx/dy_emissive_glyph.gdshader:21` y `:23` | `core_whiten` y `edge_emission_ratio` valen 0 y no los toca nadie. Si look-dev no los va a usar, borrarlos. |

## Duplicados para la biblioteca (`studio_lib`)

Por ahora nada sale del juego, porque M10 (estilo de vigilancia) es propio de este proyecto. El patrón
«`static var _instances` + `static func set_x_enabled`» de `LookdevTento` y la caché de materiales por
clave de `Tile` (`_boom_materials` y `_glyph_materials`) van por la primera vez fuera de su sitio. Si
aparecen una segunda vez, extraigo `studio_lib/core/material_cache.gd` (regla de dos).

— Junior Isla, lead-programmer
