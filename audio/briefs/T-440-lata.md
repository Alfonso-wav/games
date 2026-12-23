# T-440 — Foley de la lata 0417 (lata de conserva oxidada, abierta con abrelatas)

**Autor:** sound-designer (Haiku 5.5, carril Audio). **Brief de origen:** `art/briefs/T-391-can_0417.md`. **Modo:** desarrollo.
**Integración:** gameplay-programmer, tras T-391 (no cableado aquí).

## Lista de audio

| Nombre (OGG) | Evento que lo dispara | Duración | Carácter | Bucle | Prioridad |
|---|---|---|---|---|---|
| `can_0417_lid_creak_01/02/03` | Tapa doblada 95–100° que se flexiona o se mueve sobre la bisagra | 0,6 / 0,9 / 1,1 s | Chirrido corto, metal oxidado; 01 arranca con cola muda y el chirrido a 0,15 s | No | Media |
| `can_0417_rattle_01/02/03` | Lata colgada del gancho por el asa de alambre, balanceo o contacto | 1,7 / 1,8 / 1,4 s | Traqueteo de chapa vacía y alambre, ticks dispersos que se apagan | No | Media |
| `can_0417_set_down_01/02/03` | Lata vacía que se deja sobre la superficie | 0,35 s (los tres) | Golpe seco y hueco, sin anillo; cola de 0,15–0,2 s y después silencio | No | Alta |

Fuentes WAV en `audio/source/sfx/can_0417_*.wav` (24 bit, 44,1 kHz). Sidecars de procedencia `can_0417_*.json` junto a cada WAV. Candidatos crudos en `audio/source/_generated/can_0417_*_raw_v#.wav` (no van al repo).

Prompts (`generate_audio` sfx, `variations=3`, cfg 1, steps 8):
- Chirrido: fuente «rusted tin can lid hinge, bent lid tab»; acción «one short creak as the bent lid is flexed»; material «oxidized thin tin plate, rough, dull, gritty metallic rasp»; espacio «small dark room, close-up, dry».
- Traqueteo: fuente «empty rusted tin can hanging from a thin wire handle»; acción «light rattle as the loose tin plate and the wire handle knock»; material «hollow thin tin, iron wire, dull clinks, no bright ring»; espacio igual.
- Golpe: fuente «empty opened tin can set down on a hard surface»; acción «single dry thud, one hollow knock with a tiny rattle after it»; material «thin tin plate, hollow, dull knock»; espacio «small dark room, wooden table, dry».

## Procesado

1. Recorte por candidato (tabla de candidatos abajo), fade in 3 ms y fade out 30 ms.
2. Ganancia fija para pico WAV de **−1,5 dBFS** (`volumedetect` + `volume=`).
3. OGG `libvorbis` q6, 44,1 kHz, en `game/assets/audio/sfx/can_0417_*.ogg`.
4. Medidas sobre el OGG publicado (L-156): true peak y LUFS con `apad=pad_dur=2` + `ebur128=peak=true` (L-176).

Candidatos elegidos (medición de `silencedetect` −45 dB y `volumedetect` por franjas de 0,1 s; sin escucha):

| Final | Crudo | Recorte | Motivo |
|---|---|---|---|
| lid_creak_01 | v2 | 0,6–1,2 s del crudo | Chirrido de pico a 0,7–0,9 s; 0–0,6 s es cola muda (−30 dB), no se usa |
| lid_creak_02 | v1 | 0–0,9 s | Dos ráfagas (0,06–0,22 s y 0,55–0,82 s) |
| lid_creak_03 | v3 | 0–1,1 s | Tres ráfagas, cola limpia; el crudo sigue a 1,2 s |
| rattle_01 | v1 | 0–1,7 s | Ticks repartidos, cola que cae a 1,65 s |
| rattle_02 | v2 | 0–1,8 s | Traqueteo sostenido, el más alto |
| rattle_03 | v3 | 0–1,4 s | Silencio de 0,44 s al final; se corta antes |
| set_down_01 | v2 | 0–0,35 s | Golpe en 0 s, silencio desde 0,19 s |
| set_down_02 | v3 | 0–0,35 s | Golpe en 0 s y tic de 0,25 s |
| set_down_03 | v1 | 0–0,35 s | Golpe en 0 s, silencio desde 0,15 s |

