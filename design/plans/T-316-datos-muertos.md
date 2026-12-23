# T-316 — Auditoría de datos muertos del Buscaminas 3D

Autor: Kenji (game-designer). Fecha: 2026-12-17. Modo desarrollo, solo lectura. No se ha borrado ni cambiado nada.

## Método y límites

- Ficheros auditados: los cuatro JSON de `game/data/minesweeper3d/`: `board.json`, `cine_shots.json`, `orox.json`, `ui_text.json`.
- Lectores: se buscó con Grep en `game/scripts/` (y en `game/tests/` aparte). Se excluyen `game/data/`, `game/addons/` y la documentación de `game/plans/`.
- Una clave cuenta como «leída» si algún `.gd` la pide con `get_*("sección","clave")`, `.get("clave")`, `["clave"]` o por una familia construida con formato.
- Estado «dinámica»: la clave se construye con formato o se lee por diccionario entero (`get_section`, `get_variant_keys`, `"%s_x" % clip`). No se da por muerta.
- Estado «solo tests»: la lee un test y ningún script del juego.
- Limitación: no tenía Bash ni Python. Hice todo con Grep y Read. No pude comparar byte a byte las copias de `game/data/` con las de `design/` (`design/data/minesweeper3d/board.json`, `cine_shots.json`, `orox.json` y `design/narrative/minesweeper3d/ui_text.json`). Esa comparación queda pendiente.
- Limitación: la dirección «falta en JSON» se comprobó con las claves literales de `ui_text` (todas existen) y con las secciones `mole`, `animation` y `flag_mast`. En `board.json` no encontré claves que el código pida y falten, pero las lecturas con valor por defecto en `audio_pressure` y `flag_mast` (leídas por diccionario) no se contrastaron una a una.
- Las claves del chip de `orox.json` van como «en obra (T-309)»: Fernando las está conectando.

## 1. board.json

Las secciones no listadas aquí tienen todas sus claves leídas por `get_*` tipado (timing, glyph_3d, beacon, input, round_title.enabled/show_s/on_restart, la mayor parte de camera, character, hud, vfx y house).

