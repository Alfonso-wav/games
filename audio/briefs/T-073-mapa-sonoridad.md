# T-073 — Mapa objetivo de sonoridad (análisis sin escucha)

Autor: Alfonso (sound designer). Fecha: 2026-12-15. Solo medición con ffmpeg y lectura de código/datos; no se ha tocado nada.

## Método
- `ffmpeg ebur128=peak=true` (LUFS integrado I, momentáneo máximo Mmax, pico verdadero TP) y `volumedetect` (RMS medio).
- Los ficheros de menos de 0,4 s salen como I = -70 (no hay ventana): para ellos se usa el RMS medio (`mean`), marcado con `~`.
- Bucles: RMS de los primeros 20 ms / últimos 20 ms (dB). Un salto mayor de ~6 dB es sospechoso.
- Nivel efectivo (Ef) = I (o `~mean`) + dB del reproductor + dB del bus. Es aproximado: suma de niveles, no tiene en cuenta distancia 3D, paso bajo ni el solape de capas.
- Fuentes de dB: `audio.gd` (pasos: good -6, bad -6, drag -9, cane -5; acúfeno -24; `target_tick` -10; `cascade_flag_remove` -6; el resto de one-shots 0), `room_audio.gd` (sala -12, neón -12, CRT -14), `board.json > audio_pressure` (capas, bus AmbientPressure -3 dB), `cine_shots.json` (murmullo -18 / -24) y `cine_director`/`end_director` (pool SFX a 0 dB, bus SFX 0).
- Buses: Music 0, SFX 0, UI 0, Ambience 0, AmbientPressure -3.

## Tabla

