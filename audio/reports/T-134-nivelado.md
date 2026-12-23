# T-134 — Nivelado de `game/assets/audio/` (fase 1)

- Autor: sound-designer (Alfonso, Haiku 5.5). Fase 1 del encargo T-134 (modo desarrollo). Solo `audio/` y `game/assets/audio/`.
- Originales: copia de los OGG publicados en `audio/source/_pre_T134/sfx/` y `audio/source/_pre_T134/music/` (83 ficheros).
- Cadena por fichero: decodificar OGG, `volume=<g>dB` + `alimiter` (limit = techo, `level=disabled`, L-175), encode `libvorbis -q:a 6`. Medido sobre el OGG publicado (L-175): `ebur128=peak=true`.
- Ganancia `g`: búsqueda por bisección sobre el LUFS medido con el limitador ya dentro, para que el resultado final cumpla el objetivo (no solo la ganancia lineal, porque el limitador reduce la sonoridad).
- Techo del limitador: −1,8 dBTP. Si el OGG sale por encima de −1,0 dBTP tras Vorbis, se baja el techo y se repite (`attempts`).
- Objetivos: SFX −16,5 LUFS integrados; ambientes y camas (`amb_pressure_*`, `room_ambience`, `crowd_murmur_loop`, `crt_hum_loop`, `neon_buzz_loop`) −20,5 LUFS; música `music_field_loop` −15,0 LUFS de fichero (ver cuenta).
- Ficheros de menos de 0,4 s: `ebur128` da −70 (gating). Se mide una ventana de 0,4 s con silencio de relleno y se corrige por 10·log10(0,4/d): es un LUFS equivalente, marcado «eq». Con la medida estándar no hay criterio posible. Indicativo.
- `tinnitus_loss` y `ear_ring`: NO tocados (pueden ser bajos a propósito; `ear_ring` no tiene llamada en código).

## Cuenta de la música

- Bus Music = −7 dB (aplicado en T-135, `default_bus_layout.tres`). `volume_db` del player = 0 (sin duck en partida).
- Efectivo = LUFS del fichero + bus + `volume_db` = fichero − 7 + 0.
- Para −22 efectivos: fichero = −22 + 7 = **−15,0 LUFS**. Medido antes: -17.0 LUFS; después: -14.9 LUFS.
- Si la fase 2 cambia el bus de Music, rehacer esta cuenta; el fichero no cambia.

## Resumen

- Ficheros niveladados: 81 de 83 (2 no tocados: `tinnitus_loss`, `ear_ring`).
- Dentro de criterio (±1 LU del objetivo y ≤ −1 dBTP): 81 de 81.
- Fuera de criterio: ninguno.
- Objetivo no alcanzado con techo −1,8 dBTP (el limitador no deja subir más): ninguno.
- Pico real más alto tras nivelar (no tocados excluidos): -1.20 dBTP.

## Tabla 1 — LUFS y dBTP antes/después (fichero OGG)

