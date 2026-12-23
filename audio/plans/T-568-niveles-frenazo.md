# T-568 — Cotejo de nivel del SFX de frenazo (tento_brake)

Autor: Sound designer (Haiku 5.5). Fecha: 2026-12-18. Sin generación de audio. Medido sobre los OGG publicados en `game/assets/audio/sfx/`, con `apad` 2 s + `ebur128=peak=true` (LUFS integrado y true peak) y `volumedetect` para la cola.

## Tabla de medidas

| Clip | LUFS integ. | TP (dBTP) | Duración (s) | Cola (último sonido) |
|---|---|---|---|---|
| tento_brake_01 | -16.2 | -4.1 | 0.50 | sin decaer: 0.42–0.50 s con media -20.7 dB, máx -5.2 dB (corte seco) |
| tento_brake_02 | -16.4 | -1.9 | 0.50 | decae: 0.42–0.50 s media -41.8 dB |
| tento_brake_03 | -16.7 | -3.3 | 0.50 | decae: 0.42–0.50 s media -37.2 dB |
| footstep_good_01 / 02 / 03 | -17.5 / -18.2 / -16.6 | -1.5 / -1.3 / -1.4 | 1.49 / 1.06 / 1.39 | ref. |
| footstep_bad_01 / 02 / 03 | -21.3 / -18.0 / -18.0 | -1.5 / -1.5 / -1.5 | 0.25 / 1.07 / 0.92 | ref. |
| footstep_dirt_01 / 02 / 03 | -15.4 / -15.2 / -15.5 | -1.2 / -1.3 / -1.5 | 1.15 / 0.85 / 0.94 | ref. (0.5–0.6 s: -55.5 dB) |
| footstep_drag_01 / 02 / 03 | -15.5 / -17.2 / -16.4 | -1.5 / -3.6 / -1.9 | 1.17 / 1.34 / 1.18 | ref. |
| flag_draw / _02 / _03 | -16.5 / -16.6 / -16.4 | -1.6 / -1.4 / -1.5 | 0.50 | ref. (0.42–0.5 s en _02: -39.6 dB) |
| flag_whoosh / _02 / _03 | -19.8 / -20.2 / -19.8 | -1.7 / -1.6 / -1.5 | 0.60 / 0.60 / 0.53 | ref. |
| flag_throw_impact / _02 / _03 | -27.9 / -28.0 / -27.9 | -1.6 / -1.5 / -1.5 | 1.00 | ref. |
| flag_plant / flag_remove | -16.8 / -18.9 | -1.3 / -1.3 | 0.78 / 0.40 | ref. |
| probe_tap | -24.7 | -3.1 | 0.06 | ref. |

Referencias agregadas:
- Pasos (12 variantes): mediana -16.9 LUFS. Banda ±2 LU: **-18.9 a -14.9 LUFS**.
- Bandera (sin impacto, 9 variantes ya listadas): TP máx **-1.3 dBTP** (flag_plant). Con impacto, máx -1.5.

## Criterio

| Comprobación | Resultado | Veredicto |
|---|---|---|
| Frenazo a ±2 LU de los pasos | -16.2 a -16.7 LUFS; delta a la mediana de pasos 0,2–0,7 LU | Cumple (las 3 variantes) |
| Frenazo no supera el pico de la bandera | TP frenazo -1,9 a -4,1 dBTP; máx bandera -1,3 dBTP | Cumple (las 3 variantes) |

**Conclusión: no hace falta normalizar.** No se ha tocado nada: no se ha exportado ni reescrito ningún fichero. `audio/source/sfx/tento_brake_0{1,2,3}.wav` ya son la fuente de los OGG publicados. `game/` y `board.json` sin cambios.

## Observaciones (fuera del criterio)

1. **tento_brake_01 corta sin decaer.** A 0,42–0,50 s sigue a -20,7 dB medios con pico -5,2 dB: el clip acaba en mitad del sonido y puede sonar a click. 02 y 03 sí decaen (-37 a -42 dB). Recomendación: fade-out de ~60 ms en 01 con `process_audio` (`fade_out_ms=60`) y re-medir. No se aplica aquí porque el criterio pedía solo nivel y el nivel ya cumple. Pendiente de decisión del Productor.
2. Los tres brake duran 0,50 s exactos; el resto de SFX de Tento van de 0,06 a 1,5 s. Comprobar en juego que el frenazo no se pisa con el siguiente paso.
3. Pico de 02 (-1,9 dBTP) queda cerca del techo de bandera (-1,3): dentro del criterio.