| Sonido | Dur (s) | I / ~RMS (LUFS) | Mmax | TP (dBFS) | Bucle: 20 ms ini/fin (dB) | Player dB | Bus dB | Ef (LUFS) |
|---|---|---|---|---|---|---|---|---|
| amb_pressure_l0_room | 16,00 | -26,0 | -24,8 | -2,9 | -22,5 / -27,3 (salto 4,8) | -8 | -3 | -37,0 |
| amb_pressure_l1_drone | 16,00 | -16,4 | -11,8 | -2,9 | -14,7 / -13,1 | -10 | -3 | -29,4 |
| amb_pressure_l2_pulse | 16,00 | -18,6 | -17,0 | -2,9 | -23,2 / -49,0 (cola del pulso, ok) | -9 | -3 | -30,6 |
| amb_pressure_l3_strain | 16,00 | -18,3 | -11,2 | -3,0 | -69,2 / -68,5 | -8 | -3 | -29,3 |
| Presión, 4 capas a pressure 1,0 (suma) | | | | | | | | **-24,7** |
| room_ambience | 23,50 | -23,4 | -18,8 | -2,8 | -27,0 / -26,1 | -12 | 0 | -35,4 |
| neon_buzz_loop | 7,70 | -15,4 | -10,7 | **+0,5** | **-43,6 / -91,0** | -12 | 0 | -27,4 (más cerca, 3D) |
| crt_hum_loop | 7,60 | -21,6 | -18,0 | -2,8 | -22,6 / -22,7 | -14 | 0 | -35,6 (3D) |
| crowd_murmur_loop (planos -18) | 16,00 | -30,4 | -20,5 | -2,8 | -43,9 / -42,4 | -18 | 0 | -48,4 |
| crowd_murmur_loop (planos 3, 6, 9: -24) | | | | | | -24 | 0 | -54,4 |
| tinnitus_loss en juego (derrota) | 3,00 | -9,2 | -3,5 | -1,8 | | -24 | 0 | -33,2 |
| tinnitus_loss en cine (plano 1 y derrota d01) | 3,00 | -9,2 | -3,5 | -1,8 | | 0 | 0 | **-9,2** |
| ear_ring | 4,00 | -11,3 | -6,7 | -1,5 | | no verificado | | |
| tento_breath_01 | 3,00 | -15,4 | -11,8 | -1,3 | | 0 | 0 | **-15,4** |
| tento_breath_02 | 3,00 | -16,0 | -13,8 | -0,4 | | 0 | 0 | **-16,0** |
| footstep_good_01/02/03 | 1,49 / 1,06 / 1,39 | -24,6 / -22,3 / -27,3 | -19,0 / -18,0 / -21,2 | -0,7 a -0,9 | | -6 | 0 | -28,3 a -33,3 (media -30,8) |
| footstep_bad_01/02/03 | 0,25 / 1,07 / 0,92 | ~-20,8 / -26,6 / -23,8 | -23,9 / -19,8 (01 sin dato) | -0,8 a -1,1 | | -6 | 0 | media aprox. -31 |
| footstep_drag_01/02/03 | 1,17 / 1,34 / 1,18 | -17,4 / -14,5 / -19,1 | -12,6 / -11,0 / -15,5 | -0,8 a -1,3 | | -9 | 0 | -26,4 / -23,5 / -28,1 (media -26) |
| cane_strike_01/02/03 | 1,19 / 1,14 / 0,63 | -20,3 / -18,6 / -20,6 | -17,9 / -16,3 / -19,2 | -0,7 a -1,2 | | -5 | 0 | -25,3 / -23,6 / -25,6 (media -24,8) |
| footstep_dirt_01/02/03 | 1,15 / 0,85 / 0,94 | -26,5 / -25,8 / -29,2 | -22,5 / -23,8 / -25,8 | -0,9 a -1,0 | | 0 (lista `footstep` de board.json) | 0 | -26,5 / -25,8 / -29,2 |
| probe_tap | 0,06 | ~-18,0 | n/d | -0,9 | | 0 | 0 | ~-18 |
| tile_reveal | 1,17 | -18,3 | -16,0 | -1,0 | | 0 | 0 | -18,3 |
| cascade_reveal | 2,44 | -27,8 | -22,1 | -1,0 | | 0 | 0 | -27,8 |
| flag_plant | 0,78 | -23,5 | -21,6 | -0,8 | | 0 | 0 | -23,5 |
| mine_explosion | 2,73 | -25,6 | -20,3 | -0,9 | | 0 | 0 | -25,6 |
| lose_sting | 1,82 | -16,4 | -12,9 | -0,9 | | 0 | 0 | -16,4 |
| win_jingle | 3,32 | -8,7 | -7,2 | -0,8 | | 0 | 0 | **-8,7** |
| hinge_rust | 2,00 | -17,0 | -15,7 | -0,7 | | 0 | 0 | -17,0 |
| cam_beep_01 / 02 | 1,00 | -17,8 / -16,4 | -15,3 / -16,4 | -0,9 / -0,7 | | 0 | 0 | -17,8 / -16,4 |
| chapter_cut_01 / 02 | 1,97 / 2,30 | -19,9 / -19,7 | -13,2 / -12,9 | -1,2 / -0,5 | | 0 (la tarjeta de ronda -6) | 0 | -19,9 / -19,7 |
| defeat_drain | 3,00 | -18,9 | -15,0 | -1,2 | | 0 | 0 | -18,9 |
| relay_click | 0,45 | -19,3 | -19,3 | -1,1 | | 0 | 0 | -19,3 |
| crt_power_on | 4,00 | -26,3 | -22,8 | -1,3 | | 0 | 0 | -26,3 |
| coin_wet_tile | 2,00 | -28,4 | -19,9 | -1,1 | | 0 | 0 | -28,4 |
| stamp_house_01 / 02 | 0,88 / 0,95 | -23,7 / -21,4 | -22,8 / -21,4 | -1,1 / -0,9 | | 0 | 0 | -23,7 / -21,4 |
| pencil_sign | 1,50 | -16,1 | -14,2 | -0,8 | | 0 | 0 | -16,1 |

## Problemas de equilibrio (ordenados por gravedad)