| fichero | cat. | duración (s) | LUFS antes | dBTP antes | objetivo | LUFS después | dBTP después | ganancia (dB) | techo alimiter (dBTP) | veredicto |
|---|---|---|---|---|---|---|---|---|---|---|
| music_field_loop.ogg | music | 68.10 | -17.0 | -1.7 | -15.0 | -14.9 | -1.5 | +2.4 | -1.8 | ok |
| amb_pressure_l0_room.ogg | sfx | 16.00 | -26.0 | -2.9 | -20.5 | -20.5 | -1.7 | +5.5 | -1.8 | ok |
| amb_pressure_l1_drone.ogg | sfx | 16.00 | -16.4 | -2.9 | -20.5 | -20.4 | -6.9 | -4.1 | -1.8 | ok |
| amb_pressure_l2_pulse.ogg | sfx | 16.00 | -18.6 | -2.9 | -20.5 | -20.4 | -4.8 | -1.9 | -1.8 | ok |
| amb_pressure_l3_strain.ogg | sfx | 16.00 | -18.3 | -3.0 | -20.5 | -20.5 | -5.0 | -2.1 | -1.8 | ok |
| blocked_tap.ogg | sfx | 0.18 | -15.3 (eq) | -1.7 | -16.5 | -16.3 (eq) | -2.8 | -1.1 | -1.8 | ok |
| cam_beep_01.ogg | sfx | 1.00 | -18.5 | -1.6 | -16.5 | -16.5 | -1.7 | +4.3 | -1.8 | ok |
| cam_beep_02.ogg | sfx | 1.00 | -17.5 | -1.8 | -16.5 | -16.5 | -1.3 | +21.2 | -1.8 | ok |
| cane_slam_01.ogg | sfx | 0.55 | -21.3 | -4.2 | -16.5 | -16.6 | -1.6 | +6.0 | -1.8 | ok |
| cane_slam_02.ogg | sfx | 0.55 | -20.2 | -1.7 | -16.5 | -16.5 | -1.7 | +5.4 | -1.8 | ok |
| cane_strike_01.ogg | sfx | 1.19 | -21.2 | -1.9 | -16.5 | -16.7 | -1.5 | +11.1 | -1.8 | ok |
| cane_strike_02.ogg | sfx | 1.14 | -18.6 | -1.0 | -16.5 | -16.6 | -1.6 | +9.2 | -1.8 | ok |
| cane_strike_03.ogg | sfx | 0.63 | -20.6 | -1.2 | -16.5 | -16.6 | -1.7 | +10.4 | -1.8 | ok |
| cane_strike_soft_01.ogg | sfx | 1.50 | -29.2 | -9.3 | -16.5 | -16.6 | -1.3 | +26.5 | -1.8 | ok |
| cane_strike_soft_02.ogg | sfx | 1.50 | -27.0 | -9.2 | -16.5 | -16.5 | -1.3 | +24.1 | -1.8 | ok |
| cane_strike_soft_03.ogg | sfx | 1.50 | -27.0 | -8.0 | -16.5 | -16.6 | -1.6 | +16.3 | -1.8 | ok |
| cascade_reveal.ogg | sfx | 2.44 | -27.8 | -1.0 | -16.5 | -16.6 | -1.4 | +26.3 | -2.3 | ok |
| chapter_cut_01.ogg | sfx | 1.97 | -19.9 | -1.2 | -16.5 | -16.5 | -1.5 | +4.3 | -1.8 | ok |
| chapter_cut_02.ogg | sfx | 2.30 | -20.8 | -1.8 | -16.5 | -16.5 | -1.6 | +5.4 | -1.8 | ok |
| coin_wet_tile.ogg | sfx | 2.00 | -28.4 | -1.1 | -16.5 | -16.6 | -1.4 | +22.2 | -2.2 | ok |
| crowd_murmur_loop.ogg | sfx | 16.00 | -30.4 | -2.8 | -20.5 | -20.6 | -1.4 | +10.8 | -1.8 | ok |
| crt_hum_loop.ogg | sfx | 7.60 | -21.6 | -2.8 | -20.5 | -20.5 | -1.7 | +1.2 | -1.8 | ok |
| crt_power_on.ogg | sfx | 4.00 | -26.3 | -1.3 | -16.5 | -16.6 | -1.4 | +24.4 | -1.8 | ok |
| defeat_drain.ogg | sfx | 3.00 | -18.9 | -1.2 | -16.5 | -16.5 | -1.7 | +4.1 | -1.8 | ok |
| ear_ring.ogg | sfx | 4.00 | -11.3 | -1.5 | — | -11.3 | -1.5 | 0,0 | — | no tocado |
| flag_plant.ogg | sfx | 0.78 | -24.4 | -1.8 | -16.5 | -16.7 | -1.3 | +12.6 | -1.8 | ok |
| flag_remove.ogg | sfx | 0.40 | -19.8 (eq) | -1.9 | -16.5 | -16.6 (eq) | -1.3 | +6.7 | -1.8 | ok |
| footstep_bad_01.ogg | sfx | 0.25 | -19.1 (eq) | -1.1 | -16.5 | -16.6 (eq) | -1.5 | +8.7 | -1.8 | ok |
| footstep_bad_02.ogg | sfx | 1.07 | -27.5 | -1.8 | -16.5 | -16.5 | -1.5 | +22.2 | -1.8 | ok |
| footstep_bad_03.ogg | sfx | 0.92 | -23.8 | -1.1 | -16.5 | -16.5 | -1.5 | +18.8 | -3.1 | ok |
| footstep_dirt_01.ogg | sfx | 1.15 | -27.3 | -1.7 | -16.5 | -16.7 | -1.2 | +28.8 | -1.8 | ok |
| footstep_dirt_02.ogg | sfx | 0.85 | -26.5 | -1.8 | -16.5 | -16.5 | -1.3 | +29.3 | -1.8 | ok |
| footstep_dirt_03.ogg | sfx | 0.94 | -29.2 | -1.0 | -16.5 | -16.6 | -1.5 | +34.5 | -2.2 | ok |
| footstep_drag_01.ogg | sfx | 1.17 | -18.3 | -1.8 | -16.5 | -16.6 | -1.5 | +2.8 | -1.8 | ok |
| footstep_drag_02.ogg | sfx | 1.34 | -14.5 | -1.3 | -16.5 | -16.7 | -3.6 | -1.9 | -1.8 | ok |
| footstep_drag_03.ogg | sfx | 1.18 | -19.1 | -1.1 | -16.5 | -16.6 | -1.9 | +2.9 | -1.8 | ok |
| footstep_good_01.ogg | sfx | 1.49 | -25.6 | -1.9 | -16.5 | -16.6 | -1.5 | +16.3 | -2.5 | ok |
| footstep_good_02.ogg | sfx | 1.06 | -23.4 | -1.9 | -16.5 | -16.6 | -1.3 | +14.4 | -2.7 | ok |
| footstep_good_03.ogg | sfx | 1.39 | -28.4 | -1.7 | -16.5 | -16.6 | -1.4 | +21.2 | -3.4 | ok |
| hatch_slam.ogg | sfx | 1.60 | -17.5 | -1.6 | -16.5 | -16.6 | -1.9 | +1.0 | -1.8 | ok |
| hinge_rust.ogg | sfx | 2.00 | -17.6 | -1.7 | -16.5 | -16.6 | -1.5 | +2.0 | -1.8 | ok |
| lose_sting.ogg | sfx | 1.82 | -17.2 | -1.7 | -16.5 | -16.4 | -1.5 | +0.8 | -1.8 | ok |
| mast_banner.ogg | sfx | 0.45 | -16.8 | -1.5 | -16.5 | -16.7 | -2.2 | +0.6 | -1.8 | ok |
| mast_extend.ogg | sfx | 0.65 | -28.9 | -1.7 | -16.5 | -16.6 | -1.4 | +29.3 | -2.2 | ok |
| mast_plant.ogg | sfx | 1.00 | -23.2 | -1.3 | -16.5 | -16.6 | -1.5 | +20.3 | -1.8 | ok |
| mast_plant_neon.ogg | sfx | 1.00 | -23.9 | -1.7 | -16.5 | -16.7 | -1.4 | +16.6 | -1.8 | ok |
| mast_unflag.ogg | sfx | 1.00 | -22.7 | -2.0 | -16.5 | -16.7 | -1.6 | +7.6 | -1.8 | ok |
| mast_unflag_neon.ogg | sfx | 1.50 | -20.6 | -1.6 | -16.5 | -16.7 | -1.7 | +5.2 | -3.8 | ok |
| mine_explosion.ogg | sfx | 3.50 | -15.0 | -2.3 | -16.5 | -16.5 | -3.8 | -1.6 | -1.8 | ok |
| neon_buzz_loop.ogg | sfx | 7.70 | -17.6 | -1.9 | -20.5 | -20.6 | -5.4 | -3.0 | -1.8 | ok |
| neon_flicker.ogg | sfx | 1.40 | -27.3 | -1.6 | -16.5 | -16.6 | -1.3 | +26.6 | -4.6 | ok |
| pencil_sign.ogg | sfx | 1.50 | -17.3 | -1.9 | -16.5 | -16.6 | -1.6 | +0.8 | -1.8 | ok |
| probe_tap.ogg | sfx | 0.06 | -15.1 (eq) | -1.7 | -16.5 | -16.4 (eq) | -3.1 | -1.4 | -1.8 | ok |
| relay_click.ogg | sfx | 0.45 | -19.3 | -1.1 | -16.5 | -16.6 | -1.5 | +9.2 | -1.8 | ok |
| room_ambience.ogg | sfx | 23.50 | -23.4 | -2.8 | -20.5 | -20.5 | -1.5 | +3.0 | -1.8 | ok |
| selector_flicker_01.ogg | sfx | 0.30 | -18.1 (eq) | -1.6 | -16.5 | -16.6 (eq) | -1.8 | +2.4 | -1.8 | ok |
| selector_flicker_02.ogg | sfx | 0.30 | -18.6 (eq) | -1.5 | -16.5 | -16.6 (eq) | -1.6 | +6.7 | -2.4 | ok |
| selector_flicker_03.ogg | sfx | 0.30 | -17.6 (eq) | -2.0 | -16.5 | -16.6 (eq) | -1.9 | +1.8 | -1.8 | ok |
| splint_creak_01.ogg | sfx | 0.50 | -23.4 | -1.7 | -16.5 | -16.6 | -1.2 | +28.5 | -2.7 | ok |
| splint_creak_02.ogg | sfx | 0.50 | -21.7 | -1.5 | -16.5 | -16.7 | -1.2 | +25.6 | -1.8 | ok |
| splint_creak_03.ogg | sfx | 0.50 | -23.3 | -1.4 | -16.5 | -16.5 | -1.5 | +28.0 | -1.8 | ok |
| stamp_house_01.ogg | sfx | 0.88 | -23.7 | -1.1 | -16.5 | -16.5 | -1.2 | +30.6 | -1.8 | ok |
| stamp_house_02.ogg | sfx | 0.95 | -22.2 | -1.8 | -16.5 | -16.5 | -1.3 | +30.3 | -1.8 | ok |
| target_tick.ogg | sfx | 0.06 | -16.6 (eq) | -1.7 | -16.5 | -16.4 (eq) | -1.7 | +3.1 | -1.8 | ok |
| tento_breath_01.ogg | sfx | 3.00 | -15.4 | -1.3 | -16.5 | -16.5 | -2.5 | -1.1 | -1.8 | ok |
| tento_breath_02.ogg | sfx | 3.00 | -17.3 | -1.7 | -16.5 | -16.6 | -1.6 | +0.8 | -1.8 | ok |
| tento_cough_01.ogg | sfx | 0.46 | -15.3 | -1.8 | -16.5 | -16.5 | -2.8 | -1.1 | -1.8 | ok |
| tento_cough_02.ogg | sfx | 0.40 | -16.8 (eq) | -1.3 | -16.5 | -16.5 (eq) | -1.6 | +0.6 | -1.8 | ok |
| tento_cough_03.ogg | sfx | 0.50 | -16.8 | -1.8 | -16.5 | -16.6 | -1.9 | +0.6 | -1.8 | ok |
| tento_pant_loop.ogg | sfx | 2.00 | -23.0 | -2.0 | -16.5 | -16.9 | -1.5 | +8.9 | -2.2 | ok |
| tile_reveal.ogg | sfx | 1.17 | -18.3 | -1.0 | -16.5 | -16.5 | -1.8 | +2.4 | -1.8 | ok |
| tinnitus_loss.ogg | sfx | 3.00 | -9.2 | -1.8 | — | -9.2 | -1.8 | 0,0 | — | no tocado |
| typewriter_key_01.ogg | sfx | 0.24 | -17.5 (eq) | -1.0 | -16.5 | -16.6 (eq) | -1.7 | +4.5 | -1.8 | ok |
| typewriter_key_02.ogg | sfx | 0.26 | -18.5 (eq) | -1.8 | -16.5 | -16.6 (eq) | -2.0 | +8.0 | -1.8 | ok |
| typewriter_key_03.ogg | sfx | 0.37 | -21.2 (eq) | -1.8 | -16.5 | -16.6 (eq) | -1.5 | +13.4 | -2.2 | ok |
| typewriter_key_04.ogg | sfx | 0.23 | -17.7 (eq) | -1.0 | -16.5 | -16.7 (eq) | -1.8 | +4.7 | -1.8 | ok |
| typewriter_key_short_01.ogg | sfx | 0.11 | -14.0 (eq) | -1.0 | -16.5 | -16.0 (eq) | -3.0 | -1.9 | -1.8 | ok |
| typewriter_key_short_02.ogg | sfx | 0.11 | -14.7 (eq) | -1.8 | -16.5 | -16.7 (eq) | -3.7 | -1.8 | -1.8 | ok |
| typewriter_key_short_03.ogg | sfx | 0.11 | -16.0 (eq) | -1.8 | -16.5 | -16.5 (eq) | -2.2 | -0.5 | -1.8 | ok |
| typewriter_key_short_04.ogg | sfx | 0.11 | -14.5 (eq) | -1.0 | -16.5 | -16.1 (eq) | -2.6 | -1.5 | -1.8 | ok |
| typewriter_return.ogg | sfx | 1.50 | -20.8 | -1.5 | -16.5 | -16.6 | -1.7 | +8.6 | -1.8 | ok |
| ui_click.ogg | sfx | 0.17 | -20.7 (eq) | -1.0 | -16.5 | -16.6 (eq) | -1.4 | +19.5 | -1.8 | ok |
| win_jingle.ogg | sfx | 3.32 | -15.9 | -8.1 | -16.5 | -16.4 | -8.6 | -0.6 | -1.8 | ok |

