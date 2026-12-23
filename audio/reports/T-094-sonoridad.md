# T-094 — Sonoridad y pico verdadero de los OGG del juego

Autor: Alfonso (sound designer). Fecha: 2026-12-15. Modo desarrollo. Solo medición (ffmpeg `ebur128=peak=true` y `volumedetect`). No se ha generado audio, ni normalizado, ni sobrescrito ningún fichero. Backlog no tocado.
Script de medición: `C:\Users\usuario\AppData\Local\Temp\claude\02bff579acb121c5\b5d1c315-5227-4ece-a96a-0590e9539a2c\scratchpad\measure.sh` (salida: `table.tsv` en la misma carpeta).

## Objetivo propuesto (el proyecto no fija cifras nuevas; se toman las ya vigentes)
- Música: -16 LUFS integrados (T-010, normalización de música del brief).
- Eventos de partida y cine (one-shots): hasta -16 LUFS efectivos en el máximo del juego; resto de eventos entre -16 y -24 (T-073, «lo más fuerte en -16 efectivo en eventos»).
- Pasos, UI y detalle: -20 a -28 LUFS.
- Camas y bucles de ambiente: -26 a -32 LUFS (T-073: «-30 en camas»).
- Pico verdadero de todo OGG: **≤ -1,0 dBTP** (límite de la casa; el margen real que pide Vorbis q6 es de 0,3 a 0,5 dB, por eso el WAV va a -1,5 dBFS).
- Medidas con menos de 0,4 s: `ebur128` no da LUFS fiable (sale -70). Se usa RMS medio (`mean_volume`), marcado con «RMS».