| clave | estado | dónde | recomendación |
|---|---|---|---|
| `rules.width`, `rules.height`, `rules.mines` | sin uso (duplican `board.width/height/mines`) | Grep `"rules"` en `game/scripts`: 0 resultados. El código lee `board.*` | borrar la sección `rules` entera, o dejarla solo como documentación |
| `rules.safe_tiles`, `first_probe_safe_radius`, `flags_unlimited`, `cascade_opens_flags` | sin uso | Grep `safe_tiles\|first_probe_safe_radius\|flags_unlimited\|cascade_opens_flags` en `game/scripts`: 0 | mantener como regla documentada si el CEO quiere reglas por datos; si no, borrar. Las reglas están fijas en `board_model.gd` |
| `board.tile_gap_m`, `collision_floor_y_m`, `platform_cell`, `neighbor_order`, `sector_offsets` | sin uso | Grep `tile_gap_m\|collision_floor_y_m\|platform_cell\|neighbor_order\|sector_offsets`: solo comentarios en `board_model.gd:15` y `board_geometry.gd:14`, con el valor fijo en el código | borrar, o conectar si se quiere variar la rejilla |
| `board.curb_height_m`, `curb_opening_x_m`, `invisible_wall_height_m`, `invisible_wall_thickness_m` | sin uso (obsoletas según `room._note`) | Grep `curb_height_m\|curb_opening\|invisible_wall`: 0 resultados en scripts. `curb_width_m` sí se lee (camera_rig) | borrar |
| `room.gutter_width_m`, `gutter_step_height_m`, `ceiling_height_m`, `fiction_scale` | sin uso | Grep `gutter_width_m\|gutter_step_height_m\|ceiling_height_m\|fiction_scale`: 0 en scripts. Solo aparecen en `game/plans/T-037-integracion.md` | mantener como spec de la sala, o borrar si la sala ya está fijada en la escena |
| `room.bulb_sway_deg`, `bulb_sway_period_s`, `bulb_sway_defeat_deg`, `bulb_sway_defeat_decay_s` | sin uso | Grep `bulb_sway`: 0 en scripts. `light_swing.gd` repite los valores a mano y el balanceo de derrota no está hecho (T-037-revision M12) | conectar: el balanceo debería leer estos datos |
| `room.gate_close_s` | sin uso | Grep `gate_close_s`: 0 | mantener hasta decidir la puerta; si no, borrar |
| `character.hip_height_m` | sin uso | Grep `hip_height_m`: 0 | borrar |
| `character.limp_step_good_m`, `limp_step_bad_m`, `limp_slow_step_good_m`, `limp_slow_step_bad_m` | sin uso en el juego (duplicadas en `character_v31`) | Grep `limp_(slow_)?step`: solo `game/tests/core/test_mole_gears.gd` | borrar de `character` y decidir con `character_v31` (ver abajo) |
| `character.gait_mode`, `slow_speed_mps`, `fast_speed_mps`, `gear_*`, `fast_gear_*` | dinámica (leídas por `MoleGears.from_config`, sección `character` por defecto) | `game/scripts/mole/mole_gears.gd`. El comentario del fichero «solo en character_v31, NO ACTIVO» está desfasado | mantener y corregir el comentario |
| `camera.follow_vertical_lerp_speed`, `collision_probe_radius_m`, `collision_return_lerp_speed`, `look_trigger_threshold` | sin uso | Grep `follow_vertical_lerp\|collision_probe_radius\|collision_return_lerp\|look_trigger_threshold`: 0 | borrar, o conectar si la cámara necesita esa suavidad |
| `defeat.mine_glow_color` | sin uso | Grep `mine_glow_color`: solo una nota en el JSON | borrar |
| `hud.reference_resolution_px`, `hud.hold_bar_thickness_px` | sin uso | Grep `reference_resolution_px\|hold_bar_thickness_px`: 0 | borrar |
| `audio.step_variants` | sin uso | Grep `step_variants`: 0 | borrar |
| `debug.show_mines_overlay_in_debug_build`, `debug.toggle_mines_action` | sin uso | Grep `show_mines_overlay_in_debug_build\|toggle_mines_action`: 0 en scripts. Falta revisar `project.godot` | mantener si hay una acción de mapa de entrada con ese nombre; si no, borrar |
| `round_title.overlay`, `house.persist` | sin uso | Grep `"overlay"` y `"persist"` en `game/scripts`: 0 | borrar, o conectar si se quiere un título superpuesto o deuda persistente |
| `house.debt_never_decreases`, `cine.opening_total_s` | solo tests | Grep: solo `game/tests/core/test_cine_data.gd` | mantener (son invariantes que el test comprueba) |
| `animation.footstep_kinds` (también en `animation_v31`), `idle_var_interval_s`, `blink_frames`, `blink_interval_s`, `idle_sniff_interval_s`, `idle_sniff_add_frames`, `idle_sniff_fade_s` | sin uso | Grep `footstep_kinds\|idle_var_interval_s\|blink_frames\|blink_interval_s\|idle_sniff`: 0 en `game/scripts` | conectar si el animador debe usar parpadeo y olisqueo; si no, borrar |
| `animation.*_footstep_frames`, `*_drag_start_frame`, `*_stick_plant_frame`, `victory_hit_frames`, `probe_root_push_min_m`, `flag_root_push_min_m`, `root_push_max_*`, `push_tip_target_diag_m`, `probe_reach_m`, `probe_clip_reach_m`, `flag_clip_reach_m`, y las claves de fade y xfade | dinámica | `mole_animator_tree.gd:258-282` (patrón `"%s_footstep_frames"`, `"%s_%s_frame"`, `LIST_MARKER_KEYS`) y `mole.gd:521-531` (`get_section("animation")`) | mantener |
| `animation_v31` (sección entera) | solo tests | Grep: `test_mole_gears.gd` lee `animation_v31.active`. Ningún script del juego la lee. Su nota dice «NO ACTIVO» pero `active` vale `true` | mantener mientras el test dependa. Luego borrar con el test, o corregir la nota |
| `character_v31` (sección entera) | solo tests | Grep `character_v31`: solo `test_mole_gears.gd`. `min_walk_speed_mps` aparece marcada ahí como «no lo lee ningún script» | mantener mientras el test dependa. Luego borrar con el test |
| `mole.*` (`flag_v5_enabled`, `flag_mast_lateral_m`, `flag_mast_forward_m`, `flag_turn_deg`, `flag_stand_dist_m`, `flag_stand_dist_diag_m`, `flag_push_*`, `unflag_use_mast_pos`, `flag_v5_marks`, `unflag_marks`) | dinámica | `mole.gd:532-544`, `mole_animator_tree.gd:283-293` | mantener |
| `flag_mast.*` | dinámica (sección leída entera) | `board.gd:182` pasa el diccionario a `FlagMasts` | mantener |
| `audio_pressure.*` (`weights`, `layers`, `lowpass`, `look`, `pause`, `defeat`, `win`, `files`, `smoothing`, …) | dinámica (sección leída entera) | `audio.gd:662`, `pressure_meter.gd:51` | mantener. Falta contrastar clave a clave contra los valores por defecto del código |
| `target_spot.*` (`breath_*`, `corner_*`, `probe_flicker_*`, `spill_rim_energy`, etc.) | dinámica (leída por diccionario) | `gobo_light.gd:52-64`. `test_target_spot_keys.gd` exige un lector por clave | mantener |
| `number_colors.1`–`8` | dinámica (bucle) | `game_config.gd`, `apply()` | mantener |