## Tabla 2 — volume_db recomendados para la fase 2

Fórmula: la fase 2 quita los +9 (SFX/UI/Ambience) y +6 (AmbientPressure). Para conservar el nivel que se oye hoy:
`volume_db_nuevo = volume_db_actual + (LUFS_antes − LUFS_después) + bus_actual`, con `bus_actual` = +9 / +6 según bus. Música: `volume_db` = 0 (fijo, ver cuenta).
Los valores «actual» son los de T-133 (antes de T-135), salvo `mine_explosion` y `win_jingle`, que tienen −6 de T-135.

| fichero | bus | volume_db actual | LUFS después | volume_db recomendado (fase 2) | nota |
|---|---|---|---|---|---|
| music_field_loop | Music | 0 | -14.9 | 0 | Fijo: efectivo = -15 + (-7) + 0 = -22 |
| amb_pressure_l0_room | AmbientPressure | -8 | -20.5 | -7.5 |  |
| amb_pressure_l1_drone | AmbientPressure | -13 | -20.4 | -3.0 |  |
| amb_pressure_l2_pulse | AmbientPressure | -12 | -20.4 | -4.2 |  |
| amb_pressure_l3_strain | AmbientPressure | -11 | -20.5 | -2.8 |  |
| blocked_tap | SFX | 0 | -16.3 (eq) | 10.0 |  |
| cam_beep_01 | SFX | -5 | -16.5 | 2.0 |  |
| cam_beep_02 | SFX | -5 | -16.5 | 3.0 |  |
| cane_slam_01 | SFX | -6 | -16.6 | -1.7 |  |
| cane_slam_02 | SFX | -3 | -16.5 | 2.3 |  |
| cane_strike_01 | SFX | -9 | -16.7 | -4.5 |  |
| cane_strike_02 | SFX | -9 | -16.6 | -2.0 |  |
| cane_strike_03 | SFX | -9 | -16.6 | -4.0 |  |
| cane_strike_soft_01 | SFX | n/a | -16.6 | n/a | sin llamada/cableado: no tocar |
| cane_strike_soft_02 | SFX | n/a | -16.5 | n/a | sin llamada/cableado: no tocar |
| cane_strike_soft_03 | SFX | n/a | -16.6 | n/a | sin llamada/cableado: no tocar |
| cascade_reveal | SFX | 0 | -16.6 | -2.2 |  |
| chapter_cut_01 | SFX | -5 | -16.5 | 0.6 |  |
| chapter_cut_02 | SFX | -5 | -16.5 | -0.3 |  |
| coin_wet_tile | SFX | -5 | -16.6 | -7.8 |  |
| crowd_murmur_loop | SFX | -10 | -20.6 | -10.8 |  |
| crt_hum_loop | Ambience | -14 | -20.5 | -6.1 |  |
| crt_power_on | SFX | -5 | -16.6 | -5.7 |  |
| defeat_drain | SFX | -5 | -16.5 | 1.6 |  |
| ear_ring | SFX | n/a | -11.3 | n/a | sin llamada/cableado: no tocar |
| flag_plant | SFX | 0 | -16.7 | 1.3 |  |
| flag_remove | SFX | 0 | -16.6 (eq) | 5.8 |  |
| footstep_bad_01 | SFX | -6 | -16.6 (eq) | 0.5 |  |
| footstep_bad_02 | SFX | -6 | -16.5 | -8.0 |  |
| footstep_bad_03 | SFX | -6 | -16.5 | -4.3 |  |
| footstep_dirt_01 | SFX | 0 | -16.7 | -1.6 |  |
| footstep_dirt_02 | SFX | 0 | -16.5 | -1.0 |  |
| footstep_dirt_03 | SFX | 0 | -16.6 | -3.6 |  |
| footstep_drag_01 | SFX | -14 | -16.6 | -6.7 |  |
| footstep_drag_02 | SFX | -14 | -16.7 | -2.8 |  |
| footstep_drag_03 | SFX | -14 | -16.6 | -7.5 |  |
| footstep_good_01 | SFX | -6 | -16.6 | -6.0 |  |
| footstep_good_02 | SFX | -6 | -16.6 | -3.8 |  |
| footstep_good_03 | SFX | -6 | -16.6 | -8.8 |  |
| hatch_slam | SFX | -5 | -16.6 | 3.1 |  |
| hinge_rust | SFX | -5 | -16.6 | 3.0 |  |
| lose_sting | SFX | -2 | -16.4 | 6.2 |  |
| mast_banner | SFX | -10 | -16.7 | -1.1 |  |
| mast_extend | SFX | 0 | -16.6 | -3.3 |  |
| mast_plant | SFX | 0 | -16.6 | 2.4 |  |
| mast_plant_neon | SFX | 0 | -16.7 | 1.8 |  |
| mast_unflag | SFX | -3 | -16.7 | 0.0 |  |
| mast_unflag_neon | SFX | -3 | -16.7 | 2.1 |  |
| mine_explosion | SFX | -6 | -16.5 | 4.5 |  |
| neon_buzz_loop | Ambience | -19 | -20.6 | -7.0 |  |
| neon_flicker | SFX | -6 | -16.6 | -7.7 |  |
| pencil_sign | SFX | -6 | -16.6 | 2.3 |  |
| probe_tap | SFX | -3 | -16.4 (eq) | 7.4 |  |
| relay_click | SFX | -5 | -16.6 | 1.3 |  |
| room_ambience | Ambience | -18 | -20.5 | -11.9 |  |
| selector_flicker_01 | SFX | -4 | -16.6 (eq) | 3.6 |  |
| selector_flicker_02 | SFX | -4 | -16.6 (eq) | 3.1 |  |
| selector_flicker_03 | SFX | -4 | -16.6 (eq) | 4.1 |  |
| splint_creak_01 | SFX | -14.5 | -16.6 | -12.3 |  |
| splint_creak_02 | SFX | -14.5 | -16.7 | -10.5 |  |
| splint_creak_03 | SFX | -14.5 | -16.5 | -12.3 |  |
| stamp_house_01 | SFX | -6 | -16.5 | -4.2 |  |
| stamp_house_02 | SFX | -6 | -16.5 | -2.7 |  |
| target_tick | SFX | -10 | -16.4 (eq) | -1.2 |  |
| tento_breath_01 | SFX | -10 | -16.5 | 0.1 |  |
| tento_breath_02 | SFX | -10 | -16.6 | -1.7 |  |
| tento_cough_01 | SFX | -12 | -16.5 | -1.8 |  |
| tento_cough_02 | SFX | -12 | -16.5 (eq) | -3.3 |  |
| tento_cough_03 | SFX | -12 | -16.6 | -3.2 |  |
| tento_pant_loop | SFX | -6 | -16.9 | -3.1 |  |
| tile_reveal | SFX | -4 | -16.5 | 3.2 |  |
| tinnitus_loss | SFX | -24 | -9.2 | -15.0 | no tocado (decidir en fase 2) |
| typewriter_key_01 | SFX | n/a | -16.6 (eq) | n/a | sin llamada/cableado: no tocar |
| typewriter_key_02 | SFX | n/a | -16.6 (eq) | n/a | sin llamada/cableado: no tocar |
| typewriter_key_03 | SFX | n/a | -16.6 (eq) | n/a | sin llamada/cableado: no tocar |
| typewriter_key_04 | SFX | n/a | -16.7 (eq) | n/a | sin llamada/cableado: no tocar |
| typewriter_key_short_01 | SFX | -10 | -16.0 (eq) | 1.0 |  |
| typewriter_key_short_02 | SFX | -10 | -16.7 (eq) | 1.0 |  |
| typewriter_key_short_03 | SFX | -10 | -16.5 (eq) | -0.5 |  |
| typewriter_key_short_04 | SFX | -10 | -16.1 (eq) | 0.6 |  |
| typewriter_return | SFX | -10 | -16.6 | -5.2 |  |
| ui_click | UI | 0 | -16.6 (eq) | 4.9 |  |
| win_jingle | SFX | -6 | -16.4 | 3.5 |  |