## Resultados por fichero (83 OGG: 82 en `sfx/` y 1 en `music/`)
| Archivo | Dur (s) | I (LUFS) | TP (dBTP) | RMS medio (dB) | Pico (dBFS) |
|---|---|---|---|---|---|
| amb_pressure_l0_room | 16.00 | -26.0 | -2.9 | -19.5 | -2.9 |
| amb_pressure_l1_drone | 16.00 | -16.4 | -2.9 | -13.0 | -2.9 |
| amb_pressure_l2_pulse | 16.00 | -18.6 | -2.9 | -26.3 | -2.9 |
| amb_pressure_l3_strain | 16.00 | -18.3 | -3.0 | -23.8 | -3.0 |
| blocked_tap | 0.18 | -70.0 | -0.9 | -16.7 | -0.9 |
| cam_beep_01 | 1.00 | -17.8 | -0.9 | -24.8 | -1.0 |
| cam_beep_02 | 1.00 | -16.4 | -0.7 | -24.5 | -0.9 |
| cane_slam_01 | 0.55 | -21.3 | -4.2 | -24.0 | -4.2 |
| cane_slam_02 | 0.55 | -20.2 | -1.7 | -23.0 | -1.7 |
| cane_strike_01 | 1.19 | -20.3 | -0.7 | -27.8 | -0.8 |
| cane_strike_02 | 1.14 | -18.6 | -1.0 | -24.9 | -1.1 |
| cane_strike_03 | 0.63 | -20.6 | -1.2 | -25.7 | -1.1 |
| cane_strike_soft_01 | 1.50 | -29.2 | -9.3 | -35.6 | -9.3 |
| cane_strike_soft_02 | 1.50 | -27.0 | -9.2 | -32.5 | -9.6 |
| cane_strike_soft_03 | 1.50 | -27.0 | -8.0 | -33.9 | -8.0 |
| cascade_reveal | 2.44 | -27.8 | -1.0 | -33.5 | -1.0 |
| chapter_cut_01 | 1.97 | -19.9 | -1.2 | -21.8 | -1.2 |
| chapter_cut_02 | 2.30 | -19.7 | -0.5 | -22.4 | -0.6 |
| coin_wet_tile | 2.00 | -28.4 | -1.1 | -33.1 | -1.1 |
| crowd_murmur_loop | 16.00 | -30.4 | -2.8 | -33.5 | -3.0 |
| crt_hum_loop | 7.60 | -21.6 | -2.8 | -20.9 | -2.9 |
| crt_power_on | 4.00 | -26.3 | -1.3 | -33.2 | -1.3 |
| defeat_drain | 3.00 | -18.9 | -1.2 | -24.8 | -1.2 |
| ear_ring (de reserva, no suena en juego) | 4.00 | -11.3 | -1.5 | -22.2 | -1.7 |
| flag_plant | 0.78 | -23.5 | -0.8 | -27.1 | -1.1 |
| flag_remove | 0.40 | -70.0 | -0.7 | -23.1 | -0.8 |
| footstep_bad_01 | 0.25 | -70.0 | -1.1 | -20.8 | -1.1 |
| footstep_bad_02 | 1.07 | -26.6 | -0.8 | -30.9 | -1.0 |
| footstep_bad_03 | 0.92 | -23.8 | -1.1 | -26.3 | -1.1 |
| footstep_dirt_01 | 1.15 | -26.5 | -0.9 | -26.8 | -0.9 |
| footstep_dirt_02 | 0.85 | -25.8 | -0.9 | -28.5 | -0.9 |
| footstep_dirt_03 | 0.94 | -29.2 | -1.0 | -30.7 | -1.0 |
| footstep_drag_01 | 1.17 | -17.4 | -0.8 | -20.8 | -0.8 |
| footstep_drag_02 | 1.34 | -14.5 | -1.3 | -20.8 | -1.4 |
| footstep_drag_03 | 1.18 | -19.1 | -1.1 | -23.8 | -1.1 |
| footstep_good_01 | 1.49 | -24.6 | -0.7 | -29.6 | -1.2 |
| footstep_good_02 | 1.06 | -22.3 | -0.9 | -26.4 | -1.2 |
| footstep_good_03 | 1.39 | -27.3 | -0.6 | -31.2 | -1.0 |
| hatch_slam | 1.60 | -17.5 | -1.6 | -21.7 | -1.6 |
| hinge_rust | 2.00 | -17.0 | -0.7 | -25.4 | -0.7 |
| lose_sting | 1.82 | -16.4 | -0.9 | -20.3 | -1.0 |
| mast_banner | 0.45 | -16.8 | -1.5 | -20.3 | -1.5 |
| mast_extend | 0.65 | -28.9 | -1.7 | -34.3 | -2.4 |
| mast_plant | 1.00 | -23.2 | -1.3 | -27.0 | -1.4 |
| mast_plant_neon | 1.00 | -23.9 | -1.7 | -28.9 | -1.8 |
| mast_unflag | 1.00 | -22.7 | -2.0 | -25.6 | -2.0 |
| mast_unflag_neon | 1.50 | -20.6 | -1.6 | -27.8 | -3.9 |
| mine_explosion | 2.73 | -25.6 | -0.9 | -29.3 | -0.9 |
| neon_buzz_loop | 7.70 | -16.4 | -0.9 | -24.9 | -2.9 |
| neon_flicker | 1.40 | -26.3 | -0.7 | -30.4 | -0.9 |
| pencil_sign | 1.50 | -16.1 | -0.8 | -20.2 | -1.0 |
| probe_tap | 0.06 | -70.0 | -0.9 | -18.0 | -0.9 |
| relay_click | 0.45 | -19.3 | -1.1 | -25.5 | -1.3 |
| room_ambience | 23.50 | -23.4 | -2.8 | -24.4 | -2.8 |
| selector_flicker_01 | 0.30 | -70.0 | -1.6 | -22.7 | -1.6 |
| selector_flicker_02 | 0.30 | -70.0 | -1.5 | -23.7 | -1.8 |
| selector_flicker_03 | 0.30 | -70.0 | -2.0 | -22.4 | -2.1 |
| splint_creak_01 | 0.50 | -23.4 | -1.7 | -26.3 | -1.7 |
| splint_creak_02 | 0.50 | -21.7 | -1.5 | -25.1 | -1.6 |
| splint_creak_03 | 0.50 | -23.3 | -1.4 | -26.5 | -1.4 |
| stamp_house_01 | 0.88 | -23.7 | -1.1 | -27.2 | -1.1 |
| stamp_house_02 | 0.95 | -21.4 | -0.9 | -27.7 | -0.9 |
| target_tick | 0.06 | -70.0 | -0.7 | -21.3 | -0.9 |
| tento_breath_01 | 3.00 | -15.4 | -1.3 | -20.8 | -1.4 |
| tento_breath_02 | 3.00 | -16.0 | -0.4 | -21.2 | -0.9 |
| tento_cough_01 | 0.46 | -15.3 | -1.8 | -18.3 | -1.8 |
| tento_cough_02 | 0.40 | -70.0 | -1.3 | -19.8 | -1.3 |
| tento_cough_03 | 0.50 | -16.8 | -1.8 | -19.2 | -1.8 |
| tento_pant_loop | 2.00 | -23.0 | -2.0 | -28.3 | -2.6 |
| tile_reveal | 1.17 | -18.3 | -1.0 | -25.1 | -1.0 |
| tinnitus_loss | 3.00 | -9.2 | -1.8 | -13.2 | -2.0 |
| typewriter_key_01 | 0.24 | -70.0 | -1.0 | -22.5 | -1.1 |
| typewriter_key_02 | 0.26 | -70.0 | -0.7 | -23.1 | -0.7 |
| typewriter_key_03 | 0.37 | -70.0 | -0.5 | -25.7 | -0.9 |
| typewriter_key_04 | 0.23 | -70.0 | -1.0 | -22.5 | -1.0 |
| typewriter_key_short_01 | 0.11 | -70.0 | -1.0 | -19.0 | -1.1 |
| typewriter_key_short_02 | 0.11 | -70.0 | -0.7 | -19.3 | -0.7 |
| typewriter_key_short_03 | 0.11 | -70.0 | -0.5 | -20.5 | -0.9 |
| typewriter_key_short_04 | 0.11 | -70.0 | -1.0 | -19.3 | -1.0 |
| typewriter_return | 1.50 | -20.8 | -1.5 | -29.9 | -1.5 |
| ui_click | 0.17 | -70.0 | -1.0 | -26.7 | -1.0 |
| win_jingle | 3.32 | -8.7 | -0.8 | -13.9 | -0.9 |
| music_field_loop | 68.10 | -16.1 | -0.8 | -18.9 | -0.8 |

