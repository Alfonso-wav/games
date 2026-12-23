# T-628.7b · Hoja de sonido del paseo de Tento (v2, 77 s)

Autor: Alfonso (sound-designer) · 2026-12-22 · corrección tras revisión del Productor
Fuentes: `art/briefs/T-628_paseo_tento.md` (planos, líneas 35–42; silencios, línea 184; sonido, líneas 176–184) · `game/data/cinematics/house_walk.json` (manda en tiempos y eventos) · `game/scripts/cinematics/house_walk_timeline.gd` (genera los pasos).
Fuera de alcance: no se ha generado audio, no se ha tocado `game/`, no se ha abierto Godot.

## Reglas de la hoja

- Tiempos en segundos del vídeo de 77 s. Coma decimal.
- **Fuente de cableado de los pasos:** los `cues` ({t, id, position, shot}) que `house_walk_timeline.gd` calcula en ejecución. Las horas de la tabla B son **orientativas** (simulación en Python, ±0,1 s). Quien cablea usa el array `cues`.
- **Fade-out** = bajada a -80 dB y parada del reproductor. Un fade «a 0 dB» es un nivel pleno, no una salida.
- Volúmenes: **partida** de `volume_db`. La última palabra de niveles es la revisión in-game del CEO.
- Bus: `Ambience` para viento, vapor, reloj y cama de sala (bus 4). `SFX` para pasos, crujidos, vara, puerta, bombilla (bus 2).
- Volumen por archivo: `AudioStreamRandomizer` no tiene dB por clip (L-338). Los crujidos 01/02 (-10) y 03 (-9) van en reproductores separados, o se iguala la partida a -10.
- Plantas: planos 1–2 y 3 (recorrido B) en planta baja, z 0,6. Plano 4 (dormitorio) en planta alta, z 3,9.

## Tabla A · Eventos sonoros no de paso (cronológica)

