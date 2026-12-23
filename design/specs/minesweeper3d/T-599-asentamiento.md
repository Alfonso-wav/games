# T-599 — Integración del asentamiento al parar (clip `settle` de Tento)

Autor: Kenji (game-designer), 2026-12-18. Identidad: `studio/IDENTIDAD.md` (peso, imperfección, cojera). Brief: `art/briefs/minesweeper3d/T-592-frenazo-asentamiento.md`. Referencias: `research/T-594-asentamiento.md`. Para: gameplay-programmer (sonnet), cuando T-593 entregue el clip. No cambia la física: es solo capa visual en esqueleto.

## 1. Hueco en el árbol y dónde ponerlo
`MoleAnimatorTree._build_locomotion` (mole_animator_tree.gd:542) es `idle/Gait → Move(Blend2) → action(OneShot, BLEND) → output`. **No hay sitio para un aditivo sin pisar `action`.** Propuesta: nodo nuevo `settle` (OneShot, `mix_mode = MIX_MODE_ADD`, `filter_enabled = true`) entre `Move` y `action`: `Move → settle → action → output`; entrada 1 de `settle` = `_clip_node(ANIM_SETTLE)`. Así `action` (probe/flag) sigue encima y lo tapa solo. Filtro de huesos: pelvis, columna (spine*), pierna mala; sin raíz ni pierna buena fuera del asentamiento de carga. Nombres exactos según el esqueleto de T-593.
- **Peso:** OneShot no trae `blend_amount` (a verificar con prueba mínima antes de cablear). Si no lo hay, escalar con un `AnimationNodeAdd2` filtrado con `add_amount` = peso, activado/desactivado por el mismo disparo (o con `AnimationNodeBlend2` sobre una entrada neutra). Elegir lo que funcione; el criterio de §6 lo mide igual.
- El clip va como delta respecto a `idle` (lo entrega T-593; si llega absoluto, avisar al artista, no recortar).

## 2. Disparo
Reutiliza el detector del SFX de frenazo (`mole.gd::_step_brake_sfx`, T-530): mismo evento, misma cuenta `raw <= -sfx_brake_decel_threshold_mps2 (18)` y `prev_speed >= sfx_brake_min_speed_mps (0,45)`, **armado** por ese evento. El asentamiento se lanza cuando, con el armado vivo, `_horizontal_speed() <= rest_speed_threshold_mps (0,1)` en ≤ `settle_arm_window_s` (0,15 s); si pasa la ventana sin parar, se desarma (era un frenazo parcial o giro, no hay asentamiento). Vale en slow (≥0,45 m/s) y fast; el muro y la parada por caída/derrota/victoria no disparan. Condiciones extra: animación actual = idle (no `action` activa, no `Cine`, no estados `victory/defeat`) y cooldown propio `settle_cooldown_s` = el del SFX (0,35). A 30 m/s² desde 1,25 m/s la parada tarda ~0,042 s, así que parada y SFX caen a ±1 frame.

## 3. Peso por velocidad
`w = settle_weight_slow + (settle_weight_fast - settle_weight_slow) * clamp((m - m_slow)/(1 - m_slow), 0, 1)`, con `m = _brake_pending_m` (= prev_speed/_max_speed, ya calculado) y `m_slow = sfx_brake_min_speed_mps/_max_speed`. Fast = x1,5 máx (brief). El peso se fija al lanzar y no cambia durante el clip.

## 4. Cancelación
Cualquier entrada nueva corta con `ONE_SHOT_REQUEST_FADE_OUT` y `fadeout_time = settle_fade_out_s` (0,05 s = 3 f a 60 Hz). Nunca `ABORT`. Entradas: dirección de movimiento con `target_speed > 0` o giro del visual, `probe`, `flag`/`unflag`/`flag_throw`, `reset`/reentrada (`_reset_accel_lean` también cancela el shot y desarma), victoria, derrota, cine, cambio de escena. Cancelable desde el frame 0 (sin zona no interrumpible). Reentrada: tras cancelar o terminar, el siguiente frenazo con cooldown cumplido lanza otro igual; sin estado residual (armado y peso reinician).

## 5. Sincronía con el SFX
El impacto del pie (marca `impact` del clip, f0-f1 a 30 fps) cae en el retardo `sfx_brake_delay_s` = 0,05 s. `Audio.play_tento_brake` se mantiene tal cual (a `trigger + 0,05 s`); el clip arranca en el frame de parada (§2), ≤ 1 frame de diferencia con el trigger. Tolerancia: |t_clip_start - t_sfx| ≤ 0,02 s. No mover el SFX.

## 6. Claves nuevas (sección `mole` de `game/data/minesweeper3d/board.json`; no editado por mí)
| Clave | Valor | Rango |
|---|---|---|
| `settle_enabled` | true | bool |
| `settle_arm_window_s` | 0.15 | 0.05–0.30 |
| `settle_weight_slow` | 1.0 | 0.5–1.0 |
| `settle_weight_fast` | 1.5 | 1.0–1.5 (techo x1,5) |
| `settle_fade_out_s` | 0.05 | 0.017–0.05 (≤ 3 f) |
| `settle_fade_in_s` | 0.017 | 0–0.033 (≤ 2 f, no ocultar la pose clave) |
| `settle_cooldown_s` | 0.35 | 0.2–0.6 |
Duración del clip (0,20 s) vive en el clip, no en datos.

## 7. Criterios de prueba (medibles)
1. **Headless** (`game/tests`, patrón de los de animación): (a) frenazo desde fast (1,25 m/s) con `s=1` lanza `settle` una vez; el peso medido = 1,5 ±0,05; desde slow (0,5 m/s) = 1,0 ±0,05. (b) Frenazo parcial (no baja de 0,1 en 0,15 s) no lanza. (c) Input de movimiento en el frame 0, 1 y 6 tras el lanzamiento: el shot pasa a `active=false` en ≤ 3 frames y la pose no salta (delta de hueso entre frames consecutivos < 1,5 cm / 3° en pelvis y columna). (d) 20 ciclos frenar/arrancar seguidos sin estado roto (cooldown, peso, `active`). (e) |t_clip_start - t_sfx| ≤ 0,02 s.
2. **`analyze_frames` (T-593/T-163):** `root_displacement` = 0 m en el clip y el juego; duración 0,15–0,25 s; torso baja 1–2 cm, rebote < 0,5 cm, una oscilación; pierna mala asienta 2–3 f (0,033–0,050 s a 60 Hz) más tarde que la buena; en la hoja de contacto de 3 vistas fast vs slow la amplitud fast / slow ≤ 1,5.
3. Juego arranca, 0 errores en el log. Revisión final: CEO en el juego (cojera, peso, lectura lúgubre).

## 8. Assets
Solo el clip `settle` de T-593 (aditivo sobre idle). Nada de sonido nuevo.

## [DECISIÓN PENDIENTE]
Si OneShot no admite peso, elegir Add2 o amplitud por clip (slow/fast como dos clips). Decide gameplay-programmer tras prueba mínima; no bloquea.