## Ficheros fuera del objetivo

### A. Pico verdadero por encima de -1,0 dBTP (30 ficheros)
Rango -0,4 a -0,9 dBTP (ninguno clipea). Causa: Vorbis q6 sube 0,1 a 0,4 dB sobre el WAV. Arreglo propuesto (no aplicado): re-exportar con WAV a -1,5 dBFS (o bajar -0,6 dB solo en el OGG, como en T-037) y medir de nuevo el TP del OGG.
`blocked_tap, cam_beep_01, cam_beep_02, cane_strike_01, chapter_cut_02, flag_plant, flag_remove, footstep_bad_02, footstep_dirt_01, footstep_dirt_02, footstep_drag_01, footstep_good_01, footstep_good_02, footstep_good_03, hinge_rust, lose_sting, mine_explosion, neon_buzz_loop, neon_flicker, pencil_sign, probe_tap, stamp_house_02, target_tick, tento_breath_02, typewriter_key_02, typewriter_key_03, typewriter_key_short_02, typewriter_key_short_03, win_jingle, music_field_loop`

Nota: `music_field_loop` (-0,8 dBTP) y `neon_buzz_loop` (-0,9) incumplen el objetivo. La medición de T-073 daba -0,9 para el neón tras el reexport y lo aceptó por redondeo de Vorbis; según este criterio, no cumple.

### B. Sonoridad alta frente al objetivo (I > -16 LUFS)
| Archivo | I (LUFS) | Lectura |
|---|---|---|
| `win_jingle` | -8,7 | 7 dB por encima del tope. Es el mayor desequilibrio (T-073 #2). |
| `tinnitus_loss` | -9,2 | Fichero muy alto. En cine: `sfx_level_db` -14 → ≈ -23 efectivo. En partida: `_tinnitus_db` -24 → ≈ -33. Tope de fichero incumplido, nivel efectivo correcto en partida. |
| `ear_ring` | -11,3 | De reserva, no suena en juego. Sin llamada en código (solo aparece en notas de `cine_shots.json`). Si no se usa, no cuenta; si se usa, sube 5 dB sobre el tope. |
| `footstep_drag_02` | -14,5 | `audio.gd` lo pone a -9 dB → ≈ -23,5 efectivo. Fichero alto, efectivo dentro de rango. |
| `tento_breath_01` | -15,4 | Con `sfx_level_db` -10 → ≈ -25,4 efectivo en cine. |
| `tento_cough_01` | -15,3 | Con `sfx_level_db` -12 → ≈ -27,3 efectivo en cine. |

### C. Por debajo del objetivo de evento
- `mine_explosion` -25,6 LUFS (pico -0,9). El mayor evento de partida suena por debajo de `tile_reveal` (-18,3). Ya señalado en T-073 #3. Sin limitador no sube: hace falta decisión de diseño (subir fichero con limitador, o subir `dB` del reproductor).
- `cascade_reveal` -27,8, `coin_wet_tile` -28,4, `mast_extend` -28,9, `cane_strike_soft_*` -27 a -29: suaves a propósito (no es fallo, pero confirmar).

### D. Ficheros de menos de 0,4 s (I no fiable, usar RMS)
`blocked_tap` (RMS -16,7), `footstep_bad_01` (-20,8), `probe_tap` (-18,0), `selector_flicker_01/02/03` (-22,7 / -23,7 / -22,4), `target_tick` (-21,3), `typewriter_key_01..04` (-22,5 / -23,1 / -25,7 / -22,5), `typewriter_key_short_01..04` (-19,0 / -19,3 / -20,5 / -19,3), `ui_click` (-26,7), `tento_cough_02` (I -70 con 0,40 s; RMS -19,8), `flag_remove` (RMS -23,1).
Estos se sitúan por RMS: no hay conflicto con el objetivo. `flag_remove` y `tento_cough_02` quedan en el límite de 0,4 s; si se usan con cola, medir de nuevo.

### E. Bucles
- `neon_buzz_loop` pico verdadero -0,9 (ver A) y salto del bucle medido en T-073 (47 dB, corregido en el reexport a 5 dB). Escucha en T-049y-e.
- `crowd_murmur_loop` I -30,4: cumple como cama.
- `amb_pressure_l*`: cumplen como camas (-18 a -26 de fichero; el pool los baja en partida).

## Lectura del conjunto
- El fichero más fuerte del juego es `win_jingle` (-8,7). El acúfeno de cine sigue al mismo nivel que un golpe, aunque ya baja -14 en `cine_shots.json`.
- 30 de 83 incumplen el pico; ninguno pasa de 0 dBTP. Ningún fichero clipea en el decodificador.
- No hay cambios en ficheros. Pendiente: decidir los ajustes (re-export de A, `win_jingle` y `tinnitus_loss` a -16 con reexport, mine_explosion).