1. **Acúfeno en el cine, 0 dB.** -9,2 LUFS y Mmax -3,5: es lo más fuerte de todo el juego, 39 dB sobre el murmullo (-48,4) y 8 dB sobre el resto de SFX. En partida va a -24 (-33,2) y está bien; en el cine suena 24 dB más fuerte con el mismo fichero. Probablemente dañe los oídos con auriculares.
2. **win_jingle a -8,7 LUFS.** 17 dB por encima de `mine_explosion` (-25,6) y 8 dB sobre `lose_sting`. La victoria ruge y la mina apenas se nota. Es el mayor desequilibrio entre eventos de partida.
3. **mine_explosion floja.** -25,6 LUFS (Mmax -20,3): más baja que `tile_reveal` (-18,3), `probe_tap` (~-18) y un paso `cane`. El mayor evento de la partida queda por debajo de los eventos de rutina. El fichero ya está a -0,9 dBFS de pico, así que no admite subida sin limitador.
4. **La respiración de Tento va muy por encima del murmullo, no por debajo.** Con los niveles actuales -15,4 / -16,0 LUFS frente a -48,4 del murmullo (-54 en los planos de -24): 33 dB de diferencia. Si en la escucha se oye baja, el problema no es el nivel del fichero, sino los 2,0 s de `sfx_at_s` o la ventana del pool. Si no se oye, comprobar que no es silencio por pool agotado, no mezcla. En números, queda como un SFX más del cine (junto a hinge/beep a -17) y no como un detalle íntimo.
5. **SFX de cine sin bus propio, a 0 dB y a -16..-20 LUFS sobre un lecho a -48.** `hinge_rust`, `cam_beep`, `chapter_cut`, `defeat_drain`, `relay_click` van 28-32 dB por encima del murmullo. No hay cama que sostenga el cine: o el murmullo sube, o los SFX bajan.
6. **Capas de presión al máximo tapan los pasos.** Con pressure 1,0 las capas suman -24,7 LUFS; l3 (Mmax -22,2 efectivo) y l1 (-24,8) superan los picos de los pasos `good`/`bad` (Mmax efectivo -25 a -27). Con pressure bajo no pasa (solo l0 a -37).
7. **drag y cane suenan más que good/bad pese a la intención.** `drag` (-9 dB «3 por debajo de bad») sale a -26 LUFS de media, 5 dB por encima de good/bad (-31): el fichero es 8 dB más fuerte, y con 2 voces solapadas sube aún más. `cane` -24,8, 6 dB sobre good/bad.
8. **neon_buzz_loop.** Pico verdadero **+0,5 dBFS** (clip en el decodificador) y salto de bucle de 47 dB (inicio -43,6 / final -91,0): cada 7,7 s hay un hueco audible o un tropiezo. Va a -27,4 LUFS efectivo, 8 dB sobre la sala (-35,4) y 10 dB sobre l0 (-37): es la capa dominante de la sala y tapa los pasos good/bad (-31) cuando uno está cerca del neón.
9. **amb_pressure_l0_room**: salto de 4,8 dB entre inicio y final del bucle. Con el paso bajo del bus es leve; vigilar en la escucha.
10. **Sala doble.** `room_ambience` (-35,4) + L0 (-37,0) suman a -33,1. El comentario de `room_audio.gd` dice que quedaban 6 dB debajo; en realidad quedan 1,6 dB. Hay dos camas de sala casi al mismo nivel.
11. **Mensajes menores:** `ear_ring` (-11,3, Mmax -6,7) es el segundo sonido más alto del juego; no he verificado dónde se usa. `ui_click`, `blocked_tap`, `flag_remove`, teclas de máquina de escribir y `target_tick`: ≤0,4 s, sin LUFS fiable. RMS entre -16 y -27 dB.

## Ajustes propuestos (en dB, sobre el valor actual)

Todo orientado a que lo más fuerte del juego quede en -16 LUFS efectivo en eventos y -30 en camas, con los pasos good/bad (-31) legibles sobre la sala.

