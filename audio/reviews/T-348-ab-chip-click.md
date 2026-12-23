# T-348 — Escucha A/B de orox_chip_click (nivel)

Fichero: `audio/reviews/T-348-ab-chip-click.wav` (7,80 s, 44,1 kHz, 24 bit, estéreo).
Fuentes: los OGG publicados en `game/assets/audio/sfx/` (orox_chip_take, orox_chip_fit, orox_chip_click), decodificados tal cual suenan en el juego. No se ha generado audio nuevo ni se ha tocado `game/`.

## Qué cambia entre tomas

Solo el clic sube de nivel. Take y encaje se quedan a +0 dB en las tres tomas, igual que en el juego (el ajuste de T-346 va solo a `orox_chip_click`).

## Reconstrucción de la secuencia

Tiempos del gesto según `game/scripts/mole/orox_chip_gesture.gd` (30 fps):
- take en el frame 8 del clip de take: 0,267 s.
- encaje (fit) en el frame 12 del clip de montaje: 0,900 s.
- clic en el frame 13 del mismo clip: 0,933 s.

Supuesto: el clip de montaje empieza cuando acaba el de take (15 frames, 0,5 s). El intervalo take→encaje depende del juego y se puede ajustar si Fernando lo sabe mejor.

## Orden de las tomas

| Toma | Inicio en el WAV | Fin | Ganancia del clic | Pico muestra | Pico real | LUFS integrado |
|---|---|---|---|---|---|---|
| 1 | 0,000 s | 1,933 s | +0 dB | −11,9 dBFS | −11,8 dBTP | −30,0 LUFS |
| silencio 1 s | 1,933 s | 2,933 s | | | | |
| 2 | 2,933 s | 4,866 s | +4 dB | −8,1 dBFS | −7,8 dBTP | −29,5 LUFS |
| silencio 1 s | 4,866 s | 5,866 s | | | | |
| 3 | 5,866 s | 7,800 s | +8 dB | −4,1 dBFS | −3,7 dBTP | −28,5 LUFS |

Sin recorte: el pico más alto del fichero es −3,7 dBTP.

Referencia de cada fuente sola, a +0 dB (LUFS con apad de 2 s, pico real):
- orox_chip_take: −32,3 LUFS, −12,1 dBFS.
- orox_chip_fit: −28,2 LUFS, −11,8 dBFS.
- orox_chip_click: −38,0 LUFS, −11,7 dBFS.

El clic sale 6,3 LU por debajo del take y 9,8 LU por debajo del encaje con el mismo pico. Es el efecto de L-291: un transitorio de 0,1 s no se mide bien con BS.1770. El oído manda aquí, no el LUFS. En la toma 2 y la toma 3, el LUFS sube poco porque el take y el encaje, que siguen a +0, dominan la medida integrada.
