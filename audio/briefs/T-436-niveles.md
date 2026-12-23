# T-436 — Niveles de los OGG de Tento (gesto de lanzar la bandera)

Medida: ffmpeg `ebur128=peak=true` con `apad=pad_dur=2` antes (L-176: sin relleno el LUFS de clips cortos da -70 o sale desplazado). Pico = true peak del OGG publicado. Criterio: pico OGG ≤ -1 dBFS; effort ≤ whoosh + 3 LU.

## Tabla (OGG publicado en game/assets/audio/sfx/)

| Fichero | LUFS integrado | Pico OGG (dBFS) | Diff. vs whoosh (LU) | Estado |
|---|---|---|---|---|
| tento_flag_strap_01 | -23,2 | -1,6 | — | OK, sin cambio |
| tento_flag_strap_02 | -23,3 | -2,6 | — | OK, sin cambio |
| tento_flag_strap_03 | -23,2 | -2,5 | — | OK, sin cambio |
| tento_throw_effort_01 | -16,2 → **-18,5** | -3,8 → **-6,2** | +3,7 → **+1,4** | Regenerado (-2,3 dB) |
| tento_throw_effort_02 | -20,6 | -2,5 | -0,7 | OK, sin cambio |
| tento_throw_effort_03 | -16,2 → **-18,6** | -6,7 → **-9,2** | +3,7 → **+1,3** | Regenerado (-2,3 dB) |

Referencias (mismo método):

| Fichero | LUFS | Pico OGG (dBFS) |
|---|---|---|
| flag_whoosh | -19,8 | -1,7 |
| flag_whoosh_02 | -20,2 | -1,6 |
| flag_whoosh_03 | -19,8 | -1,5 |
| flag_draw | -16,5 | -1,6 |
| flag_draw_02 | -16,6 | -1,4 |
| flag_draw_03 | -16,4 | -1,5 |

Media whoosh: -19,9 LUFS. Objetivo effort: -18,5 (+1,4 sobre la media).

## Cambios

- `tento_throw_effort_01` y `_03`: el OGG publicado tenía +3,7 LU sobre el whoosh. Regenerado desde su WAV fuente (sin tocar el WAV) con `process_audio` modo peak, techo -5,8 (01) y -8,5 (03), es decir -2,30 dB sobre el pico WAV (-3,5 y -6,2). Formato OGG q 0,6 a 44,1 kHz, como el resto. Master en `audio/source/_generated/tento_throw_effort_0{1,3}_t436.ogg`. Copia del OGG anterior en el scratchpad (`t436-antes/`).
- `tento_throw_effort_02` y los tres `strap` no se tocan: cumplen el criterio.
- Ningún OGG supera -1 dBFS de pico (máximo -1,6, strap_01).

## Nota sobre cifras de T-429

Las cifras de LUFS de T-429 para effort (-14,3 / -17,8 / -14,8) no coinciden con esta medida (-16,2 / -20,6 / -16,2). Se midieron con otro método (pyloudnorm sobre WAV, según la libreta). Desde T-436 vale la tabla de arriba.

## volume_db para el cableado (Fernando, T-434)

- No hace falta `volume_db` nuevo en los reproductores de `tento_throw_effort_*`: con el regenerado quedan a +1,3/+1,4 LU sobre whoosh.
- `tento_flag_strap_*`: -23,2 LUFS, 3,3 LU bajo whoosh. Es intencionado (seco y discreto). Si el CEO lo quiere más presente en la revisión in-game, +3 dB en `volume_db` del reproductor; no reexportar.
- Riesgo: Godot reimporta los `.ogg` cambiados; los `.ogg.import` no se han tocado.

## Pendiente

- Escucha de los OGG regenerados: sin escucha, por medición. La escucha final la hace el CEO in-game.