## T-571 — fade-out de 60 ms en tento_brake_01

Aplicado con `process_audio` (`fade_out_ms=60`, WAV 44,1 kHz, sin normalizar). Fuente sobrescrita en `audio/source/sfx/tento_brake_01.wav` (copia previa en la carpeta de trabajo); OGG re-exportado a `game/assets/audio/sfx/tento_brake_01.ogg` (libvorbis q6, 44,1 kHz). Sin generación de audio, GPU sin usar. `game/` y `board.json` sin tocar.

| Clip | LUFS integ. | TP (dBTP) | Duración (s) | Cola 0,44–0,50 s (media / máx) | Cola 0,42–0,50 s (media / máx) |
|---|---|---|---|---|---|
| tento_brake_01 antes (T-568) | -16.2 | -4.1 | 0.50 | -24.5 / -9.7 dB | -20.7 / -5.2 dB |
| tento_brake_01 + fade 60 ms (T-571) | -16.2 | -4.1 | 0.50 | -26.1 / -9.8 dB | -21.2 / -5.2 dB |

Criterio T-571:

| Comprobación | Resultado | Veredicto |
|---|---|---|
| Cola 0,44–0,50 s < -35 dB | media -26,1 dB, máx -9,8 dB | **No cumple** |
| LUFS en -18,9 a -14,9 | -16,2 | Cumple |
| TP ≤ -1,3 dBTP | -4,1 | Cumple |
| Duración 0,50 s | 0,50 | Cumple |

Lectura: el fade de 60 ms cae sobre la misma franja que se mide (0,44–0,50 s), y el sonido ya está a -10 dB pico al empezar esa franja. Por eso la cola apenas baja (1,6 dB de media). Para cumplir -35 dB hace falta un fade que arranque antes del 0,44 s. El criterio no se da por cumplido; queda para decisión del Productor (p. ej. fade más largo, desde ~0,30 s).

### T-571 fase 2 — fade-out de 150 ms (0,35–0,50 s), curva exponencial

Decisión del Productor: el criterio de cola pasa a ser «sin click». Comprobación previa: el fade de 60 ms sí estaba aplicado (0,49–0,50 s: -40,2 dB en el original, -67,1 dB con el fade de 60 ms). El -9,8 dB de pico viene del inicio del fade (0,44–0,45 s a nivel pleno), no de un fallo. Partido del original guardado en el scratchpad (`t571/tento_brake_01.wav`), `afade=t=out:st=0.35:d=0.15:curve=exp`, WAV 24 bit 44,1 kHz. OGG libvorbis q6 (igual que fase 1).

| Clip | LUFS integ. | TP (dBTP) | Duración (s) | Cola 0,49–0,50 s (media / máx) | Cola 0,44–0,50 s (media / máx) | Cola 0,42–0,50 s (media) |
|---|---|---|---|---|---|---|
| tento_brake_01 antes (T-568) | -16.2 | -4.1 | 0.50 | -40.2 / -35.3 dB (original, 0,49–0,50) | -24.5 / -9.7 dB | -20.7 dB |
| tento_brake_01 + fade 60 ms (T-571 f1) | -16.2 | -4.1 | 0.50 | -67.1 / -59.2 dB | -26.1 / -9.8 dB | -21.2 dB |
| tento_brake_01 + fade 150 ms exp (T-571 f2) | -18.5 | -4.1 | 0.50 | -91.0 / -91.0 dB | -87.3 / -68.7 dB | -72.1 / -51.2 dB |
| tento_brake_02 (ref.) | -16.4 | -1.9 | 0.50 | — | — | -41.8 dB |
| tento_brake_03 (ref.) | -16.7 | -3.3 | 0.50 | — | — | -37.2 dB |

Criterio T-571 fase 2:

