# T-037.4 — Prototipo jugable del look DarkYneo (modo desarrollo)

Autor: Fernando (gameplay). Valores ajustados al GDD v2 (§3.3, §6.6, §7). Todo es provisional
hasta la guía de estilo de Carla y el arte final.

## Qué tocar y dónde
| Qué | Dónde | Claves / nodos |
|---|---|---|
| Cámara sobre el hombro | `board.json › camera` (game y design, iguales) | `distance_min/max/default_m` 2,4/4,5/3,2 · `pitch_min/max/default_deg` 10/50/25 · `fov_deg` 50 · `pivot_height_m` 1,2 · `shoulder_offset_m` 0,45 · `follow_lerp_speed` 9 (0 = sin retardo) · `zoom_step_m` 0,4 |
| Brazo con muelle | `board.json › camera` + `dark_room.tscn/RoomCollision` | `collision_mask` 256 (capa 9) · `collision_margin_m` 0,25 |
| DOF | `board.json › camera` | `dof_mode` "subject" (o "board" = T-034) · `dof_subject_far_margin_m` 10 · `dof_far_transition_m` 8 · `dof_blur_amount` 0,08 |
| Vista «Mirar» (Tab / rueda pulsada / gatillo izq.) | `board.json › camera` + acción `look` | `look_position_m`, `look_target_m`, `look_fov_deg`. Sin filtro CRT todavía |
| Números 3D | `board.json › glyph_3d` | `height_m` 0,75 · `base_y_m` 0,5 · `depth_m` 0,06 por cara (0,12 total) · `spin_min_dps` 45 · `spin_extra_dps` 255 · `bob_amplitude_m` 0,04 · `bob_period_s` 3 · `appear_s` 0,15 · `near_fade_distance_m` 1,5 · `near_fade_transparency` 0,7 · `emission_energy` 1,6 · `emission_lighten` 0,15 · `avoid_*` (encogen si Tento está encima) · `enabled` false = glifo plano antiguo |
| Velocidad | `board.json › character` | `max_speed_mps` 2,2 |
| Sala y luz | `game/scenes/environment/dark_room.tscn` (sustituye a `lighting.tscn` en `main.tscn`; el viejo sigue en disco) | `WorldEnvironment` (ambiente 0,06, niebla volumétrica 0,012, glow) · `BulbAnchor` (`light_swing.gd`: ±0,5°, 4 s) · `BulbLight` 5,0 · `Monitors/CrtLight` (`light_flicker.gd`) · `Vent/VentLight` rosa · paredes `PLACEHOLDER_*` |
| Diorama antiguo | `scenes/props/arena_final.tscn` | `Diorama.visible = false` (césped, mesa y props fuera) |
| Luces de relleno del topo | `scenes/camera/camera_rig.tscn` | `FillLight` 0,3 · `RimLight` 3,0 |

## Cómo probar
- Arrancar `main.tscn`: cámara detrás y a la derecha de Tento, sala cerrada con bombilla, monitores al norte, neón rosa al este.
- Sondear: los números suben de la losa, giran despacio de cara y deprisa de canto, flotan y brillan.
- Mantener Tab: corte a la cámara de vigilancia, números quietos de cara, Tento no se mueve. Soltar: vuelve.
- Pegarse a una pared y girar la cámara hacia ella: la cámara se acerca y no la atraviesa.

## Pendiente
Filtro CRT de «Mirar», foco L2 con recorte de losa, balizas L6, luz real bajo cada número (L5), temblor ±0,3°,
grano/aberración, glifo de tubo de neón con marco (arte), sala con materiales finales.
