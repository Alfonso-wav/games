# T-176 — Mezcla de los pasos de Orox (medida, sin modificar ficheros)

Dueño: sound-designer (Alfonso). Modo desarrollo. Solo lectura: no se generó audio ni se reescribió ningún `.ogg` (L-206). Consumidor: gameplay-programmer → T-173 (AudioStreamRandomizer).

## Método

- Ficheros: `game/assets/audio/sfx/orox/orox_step_walk_01..04.ogg` y `orox_step_run_01..04.ogg` (lista explícita, 8 ficheros). Referencia de coherencia: `orox_step_wet_01.ogg` (T-148, ya en la carpeta de Orox).
- Herramienta: ffmpeg 9.1, `ebur128=peak=true` (LUFS integrado y true peak) y `volumedetect` (pico de muestra y media).
- Los clips duran 0,36–0,44 s, menos que el bloque de gating de 400 ms. Sin relleno, el LUFS integrado de los `run` daba −70,0 LUFS (artefacto del gating). Por eso la medida final añade 2 s de silencio (`apad=pad_dur=2`) antes del `ebur128`. Sin relleno, los `walk` daban −26,0…−29,9 LUFS, es decir, 2,7–4,1 LU más fuertes que con relleno (el gating las infla). La cifra con relleno es la que se usa.
- Medida en bruto guardada en `C:\Users\usuario\AppData\Local\Temp\claude\02bff579acb121c5\d84d66e2-0803-406c-93ed-944c159f4bad\scratchpad\T176-raw.txt`.

## Tabla de medidas

Pico real = true peak de `ebur128`. Pico de muestra = `volumedetect` (coincide con el true peak en todos los ficheros). LUFS con relleno de 2 s.

| Fichero | LUFS integrado | Pico real (dBFS) | volume_db propuesto (grupo) |
|---|---|---|---|
| orox_step_walk_01.ogg | −28,7 | −7,8 | +1,2 (grupo walk) |
| orox_step_walk_02.ogg | −31,6 | −11,8 | +1,2 (grupo walk) |
| orox_step_walk_03.ogg | −32,9 | −15,5 | +1,2 (grupo walk) |
| orox_step_walk_04.ogg | −29,0 | −10,0 | +1,2 (grupo walk) |
| orox_step_run_01.ogg | −21,9 | −2,1 | −1,3 (grupo run) |
| orox_step_run_02.ogg | −21,9 | −1,3 | −1,3 (grupo run) |
| orox_step_run_03.ogg | −22,3 | −2,7 | −1,3 (grupo run) |
| orox_step_run_04.ogg | −21,9 | −1,0 | −1,3 (grupo run) |
| orox_step_wet_01.ogg (referencia, sin tocar) | −23,3 | −1,5 | — (no cableado en código) |

Medias por grupo: walk −30,6 LUFS (pico medio −11,3 dBFS); run −22,0 LUFS (pico medio −1,8 dBFS). Brecha actual en fichero: walk queda 8,6 LU por debajo de run.

## Propuesta

Criterio: el grupo run se sitúa al nivel de `orox_step_wet_01` (−23,3 LUFS). El grupo walk queda 6 dB por debajo de run (objetivo del encargo).

- **Run: `volume_db = −1,3`** (en el reproductor o en el randomizer que lo contenga). Resultado: run ≈ −23,3 LUFS, picos hasta −2,3 dBFS. Sin clip.
- **Walk: `volume_db = +1,2`**. Resultado: walk ≈ −29,3 LUFS (6,0 LU bajo run), picos hasta −6,6 dBFS. Sin clip.
- Brecha de picos tras la propuesta: walk medio −10,1 vs run medio −3,1, unos 7 dB. La brecha de LUFS es la que sale de la medida de volumen (6 dB).

Cada `volume_db` vale para el grupo entero. Un AudioStreamRandomizer no lleva ganancia por fichero, así que la dispersión dentro del grupo se queda tal cual:
- walk: 4,2 LU entre el más fuerte (01) y el más flojo (03).
- run: 0,4 LU, muy estable.

Si el CEO quiere walk más uniforme, la vía es reexportar los `walk` con `process_audio` (normalize loudness con relleno). No se ha hecho en esta tarea (regla de solo lectura).

## Pendiente / riesgos

- **L-181, cadena completa no medida.** Los valores son de fichero solo. Falta medir en partida: bus Sfx, atenuación del `AudioStreamPlayer3D` y `volume_db` final. Para eso hace falta `audio_manage bus_list` y una partida real (QA). Mientras tanto, −1,3 y +1,2 son propuestas, no cifras cerradas.
- Medir clips de 0,4 s con LUFS integrado es poco fiable (gating). Diferencia de 2,7–4,1 LU según se rellene o no. Si el CEO quiere cifras absolutas, usar la media RMS o medir en partida.
- `orox_step_wet_01` está en la carpeta de Orox, pero ningún `.gd` ni `.tscn` lo referencia (búsqueda en `game/scripts` y `game/scenes`). Se toma como referencia de coherencia, no como pieza ya en juego.
- Los `walk` tienen cuatro niveles de pico diferentes (−7,8 a −15,5 dBFS). Un solo `volume_db` no los iguala: decisión del CEO si aceptable o se reexportan.

## Verificación de no modificación (L-206)

Mtimes, tamaños y md5 de los 9 ficheros guardados antes y después de medir (`T176-before.txt` en scratchpad). Resultado: sin cambios, ver informe.

## T-176b — Nivelado de los 4 walk (2026-12-16, Alfonso)

Lista cerrada: `orox_step_walk_01..04.ogg` (run y wet sin tocar). Fuente: WAV maestros de `audio/source/sfx/orox/`. Ganancia lineal (`volume` de ffmpeg, dB fijos) y reexportación OGG 44,1 kHz, estéreo, Vorbis 192 kbps (mismos parámetros que los .ogg previos). Backup de los 4 OGG previos en `%TEMP%\T176b-bak\`.

| Fichero | LUFS antes (con relleno 2 s) | Ganancia aplicada | LUFS después | Pico real después (dBFS) |
|---|---|---|---|---|
| orox_step_walk_01.ogg | −28,7 | −1,8 dB | −30,5 | −9,5 |
| orox_step_walk_02.ogg | −31,6 | +1,1 dB | −30,5 | −10,7 |
| orox_step_walk_03.ogg | −32,9 | +2,4 dB | −30,5 | −12,8 |
| orox_step_walk_04.ogg | −29,0 | −1,5 dB | −30,5 | −11,6 |

Rango walk tras el nivelado: 0,0 LU (criterio ≤ 2 LU). Picos ≤ −3 dBFS.

**volume_db de grupo para T-173 (walk):** objetivo en juego −29,3 LUFS (6 LU bajo run ≈ −23,3). `volume_db = −29,3 − (−30,5) = +1,2`. Se mantiene el +1,2 propuesto en T-176. Run sigue en −1,3 (sin cambios).

Verificación: md5 de `orox_step_run_01..04.ogg` y `orox_step_wet_01.ogg` iguales antes y después (`%TEMP%\T176b-md5-before.txt` = `T176b-md5-after.txt`). Ficheros `.import` no tocados.

Pendiente: L-181 exige medir la cadena completa en partida (bus Sfx, atenuación 3D, volume_db final). Sin partida, +1,2 y −1,3 siguen siendo propuestas.