| Comprobación | Resultado | Veredicto |
|---|---|---|
| 0,49–0,50 s < -40 dB de media | -91,0 dB | Cumple |
| Cola parecida a 02 y 03 (-37 a -42 dB) | -72,1 dB en 0,42–0,50 s | **No se parece**: queda ~30 dB por debajo. Cumple la intención de «sin click», pero no el rango numérico |
| LUFS en -18,9 a -14,9 | -18,5 | Cumple, pero cerca del límite (bajó 2,3 LU por el fade) |
| TP ≤ -1,3 dBTP | -4,1 | Cumple |
| Duración 0,50 s | 0,50 | Cumple |

Nota para el Productor: el fade de 150 ms quita más energía de la que hacía falta para «sin click» y deja la cola mucho más baja que 02/03. Para acercarse a 02/03 (-37 a -42 dB en 0,42–0,50 s) hay que subir la cola, es decir, un fade más corto o que empiece más tarde. El fade de 60 ms desde 0,44 s dio -21,2 dB en esa franja, y 150 ms desde 0,35 s dio -72,1 dB: ni una cosa ni la otra da el rango. Hace falta probar una duración intermedia (no probado aquí). Esto lo decide el Productor; no lo he cambiado.

## T-587 — Preparación: medida de click y variantes de fade intermedio (no publicado)

Autor: Sound designer (Haiku 5.5). Fecha: 2026-12-18. Sin generación de audio (GPU sin usar). `game/` y el OGG publicado no se han tocado. Todo lo publicado se midió sobre el OGG decodificado.

### 1. Medida de click en el corte

Último tramo de cada OGG publicado (decodificado a float, 44,1 kHz). «Salto» = |última muestra − 0| (el fichero termina en silencio). HF = pico de la FFT con ventana Hann en ≥ 5 kHz, sobre los últimos 20 ms; referencia = cuerpo 0,10–0,30 s.

| Clip | Última muestra (dBFS) | Salto en el corte (dBFS) | Pico HF cola 20 ms (dB) | Pico HF cuerpo 0,10–0,30 s (dB) | Δ HF (cola − cuerpo) |
|---|---|---|---|---|---|
| tento_brake_01 (publicado, fase 2) | −240,0 (cero digital) | −240,0 | −144,8 | −52,2 | −92,6 |
| tento_brake_02 | −88,2 | −116,3 | −115,1 | −46,9 | −68,2 |
| tento_brake_03 | −91,6 | −110,5 | −117,3 | −45,8 | −71,5 |

Veredicto: **no hay click en el corte de 01, 02 ni 03.** El corte de 01 cae a cero digital con una cola ya en −91 dB. El pico HF de la cola queda más de 90 dB bajo el cuerpo. El riesgo de 01 era la cola alta del T-568 (−20,7 dB), no el corte: ya resuelto en T-571 fase 2.

### 2. Variantes de fade intermedio sobre el master T-544

Master reconstruido: `audio/source/_generated/tento_brake_t587_master_rebuilt.wav`. Se rehízo desde el raw `tento_brake_t544_v2.wav` con los pasos del sidecar T-544 (trim 0–0,5 s, +11,9 dB, fade lineal 60 ms en 0,44 s). Verificación: en 0–0,35 s coincide con `audio/source/sfx/tento_brake_01.wav` (diferencia máxima 1,2·10⁻⁷). Medidas del master: LUFS OGG −16,2, TP −4,1, cola 0,42–0,50 s −20,7 dB.

Método de medida (igual que T-580): OGG libvorbis q6 a 44,1 kHz; LUFS integrado y TP con `apad=pad_dur=2,ebur128=peak=true`; cola con `volumedetect` (`mean_volume`) en `atrim` 0,42 / 0,44 / 0,49 s. Referencias: 02 cola 0,42–0,50 = −41,8 dB; 03 = −37,2 dB.