## 2. cine_shots.json

Lectores: `cine_timeline.gd`, `cine_director.gd`, `cine_end_block.gd`, `end_director.gd`, `round_end_card.gd`, `crt_screens.gd`.

| clave | estado | dónde | recomendación |
|---|---|---|---|
| `shots[]`: `n`, `id`, `dur_s`, `camera`, `card`, `text`, `crt`, `mole`, `lights`, `sfx`, `sfx_at_s`, `loop`, `cam_overlay`, `marker`, `clip`, `freeze_frame`, `clip_fallback` | leída | `cine_director.gd:135-290`, `cine_timeline.gd:51-119` | mantener |
| `crt.M1`…`M5` (subclaves de `crt`) | dinámica (por id de pantalla) | `crt_screens.gd:71` (`SCREEN_IDS`) | mantener |
| `defeat.shots[]` y `victory.shots[]`: `fov`, `move`, `camera_to`, `dolly_speed_mps`, `dolly_len_m`, `flash_at_s`, `flash_frames`, `tail_s`, `loop_stop`, `loop_level_db`, `loop_fade_out_s` | leída | `end_director.gd:219-330`, `cine_end_block.gd:88-190` | mantener |
| `audio_t056c.*` (`sfx_level_db`, `shots`, `silent_shots`, `level_db`, `level_db_shot6`, `fade_in_s`, `derrota_plano_1`, `victoria_plano_2`) | dinámica (`level_db_shot<n>`) | `cine_timeline.gd:58-119`, `round_end_card.gd:181-183`. `silent_shots` solo la lee `test_cine_audio.gd` | mantener |
| `t5_insert.enabled_if_crt_dynamic` | leída | `crt_screens.gd:539` | mantener |
| `post_opening[].bg`, `blocks_input` | leída | `cine_director.gd:236-239` | mantener |
| `shots[].cut` (y `defeat/victory.shots[].cut`) | sin uso | Grep `"cut"` en `game/`: 0 en `.gd` | mantener como nota de montaje del guion o borrar. Si el guion lo usa solo para describir, es documentación |
| `lens_mm` (en `defeat`, `victory` y `t5_insert`) | sin uso | Grep `lens_mm` en `game/` `.gd`: 0 (el código usa `fov`) | borrar, o dejarlo como referencia de lente |
| `text_pick` (victoria y derrota, plano de rúbrica) | sin uso | Grep `text_pick`: 0 | conectar si el plano debe elegir texto; si no, borrar |
| `card_s` | sin uso | Grep `card_s`: 0 (`ChapterCard` recibe la duración de `dur_s`) | borrar |
| `new_markers` | solo tests | Grep: `test_cine_end.gd:88` | mantener (el test valida los marcadores de cámara) |
| `sfx_note`, `t5_insert.view`, `version`, `task` | sin uso | Grep `sfx_note`, `"view"`, `"task"`: 0 en scripts del juego | mantener como metadatos o borrar; sin riesgo |
| `text` → `cine_title_card`, `cine_before_*`, `crt_cam_shot7_sub` | dinámica (claves de `ui_text` enlazadas desde `text`) | `cine_shots.json` líneas 20, 24, 36, 37 | mantener |