| t (s) | Evento / cue | Fichero | Volumen | Bus | Posición | Fade / corte |
|---|---|---|---|---|---|---|
| 0,00 | Exterior: viento | `house_wind_night_loop.ogg` | -12 dB | Ambience | 2D | entrada 0,5 s |
| 0,04–12,79 | Pasos exteriores de la llegada | ver tabla B | pasos -6 dB, vara -8 dB | SFX | 3D (pos. actor + offset) | — |
| 13,00 | Entra a la casa: el viento pasa de golpe a oírse sordo desde dentro (brief, l. 183) | `house_wind_night_loop.ogg` (segunda instancia, interior) | -20 dB | Ambience | 2D | corte de golpe, sin fade |
| 14,04 | Golpe de vara en el umbral (`probe`) | `probe_tap.ogg` | -6 dB | SFX | 3D (offset `probe_tap` -0,505 / 0,727) | — |
| 14,10 | **Silencio a propósito 14,1–15,1 (brief, l. 184):** se paran todos los reproductores, viento incluido | — | — | todos | — | parada dura en 14,10 |
| 15,10 | Puerta principal se abre (`door_open_started`) | `hinge_rust.ogg` (2,0 s) | -6 dB | SFX | 3D en `Door_Main` | 15,10–17,10, sin fade |
| 15,10 | Reentrada del viento con la puerta abierta | `house_wind_night_loop.ogg` | -24 dB en 15,10, rampa lineal a -16 dB en 17,10; se mantiene -16 hasta 68,0 | Ambience | 2D | rampa 2,0 s |
| 15,10 | Cama de sala del recibidor | `room_ambience.ogg` | -24 dB | Ambience | 2D | entrada 0,5 s |
| 15,10 | Vapor de tubería (recibidor) | `house_steam_pipe_loop.ogg` | -26 dB | Ambience | 2D | entrada 0,5 s |
| 19,00 | El tictac asoma en el recibidor (brief, l. 183) | `house_clock_tick_loop.ogg` | -30 dB en 19,0, rampa a -24 dB en 24,8 | Ambience | 2D | entrada 0,5 s |
| 24,80 | **Cruce 1, recibidor → estudio** (brief ~24,8). El tictac «llena» el estudio | `house_clock_tick_loop.ogg`: rampa a -16 dB en 24,8–26,0 · `house_steam_pipe_loop.ogg`: -26 → -22 dB · `room_ambience.ogg`: -24 dB sin cambio | — | Ambience | 2D | cambio de nivel en 0,6 s |
| 41,00 | **Cruce 2, estudio → recibidor** (brief ~41,0). El tictac **se queda atrás** en el estudio | `house_clock_tick_loop.ogg`: -16 → -80 dB, fade-out 41,0–44,0 y parada en 44,0 · `house_steam_pipe_loop.ogg`: -22 → -26 dB · `room_ambience.ogg`: -24 dB | — | Ambience | 2D | fade del reloj 3,0 s |
| 51,60 | Tento entra en el hueco de la torre (brief, l. 39). **Sin cambio de ambiente**: el hueco es planta baja, no hay peldaños en cámara | — | — | — | — | — |
| 52,50 | **Corte de plano 3 → 4a.** No es cruce de ambiente. Los pasos del pasillo se oyen antes que Tento (brief, l. 183) | — | — | — | — | corte de imagen |
| 55,20 | **Cruce 3, pasillo → dormitorio** (brief ~55,2) | `room_ambience.ogg`: -24 → -26 dB en 0,6 s · `house_steam_pipe_loop.ogg`: -26 dB sin cambio | — | Ambience | 2D | cambio de nivel 0,6 s |
| 61,50 | La bombilla empieza a parpadear (`bulb_flicker_started`, 1,5 s) | `neon_flicker.ogg` (1,4 s, una vez) | -8 dB | SFX | 3D (pos. bombilla, pendiente) | sin fade |
| 61,50 | El vapor se apaga (brief: «solo el viento» en 63,0) | `house_steam_pipe_loop.ogg` | -26 → -80 dB | Ambience | 2D | fade-out 1,5 s (61,5–63,0), parada en 63,0 |
| 63,00 | **La bombilla muere** (`bulb_died`) | `relay_click.ogg` (0,45 s) | -6 dB | SFX | 3D (pos. bombilla) | sin fade |
| 63,00 | La cama de sala se apaga: a partir de aquí, solo viento (brief, l. 184) | `room_ambience.ogg` | -26 → -80 dB | Ambience | 2D | fade-out 0,3 s (63,0–63,3), parada en 63,3 |
| 63,00–68,00 | **Silencio a propósito, salvo el viento.** Única capa: `house_wind_night_loop.ogg` a -16 dB | `house_wind_night_loop.ogg` | -16 dB | Ambience | 2D | sin cambio |
| 68,00 | **Corte a exterior (plano 5).** El viento pasa a exterior | `house_wind_night_loop.ogg` | -16 → -12 dB | Ambience | 2D | cruce 0,3 s |
| 68,40 | Puerta principal se cierra (`door_close_started`) | `hinge_rust.ogg` recortado a 0–1,6 s (1,6 s: 68,4–70,0) | -6 dB | SFX | 3D en `Door_Main` | fade-out 0,2 s al final |
| 70,00 | Puerta cerrada: portazo (`door_closed`) | `house_door_slam_heavy.ogg` (1,80 s) | -4 dB | SFX | 3D en `Door_Main` | sin fade |
| 71,50 | Se apaga la ventana del recibidor (`window_dark`, planos 1 y 5) | — | — | — | — | **silencio a propósito** |
| 73,00 | Se apaga la ventana sur de la planta alta (`window_dark`) | — | — | — | — | **silencio a propósito** |
| 75,00 | Se apaga la torre (`window_dark`). **Corte: nada** (brief, l. 184) | `house_wind_night_loop.ogg` | -12 dB → -80 dB | Ambience | 2D | **parada dura en 75,00** |
| 75,00–77,00 | **Silencio a propósito** (cola negra incluida) | — | — | todos | — | — |
| 77,00 | Fin | — | — | — | — | — |