## `sting_lose_db`

- Hoy: efectivo = -17.2 + 9 (SFX) − 2 (`sting_lose_db`) = -10.2 LUFS.
- Tras nivelar, el fichero queda en -16.4 LUFS (antes -17.2). Para que lo que suena hoy (−10,2 efectivo con bus +9) siga igual con el bus en 0, `sting_lose_db` tendría que ser +6.2.
- Recomendación: bajar unos 4 dB el efectivo, hasta -14.2 LUFS, es decir `sting_lose_db` = +2.2 con el bus en 0. Eso deja el sting en −14,2 LUFS, cerca del objetivo de golpes y stings de T-133 (−15).
- Trampa: si la fase 2 quita el +9 y deja `sting_lose_db` en −2, el sting cae a −18,4 LUFS efectivos, unos 8 dB por debajo de lo que suena hoy. Hay que sumar el +9 que se quita antes de tocar el offset.

## Pendiente / riesgos

- Godot tiene que reimportar los OGG (cambió el contenido; los `.import` se regeneran). No toqué `.import`.
- Fase 2 (gameplay-programmer): `default_bus_layout.tres` (quitar +9/+6, dejar Music −7) y `audio.gd`, `room_audio.gd`, `tile.gd`, `typewriter_label.gd`, `round_end_card.gd`, `cine_shots.json` según tabla 2. T-133 A3 sigue vigente (cine: chapter_cut, cam_beep, hatch_slam, coin_wet_tile, crt_power_on, defeat_drain, relay_click).
- Re-encode: los OGG de partida se decodificaron de OGG publicado (segunda generación). El master WAV de `audio/source/sfx/` no coincide siempre con el OGG publicado (L-094b), así que se usó el OGG. Pérdida perceptible: no medida.
- Ganancias grandes: cam_beep_02 +21.2, cane_strike_soft_01 +26.5, cane_strike_soft_02 +24.1, cane_strike_soft_03 +16.3, cascade_reveal +26.3, coin_wet_tile +22.2, crt_power_on +24.4, flag_plant +12.6, footstep_bad_02 +22.2, footstep_bad_03 +18.8, footstep_dirt_01 +28.8, footstep_dirt_02 +29.3, footstep_dirt_03 +34.5, footstep_good_01 +16.3, footstep_good_02 +14.4, footstep_good_03 +21.2, mast_extend +29.3, mast_plant +20.3, mast_plant_neon +16.6, neon_flicker +26.6, splint_creak_01 +28.5, splint_creak_02 +25.6, splint_creak_03 +28.0, stamp_house_01 +30.6, stamp_house_02 +30.3, typewriter_key_03 +13.4, ui_click +19.5 dB. Sobre todo sonidos de < 0,5 s: con la medida equivalente piden mucha ganancia y el limitador trabaja duro. Pueden sonar aplastados: oír antes de dar por buenos.
- Limitador: los sonidos de pico alto (golpes, pasos con TP cerca de −1) pierden pico; el efectivo final es el medido, no el teórico. Los loops (`music_field_loop`, camas, `crt_hum_loop`, `neon_buzz_loop`, `crowd_murmur_loop`) no llevan fundido nuevo; el limitador puede dejar un micro-salto en la costura si el pico cae justo ahí (no oído, no medido).
- `tinnitus_loss` (−9,2 LUFS) y `ear_ring` (−11,3): no tocados. Con el −24 de `tinnitus_db` de código quedan en −33 efectivo: si se quiere oír, subir el `volume_db`, no el fichero. `ear_ring` no está cableado.
- Ficheros de menos de 0,4 s: el objetivo es el LUFS equivalente, no el integrado de un medidor. Mide en partida con `AudioServer.get_bus_peak_volume_left_db` para confirmar.
- Sin escucha: medidas en ffmpeg, no en partida (el editor no estaba disponible).

## Informe de cierre

## Informe — sound-designer (Alfonso) — T-134
Hecho: nivelados 81 ficheros de sfx/music (ver resumen) con limitador; `tinnitus_loss` y `ear_ring` sin tocar.
Ficheros: `game/assets/audio/sfx/*.ogg` (82 sfx, incluido el ambiente), `game/assets/audio/music/music_field_loop.ogg`, `audio/source/_pre_T134/` (copia de originales), `audio/reports/T-134-nivelado.md`.
Decisiones tomadas: SFX −16,5; ambientes −20,5; música −15 de fichero (−22 efectivos con bus −7); techo alimiter −1,8 dBTP; LUFS equivalente para < 0,4 s.
Pendiente / riesgos: ver sección «Pendiente / riesgos».
Lección: ebur128 da −70 con 0,40 s exactos (gating): umbral de medida equivalente a 0,41 s. Con medida equivalente, los clics piden +15 a +30 dB de ganancia; el limitador aplasta: oír. L-181 aplicada (tabla 2).
Libreta: entrada añadida en `libretas/sound-designer.md`.
Siguiente paso recomendado: gameplay-programmer → T-134 fase 2 (quitar +9/+6, re-derivar volume_db según tabla 2).
