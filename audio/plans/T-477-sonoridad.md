# T-477 — Sonoridad de los 9 OGG de can_0417

Autor: Sound designer (Alfonso). Fecha: 2026-12-18.
Método: ffmpeg `apad=pad_dur=2,ebur128=peak=true` sobre el OGG publicado (L-209, T-440). LUFS integrado (I) y pico verdadero (TP) en dBTP. Referencia: 8 SFX aprobados de `game/assets/audio/sfx/`.

## Referencia (8 SFX aprobados)

| SFX | I (LUFS) | TP (dBTP) |
|---|---|---|
| flag_draw.ogg | -16,5 | -1,6 |
| footstep_good_01.ogg | -17,5 | -1,5 |
| cane_strike_01.ogg | -17,9 | -1,5 |
| splint_creak_01.ogg | -18,2 | -1,2 |
| typewriter_key_01.ogg | -18,7 | -1,7 |
| flag_whoosh.ogg | -19,8 | -1,7 |
| ui_click.ogg | -22,9 | -1,4 |
| flag_throw_impact.ogg (golpe corto) | -27,9 | -1,6 |

Mediana de referencia: **-18,45 LUFS**. Sin el golpe corto (mediana de 7): -18,2.
Se descartó `tento_dig_01.ogg` (TP -8,1, outlier de referencia).

## Tabla can_0417 (OGG publicado)

| Fichero | I OGG | TP OGG | Desv. vs mediana | Crest (TP−I) | Offset `audio.gd` | I efectivo en partida | Estado |
|---|---|---|---|---|---|---|---|
| can_0417_lid_creak_01.ogg | -23,1 | -1,5 | -4,65 LU | 21,6 | +3,0 dB | -20,1 | Fuera de ±2 LU, TP OK |
| can_0417_lid_creak_02.ogg | -25,0 | -1,4 | -6,55 LU | 23,6 | +3,0 dB | -22,0 | Fuera de ±2 LU, TP OK |
| can_0417_lid_creak_03.ogg | -24,4 | -1,5 | -5,95 LU | 22,9 | +3,0 dB | -21,4 | Fuera de ±2 LU, TP OK |
| can_0417_rattle_01.ogg | -23,4 | -1,4 | -4,95 LU | 22,0 | — | -23,4 | Fuera de ±2 LU, TP OK |
| can_0417_rattle_02.ogg | -19,9 | -1,6 | -1,45 LU | 18,3 | — | -19,9 | Dentro, TP OK |
| can_0417_rattle_03.ogg | -21,1 | -1,4 | -2,65 LU | 19,7 | — | -21,1 | Fuera de ±2 LU, TP OK |
| can_0417_set_down_01.ogg | -22,7 | -1,4 | -4,25 LU | 21,3 | +2,0 dB | -20,7 | Fuera de ±2 LU, TP OK |
| can_0417_set_down_02.ogg | -20,2 | -1,4 | -1,75 LU | 18,8 | — | -20,2 | Dentro, TP OK |
| can_0417_set_down_03.ogg | -22,0 | -1,4 | -3,55 LU | 20,6 | +2,0 dB | -20,0 | Fuera de ±2 LU, TP OK |

WAV fuente (`audio/source/sfx/can_0417_*.wav`): I entre -25,0 y -19,8; TP entre -1,3 y -1,5. Coinciden con el OGG (±0,2 LU).

## Decisión: no se re-exporta ningún OGG

El disparador de la spec se cumple en 7 de 9 ficheros (>2 LU de la mediana). Pero no hay re-exportación que lo corrija dentro de la regla de pico:

1. Los 9 cumplen TP ≤ -1 dBTP (entre -1,4 y -1,6). Llevarlos a la mediana exige subir 2,7 a 6,6 dB (solo los 7 fuera de ±2 LU; rattle_02 y set_down_02 quedan).
2. Con crest de 18–24 dB, esa subida deja el TP entre +1,3 y +5,2 dBTP en los 7 fuera de banda. Solo se cumpliría con limitador, y el limitador aplasta el golpe (L-291, T-440).
3. `process_audio` con `normalize=peak` a -1 dBFS solo sube ~0,4–0,6 dB. No mueve el LUFS de forma útil.
4. Los `can_clip_offset_db` de `audio.gd` (L-181) se calibraron con estos ficheros. Reexportar cambiaría el nivel en partida y obligaría a recalcularlos.

Por eso no toqué `game/assets/audio/sfx/` ni los `.import`. Los OGG quedan como están.

## Propuesta para el CEO / gameplay-programmer

El ajuste de nivel va en el reproductor (`volume_db` o `can_clip_offset_db`), no en el fichero (T-440, L-291). Si el CEO quiere que los 9 suenen a la mediana:
- lid_creak 01–03: offset actual +3 dB → subir el total a +4,7 (01), +6,6 (02) y +6,0 (03), es decir +1,7 a +3,6 dB más. Validar al oído.
- set_down 01 y 03: offset actual +2 dB → total +4,3 (01) y +3,6 (03), es decir +1,6 a +2,3 dB más.
- rattle 01 y 03: sin offset → +5,0 (01) y +2,7 (03) con clave nueva en `can_clip_offset_db`.
- rattle_02 y set_down_02: sin cambio.

Esto es código de `game/scripts/autoload/audio.gd` (dueño: gameplay-programmer). No lo toco.

## Pendiente / riesgos

- Mediana sensible a la referencia: con o sin golpe corto cambia 0,25 LU.
- Los SFX de can_0417 son de pico alto y cuerpo bajo. El oído puede no coincidir con la medida integrada.
- Pendiente decisión del CEO sobre si se quiere igualar al nivel de referencia o mantener el nivel actual aprobado en T-444.