Notas de la tabla A:
- **Silencio de 14,1 a 15,1:** el brief lo define como silencio sin excepciones (en 63,0 sí lo excluye: «solo el viento»). Por eso el viento calla también aquí. La reentrada es la de la fila 15,10: nivel -24 dB, rampa a -16 dB en 2,0 s.
- **Ventanas 71,5 / 73,0:** son eventos de luz, sin sonido (el brief no pide ninguno).
- **Silencios de pasos:** 31,87–36,40 (estudio, `idle_limp`) y 57,29–68,00 (dormitorio, `idle_limp`). Ninguna huella suena ahí. El reloj y la cama siguen en el estudio hasta 41,0.
- **Cama de sala:** un solo archivo (`room_ambience.ogg`, 23,5 s) sirve a recibidor, estudio, pasillo y dormitorio. Los cruces cambian solo su nivel y las capas de vapor y reloj. No hay cama distinta por habitación (ver «Faltan»).

## Tabla B · Pasos y vara (cue por ciclo, orientativa)

La fuente de cableado son los `cues` de `house_walk_timeline.gd`. Las horas de esta tabla son una estimación de su regla sobre la polilínea sin suavizar (±0,1 s). Cada ciclo es un paso de marcha coja: vara (`cane_strike`), pie malo (`footstep_bad`), pie bueno (`footstep_good`) y arrastre (`footstep_drag`). Los sonidos rotan entre los archivos 01/02/03 de cada tipo.

Tramo 0–13 s · exterior · `walk_limp` (paso 0,85 s) · pasos -6 dB, vara -8 dB, sin crujido

| Ciclo | Vara | Malo | Bueno | Arrastre |
|---|---|---|---|---|
| 1 | — | 0,04 | 0,34 | 0,38 |
| 2 | 0,85 | 0,89 | 1,19 | 1,23 |
| 3 | 1,70 | 1,74 | 2,04 | 2,08 |
| 4 | 2,55 | 2,59 | 2,89 | 2,93 |
| 5 | 3,40 | 3,44 | 3,74 | 3,78 |
| 6 | 4,25 | 4,29 | 4,59 | 4,63 |
| 7 | 5,10 | 5,14 | 5,44 | 5,48 |
| 8 | 5,95 | 5,99 | 6,29 | 6,33 |
| 9 | 6,80 | 6,84 | 7,14 | 7,18 |
| 10 | 7,65 | 7,69 | 7,99 | 8,03 |
| 11 | 8,50 | 8,54 | 8,84 | 8,88 |
| 12 | 9,35 | 9,39 | 9,69 | 9,73 |
| 13 | 10,20 | 10,24 | 10,54 | 10,58 |
| 14 | 11,05 | 11,09 | 11,39 | 11,43 |
| 15 | 11,89 | 11,94 | 12,23 | 12,28 |
| 16 | 12,75 | 12,79 | (tras 13,0: no se emite) | (no se emite) |

Tramo A 17,3–31,9 · recibidor (17,3–24,8) y estudio (24,8–31,9) · `walk_limp_slow` (paso 1,0 s) · pasos -8 dB en interior, vara -10 dB

| Ciclo | Vara | Malo | Bueno | Arrastre | Capa de crujido |
|---|---|---|---|---|---|
| 1 | 17,77 | 17,83 | 18,20 | 18,23 | `creak_01` -10 dB (recibidor) |
| 2 | 18,77 | 18,83 | 19,20 | 19,23 | — |
| 3 | 19,77 | 19,83 | 20,20 | 20,23 | `creak_01` -10 dB |
| 4 | 20,77 | 20,83 | 21,20 | 21,23 | — |
| 5 | 21,77 | 21,83 | 22,20 | 22,23 | `creak_01` -10 dB |
| 6 | 22,77 | 22,83 | 23,20 | 23,23 | — |
| 7 | 23,77 | 23,83 | 24,20 | 24,23 | `creak_01` -10 dB (último del recibidor) |
| 8 | 24,77 | 24,83 | 25,20 | 25,23 | `creak_02` -10 dB (entrada al estudio) |
| 9 | 25,77 | 25,83 | 26,20 | 26,23 | — |
| 10 | 26,77 | 26,83 | 27,20 | 27,23 | `creak_02` -10 dB |
| 11 | 27,77 | 27,83 | 28,20 | 28,23 | — |
| 12 | 28,77 | 28,83 | 29,20 | 29,23 | — |
| 13 | 29,77 | 29,83 | 30,20 | 30,23 | — |
| 14 | 30,77 | 30,83 | 31,20 | 31,23 | — |
| 15 | 31,77 | 31,83 | (tras 31,87: no se emite) | (no se emite) | — |

