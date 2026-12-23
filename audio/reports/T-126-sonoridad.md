# T-126 — Auditoría de sonoridad de `game/assets/audio/`

- Autor: sound-designer (Haiku 5.5). Sin generación, sin GPU, ningún fichero de audio modificado.
- Método: `ffmpeg -af ebur128=peak=true` sobre el OGG publicado (L-175). Medido: LUFS integrado (I) y true peak (dBTP). `volumedetect` como apoyo.
- Alcance: 83 OGG (`music/` 1, `sfx/` 82). No hay carpetas `ui/` ni `ambience/`: los sonidos de UI y ambiente están en `sfx/`. Los de fondo se miden con la banda de fondo.
- Bandas: SFX −15 a −18 LUFS. Música y ambiente (camas, bucles de fondo) −18 a −23 LUFS.
- Ficheros de menos de 0,4 s: la medida integrada sale −70 (gating). Se usa el RMS (`volumedetect` mean_volume), marcado «n/d (RMS)». Son indicativos.
- Corrección = centro de banda − I: SFX −16,5; fondo −20,5. Positiva = subir; negativa = bajar.
- «Tope sin limitar» = −1,0 − dBTP: máxima subida sin superar −1 dBTP. Si la corrección lo supera, hace falta limitador (L-175), no solo ganancia.
- Aviso: esto mide el fichero. Lo que suena en partida es I + ganancia del bus + `sfx_level_db` de `audio.gd`. Antes de nivelar, comprobar la cadena completa.

## Resumen

- Música `music_field_loop`: −17,0 LUFS, alto leve (+1 dB sobre la banda). Ojo: la libreta fija −16 para música; la banda de esta auditoría es −18 a −23. Decidir cuál manda antes de nivelar.
- En banda: 16 de 83 (incluye camas de fondo y 1 medido por RMS). Entre ellos `mine_explosion` (−15,0 LUFS / −2,3 dBTP).
- SFX altos: `tinnitus_loss` (−9,2), `ear_ring` (−11,3), `footstep_drag_02` (−14,5), `neon_buzz_loop` (−17,6 en bucle de fondo).
- Masa de SFX bajos: 61 de 83 por debajo de −18 LUFS, muchos de −20 a −29. Son pasos, teclas, tics, cascadas, golpes suaves. Si el CEO no los oye, es la causa principal probable. Antes de subir 61 ficheros, medir en partida: el bus y `sfx_level_db` pueden ya compensar parte.
- Límite de subida: 51 de los 61 bajos tienen dBTP mayor de −2, así que su tope sin limitar es menor de +1 dB. Subir más exige limitador. Para subir de verdad hay que limitar (ganancia + `alimiter` en ffmpeg, como en T-120/L-175) y medir el OGG después.

## Tabla

