# T-094b — Ajustes de sonoridad (decisión D-011, opción A «Todo»)

Autor: Alfonso (sound designer). Fecha: 2026-12-15. Modo desarrollo. Parte de la auditoría T-094 (`audio/reports/T-094-sonoridad.md` y `T-094-escucha-ceo.md`).
Sin generación de audio: solo `process_audio` (audio-studio, responde bien) y ffmpeg `alimiter` sobre fuentes existentes. Escrito solo en `audio/` y `game/assets/audio/`. Backlog no tocado.

## Resumen
1. **30 OGG re-exportados** con pico real (TP) de **−1,6 a −2,2 dBTP** (límite pedido: −1,5 o menos). Medido sobre el OGG publicado, no sobre el WAV. El peor caso es −1,6 (`cam_beep_01`, `neon_flicker`).
2. **`win_jingle`**: de −8,7 a **−15,9 LUFS** (0,1 LU del objetivo −16 de la música). Ganancia −7,2 dB.
3. **`mine_explosion`**: de −25,6 a **−15,6 LUFS** con limitador. Techo del master −2,5 dBFS, TP final −2,2 dBTP.

## Hallazgo: ocho fuentes en `audio/source/sfx/` no son el master del OGG
`cane_strike_01`, `footstep_bad_02`, `footstep_drag_01`, `footstep_good_01/02/03`, `neon_flicker` y `neon_buzz_loop` tienen en `audio/source/sfx/` un WAV crudo (1,5 s, pico −5 a −9 dBFS) que no coincide con el OGG publicado (duración de 1,07 a 1,49 s, pico −1 dBFS). El master real es el candidato `audio/source/_generated/<x>_v#.wav` que indica el sidecar del OGG. Para estos ocho se reexportó desde ese candidato con la misma cadena del sidecar (recorte de silencio −50 dB, fundido de salida 30 ms o 40 ms en `neon_flicker`, y bucle de 300 ms en `neon_buzz_loop`). Duraciones verificadas: igual que el OGG anterior en los ocho.
**Pendiente de documentar:** los WAV crudos de `audio/source/sfx/` de esos ocho no son masters. No se han sustituido; conviene decidir si se corrigen o se archivan.

## Método
- Ganancia mínima por fichero: nuevo pico = pico anterior − (TP actual + 1,7). Así el TP queda en torno a −1,7 con margen para que Vorbis q6 no lo suba. Vorbis no es lineal en los ficheros cortos, por eso 6 ficheros necesitaron una segunda o tercera pasada (`_p2`, `_p3` en `audio/source/_generated/`).
- Medición: ffmpeg `ebur128=peak=true` y `volumedetect`, igual que T-094. Ficheros de menos de 0,4 s: I = −70 (no fiable), se compara la media RMS (`mean_volume`) en la tabla de abajo.
- Bucle `music_field_loop`: no se volvió a aplicar el bucle (el master ya tiene el fundido de 1,5 s). Solo ganancia.
- Formato: OGG Vorbis q6, 44,1 kHz estéreo, igual que las exportaciones originales. Las duraciones coinciden con las anteriores.

## Tabla antes y después (ficheros tocados)
Medidas sobre `game/assets/audio/` antes (`antes.tsv`) y después del cambio. Para ficheros < 0,4 s la columna I es −70 (no fiable): ver RMS en `audio/reports/T-094b-ajustes.md`, sección RMS, o recalcular.