Quieto en el estudio 31,87–36,40 (`idle_limp`): sin pasos.

Tramo B 36,4–52,0 · estudio (36,4–41,0), recibidor (41,0–51,6) y hueco de la torre en planta baja (51,6–52,0) · `walk_limp_slow` · pasos -8 dB, vara -10 dB. Sin peldaño en cámara.

| Ciclo | Vara | Malo | Bueno | Arrastre | Capa de crujido |
|---|---|---|---|---|---|
| 1 | 36,56 | 36,64 | 37,01 | 37,04 | `creak_02` -10 dB (estudio) |
| 2 | 37,58 | 37,64 | 38,01 | 38,04 | — |
| 3 | 38,58 | 38,64 | 39,01 | 39,04 | `creak_02` -10 dB |
| 4 | 39,58 | 39,64 | 40,01 | 40,04 | — |
| 5 | 40,58 | 40,64 | 41,01 | 41,04 | `creak_02` -10 dB (último del estudio; cruce 2 en 41,0) |
| 6 | 41,58 | 41,64 | 42,01 | 42,04 | `creak_03` -9 dB (recibidor) |
| 7 | 42,58 | 42,64 | 43,01 | 43,04 | — |
| 8 | 43,58 | 43,64 | 44,01 | 44,04 | `creak_03` -9 dB |
| 9 | 44,58 | 44,64 | 45,01 | 45,04 | — |
| 10 | 45,58 | 45,64 | 46,01 | 46,04 | `creak_03` -9 dB |
| 11 | 46,58 | 46,64 | 47,01 | 47,04 | — |
| 12 | 47,58 | 47,64 | 48,01 | 48,04 | `creak_03` -9 dB |
| 13 | 48,58 | 48,64 | 49,01 | 49,04 | — |
| 14 | 49,58 | 49,64 | 50,01 | 50,04 | `creak_03` -9 dB |
| 15 | 50,58 | 50,64 | 51,01 | 51,04 | — |
| 16 | 51,58 | 51,64 | 52,01 | 52,04 | `creak_03` -9 dB (hasta el hueco de la torre) |

Tramo C 52,5–57,3 · pasillo (52,5–55,2, sin cámara) y dormitorio (55,2–57,3), planta alta · `walk_limp_slow` · pasos -8 dB, vara -10 dB

| Ciclo | Vara | Malo | Bueno | Arrastre | Capa de crujido |
|---|---|---|---|---|---|
| 1 | 52,76 | 52,82 | 53,19 | 53,22 | `creak_03` -9 dB (pasillo) |
| 2 | 53,76 | 53,82 | 54,19 | 54,22 | — |
| 3 | 54,76 | 54,82 | 55,19 | 55,22 | `creak_03` -9 dB (entra en el dormitorio ~55,2) |
| 4 | 55,76 | 55,82 | 56,19 | 56,22 | — |
| 5 | 56,76 | 56,82 | (rampa de parada: no se emite) | (no se emite) | `creak_03` -9 dB |

Quieto en el dormitorio 57,29–68,00 (`idle_limp`): sin pasos.

Notas de la tabla B:
- Los buenos y arrastres del último ciclo de cada tramo no se emiten: quedan tras el corte de plano (13,0 y 31,87) o en la rampa de parada (57,3). Es lo que hace el script.
- Los pasos de B siguen hasta 52,04, aunque el brief dice que Tento desaparece en el hueco hacia 51,6. El JSON lo mantiene visible hasta 52,4 (`visible: false`). Manda el JSON: se oyen los ciclos hasta 52,04.
- La vara suena en cada ciclo, no solo al final.

## Faltan