| fichero | duración | LUFS (I) | dBTP | veredicto |
|---|---|---|---|---|
| music_field_loop.ogg | 68.10 s | -17.0 | -1.7 | alto |
| amb_pressure_l0_room.ogg | 16.00 s | -26.0 | -2.9 | bajo |
| amb_pressure_l1_drone.ogg | 16.00 s | -16.4 | -2.9 | alto |
| amb_pressure_l2_pulse.ogg | 16.00 s | -18.6 | -2.9 | ok |
| amb_pressure_l3_strain.ogg | 16.00 s | -18.3 | -3.0 | ok |
| blocked_tap.ogg | 0.18 s | n/d (RMS -17.5) | -1.7 | ok (RMS) |
| cam_beep_01.ogg | 1.00 s | -18.5 | -1.6 | bajo |
| cam_beep_02.ogg | 1.00 s | -17.5 | -1.8 | ok |
| cane_slam_01.ogg | 0.55 s | -21.3 | -4.2 | bajo |
| cane_slam_02.ogg | 0.55 s | -20.2 | -1.7 | bajo |
| cane_strike_01.ogg | 1.19 s | -21.2 | -1.9 | bajo |
| cane_strike_02.ogg | 1.14 s | -18.6 | -1.0 | bajo |
| cane_strike_03.ogg | 0.63 s | -20.6 | -1.2 | bajo |
| cane_strike_soft_01.ogg | 1.50 s | -29.2 | -9.3 | bajo |
| cane_strike_soft_02.ogg | 1.50 s | -27.0 | -9.2 | bajo |
| cane_strike_soft_03.ogg | 1.50 s | -27.0 | -8.0 | bajo |
| cascade_reveal.ogg | 2.44 s | -27.8 | -1.0 | bajo |
| chapter_cut_01.ogg | 1.97 s | -19.9 | -1.2 | bajo |
| chapter_cut_02.ogg | 2.30 s | -20.8 | -1.8 | bajo |
| coin_wet_tile.ogg | 2.00 s | -28.4 | -1.1 | bajo |
| crowd_murmur_loop.ogg | 16.00 s | -30.4 | -2.8 | bajo |
| crt_hum_loop.ogg | 7.60 s | -21.6 | -2.8 | ok |
| crt_power_on.ogg | 4.00 s | -26.3 | -1.3 | bajo |
| defeat_drain.ogg | 3.00 s | -18.9 | -1.2 | bajo |
| ear_ring.ogg | 4.00 s | -11.3 | -1.5 | alto |
| flag_plant.ogg | 0.78 s | -24.4 | -1.8 | bajo |
| flag_remove.ogg | 0.40 s | n/d (RMS -24.1) | -1.9 | bajo |
| footstep_bad_01.ogg | 0.25 s | n/d (RMS -20.8) | -1.1 | bajo |
| footstep_bad_02.ogg | 1.07 s | -27.5 | -1.8 | bajo |
| footstep_bad_03.ogg | 0.92 s | -23.8 | -1.1 | bajo |
| footstep_dirt_01.ogg | 1.15 s | -27.3 | -1.7 | bajo |
| footstep_dirt_02.ogg | 0.85 s | -26.5 | -1.8 | bajo |
| footstep_dirt_03.ogg | 0.94 s | -29.2 | -1.0 | bajo |
| footstep_drag_01.ogg | 1.17 s | -18.3 | -1.8 | bajo |
| footstep_drag_02.ogg | 1.34 s | -14.5 | -1.3 | alto |
| footstep_drag_03.ogg | 1.18 s | -19.1 | -1.1 | bajo |
| footstep_good_01.ogg | 1.49 s | -25.6 | -1.9 | bajo |
| footstep_good_02.ogg | 1.06 s | -23.4 | -1.9 | bajo |
| footstep_good_03.ogg | 1.39 s | -28.4 | -1.7 | bajo |
| hatch_slam.ogg | 1.60 s | -17.5 | -1.6 | ok |
| hinge_rust.ogg | 2.00 s | -17.6 | -1.7 | ok |
| lose_sting.ogg | 1.82 s | -17.2 | -1.7 | ok |
| mast_banner.ogg | 0.45 s | -16.8 | -1.5 | ok |
| mast_extend.ogg | 0.65 s | -28.9 | -1.7 | bajo |
| mast_plant.ogg | 1.00 s | -23.2 | -1.3 | bajo |
| mast_plant_neon.ogg | 1.00 s | -23.9 | -1.7 | bajo |
| mast_unflag.ogg | 1.00 s | -22.7 | -2.0 | bajo |
| mast_unflag_neon.ogg | 1.50 s | -20.6 | -1.6 | bajo |
| mine_explosion.ogg | 3.50 s | -15.0 | -2.3 | ok |
| neon_buzz_loop.ogg | 7.70 s | -17.6 | -1.9 | alto |
| neon_flicker.ogg | 1.40 s | -27.3 | -1.6 | bajo |
| pencil_sign.ogg | 1.50 s | -17.3 | -1.9 | ok |
| probe_tap.ogg | 0.06 s | n/d (RMS -18.8) | -1.7 | bajo |
| relay_click.ogg | 0.45 s | -19.3 | -1.1 | bajo |
| room_ambience.ogg | 23.50 s | -23.4 | -2.8 | bajo |
| selector_flicker_01.ogg | 0.30 s | n/d (RMS -22.7) | -1.6 | bajo |
| selector_flicker_02.ogg | 0.30 s | n/d (RMS -23.7) | -1.5 | bajo |
| selector_flicker_03.ogg | 0.30 s | n/d (RMS -22.4) | -2.0 | bajo |
| splint_creak_01.ogg | 0.50 s | -23.4 | -1.7 | bajo |
| splint_creak_02.ogg | 0.50 s | -21.7 | -1.5 | bajo |
| splint_creak_03.ogg | 0.50 s | -23.3 | -1.4 | bajo |
| stamp_house_01.ogg | 0.88 s | -23.7 | -1.1 | bajo |
| stamp_house_02.ogg | 0.95 s | -22.2 | -1.8 | bajo |
| target_tick.ogg | 0.06 s | n/d (RMS -22.3) | -1.7 | bajo |
| tento_breath_01.ogg | 3.00 s | -15.4 | -1.3 | ok |
| tento_breath_02.ogg | 3.00 s | -17.3 | -1.7 | ok |
| tento_cough_01.ogg | 0.46 s | -15.3 | -1.8 | ok |
| tento_cough_02.ogg | 0.40 s | n/d (RMS -19.8) | -1.3 | bajo |
| tento_cough_03.ogg | 0.50 s | -16.8 | -1.8 | ok |
| tento_pant_loop.ogg | 2.00 s | -23.0 | -2.0 | bajo |
| tile_reveal.ogg | 1.17 s | -18.3 | -1.0 | bajo |
| tinnitus_loss.ogg | 3.00 s | -9.2 | -1.8 | alto |
| typewriter_key_01.ogg | 0.24 s | n/d (RMS -22.5) | -1.0 | bajo |
| typewriter_key_02.ogg | 0.26 s | n/d (RMS -24.0) | -1.8 | bajo |
| typewriter_key_03.ogg | 0.37 s | n/d (RMS -26.9) | -1.8 | bajo |
| typewriter_key_04.ogg | 0.23 s | n/d (RMS -22.5) | -1.0 | bajo |
| typewriter_key_short_01.ogg | 0.11 s | n/d (RMS -19.0) | -1.0 | bajo |
| typewriter_key_short_02.ogg | 0.11 s | n/d (RMS -20.1) | -1.8 | bajo |
| typewriter_key_short_03.ogg | 0.11 s | n/d (RMS -21.6) | -1.8 | bajo |
| typewriter_key_short_04.ogg | 0.11 s | n/d (RMS -19.3) | -1.0 | bajo |
| typewriter_return.ogg | 1.50 s | -20.8 | -1.5 | bajo |
| ui_click.ogg | 0.17 s | n/d (RMS -26.7) | -1.0 | bajo |
| win_jingle.ogg | 3.32 s | -15.9 | -8.1 | ok |

