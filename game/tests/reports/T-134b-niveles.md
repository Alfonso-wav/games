# T-134b — Niveles efectivos tras quitar +9/+6 de los buses (audio fase 2)

Gameplay: Fernando. Efectivo = LUFS fichero (T-134) + volume_db + bus. Buses medidos en partida: Music -7, SFX/UI/Ambience/AmbientPressure 0, Master 0 con limitador -1 dB. Tests: 169 ok / 2 fallos ajenos (camera_defeat_shot, voxel_glyph: API vieja de CameraRig.target y Tile.setup, ya fallaban).

| grupo | fichero LUFS | volume_db | bus | efectivo LUFS |
|---|---|---|---|---|
| Música (music_field_loop) | -14.9 | 0 | -7 | -21.9 |
| Pasos dirt/good/bad (media) | -16.6 | -6.2 / -3.9 / -2 | 0 | -22.8 / -20.5 / -18.6 |
| Drag | -16.6 | -5.7 | 0 | -22.3 |
| Golpe de vara (cane) | -16.6 | -3.5 | 0 | -20.1 |
| Splint | -16.6 | -11.7 | 0 | -28.3 |
| Probe / tile_open | -16.4 / -16.5 | 5.1 / 3.2 | 0 | -11.3 / -13.3 |
| Flag plant / remove | -16.7 / -16.6 | 1.3 / 3.3 | 0 | -15.4 / -13.3 |
| Clic bloqueado | -16.3 eq | 4.8 | 0 | -11.5 |
| Clic UI | -16.6 eq | 3.4 | 0 | -13.2 |
| Sting win / lose | -16.4 / -16.4 | 3.5 / 2.2 | 0 | -12.9 / -14.2 |
| Mina | -16.5 | 4.5 | 0 | -12.0 |
| Máquina de escribir teclas / retorno | -16.4 / -16.6 | 0.5 / -5.2 | 0 | -15.9 / -21.8 |
| Sello / lápiz (round_end_card) | -16.5 / -16.6 | -4.2..-2.7 / 2.3 | 0 | -20.7..-19.2 / -14.3 |
| room_ambience / crt_hum / neon_buzz | -20.5 | -11.9 / -6.1 / -7.0 | 0 | -32.4 / -26.6 / -27.5 |
| Presión l0..l3 | -20.5 | -7.5 / -3.0 / -4.2 / -2.8 | 0 | -28 / -23.5 / -24.6 / -23.3 (a presión máx.) |

Conserva lo que sonaba hoy (el +9 se sumó al volume_db según tabla 2); SFX típicos ≈ -16/-22, clics cortos más arriba por su ajuste de mapa T-073.

## Los clics con +12 dB o más de ganancia de fichero
Con ganancia de fichero de +12 a +30 dB (pasos, sellos, splint, ui_click, neon_flicker, coin_wet_tile...) los volume_db de la tabla son todos <= 5 dB salvo cuatro, que ponían el pico del bus por encima del techo de Master (medido en partida: blocked +3,8 dB, flag_remove +2,8 dB). Regla aplicada: volume_db <= 2 - pico de fichero (el limitador de Master -1 quita como mucho 3 dB). Recortados: blocked_tap 10 -> 4,8; flag_remove 5,8 -> 3,3 (cascada -6 de offset: -2,7); probe_tap 7,4 -> 5,1 (cine 3,1); ui_click 4,9 -> 3,4. Tras recorte: bloqueado -8,2 dB, flag_remove -7,5, ui +1,6 dB de pico en ventana de 20 ms (muestreo grueso). Sin oír: escucha pendiente del CEO.

Aparte: tinnitus_loss (fichero sin tocar) conserva su efectivo: -24 -> -15 (board.json), cine -14 -> -5, round_end_card -6 -> +3.
