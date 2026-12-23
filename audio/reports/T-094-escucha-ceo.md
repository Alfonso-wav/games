# T-094 — Guía de escucha para el CEO (T-049y-e)

Autor: Alfonso (sound designer). Fecha: 2026-12-15. Qué escuchar, dónde y qué debe sonar. Los niveles son los medidos (`T-094-sonoridad.md`) más los dB de código.
Cine: `--cine-force=defeat` o `--cine-force=victory` lanza solo ese final (T-078c). Partida: juego normal.

**1. J/L de los finales** (`cine_shots.json` > `defeat` d02, `victory` v04)
- Derrota d02 (negro): el murmullo sube dentro del negro antes de la imagen. Debe oírse como aplauso contenido, no como ruido de fondo.
- Victoria v04 (portazo `hatch_slam`, 1,5 s): la cola del golpe sigue 0,4 s sobre el negro. Debe oírse el arrastre después de que la imagen corte.

**2. Empalme del neón** (`neon_buzz_loop`, 7,7 s, sala L4 a 8 m)
- Caminar hasta el tubo de neón y quedarse junto a él durante 20 s. Debe sonar continuo, sin hueco ni clic cada 7,7 s.
- Si tropieza o se oye un corte: fallo de bucle (no de nivel). Reportar el segundo exacto.

**3. Respiración frente a murmullo** (`tento_breath_01/02`, `crowd_murmur_loop`)
- Cine s01 (negro, 4 s): murmullo a -10 dB con subida de 1 s. Debe sonar lejano.
- Cine d02 (negro, 2,5 s): la respiración entra a 2,0 s, por encima del murmullo, y se alterna 01/02. Debe sentirse cercana y no como un SFX más. Si suena baja, el problema es la ventana del pool (T-073 #4), no el fichero.

**4. Pasos con presión al máximo** (`footstep_good/bad/drag`, capas `amb_pressure_l1/l3`)
- Partida con presión al máximo (`board.json audio_pressure`, pressure 1,0). Caminar sobre losas buenas y malas.
- Debe oírse el paso (good -6 dB, bad -6 dB, drag -9 dB) sobre las capas l1 y l3. Si el paso desaparece bajo la presión, reportar la losa y el momento.

**5. `mast_plant_neon` / `mast_unflag_neon`**
- Partida, plantar y quitar una bandera con neón activo (`board.json audio.mast_sfx_neon` true). Comparar con `mast_plant` / `mast_unflag` sin neón (`mast_sfx_neon` false).
- Debe oírse el chirrido de neón encima del golpe sin tapar el golpe. Plantar debe sonar seco.

**6. `hatch_slam`**
- Cine victoria v04 (1,5 s): el portazo es de una sola pieza, sin loop. Debe sonar como golpe de metal pesado con cola corta.

**7. `cane_slam_01/02`** (`audio.gd`, golpe de bastón en partida)
- Golpear con bastón dos veces seguidas. 02 debe sonar algo más fuerte que 01 (+4 dB) sin clipar.

**8. Toses** (`tento_cough_01..03`)
- Cine s02_floor (1,3 s y 3,3 s) y d03_trunk. Deben sonar secas y humanas, sin ruido de cola.

**Cómo reportar:** para cada punto, responder OK, o FALLO con la escena, el segundo exacto y lo que se oye. Así Fernando ajusta en `audio.gd` o `cine_shots.json` sin reexportar.

**9. Frenazo de Tento** (`tento_brake_01..03`, `game/assets/audio/sfx/`; disparo en `mole.gd` vía `Audio.play_tento_brake`, T-529)
- Clips: `tento_brake_01.ogg`, `tento_brake_02.ogg`, `tento_brake_03.ogg` (0,5 s cada uno). El Randomizer elige uno sin repetir el anterior.
- Cuándo suena: en partida, al frenar en seco desde la marcha rápida (mantener Shift + W y soltar). A marcha lenta (W sola) o al soltar despacio no debe sonar. Tampoco al empezar el nivel ni tras una derrota o victoria.
- Qué escuchar:
  - Que no haya click en la cola: el final del clip debe caer en silencio, sin golpe seco al cortar.
  - `tento_brake_01` tiene ahora un fade exponencial de 150 ms (T-571, fase 2). Su cola queda más baja que la de 02 y 03: en las medidas del OGG publicado, la cola de los últimos 30 ms está a -91 dB en 01, frente a -73 dB en 02 y -68 dB en 03 (RMS). En pico la diferencia es mayor (-91 frente a -64 y -57 dB). Es el 30 dB de la nota de T-571, medido en pico; en RMS son unos 20 dB. Aceptado por el estudio: no reexportar para igualarla.
  - Nivel: 01 a -18,5 LUFS y 02/03 a -16,4 y -16,7 LUFS (con relleno de 2 s), pico OGG -4,1 / -1,9 / -3,3 dBFS. La diferencia de sonoridad es aceptada, no un fallo.
- Estado: pendiente de la revisión del CEO. Lo valida la decisión **D-076** (T-551, `production/decisiones.json`, estado pendiente). Hasta que el CEO responda, esta sección no está validada.
- Nota de ficheros: el `tento_brake_01.json` aún describe el fade de 60 ms (T-544). Está sin actualizar; el fade real de 150 ms figura en la libreta y en T-571. Los clips 02 y 03 no tienen sidecar en `sfx/`.

Libreta: Alfonso (sound-designer) lo registra en `libretas/sound-designer.md`.