## 3. orox.json

Lectores: `orox_defeat_sequence.gd`, `orox_chip_gesture.gd`, `end_director.gd`, `board.gd`, `hud.gd`.

| clave | estado | dónde | recomendación |
|---|---|---|---|
| `defeat_eyes.falls`, `crackle_s`, `crackle_off_windows_u`, `crackle_peak_power`, `flash_at_s`, `black_at_s`, `image_return_s`, `mines_reveal_at_s`, `message_at_s` | leída | `orox_defeat_sequence.gd:6-134`, `board.gd:151`, `hud.gd:138` | mantener |
| `defeat_eyes.eyes_after` | sin uso | Grep `eyes_after`: 0 en scripts | conectar (apagar los ojos al final) o borrar |
| `chip.take_clip`, `mount_clip`, `take_clip_frames`, `take_frame`, `mount_clip_frames`, `mount_frame`, `mount_click_frame`, `gesture_fps`, `anchor`, `hook_slot_m`, `port_bone` | leída, en obra (T-309) | `orox_chip_gesture.gd:19-65` | mantener |
| `chip.first_chip_id`, `grant_on`, `gameplay_effect`, `persist`, `deliver_start_s`, `descend_s`, `ascend_s`, `hook_offset_m`, `hook_hand_height_m`, `hook_sway_deg`, `power_on_flicker_s`, `idle_pulse_period_s`, `idle_pulse_min_ratio`, `eyes_flash_s`, `mounted_deadline_s`, `placeholder_size_m` | en obra (T-309) | Grep de todas en `game/scripts`: sin lector hoy. Fernando está conectando el chip | no tocar hasta que cierre T-309 y repetir esta búsqueda |
| `speed.status`, `speed.min_max_speed_mps` | sin uso | Grep `min_max_speed_mps`: 0 en scripts (la nota dice que la medición está pendiente) | mantener hasta medir con el rig real (L-074, L-083) |
| `version`, `_spec` | sin uso | Metadatos | mantener |

## 4. ui_text.json

Lectores: `ui_text.gd` (`get_text`, `has_key`, `get_variant_keys`), `hud.gd`, `crt_screens.gd`, `round_end_card.gd`, `cine_*.gd`. Grep de las claves también en `.tscn` y en `game/data/**/*.json`: 0 coincidencias de las claves sin uso en `.tscn`.