Todos los archivos citados existen en disco (verificado uno a uno en la fase anterior: 8 OGG nuevos y 9 existentes). Lo que falta es lo que la escena necesita y no está en la biblioteca:

1. **Chirrido de cierre de puerta distinto del de apertura.** Ahora se usa `hinge_rust.ogg`, recortado, en 68,4. Falta un cierre propio.
2. **Cama de sala por habitación.** Hay un solo `room_ambience.ogg` (23,5 s) para recibidor, estudio, pasillo y dormitorio. Los cruces cambian nivel y capas, no la cama. Si el CEO quiere una cama distinta por cuarto, habría que crearla.
3. **Costura de `room_ambience.ogg`.** No está medida como bucle. Interior dura 15,1–63,3 (~48 s), más de 2 vueltas del archivo. Hace falta comprobar la costura.
4. **Portazo grave de madera.** El brief lo pide como «por crear». Se usa `house_door_slam_heavy.ogg`, ya existente. Confirmar con el Productor que vale.
5. **Posición en escena de la bombilla y del reloj.** El JSON no las trae. Pendiente para `tech-artist`.

No falta: sonido para las ventanas (son silencio a propósito) ni pasos de escalera (no hay escalera en cámara).

## Verificado / supuesto

**Verificado con herramientas o leyendo fuentes:**
- Existencia en disco de los 17 archivos citados.
- Duraciones y picos publicados (`ffmpeg volumedetect`): los OGG nuevos tienen pico entre -1,4 y -1,5 dBFS. Los existentes van de -1,3 a -4,4 dBFS.
- Los buses existen en `default_bus_layout.tres`.
- Brief, líneas 35–42 (planos, cortes, cruces, silencios de planos), 183 (la casa por cuartos) y 184 (los tres silencios). Todo lo de la tabla A con horas del brief sale de ahí.
- Tiempos de puertas, bombilla, ventanas, cortes de cámara, sonda y `visible` leídos de `house_walk.json`.

**Supuesto (no verificado con Godot):**
- Cruce 1 (24,8): el brief dice 24,8. Mi estimación sobre la polilínea sin suavizar sale ~25,0. Se usa el del brief.
- Cruce 2 (41,0): el brief dice 41,0. Mi estimación sale ~41,3. Se usa el del brief.
- Cruce 3 (55,2): el brief dice 55,2. No lo he podido estimar con precisión.
- Las horas de pasos (tabla B) son una simulación de la regla del script (±0,1 s). Para ±1 fotograma, usar los `cues` del runtime.
- Volúmenes, rampas de 2,0 s para la reentrada, el fade de 3,0 s del reloj y el de 0,3 s de la cama son propuesta mía, no medidos.

## Discrepancias guion / datos (manda el dato)

1. **Portazo de 51 s (v1):** no existe en v2. El dato tiene cierre de puerta en 68,4–70,0 con portazo en 70,0.
2. **Bombilla de 43 s (v1):** ahora 61,5 (parpadeo) y 63,0 (muerte).
3. **Vara y silencio:** la sonda de 14,04 va antes del silencio del brief (14,1–15,1). Las horas de vara de la tabla B son estimadas, no leídas del runtime.
4. **Hueco de la torre:** el brief dice que lo traga hacia 51,6. El JSON lo mantiene visible hasta 52,4 y el corte es en 52,5. Manda el JSON.
5. **Atenuación 3D:** si los pasos van en `AudioStreamPlayer3D` con atenuación de distancia, el plano 1 (cámara lejana) puede quedar muy bajo. Propuesta: pasos de la cinemática en 2D, o fijar la atenuación. Pendiente de comprobar en escena.
6. **Ascenso a la planta alta:** no se ve en cámara. El corte de 52,5 lo cubre y no hay sonido de subida.

## Pendiente

- La escucha final es del CEO. Esta hoja verifica duración, pico y existencia, no oído.
- Ningún archivo nuevo se ha generado (encargo sin GPU).
- `gameplay-programmer` (T-628.4b): cablear desde los `cues` del runtime y validar ±1 fotograma. Esta hoja da los eventos y niveles.
- `tech-artist`: posición de bombilla y reloj en escena.