## Tabla de niveles (OGG publicado, medida T-436)

Medida: `ebur128` con `apad=pad_dur=2`. Referencia: `flag_whoosh` −19,8 LUFS (media del grupo −19,9), pico OGG −1,7 dBFS.

| Fichero | Duración (s) | LUFS integrado | Pico OGG (dBTP) | Diff. vs whoosh (LU) | Estado |
|---|---|---|---|---|---|
| can_0417_lid_creak_01 | 0,60 | −23,1 | −1,5 | −3,3 | OK en pico. Bajo en LUFS (ver nota) |
| can_0417_lid_creak_02 | 0,90 | −25,0 | −1,4 | −5,2 | OK en pico. Bajo en LUFS (ver nota) |
| can_0417_lid_creak_03 | 1,10 | −24,4 | −1,5 | −4,6 | OK en pico. Bajo en LUFS (ver nota) |
| can_0417_rattle_01 | 1,70 | −23,4 | −1,4 | −3,6 | OK en pico. Bajo en LUFS (ver nota) |
| can_0417_rattle_02 | 1,80 | −19,9 | −1,6 | 0,0 | OK, igual que el whoosh |
| can_0417_rattle_03 | 1,40 | −21,1 | −1,4 | −1,2 | OK, un poco por debajo |
| can_0417_set_down_01 | 0,35 | −22,7 | −1,4 | −2,8 | OK en pico. Bajo en LUFS (ver nota) |
| can_0417_set_down_02 | 0,35 | −20,2 | −1,4 | −0,3 | OK, un poco por debajo |
| can_0417_set_down_03 | 0,35 | −22,0 | −1,4 | −2,1 | OK en pico. Bajo en LUFS (ver nota) |

**Criterio:** pico OGG ≤ −1 dBFS (cumple los nueve; el máximo es −1,4 dBTP y el mínimo −1,6) y nivel parecido a `flag_whoosh`, un poco por debajo.

**Nota sobre LUFS:** con pico ≤ −1 dBFS, los sonidos cortos y de transitorio no llegan a −20 LUFS sin limitador. Los 0,35–1,1 s con crestas de 15 a 25 dB quedan entre −22 y −25. Los que llegan a −19,9 y −20,2 son los de cuerpo más denso (rattle_02, set_down_02). No se ha usado limitador para no aplastar el golpe (hiperrealismo: el transitorio es lo que se oye). Los dB que faltan se ponen en el reproductor (`volume_db`) al cablear, como con `tento_flag_strap_*` en T-436. Propuesta para el integrador: +3 dB en `lid_creak_*` y +2 dB en `set_down_01/03`, a validar en partida con el CEO. Los ficheros de 0,35 s usan `apad` de 2 s, pero el criterio L-134 pide 0,41 s para una ventana equivalente exacta: la cifra de `set_down_*` es indicativa.

## Pendiente

- **Escucha:** nada escuchado. Los candidatos son por medición (sin escucha). Lo valida el CEO in-game.
- **Godot (L-193 y ejecución):** los `.ogg` nuevos en `game/assets/audio/sfx/` necesitan `scan`/`.import` del editor antes de cargarse (`ResourceLoader.exists` falla sin `.import`). El editor lo usa Miriam: no lo he abierto. Pendiente: hacer `filesystem_manage scan` o `reimport` de los nueve `can_0417_*.ogg` cuando el editor esté libre.
- **Cableado:** nada cableado en el juego (`audio.gd`, escenas y `tento_can_scene.gd` sin tocar). Integra gameplay-programmer después de T-391.
- **Ganancia de reproducción:** ver nota de LUFS.