| clave | estado | dónde | recomendación |
|---|---|---|---|
| `game_title`, `character_name` | sin uso | Grep en `.gd` y `.tscn`: 0. Ni `game/scripts` ni `game/tests` | mantener si hay menú de título o créditos previstos; si no, borrar |
| `hud_mines_label`, `hud_mines_value`, `hud_timer_label` | sin uso | Grep `hud_mines_\|hud_timer_label` en `.gd` y `.tscn`: 0 | borrar, o conectar si el HUD pasa a leer sus textos de datos |
| `hud_timer_value` | solo tests | `game/tests/core/test_ui_text.gd:37` | mantener o borrar junto con ese test |
| `round_title_line` | solo tests | `game/tests/core/test_cine_data.gd:79` | mantener o borrar junto con ese test |
| `restart_press` | leída | `hud.gd:189` | mantener |
| `hint_move`, `hint_camera`, `hint_zoom`, `hint_look`, `hint_probe`, `hint_flag`, `hint_restart_hold`, `hint_pause` | dinámica | `board.json > hud.hint_rows` las lista y `hud.gd:179-181` las resuelve | mantener |
| `victory_01`…`03`, `defeat_01`…`03` | dinámica | `hud.gd:100-101` (`get_variant_keys("victory_")`, `"defeat_"`) | mantener |
| `round_title_sub_01`…`12`, `round_title_sub_first` | dinámica | `crt_screens.gd:101` (`get_variant_keys("round_title_sub_")`) | mantener |
| `round_title_sub_flag` | leída | `crt_screens.gd:521` | mantener |
| `crt_ticker_01`…`19` | dinámica | `crt_screens.gd:98` | mantener |
| `crt_cam_1`…`4` | dinámica | `crt_screens.gd:99`, `cine_cam_overlay.gd:24` | mantener |
| `crt_fail_01`…`04` | dinámica | `crt_screens.gd:100` | mantener |
| `crt_cam` | leída | `cine_cam_overlay.gd:24`, `crt_screens.gd:312` | mantener |
| `crt_cam_shot7_sub`, `cine_title_card`, `cine_before_title`, `cine_before_sub` | dinámica (se citan desde `cine_shots.json > text`) | `cine_shots.json` líneas 20, 24, 36, 37 | mantener |
| `crt_odds_title`, `crt_odds_out`, `crt_odds_stays`, `crt_odds_drop`, `crt_hesitate`, `crt_win_big`, `crt_pay`, `crt_loss_big`, `crt_new_odds`, `crt_win_ticker`, `crt_loss_ticker`, `crt_no_signal` | leída | `crt_screens.gd:157-347` | mantener |
| `crt_debt_lot`, `crt_debt`, `crt_debt_pay`, `crt_debt_interest`, `crt_debt_charge` | leída | `crt_screens.gd:328-499` | mantener |
| `restart_hold`, `pause_title`, `pause_resume`, `pause_quit`, `victory_time`, `look_rec`, `look_cam_label`, `chip_received_01`, `round_end_chapter`, `cine_signature`, `defeat_final`, `round_title_chapter` | leída | `hud.gd`, `round_end_card.gd`, `crt_screens.gd:591` | mantener |
| `pause_shake_on`, `pause_shake_off` | leída (`on` literal; `off` probablemente por el mismo código) | `hud.gd:497` | mantener. `pause_shake_off` queda sin un Grep literal propio |
| `meta.*` | sin uso | metadatos | mantener |

Dirección inversa («falta en JSON»): todas las claves literales de `get_text`, `_tx` y `has_key` que he encontrado existen en `ui_text.json`. Ninguna falta.

## Resumen

- Datos con más ruido: sección `rules`, `room`, claves `curb_*` y otras de `board`, `character_v31`/`animation_v31` (solo tests) y `limp_*`.
- No borrar todavía: las del chip (T-309), `animation_v31`/`character_v31` (los lee un test) y `speed` de `orox.json` (medición pendiente).
- Falta decidir el destino de `room.bulb_sway_*`: conectar con `light_swing.gd` o borrar.
- Siguiente paso: el Productor decide con Fernando qué borrar y qué conectar. Pendiente la comparación de copias game/ y design/ con herramienta de ficheros.

## Borrado en T-324

Autor: Kenji. Fecha: 2026-12-17. Solo `design/data/minesweeper3d/`. Grep nuevo sobre `game/` (.gd, .tscn, .tres, tests) confirmó 0 lectores de cada clave borrada, también tras T-309 (`orox_chip_gesture.gd`, `orox_poser.gd`). Los tres JSON eran LF puro (0 CR) y siguen así. Fernando copia a `game/data` en T-325.

Versiones: `board.json` se queda en 3 (`GameConfig.SUPPORTED_VERSION = 3`; subirla rompe el juego, L-011) y lleva el campo `_changes_t324`. `cine_shots.json` sube a 2 y `orox.json` a 2: ningún código lee su versión.