## Los que desentonan: corrección propuesta

| fichero | veredicto | LUFS | corrección (dB) | tope sin limitar (dB) | nota |
|---|---|---|---|---|---|
| music_field_loop.ogg | alto | -17.0 | -3.5 | +0.7 | ganancia directa |
| amb_pressure_l0_room.ogg | bajo | -26.0 | +5.5 | +1.9 | limitador (TP) |
| amb_pressure_l1_drone.ogg | alto | -16.4 | -4.1 | +1.9 | ganancia directa |
| cam_beep_01.ogg | bajo | -18.5 | +2.0 | +0.6 | limitador (TP) |
| cane_slam_01.ogg | bajo | -21.3 | +4.8 | +3.2 | limitador (TP) |
| cane_slam_02.ogg | bajo | -20.2 | +3.7 | +0.7 | limitador (TP) |
| cane_strike_01.ogg | bajo | -21.2 | +4.7 | +0.9 | limitador (TP) |
| cane_strike_02.ogg | bajo | -18.6 | +2.1 | 0,0 | limitador (TP) |
| cane_strike_03.ogg | bajo | -20.6 | +4.1 | +0.2 | limitador (TP) |
| cane_strike_soft_01.ogg | bajo | -29.2 | +12.7 | +8.3 | limitador (TP) |
| cane_strike_soft_02.ogg | bajo | -27.0 | +10.5 | +8.2 | limitador (TP) |
| cane_strike_soft_03.ogg | bajo | -27.0 | +10.5 | +7.0 | limitador (TP) |
| cascade_reveal.ogg | bajo | -27.8 | +11.3 | 0,0 | limitador (TP) |
| chapter_cut_01.ogg | bajo | -19.9 | +3.4 | +0.2 | limitador (TP) |
| chapter_cut_02.ogg | bajo | -20.8 | +4.3 | +0.8 | limitador (TP) |
| coin_wet_tile.ogg | bajo | -28.4 | +11.9 | +0.1 | limitador (TP) |
| crowd_murmur_loop.ogg | bajo | -30.4 | +9.9 | +1.8 | limitador (TP) |
| crt_power_on.ogg | bajo | -26.3 | +9.8 | +0.3 | limitador (TP) |
| defeat_drain.ogg | bajo | -18.9 | +2.4 | +0.2 | limitador (TP) |
| ear_ring.ogg | alto | -11.3 | -5.2 | +0.5 | ganancia directa |
| flag_plant.ogg | bajo | -24.4 | +7.9 | +0.8 | limitador (TP) |
| flag_remove.ogg | bajo | n/d (RMS -24.1) | +7.6 | +0.9 | limitador (TP) |
| footstep_bad_01.ogg | bajo | n/d (RMS -20.8) | +4.3 | +0.1 | limitador (TP) |
| footstep_bad_02.ogg | bajo | -27.5 | +11.0 | +0.8 | limitador (TP) |
| footstep_bad_03.ogg | bajo | -23.8 | +7.3 | +0.1 | limitador (TP) |
| footstep_dirt_01.ogg | bajo | -27.3 | +10.8 | +0.7 | limitador (TP) |
| footstep_dirt_02.ogg | bajo | -26.5 | +10.0 | +0.8 | limitador (TP) |
| footstep_dirt_03.ogg | bajo | -29.2 | +12.7 | 0,0 | limitador (TP) |
| footstep_drag_01.ogg | bajo | -18.3 | +1.8 | +0.8 | limitador (TP) |
| footstep_drag_02.ogg | alto | -14.5 | -2.0 | +0.3 | ganancia directa |
| footstep_drag_03.ogg | bajo | -19.1 | +2.6 | +0.1 | limitador (TP) |
| footstep_good_01.ogg | bajo | -25.6 | +9.1 | +0.9 | limitador (TP) |
| footstep_good_02.ogg | bajo | -23.4 | +6.9 | +0.9 | limitador (TP) |
| footstep_good_03.ogg | bajo | -28.4 | +11.9 | +0.7 | limitador (TP) |
| mast_extend.ogg | bajo | -28.9 | +12.4 | +0.7 | limitador (TP) |
| mast_plant.ogg | bajo | -23.2 | +6.7 | +0.3 | limitador (TP) |
| mast_plant_neon.ogg | bajo | -23.9 | +7.4 | +0.7 | limitador (TP) |
| mast_unflag.ogg | bajo | -22.7 | +6.2 | +1.0 | limitador (TP) |
| mast_unflag_neon.ogg | bajo | -20.6 | +4.1 | +0.6 | limitador (TP) |
| neon_buzz_loop.ogg | alto | -17.6 | -2.9 | +0.9 | ganancia directa |
| neon_flicker.ogg | bajo | -27.3 | +10.8 | +0.6 | limitador (TP) |
| probe_tap.ogg | bajo | n/d (RMS -18.8) | +2.3 | +0.7 | limitador (TP) |
| relay_click.ogg | bajo | -19.3 | +2.8 | +0.1 | limitador (TP) |
| room_ambience.ogg | bajo | -23.4 | +2.9 | +1.8 | limitador (TP) |
| selector_flicker_01.ogg | bajo | n/d (RMS -22.7) | +6.2 | +0.6 | limitador (TP) |
| selector_flicker_02.ogg | bajo | n/d (RMS -23.7) | +7.2 | +0.5 | limitador (TP) |
| selector_flicker_03.ogg | bajo | n/d (RMS -22.4) | +5.9 | +1.0 | limitador (TP) |
| splint_creak_01.ogg | bajo | -23.4 | +6.9 | +0.7 | limitador (TP) |
| splint_creak_02.ogg | bajo | -21.7 | +5.2 | +0.5 | limitador (TP) |
| splint_creak_03.ogg | bajo | -23.3 | +6.8 | +0.4 | limitador (TP) |
| stamp_house_01.ogg | bajo | -23.7 | +7.2 | +0.1 | limitador (TP) |
| stamp_house_02.ogg | bajo | -22.2 | +5.7 | +0.8 | limitador (TP) |
| target_tick.ogg | bajo | n/d (RMS -22.3) | +5.8 | +0.7 | limitador (TP) |
| tento_cough_02.ogg | bajo | n/d (RMS -19.8) | +3.3 | +0.3 | limitador (TP) |
| tento_pant_loop.ogg | bajo | -23.0 | +6.5 | +1.0 | limitador (TP) |
| tile_reveal.ogg | bajo | -18.3 | +1.8 | 0,0 | limitador (TP) |
| tinnitus_loss.ogg | alto | -9.2 | -7.3 | +0.8 | ganancia directa |
| typewriter_key_01.ogg | bajo | n/d (RMS -22.5) | +6.0 | 0,0 | limitador (TP) |
| typewriter_key_02.ogg | bajo | n/d (RMS -24.0) | +7.5 | +0.8 | limitador (TP) |
| typewriter_key_03.ogg | bajo | n/d (RMS -26.9) | +10.4 | +0.8 | limitador (TP) |
| typewriter_key_04.ogg | bajo | n/d (RMS -22.5) | +6.0 | 0,0 | limitador (TP) |
| typewriter_key_short_01.ogg | bajo | n/d (RMS -19.0) | +2.5 | 0,0 | limitador (TP) |
| typewriter_key_short_02.ogg | bajo | n/d (RMS -20.1) | +3.6 | +0.8 | limitador (TP) |
| typewriter_key_short_03.ogg | bajo | n/d (RMS -21.6) | +5.1 | +0.8 | limitador (TP) |
| typewriter_key_short_04.ogg | bajo | n/d (RMS -19.3) | +2.8 | 0,0 | limitador (TP) |
| typewriter_return.ogg | bajo | -20.8 | +4.3 | +0.5 | limitador (TP) |
| ui_click.ogg | bajo | n/d (RMS -26.7) | +10.2 | 0,0 | limitador (TP) |

Nota de la tabla: «limitador (TP)» = la corrección supera el tope; hace falta limitar (L-175) o aceptar la subida parcial.

## Sin tocar (candidatos a reserva o sin llamada)

- `ear_ring.ogg` (−11,3 LUFS): según libreta T-094, no está cableado. Confirmar la llamada antes de bajarlo. No se cambia.
- `tinnitus_loss.ogg` (−9,2 LUFS): alto incluso para SFX. Revisar si es intencionado (efecto de acúfeno) antes de bajarlo 7 dB.

## Siguiente

- sound-designer → nivelar los que desentonan. Orden: 1) los altos (`tinnitus_loss`, `ear_ring`, `footstep_drag_02`); 2) bajos sin problema de TP; 3) bajos con limitador; 4) decidir música −16 o −20.
- Antes de nivelar, medir la cadena de partida (bus y `sfx_level_db`) con `audio_manage` para no duplicar la corrección.
