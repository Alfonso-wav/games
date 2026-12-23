# Catálogo de audio — «Sondeo» (MVP, T-010)

Generado con Stable Audio 3 (audio-studio), modelo medium. Brief: `audio/briefs/T-010-audio.md`.
Fuentes WAV 44,1 kHz en `audio/source/`; OGG en `game/assets/audio/`.
Las tomas brutas y sus `.json` (prompt, seed) están en `audio/source/_generated/`.
Normalización SFX: pico −1 dBFS. Música: −16 LUFS con pico −1 dBFS.

| Nombre | Evento | Duración | Bucle | Seed (toma elegida) | Prompt (inglés) | Descripción |
|---|---|---|---|---|---|---|
| `footstep_dirt_01` | Paso del topo sobre la losa (variación 1) | 1,15 s | No | 342087123 | Single cartoon footstep on a packed-dirt stone slab, soft and dry. | Paso blando de tierra y piedra, seco y de juguete. |
| `footstep_dirt_02` | Paso (variación 2) | 0,85 s | No | 342087124 | (mismo prompt) | Paso más corto y algo más apagado. |
| `footstep_dirt_03` | Paso (variación 3) | 0,94 s | No | 342087125 | (mismo prompt) | Paso con más peso y un poco de grano. |
| `probe_tap` | Sondeo: la vara toca la losa | 0,06 s | No | 7430482 | Wooden probing stick taps a stone slab once, crisp cartoon knock. | Golpe seco de madera sobre piedra. **Muy corto: revisar en el juego.** |
| `tile_reveal` | Losa que se abre | 1,17 s | No | 907598780 | Stone tile lifts open with a gritty scrape and a small wooden clack. | Roce de piedra y clac de madera al asentarse. |
| `cascade_reveal` | Apertura en cascada | 2,44 s | No | 179095814 | A chain of stone slabs opens in sequence with gritty scrapes and small wooden clacks. | Varias losas en cadena, más amplio que `tile_reveal`. |
| `flag_plant` | Plantar bandera | 0,78 s | No | 807597908 | Small wooden flag stuck into soft dirt with a light earthy tick. | Palito que se hunde en tierra blanda, con un tic. |
| `flag_remove` | Quitar bandera | 0,40 s | No | 1337899643 | Small wooden flag pulled out of soft dirt with a soft pop. | Palito que sale de la tierra con un pop blando. |
| `target_tick` | Cambio de losa objetivo | 0,06 s | No | 1911663757 | Very quiet wooden tick, a subtle target-change cue. | Tic de madera casi inaudible. **Muy corto: revisar en el juego.** |
| `blocked_tap` | Acción bloqueada (bandera o losa abierta) | 0,18 s | No | 639066518 | Short dull wooden bonk signalling a blocked action. | Golpe apagado y corto, de rechazo. |
| `mine_explosion` | Derrota: estallido de la mina | 2,73 s | No | 1703698803 | Exaggerated comic cartoon explosion with a playful pop, soil clumps falling afterwards. | Pop cómico y blando, con tierra que cae al final. Sin daño. |
| `win_jingle` | Victoria | 3,32 s | No | 1665350032 | Short cheerful toy-like fanfare with a bright glockenspiel melody, light wooden percussion and a music-box sparkle. | Fanfarria corta de caja de música y xilófono. Se guarda en `sfx/` por ser un sting. |
| `lose_sting` | Derrota (tras la explosión) | 1,82 s | No | 1082713741 | Short sad-but-funny toy music-box motif with a soft descending woodwind figure and a gentle deflating xylophone tail. | Motivo descendente de juguete, sin dramatismo. Se guarda en `sfx/`. |
| `ui_click` | Botón de interfaz | 0,17 s | No | 2080866392 | Crisp small wooden UI click. | Clic de madera pequeño y limpio. |
| `music_field_loop` | Música ambiente de la partida | 68,1 s | Sí (cruce 1,5 s) | 967208512 (toma base) | Calm, playful instrumental background track with soft marimba and pizzicato strings over a gentle wooden percussion pulse, subtle low tremolo strings adding quiet suspense, warm and tidy diorama mood, steady rhythm with no big build-ups. (BPM 96; negativo: vocals, singing, drums with heavy hits, sudden crescendo, loud brass) | Instrumental tranquilo: marimba y pizzicato sobre una pulsación de madera, con cuerdas en trémolo grave que dan tensión suave. |

## Notas de calidad

- **Selección sin escucha.** El agente no puede reproducir audio. Las variaciones se eligieron por métricas (pico,
  duración y silencios), no por escucha. Hay que revisar auditivamente antes de dar el visto bueno.
- **Música.** La toma base (`music_field_loop_v1`) tenía 2,4 s de silencio al final y pausas de 0,8 s cada 5 s.
  Se rellenaron cuatro huecos con inpaint (seeds 1270685490, 1863282660, 2105230580, 919654351). Las pausas
  de unos 0,4 s que quedan se toman como respiraciones de la pulsación. Se recortó la cola a 69,6 s.
- **Clips muy cortos.** `probe_tap` y `target_tick` duran unos 60 ms tras el recorte de silencio. Si en el juego
  se oyen demasiado secos, conviene alargar la generación o aplicar un tail corto.
- **Tomas descartadas.** Se generaron segundas variaciones de `probe_tap`, `tile_reveal`, `cascade_reveal`,
  `mine_explosion`, `footstep_dirt` (v2 y v3 se usan), `music_field_loop` v2 (15 silencios, descartada).
  Quedan en `_generated/`.
- **Sin integrar.** Ninguno de estos clips está aún en escenas ni en el proyecto Godot. Eso viene después.