| # | Dónde | Valor actual | Propuesto | Efecto |
|---|---|---|---|---|
| 1 | Cine: acúfeno (`tinnitus_loss` en s01 y d01) | 0 | -14 (nivel individual) | Ef -23,2 |
| 2 | `win_jingle` (player `StingWin`) | 0 | -8 | Ef -16,7 |
| 3 | `lose_sting` | 0 | -2 | Ef -18,4 |
| 4 | `mine_explosion` | 0 | +3 con limitador (`AudioEffectHardLimiter` techo -1 en SFX) o reexportar el fichero con +3 dB y limitador | Ef -22,6; Mmax -17,3 |
| 5 | `tile_reveal` | 0 | -4 | Ef -22,3 |
| 6 | `probe_tap` | 0 | -3 | ~-21 |
| 7 | `tento_breath_01/02` (cine) | 0 | -10 | Ef ~-26; sigue 17 dB sobre el murmullo |
| 8 | Cine, pool SFX (`cine_director` y `end_director.sfx_volume_db`) | 0 | -5 global | Hinge/beep/cut/drain a ~-22 |
| 9 | `crowd_murmur_loop` `level_db` (planos -18 / -24) | -18 / -24 | -10 / -16 | Ef -40,4 / -46,4 |
| 10 | Presión: `l1_drone.level_db` | -10 | -13 | Suma a p=1: -27,5 aprox. con #11 y #12 |
| 11 | Presión: `l2_pulse.level_db` | -9 | -12 | |
| 12 | Presión: `l3_strain.level_db` | -8 | -11 | |
| 13 | `step_drag_db` | -9 | -14 | Ef -31 (=good/bad) |
| 14 | `cane_db` | -5 | -9 | Ef -28,8; sigue 2 dB sobre good/bad (es un golpe) |
| 15 | `neon_buzz_db` | -12 | -20 | Ef -35,4 (a la par de la sala); y recortar a TP ≤ -1 dBFS |
| 16 | `room_ambience_db` | -12 | -18 | Ef -41,4; L0 manda como cama de sala y no se suman dos |
| 17 | `crt_hum_db` | -14 | -14 (sin cambio) | Ef -35,6, correcto |
| 18 | Ficheros (sin GPU, ffmpeg) | | `neon_buzz_loop`: reexportar con crossfade de 0,5 s y pico -1,0 | Quita el hueco de 47 dB y el clip |
| 19 | `amb_pressure_l0_room` | | Opcional: crossfade equal-power de 0,3 s | Salto 4,8 dB a ≤1 dB |

Con #1-#9 el cine queda: bucle -40 / SFX de cine -22 / acúfeno -23 / respiración -26 / sellos -29 (sellos, lápiz y escritura a -5): rango de 17 dB entre el más suave y el más fuerte, sin nada sobre -16.

## Qué comprobar con escucha (Fernando)
- Nivel de `ear_ring` (dónde se llama) y si #1 es suficiente tras el ajuste.
- Que la respiración de Tento sea audible tras #7 y #9 con auriculares; si se oye lejos, no subirla más de -6.
- Pasos a pressure 0,9-1,0 tras #10-#12.
- Mina frente a victoria: después de #2 y #4 el orden debería ser victoria ≈ mina > derrota.
- Neón: confirmar que el hueco del bucle se oye antes de reexportar.

## T-073a — Reexportación de bucles (Alfonso, 2026-12-15)
Método: ffmpeg desde WAV fuente; salida = `a[x:N]` + mezcla equal-power (qsin) de cola y cabeza; longitud exacta N; Vorbis q6.

| Fichero | Antes | Después |
|---|---|---|
| neon_buzz_loop | 44100 Hz, 339570 muestras (7,70 s); I -15,4 LUFS; TP +0,5 dBFS; salto bucle 47 dB (-43,6/-91,0, RMS 20 ms) | 44100 Hz, 339570 muestras (7,70 s); I -16,4 LUFS; TP -0,9 dBFS (medido, redondeo de Vorbis); crossfade 0,5 s; salto RMS 20 ms ≈ 5 dB (-42,1/-36,7, variación natural del material; sin hueco ni clic) |
| amb_pressure_l0_room | 48000 Hz, 768000 muestras (16,000 s); I -26,0; TP -2,9; salto 4,8 dB | 48000 Hz, 768000 muestras (16,000 s); I -26,0; TP -2,9; crossfade 0,3 s; salto RMS 20 ms 0,1 dB (-23,8/-23,9) |

Nota: neon baja 1,0 dB (-15,4 a -16,4 LUFS) de nivel (por el tope de pico); Fernando puede compensar en `neon_buzz_db`. Reimportar ambos .ogg en el editor.