| Archivo | Fuente | Ajuste | Dur. (s) | I antes (LUFS) | I después (LUFS) | TP antes (dBTP) | TP después (dBTP) |
|---|---|---|---|---|---|---|---|
| blocked_tap | master (sfx) | pico -1.8 | 0.18 | -70.0 | -70.0 | -0.9 | -1.7 |
| cam_beep_01 | master (sfx) | pico -1.8 | 1.00 | -17.8 | -18.5 | -0.9 | -1.6 |
| cam_beep_02 | master (sfx) | pico -2.0 | 1.00 | -16.4 | -17.5 | -0.7 | -1.8 |
| cane_strike_01 | candidato crudo (rehecho) | pico -2.0 | 1.19 | -20.3 | -21.2 | -0.7 | -1.9 |
| chapter_cut_02 | master (sfx) | pico -2.2 | 2.30 | -19.7 | -20.8 | -0.5 | -1.8 |
| flag_plant | master (sfx) | pico -1.9 | 0.78 | -23.5 | -24.4 | -0.8 | -1.8 |
| flag_remove | master (sfx) | pico -2.0 | 0.40 | -70.0 | -70.0 | -0.7 | -1.9 |
| footstep_bad_02 | candidato crudo (rehecho) | pico -1.9 | 1.07 | -26.6 | -27.5 | -0.8 | -1.8 |
| footstep_dirt_01 | master (sfx) | pico -1.8 | 1.15 | -26.5 | -27.3 | -0.9 | -1.7 |
| footstep_dirt_02 | master (sfx) | pico -1.8 | 0.85 | -25.8 | -26.5 | -0.9 | -1.8 |
| footstep_drag_01 | candidato crudo (rehecho) | pico -1.9 | 1.17 | -17.4 | -18.3 | -0.8 | -1.8 |
| footstep_good_01 | candidato crudo (rehecho) | pico -2.0 | 1.49 | -24.6 | -25.6 | -0.7 | -1.9 |
| footstep_good_02 | candidato crudo (rehecho) | pico -2.1 (2.ª pasada) | 1.06 | -22.3 | -23.4 | -0.9 | -1.9 |
| footstep_good_03 | candidato crudo (rehecho) | pico -2.1 | 1.39 | -27.3 | -28.4 | -0.6 | -1.7 |
| hinge_rust | master (sfx) | pico -1.6 (2.ª pasada) | 2.00 | -17.0 | -17.6 | -0.7 | -1.7 |
| lose_sting | master (sfx) | pico -1.8 | 1.82 | -16.4 | -17.2 | -0.9 | -1.7 |
| mine_explosion | master nuevo | limitador -2.5 dBFS con +14 dB en master | 2.73 | -25.6 | -15.6 | -0.9 | -2.2 |
| music_field_loop | master (music) | pico -1.9 (sin nuevo bucle) | 68.10 | -16.1 | -17.0 | -0.8 | -1.7 |
| neon_buzz_loop | candidato crudo (rehecho) | pico -5.2 (3.ª pasada) | 7.70 | -16.4 | -17.6 | -0.9 | -1.9 |
| neon_flicker | candidato crudo (rehecho) | pico -2.0 | 1.40 | -26.3 | -27.3 | -0.7 | -1.6 |
| pencil_sign | master (sfx) | pico -2.2 (2.ª pasada) | 1.50 | -16.1 | -17.3 | -0.8 | -1.9 |
| probe_tap | master (sfx) | pico -1.8 | 0.06 | -70.0 | -70.0 | -0.9 | -1.7 |
| stamp_house_02 | master (sfx) | pico -1.8 | 0.95 | -21.4 | -22.2 | -0.9 | -1.8 |
| target_tick | master (sfx) | pico -2.0 | 0.06 | -70.0 | -70.0 | -0.7 | -1.7 |
| tento_breath_02 | master (sfx) | pico -2.3 | 3.00 | -16.0 | -17.3 | -0.4 | -1.7 |
| typewriter_key_02 | master (sfx) | pico -1.85 (2.ª pasada) | 0.26 | -70.0 | -70.0 | -0.7 | -1.8 |
| typewriter_key_03 | master (sfx) | pico -2.2 | 0.37 | -70.0 | -70.0 | -0.5 | -1.8 |
| typewriter_key_short_02 | master (sfx) | pico -1.85 (2.ª pasada) | 0.11 | -70.0 | -70.0 | -0.7 | -1.8 |
| typewriter_key_short_03 | master (sfx) | pico -2.2 | 0.11 | -70.0 | -70.0 | -0.5 | -1.8 |
| win_jingle | master nuevo | sonoridad -16 LUFS (ganancia -7,2 dB) | 3.32 | -8.7 | -15.9 | -0.8 | -8.1 |

### RMS de los ficheros < 0,4 s (I no fiable)
| Archivo | RMS antes (dB) | RMS después (dB) |
|---|---|---|
| blocked_tap | -16.7 | -17.5 |
| probe_tap | -18.0 | -18.8 |
| target_tick | -21.3 | -22.3 |
| typewriter_key_02 | -23.1 | -24.0 |
| typewriter_key_03 | -25.7 | -26.9 |
| typewriter_key_short_02 | -19.3 | -20.1 |
| typewriter_key_short_03 | -20.5 | -21.6 |
| flag_remove | -23.1 | -24.1 |

## Efecto en partida y cine (lo que oye el jugador)
- `win_jingle`: `audio.gd` lo reproduce con `sting_win_db` = −8 dB encima del fichero. Efectivo antes: −8,7 − 8 = **−16,7 dB**; ahora: −15,9 − 8 = **−23,9 dB**. Si se quiere el nivel efectivo anterior, `sting_win_db` tendría que subir a unos 0 dB. Ese cambio es de ingeniería (`game/scripts/autoload/audio.gd`), no lo toco: lo dejo como decisión para el Productor.
- `mine_explosion`: se reproduce a 0 dB sobre el bus SFX. Efectivo antes −25,6; ahora **−15,6 dB**. Pasa a ser el golpe más fuerte de los eventos del juego: `lose_sting` suena a −18,4 (−16,4 con −2 dB de `sting_lose_db`) y `pencil_sign` a −16,1 en cine (sin comprobar su ajuste de cine).
- `music_field_loop`: queda en **−17,0 LUFS** (antes −16,1). Es la bajada de 0,9 dB que pide el pico −1,5 dBTP. Si la música debe quedarse en −16, hará falta un limitador en la música, no solo ganancia. Lo dejo como decisión.

## Pendiente y riesgos
- **Sin escucha.** Todo está decidido por medición. Conviene que el CEO escuche `mine_explosion` (el limitador da unos 12 dB de reducción de pico y el ataque puede verse blando) y `win_jingle` en partida (ver punto de `sting_win_db`).
- Los ocho masters crudos de `audio/source/sfx/` del apartado «Hallazgo» no son el master real. Pendiente de decidir.
- `ear_ring` (−11,3 LUFS, de reserva, sin llamada) no se ha tocado.
- Frescura: `python tools/lib/pipeline/freshness.py` → DESFASADO 0, sin exportar 0, al día 124. Ningún `.wav` de `audio/source` es más nuevo que su OGG. El único aviso es de caché de Godot de la textura `tento_v31d_tip.png` (arte, no audio).
- Copias de seguridad: OGG anteriores en `audio/source/_generated/t094a_ogg_antes/` y masters anteriores de `win_jingle` y `mine_explosion` en `audio/source/_generated/*_T094a_antes.wav`.
- Los OGG de `game/assets/audio/` se reimportan solos en Godot (no hay cambios en `.import`: el bucle de la música sigue en `loop=true`).
