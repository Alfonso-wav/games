# Brief de audio — T-010 · «Sondeo» (buscaminas 3D, MVP)

Fuente de tono: GDD §4 y §10 (`design/gdd/minesweeper3d/gdd.md`). Tono de juguete de madera,
tensión tranquila, explosión cómica. La spec T-003 no existe todavía: esta lista sigue la sección 10 del GDD.

| Nombre | Evento que lo dispara | Duración | Carácter | Bucle | Prioridad |
|---|---|---|---|---|---|
| `footstep_dirt_01` a `_03` | El personaje se mueve sobre una losa (paso alterno, variación aleatoria) | 0,6–0,9 s | Toc suave de tierra y piedra, seco | No | Alta |
| `probe_tap` | Sondear: la vara golpea la losa objetivo | 0,4–0,6 s | Golpe de madera sobre piedra, corto | No | Alta |
| `tile_reveal` | Una losa se abre (sondeo con número) | 0,8–1,2 s | Losa que se levanta con roce de piedra y clic de madera | No | Alta |
| `cascade_reveal` | Apertura en cascada (0 que abre vecinos) | 2,5–3,5 s | Varias losas que se abren en cadena, más amplio y encadenado | No | Alta |
| `flag_plant` | Plantar bandera | 0,4–0,6 s | Palito de madera hundido en tierra, con un tic | No | Media |
| `flag_remove` | Quitar bandera | 0,4–0,6 s | Palito que sale de la tierra con un pop blando | No | Media |
| `target_tick` | La losa objetivo cambia por giro del personaje | 0,1–0,2 s | Tic de madera muy bajo, casi imperceptible | No | Baja |
| `blocked_tap` | Sondear una losa con bandera o ya abierta | 0,2–0,3 s | Toc apagado y corto, de «no» | No | Media |
| `mine_explosion` | Derrota: mina explota en la losa objetivo | 2,5–3 s | Cómica: «¡pof!», humo de colores, tierra que cae | No | Alta |
| `win_jingle` | Victoria | 2,5–3 s | Motivo corto de caja de música o xilófono, alegre | No | Alta |
| `lose_sting` | Derrota (tras la explosión) | 1,5–2 s | Motivo corto descendente, de juguete, sin dramatismo | No | Alta |
| `ui_click` | Pulsar un botón de UI (pausa, reinicio) | 0,1–0,2 s | Clic de madera pequeño | No | Media |
| `music_field_loop` | Música ambiente durante la partida | 60–90 s (se pide 72 s) | Instrumental, tranquila, con tensión suave | Sí | Alta |

**Notas de integración (para el integrador):**
- Los `footstep_*` se alternan y no se repiten dos veces seguidas.
- `cascade_reveal` reemplaza a `tile_reveal` cuando la apertura abre más de una losa.
- `mine_explosion` y `lose_sting` se encadenan: el sting empieza al final del estallido.
- La música se corta al ganar o perder (fade corto), no se reinicia por tablero nuevo.

**Formato:** fuentes WAV en `audio/source/sfx/` y `audio/source/music/`; OGG en
`game/assets/audio/sfx/` y `game/assets/audio/music/`. Pico máximo −1 dBFS en SFX.
Música normalizada a −16 LUFS y bucle sin cortes.