## T-073b — Sonidos nuevos medidos (Alfonso, 2026-12-15)
Método igual que arriba (`ebur128=peak=true` + `volumedetect`). `~` = RMS medio (fichero < 0,4 s útiles o sin ventana LUFS). Niveles: cine = `cine_shots.json > audio_t056c.sfx_level_db` (pool, bus SFX 0); partida = `audio.gd` (bus SFX 0). Murmullo actual: -10 dB (plano 6 y d03 -16) → Ef -40,4 / -46,4. Respiración de Tento en cine: -15,4/-16,0 -10 = -25,4 / -26,0.

| Sonido | Dur (s) | I / ~RMS (LUFS) | TP (dBFS) | Reproductor | dB | Bus | Ef (LUFS) |
|---|---|---|---|---|---|---|---|
| hatch_slam | 1,60 | -17,5 | -1,6 | pool cine (v04, sin nivel propio en `sfx_level_db`) | -5 | SFX | **-22,5** |
| splint_creak_01 | 0,50 | -23,4 | -1,7 | `StepSplint` (`step_splint_db`) | -13 | SFX | -36,4 |
| splint_creak_02 | 0,50 | -21,7 | -1,5 | idem | -13 | SFX | -34,7 |
| splint_creak_03 | 0,50 | -23,3 | -1,4 | idem | -13 | SFX | -36,3 |
| tento_cough_01 (cine s02) | 0,46 | -15,3 | -1,8 | pool cine | -12 | SFX | -27,3 |
| tento_cough_02 (cine s02) | 0,40 | ~-19,8 | -1,3 | pool cine | -12 | SFX | ~-31,8 |
| tento_cough_03 (cine d03) | 0,50 | -16,8 | -1,8 | pool cine | -12 | SFX | -28,8 |
| tento_cough_01/03 (`defeat_loop`) | | | | `TentoCough` (`cough_db`) | -12 | SFX | -27,3 / -28,8 |
| tento_pant_loop (`victory_loop`) | 2,00 | -23,0 | -2,0 | `TentoPant` (`pant_db`) | -6 | SFX | **-29,0** |
| (ref) footstep_bad_01/02/03 | 0,25/1,07/0,92 | ~-20,8 / -26,6 / -23,8 | -1,1/-0,8/-1,1 | `step_bad_db` | -6 | SFX | -26,8 / -32,6 / -29,8 (media -29,7) |

Splint a -13 pasa por el randomizer (±1 dB), igual que `step_bad`. Sin escucha: todo por medición.

### Comprobación contra referencias
| Regla | Resultado | Veredicto |
|---|---|---|
| Eventos ≤ -16 LUFS efectivos | Máximo nuevo: hatch_slam -22,5; toses -27 a -32; jadeo -29. TP todos ≤ -1,4 | OK |
| Capa férula ~7 dB bajo `step_bad` | Splint media -35,8 frente a bad -29,7: **6,1 dB** (con la media del mapa, -31: 4,8 dB). Splint_02 (-34,7) queda a solo 5 dB de bad_03 | Algo alta, 1-2 dB |
| Tos sobre murmullo | Cine: tos -27 a -32 sobre murmullo -40,4 (plano 2): +9 a +13 dB; en d03 sobre -46,4: +17 dB. Partida: sobre sala -35,4 / presión -37: +7 dB | OK |
| Jadeo bajo respiración | Jadeo -29,0 frente a respiración -25,4 / -26,0: **3,4 a 3,0 dB** por debajo. Contextos distintos (partida vs cine), pero cumple | OK |
| hatch_slam vs hinge_rust (pool -5) | -22,5 frente a -22,0: a la par; portazo y chirrido de la misma escena | OK |

