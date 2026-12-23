# T-037.9 — Integración de la spec v2 (Fernando, gameplay)

Fecha: 2026-12-14. Entradas: spec T-003 parte V, `board.json` v3 con claves v2, `ui_text.json` v2.0, look-dev v1 (Ximena).

## Hecho
1. **Tests en verde (93/93).** Los tests de locomoción ya no llevan cifras de la v1: puntos, frames de marca y
   zancadas salen de `board.json` (L-011). `test_mole` aplica `_load_tuning` al Mole (antes pasaba por
   casualidad con el 0,5 por defecto). Marcas asimétricas de la cojera (f0/f8 de 24; f0/f4 de 14)
   comprobadas con la tabla de marcas. `ui_text.json` v2.0 copiado (con el título de D-003).
   `config/name` = «El Cuarto de Abajo».
2. **Sala 22 × 22 × 16 m** (`dark_room.tscn`): paredes en x −1 / 21, z −21 / +1, techo con la cara de abajo
   a 16 m, nicho de la compuerta en x 8–10, z 1–2 (hoja en z = 2, dintel sobre 3 m), con colisión de capa 9
   también en el nicho (si no, la cámara salía detrás de la pared sur). Bombilla: anclaje a 16 m, cable de
   11,8 m, la luz sigue a 4,2 m (misma luz de look-dev). Monitores, respiradero y nieblas recolocados
   dentro. Fuera `hide_up_faces` de `room_ceiling.tres` (la cámara de «Mirar», a 14,5 m, queda dentro).
   «Mirar» usa `look_position_m` (10; 14,5; −20,8) → `look_target_m`: 60° de picado, yaw 180, tablero entero.
3. **Revisión de `tile.gd` (Ximena):** limpio y sin errores. Cambios: `POOL_RADIUS_M`/`POOL_ENERGY` y el
   «8 al 60 %» (antes comparaba el html `8c95a3`) pasan a `@export`. Observación: `emission_energy` y
   `emission_lighten` de `glyph_3d` se leen pero ya no se usan (la energía la fija el shader).
4. **Spec V.4–V.8:**
   - Foco: el `Highlight` (con `GoboLight` de hijo) se desliza en `target_spot.slide_s` con ease-out cúbico;
     si cambia a mitad, sale desde donde está. `GoboLight` es `class_name` y recibe `set_spot_state()`
     (baliza o «bloqueado» = `color_flagged`); ya no deduce el estado comparando colores.
   - Temblor ±`handheld_shake_deg` a `handheld_shake_freq_hz` (dos senos) en la `Camera3D`; T en la pausa lo
     alterna (`GameState.set_camera_shake`, señal `camera_shake_toggled`) y la pausa muestra la línea.
   - Balizas: `PLACEHOLDER_BeaconPilot` (esfera emisiva + omni de 1,2 m) en la punta de la varilla
     (`beacon.height_m`), late con `pulse_period_s` entre `pulse_min_ratio` y 1, fase por celda.
   - Derrota: el fogonazo de 0,1 s ya lo tenía `explosion_pof`; `Main` pone el negro de `flash_s` a
     `flash_s + black_cut_s` (medido: 0,098 → 0,498 s). R reinicia durante el negro y lo quita en el mismo
     frame. «Mirar» no entra durante el negro.
   - `Events.footstep(kind)` con `step_bad` (marca `step_l`, f0) y `step_good`; el respaldo por distancia
     alterna. `Events.look_view_changed(active)` y `defeat_blackout_changed(active)`.
   - InputMap: `look` → **`look_view`** (Tab, botón central, gatillo izq. 0,5) y **`toggle_camera_shake`** (T).
     «Mirar» vale también en WON y LOST.
5. **HUD de vigilancia mínimo:** monoespaciada del sistema, mayúsculas, texto claro sobre negro al 55 %,
   sin esquinas ni iconos ni cintas. «● REC» rojo + «CAM 2 · CUARTO DE ABAJO» bajo el cronómetro en «Mirar».
   Plataforma de franjas sustituida por `PLACEHOLDER_GateGrate` (bloque oscuro metálico 2 × 0,1 × 2).
   Fuera `vignette.tscn` de `main.tscn`; la viñeta de `dy_post` sube de 0,24 a 0,32 para conservar el total.

## Pendiente
- Rótulo «CAPÍTULO n»: `round_title.enabled` = false en `board.json`; no se monta.
- `hint_look` no está en `hud.hint_rows` de `board.json` (lo tiene que añadir diseño; Julia lo pide).
- Marca `drag_start` y sonido `drag`: sin clip de audio (V.9); el código ya acepta `kind = drag` y lo calla.
- Foco sin objetivo: el fundido de 0,08 s sobre Tento (V.4) no está; hoy se oculta en seco.
- Canaleta, compuerta con hoja animada (`gate_close_s`) y balanceo de bombilla en derrota: level-designer / arte.
- Tipografía propia del HUD (hoy `SystemFont` Consolas/DejaVu Sans Mono).
- Cámara al reiniciar dentro del nicho: queda a ~0,9 m de Tento hasta que anda; la transparencia del 50 %
  a menos de 0,6 m (V.5) no está.

## Capturas
`game/tests/captures/T-037/v2/`: `01_vista_normal_hud.png` (baliza, foco ámbar y HUD),
`02_mirar.png` («Mirar» con REC), `03_derrota.png` (vuelta de la imagen, cargas y mensaje).