### board.json (borradas)

- Sección `rules` entera (`width`, `height`, `mines`, `safe_tiles`, `first_probe_safe_radius`, `flags_unlimited`, `cascade_opens_flags`). Las reglas viven en `board_model.gd` y el tamaño en `board.*`.
- `board`: `tile_gap_m`, `collision_floor_y_m`, `platform_cell`, `curb_height_m`, `curb_opening_x_m`, `invisible_wall_height_m`, `invisible_wall_thickness_m`, `neighbor_order`, `sector_offsets`, `_sector_offsets_note`.
- `room`: `gutter_width_m`, `gutter_step_height_m`, `ceiling_height_m`, `fiction_scale`, `gate_close_s`.
- `character`: `hip_height_m`, `limp_step_good_m`, `limp_step_bad_m`, `limp_slow_step_good_m`, `limp_slow_step_bad_m` (las copias de `character_v31` siguen).
- `camera`: `follow_vertical_lerp_speed` (y su nota), `collision_probe_radius_m`, `collision_return_lerp_speed`, `look_trigger_threshold`.
- `defeat.mine_glow_color` (y su mención en `_note`).
- `hud`: `reference_resolution_px`, `hold_bar_thickness_px`.
- `audio.step_variants`.
- `debug`: `show_mines_overlay_in_debug_build`, `toggle_mines_action` (la acción `debug_toggle_mines` está en `project.godot` y el código la usa por nombre fijo).
- `round_title.overlay` (y `_overlay_note`), `house.persist`.
- `animation`: `footstep_kinds`, `idle_var_interval_s`, `blink_frames`, `blink_interval_s`, `idle_sniff_interval_s`, `idle_sniff_add_frames`, `idle_sniff_fade_s`.

### board.json (conservadas)

- `room.bulb_sway_deg`, `bulb_sway_period_s`, `bulb_sway_defeat_deg`, `bulb_sway_defeat_decay_s`: orden del CEO, a conectar con `light_swing.gd`. `room._note` actualizado.
- `animation_v31` y `character_v31` enteras (incluida `animation_v31.footstep_kinds`): las lee `test_mole_gears.gd`.
- `house.debt_never_decreases`, `cine.opening_total_s`: invariantes que comprueba `test_cine_data.gd`.
- Dinámicas: `character` gear_*, `animation` por patrón de clip, `mole`, `flag_mast`, `audio_pressure`, `target_spot`, `number_colors`.

### cine_shots.json (borradas)

- `lens_mm` (defeat d01, d03, d04; victory v01 a v04; `t5_insert`): el código usa `fov`.
- `card_s` (s12_t1): la tarjeta toma `dur_s`.
- `text_pick` (d05 y v05): el texto se elige en el HUD por `defeat_` y `victory_`.
- `sfx_note` (v02) y `t5_insert.view`.

### cine_shots.json (conservadas)

- `cut` en todos los planos: ningún código lo lee, pero documenta el montaje (corte seco o a negro). Es su valor como guion.
- `new_markers` (`test_cine_end.gd`), `audio_t056c.crowd_murmur_loop.silent_shots` (`test_cine_audio.gd`), `task`, `version`, claves `text` enlazadas a `ui_text`, y todo lo leído.

### orox.json (conservadas, nada borrado)

- Bloque `chip` entero: orden del CEO. Aún sin lector tras T-309 en varias claves (`first_chip_id`, `grant_on`, `gameplay_effect`, `persist`, `deliver_start_s`, `descend_s`, `ascend_s`, `hook_*`, `power_on_flicker_s`, `idle_pulse_*`, `eyes_flash_s`, `mounted_deadline_s`, `placeholder_size_m`).
- `defeat_eyes.eyes_after`: conectar o decidir (orden del CEO).
- `speed.*`: medición pendiente (L-074, L-083).
- Solo sube `version` a 2 y se añade `_changes_t324`.

### ui_text.json

No se toca (orden del CEO).