### Ajustes propuestos (sin tocar código ni datos)
| # | Dónde | Actual | Propuesto | Efecto |
|---|---|---|---|---|
| 20 | `audio.gd` `step_splint_db` | -13 | **-14,5** (mejor -15 si se quiere margen) | Splint media -37,3, 7,6 dB bajo bad (-29,7); 6,3 con la media del mapa |
| 21 | `tento_cough_02` (RMS ~-19,8, 0,40 s, ~3 dB más baja que 01) | -12 | -10 | Ef ~-29,8, a la par de 01/03. Solo si en escucha se pierde (es de cine, plano 2, 3,3 s) |
| 22 | `hatch_slam`, `tento_cough_*`, `tento_pant_loop` | | sin cambio | Dentro de referencias |

Para Fernando (escucha): que el crujido de la férula se note como textura y no como segundo paso; que la tos 02 del plano 2 se oiga igual de presente que la 01.

## T-073c — Sonidos posteriores a T-073b (Alfonso, 2026-12-15)
Solo medición (ffmpeg `ebur128=peak=true` + `volumedetect`) y lectura de `audio.gd` y `cine_shots.json > sfx_level_db`. Nada tocado. `~` = RMS medio (fichero < 0,4 s útiles). Bus SFX 0 dB en todos.

| Sonido | Dur (s) | I / ~RMS (LUFS) | TP (dBFS) | Reproductor | dB | Ef (LUFS) | Pico ef. (dBFS) |
|---|---|---|---|---|---|---|---|
| cane_slam_01 | 0,55 | -21,3 | -4,2 | `VictoryHit` (`victory_hit_dbs[0]`) | -6 | -27,3 | -10,2 |
| cane_slam_02 | 0,55 | -20,2 | -1,7 | `VictoryHit` (`victory_hit_dbs[1]`) | -3 | **-23,2** | -4,7 |
| selector_flicker_01 / 02 / 03 | <0,4 | ~-22,7 / -23,7 / -22,4 | -1,6 / -1,5 / -2,0 | `SelectorFlicker` (`flicker_db`) | -4 | ~-26,7 / -27,7 / -26,4 (media -26,9) | -5,6 a -6,0 |
| (ref) probe_tap | 0,06 | ~-18,0 | -0,9 | `probe_hit_db` | -3 | ~-21,0 | -3,9 |
| tento_cough_01 | 0,46 | -15,3 | -1,8 | `TentoCough` (`cough_db`, partida) y pool cine (`sfx_level_db`) | -12 / -12 | -27,3 | -13,8 |
| tento_cough_02 (solo cine s02) | 0,40 | ~-19,8 | -1,3 | pool cine | -12 | ~-31,8 | -13,3 |
| tento_cough_03 | 0,50 | -16,8 | -1,8 | `TentoCough` y pool cine (d03) | -12 / -12 | -28,8 | -13,8 |

Disparo de las toses por marca (`defeat_cough` del clip `defeat_loop`, T-037.A14r): cambia el cuándo, no el nivel. dB iguales que en T-073b (-12 en `cough_db` y en `sfx_level_db`).

### Comprobación contra referencias
| Regla | Resultado | Veredicto |
|---|---|---|
| Parpadeo ~5 dB bajo el tap | -26,9 frente a -21,0: **5,9 dB** (frente a -18 sin ajuste de #6, 8,9 dB). Rango 5,4 a 6,7 según clip | OK |
| Golpe 02 sobre el 01 | 02 -23,2 frente a 01 -27,3: **+4,1 dB** de nivel efectivo; +5,5 dB de pico efectivo (-4,7 / -10,2) | OK |
| Nada sobre -16 LUFS efectivos | Máximo nuevo: cane_slam_02 -23,2. Todo con TP ≤ -1,3 y pico efectivo ≤ -4,7 | OK |
| Tos 01/03 a la par; 02 | 01 -27,3 / 03 -28,8 / 02 ~-31,8 (3-4 dB bajo, ya anotado en #21) | OK, #21 sigue pendiente de escucha |

### Ajustes propuestos
Ninguno nuevo. Todo dentro de referencias. #21 (tos 02 a -10) sigue condicionado a la escucha.
Nota: `step_splint_db` ya está en -14,5 en `audio.gd` (#20 aplicado). Para Fernando (escucha): que el golpe 01 no se pierda entre pasos (-27,3 frente a bad -29,7: solo 2,4 dB sobre ellos) y que el parpadeo se note como chispa sin tapar el tap.