| Variante | Fade (curva, inicio, duración) | LUFS I | TP (dBTP) | Cola 0,42–0,50 s | Cola 0,44–0,50 s | Cola 0,49–0,50 s | Δ vs 02 (−41,8) | Δ vs 03 (−37,2) | Fichero |
|---|---|---|---|---|---|---|---|---|---|
| Master T-544 (ref.) | lineal 60 ms, 0,44 s | −16,2 | −4,1 | −20,7 | −24,5 | −38,9 | +21,1 | +16,5 | master_rebuilt.wav |
| fade90 lineal (process_audio) | lineal 90 ms, 0,41 s | −16,4 | −4,1 | −22,5 | −29,7 | −72,6 | +19,3 | +14,7 | tento_brake_t587_fade90.wav |
| fade110 lineal (process_audio) | lineal 110 ms, 0,39 s | −16,7 | −4,1 | −24,2 | −32,2 | −75,8 | +17,6 | +13,0 | tento_brake_t587_fade110.wav |
| exp90 | exp 90 ms, 0,41 s | −17,3 | −4,1 | −37,9 | −57,8 | −91,0 | +3,9 | −0,7 | tento_brake_t587_exp90.wav |
| **exp92 (candidata)** | exp 92 ms, 0,408 s | −17,4 | −4,1 | **−39,8** | −60,8 | −91,0 | **+2,0** | **−2,6** | tento_brake_t587_exp92.wav |
| exp100 | exp 100 ms, 0,40 s | −16,8 | −4,1 | −46,6 | −67,0 | −91,0 | −4,8 | −9,4 | tento_brake_t587_exp100.wav |
| exp110 | exp 110 ms, 0,39 s | −17,1 | −4,1 | −53,6 | −73,5 | −91,0 | −11,8 | −16,4 | tento_brake_t587_exp110.wav |
| Publicado 01 (T-571 f2) | exp 150 ms, 0,35 s | −18,5 | −4,1 | −72,1 | −87,3 | −91,0 | −30,3 | −34,9 | game/assets/audio/sfx/tento_brake_01.ogg |
| tento_brake_02 (ref.) | — | −16,4 | −1,9 | −41,8 | −44,3 | −77,3 | — | — | — |
| tento_brake_03 (ref.) | — | −16,7 | −3,3 | −37,2 | −44,1 | −90,3 | — | — | — |

Cola de cada variante en la franja 0,42–0,50 s (WAV, para contrastar): exp92 −40,5 dB; exp90 −38,7 dB.

Click de las variantes exp: última muestra −240 dBFS (cero digital), salto 0, pico HF del corte entre −133 y −141 dB. Sin click. Las variantes lineales de process_audio también terminan en cero (cola −72 a −76 dB en 0,49–0,50 s).

### 3. Criterio T-587

| Comprobación | Resultado | Veredicto |
|---|---|---|
| Medida de click en el corte de 01/02/03 documentada | Sección 1 | Cumple |
| Al menos una variante con cola a ±3 dB de 02 **y** 03 | exp92: +2,0 (02) y −2,6 (03) | Cumple |
| LUFS en −18,9 a −14,9 | exp92 −17,4 | Cumple |
| TP ≤ −1,3 dBTP | −4,1 | Cumple |
| Duración 0,50 s | 0,50 | Cumple |
| Sin click en el corte | Última muestra −240 dBFS, salto 0 | Cumple |
| Sidecar `.json` en `_generated/` | Todas las variantes | Cumple |

### 4. Notas para el Productor (D-076)

- **Candidata: `exp92`** (fichero `audio/source/_generated/tento_brake_t587_exp92.wav`, 92 ms de fade exponencial desde 0,408 s). Cumple la cola a ±3 dB de 02 y 03. Si la revisión del CEO pide más cola, `exp90` es la siguiente (−37,9); si pide menos, `exp100` (−46,6).
- **La cola es muy sensible al inicio del fade.** Cada 10 ms de movimiento en el inicio mueven la cola unos 8 dB (exp90 → exp100 → exp110). Si cambia el master, hay que volver a medir y ajustar el inicio.
- **El fade lineal de `process_audio` no sirve** para esta cola: con el cuerpo a −10 dB pico en 0,42–0,44 s, la media de 0,42–0,50 s no baja de −22 dB con 90 o 110 ms. Hace falta una curva exponencial. `process_audio` solo ofrece fade lineal, así que las variantes exp se hicieron con `ffmpeg afade curve=exp` (sidecars escritos a mano, mismo formato que los de `process_audio`).
- No se publica nada. Para publicar `exp92` habría que copiarlo a `audio/source/sfx/tento_brake_01.wav`, exportar el OGG q6 a `game/assets/audio/sfx/` y actualizar el `.json` de `audio/source/sfx/`. Esto lo decide el Productor.
- Pendiente de cosmética (fuera de encargo): `audio/source/sfx/tento_brake_01.json` sigue sin el fade de 150 ms en su estado publicado (ver T-583). 02 y 03 no tienen `.json` en `sfx/`.
