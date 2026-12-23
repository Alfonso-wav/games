# T-372 — Auditoría de audio: Tento (protagonista) y restos de Orox

Autor: Alfonso (sound-designer). Fecha: 2026-12-17. Modo desarrollo. Sin generación de audio, sin tocar Godot.
Contexto: el CEO descarta a Orox y vuelve Tento, el topo, como protagonista (T-365). El ticker «CUOTAS SUJETAS A TOS» (`ui_text.json`, `crt_ticker_17`) pide tos de Tento.

## 1. Sonidos ligados a Orox

Orox ya no es protagonista. Los clips siguen en `game/assets/audio/sfx/` y en el código. Se separan los que
Tento puede heredar de los que sobran.

| Clip | Ruta del juego | Fuente | Estado | Uso actual | Decisión |
|---|---|---|---|---|---|
| `orox_eye_crackle_01` | `game/assets/audio/sfx/orox/orox_eye_crackle_01.ogg` | `audio/source/sfx/orox/orox_eye_crackle_01.wav` (+ `_cut.wav`) | Existe | `Audio.play_orox_eye_crackle()`; lo llama `orox_eye_controller.gd::_play_crackle` y `end_director.gd:259` | Chisporroteo de los ojos. Si los ojos neón son de Tento (T-341 y T-365 dicen que Tento conserva el brillo), se reutiliza tal cual. Renombrar a `eye_crackle_01` solo tras decidir. |
| `orox_eye_hum_01` / `_02` | `.../sfx/orox/` | `audio/source/sfx/orox/` | Existe | Zumbido de los ojos (`hum_player`, `hum_layer_player`) | Igual que el crackle: ligado al brillo de los ojos, reutilizable. |
| `orox_eye_tic_01..03` | `game/assets/audio/sfx/` | `audio/source/sfx/orox/orox_eye_tic_0x.wav` | Existe | Tic del ojo (`_orox_eye_tic_player`) | Reutilizable si el tic de ojos sigue en Tento. |
| `orox_eye_blink_01` | `.../sfx/orox/` | — | Existe, sin referencia directa vista | Parpadeo | Revisar si queda huérfano. |
| `orox_step_walk_01..04`, `orox_step_run_01..04`, `orox_step_wet_01` | `.../sfx/orox/` | — | Existen | Pasos de Orox (`_orox_step_players`) | **Sobran.** Tento usa `footstep_good/bad/drag/dirt`. Retirar o archivar tras decisión. |
| `orox_palm_press_01`, `orox_palm_pulse_01`, `orox_palm_lift_01` | `.../sfx/orox/` | — | Existen | Palma de Orox (`_palm_players`) | **Sobran** salvo que la palma pase a otro personaje. |
| `orox_cloth_rustle_01`, `orox_suit_rustle_01/02`, `orox_hood_drop_01` | `.../sfx/orox/` | `audio/source/sfx/orox/` | Existen | Ropa de Orox (capucha, traje) | **Sobran.** Tento no lleva capucha ni traje (revisar con el diseño de Tento). |
| `orox_chip_take`, `orox_chip_fit`, `orox_chip_click`, `orox_chip_seat_01`, `sfx_chip_*` | `.../sfx/` y `.../sfx/orox/` | `audio/source/sfx/orox_chip_*` | Existen | Chip: T-296 dice «Tento encaja chip_01 en la cadera» | **Tento (victoria).** Nombre heredado de Orox: no renombrar todavía. Hay dos copias (`sfx/` y `sfx/orox/`): dejar una. |
| `orox_hook_down`, `orox_hook_up`, `sfx_hook_descend` | `.../sfx/` | `audio/source/sfx/orox_hook_*` | Existen | Gancho que baja la lata del lote (T-296) | Mecanismo de la victoria, no de Orox. Conservar. |
| `orox_pilot_on` | `.../sfx/` | `audio/source/sfx/orox_pilot_on.wav` | Existe | Piloto del gancho | Conservar; el nombre es de Orox. |

Resumen Orox: **reutilizables para Tento** = crackle, hum (2), tic (3), chip (victoria), gancho. **Sobrantes** = pasos Orox (7 + wet), palma (3), ropa (4), blink (1). El CEO decide si se borran (ver sección 4).

## 2. Sonidos que Tento necesita

Estado comprobado en `game/assets/audio/sfx/` y en `audio/source/sfx/`.

### 2.1 Pasos

| Evento | Clips | Estado | Ruta |
|---|---|---|---|
| Pie bueno | `footstep_good_01..03` | Existe | `game/assets/audio/sfx/footstep_good_0x.ogg` |
| Pie malo (cojera) | `footstep_bad_01..03` | Existe. `bad_01` de 0,25 s: revisar sincronía | `game/assets/audio/sfx/footstep_bad_0x.ogg` |
| Arrastre del pie malo | `footstep_drag_01..03` | Existe | `game/assets/audio/sfx/footstep_drag_0x.ogg` |
| Paso sobre tierra (lista `footstep` de `board.json`) | `footstep_dirt_01..03` | Existe | `game/assets/audio/sfx/footstep_dirt_0x.ogg` |

Nota de mezcla (T-073): los pasos `good` y `bad` quedan 5–7 dB por debajo de `l3` y `neon_buzz_loop`. Afecta a audibilidad, no a la falta de clip.

### 2.2 Excavar o sondear

| Evento | Clips | Estado | Ruta |
|---|---|---|---|
| Sondeo: la vara toca la losa | `probe_tap` | Existe, **pero dura 0,06 s** (ya marcado en T-010). Revisar en el juego | `game/assets/audio/sfx/probe_tap.ogg` |
| Golpe de vara (sondeo / apoyo) | `cane_strike_01..03`, `cane_strike_soft_01..03` | Existe | `game/assets/audio/sfx/cane_strike_0x.ogg`, `cane_strike_soft_0x.ogg` |
| Golpe de vara en victoria | `cane_slam_01/02` | Existe | `game/assets/audio/sfx/cane_slam_0x.ogg` |
| Losa que se abre (sirve de «excavar» parcial) | `tile_reveal`, `cascade_reveal` | Existe | `game/assets/audio/sfx/tile_reveal.ogg`, `cascade_reveal.ogg` |
| **Excavar** (pala o vara contra tierra, con esfuerzo) | — | **FALTA** | Prompt en sección 3 |

### 2.3 Duda

| Evento | Clips | Estado |
|---|---|---|
| Duda (Tento se queda quieto antes de sondear, con peso que cambia) | — | **FALTA** — prompt en sección 3 |

### 2.4 Tos

| Evento | Clips | Estado | Ruta |
|---|---|---|---|
| Tos | `tento_cough_01..03` | **Fuente existe** (`audio/source/sfx/tento_cough_01..03.wav`). **Sin OGG en el juego.** Además, `test_tento_voice_audio.gd` (T-261) exige que no haya reproductor `TentoCough`. Bloqueado por decisión | `audio/source/sfx/tento_cough_0x.wav` |
| Respiración / jadeo (derrota, tumbado) | `tento_breath_01/02`, `tento_pant_loop` | Fuente existe, sin OGG en el juego. Ahora sin reproductor (T-261) | `audio/source/sfx/tento_breath_0x.wav`, `tento_pant_loop.wav` |

### 2.5 Derrota

| Evento | Clips | Estado | Ruta |
|---|---|---|---|
| Estallido de la mina | `mine_explosion` | Existe, -25,6 LUFS: bajo (T-073) | `game/assets/audio/sfx/mine_explosion.ogg` |
| Motivo de derrota | `lose_sting` (1,82 s) | Existe | `game/assets/audio/sfx/lose_sting.ogg` |
| Caída de la energía (CRT y luz) | `defeat_drain` | Existe | `game/assets/audio/sfx/defeat_drain.ogg` |
| Acúfeno tras la explosión | `tinnitus_loss`, `ear_ring` | Existe | `game/assets/audio/sfx/tinnitus_loss.ogg`, `ear_ring.ogg` |
| Tento tirado tras la explosión (tos, respiración) | ver 2.4 | Fuente sin OGG; sin reproductor | — |

### 2.6 Victoria

| Evento | Clips | Estado | Ruta |
|---|---|---|---|
| Fanfarria | `win_jingle` (3,32 s) | Existe, **-8,7 LUFS: 17 dB por encima de `mine_explosion`** (T-073). Bajar en el bus | `game/assets/audio/sfx/win_jingle.ogg` |
| Gancho baja la lata, Tento encaja el chip | `orox_hook_down`, `orox_hook_up`, `orox_chip_take/fit/click` | Existe (nombres de Orox) | ver sección 1 |
| Golpes de vara de la victoria | `cane_slam_01/02` | Existe | ver 2.2 |

## 3. Huecos: prompts para Stable Audio 3

Huecos reales: **excavar**, **duda**. La **tos** tiene fuente pero está bloqueada por decisión; se da prompt de respaldo por si el CEO descarta las toses de `T-261`.

Todos son SFX (`audio_type` sfx), en inglés, sin voz humana, con cfg 1 (defecto) y 2–3 variaciones.

### 3.1 FALTA — Excavar (`tento_dig_01..03`)

- Duración: **3,0 s** (acción de 3–6 s).
- `sound_source`: "wooden probing stick and a flat iron trowel digging into packed earth"
- `sound_action`: "short repeated digs with a strained rhythm, each one loosening a handful of soil that falls back into the hole, a dull metal scrape at the end"
- `sound_material`: "damp packed clay and gravel, gritty, wood knock on stone underneath, dry mineral texture"
- `sound_space`: "small underground stone chamber, close-up, dry, very little reverb, slight room tone"
- `prompt` (línea general): "Close-up of a worn wooden stick and a metal trowel digging into damp packed earth in a cramped stone chamber, gritty and heavy, no voice."
- `variations`: 3.

### 3.2 FALTA — Duda (`tento_hesitate_01..03`)

- Duración: **2,5 s**.
- `sound_source`: "heavy wooden stick lifted and held in mid-air, a worn cloth coat rubbing against a body"
- `sound_action`: "the stick stops and hovers, a small shift of weight on the feet, a soft creak of boards, a short held silence that ends with the stick lowered again"
- `sound_material`: "old wood, rough cloth, dirt on the floor, dry and tired"
- `sound_space`: "dark cramped stone room, close-up, dry, faint distant hum of a neon sign"
- `prompt` (línea general): "A tired underground figure hesitates before striking, a wooden stick and cloth rustle, a creak and a held silence, no voice, no breathing."
- `variations`: 3.
- Nota: sin respiración. La respiración de Tento ya existe en la fuente (`tento_breath`); si el CEO la quiere aquí, usar ese clip y no generar otra.

### 3.3 BLOQUEADO — Tos (`tento_cough_01..03`, respaldo)

Solo se genera si el CEO descarta la fuente existente. Hoy la fuente existe (`audio/source/sfx/tento_cough_01..03.wav`) y solo falta el OGG y la decisión sobre `T-261`.

- Duración: **1,5 s**.
- `sound_source`: "a hunched figure coughing into a rag, dry throat"
- `sound_action`: "one or two harsh coughs with a wet catch, a short strained breath between them, then silence"
- `sound_material`: "damp, muffled, close, dirt in the throat"
- `sound_space`: "underground stone room, close-up, dry, no reverb"
- `prompt` (línea general): "Close-up of a muffled dry cough from a worn figure in a cold stone room, rough and tired, no vocal words."

## 4. Decisiones que necesita el CEO (no se registran aquí)

1. **Tos de Tento.** El ticker dice «CUOTAS SUJETAS A TOS», y T-145.5 y T-365 dicen que la tos es de Tento. `T-261` (GDD v3.2 §6.4) quitó jadeo y tos de la derrota, y `test_tento_voice_audio.gd` lo exige. Hay que elegir: (a) tos en el ticker solo como texto, (b) tos en la derrota de Tento y cambiar el test. El Productor la registra en `production/decisiones.json`.
2. **Ojos neón de Tento.** Si conservan brillo, el crackle y los hum de Orox se quedan. Si no, retirar su uso.
3. **Restos de Orox.** Pasos Orox, palma y ropa sobran. Retirarlos (con grep de uso antes) o archivarlos. Propuesta: archivarlos en `audio/source/_pre_orox/` y quitar sus OGG del juego en un encargo aparte.

## 5. Pendiente para el sound-designer (encargo siguiente)

- Generar los huecos 3.1 y 3.2 (cinco llamadas máximo, sin paralelo; la GPU es compartida).
- Revisar en el juego `probe_tap` (60 ms) y `footstep_bad_01` (0,25 s).
- Bajar `win_jingle` a un nivel acorde con `mine_explosion` (T-073, punto 2).
- Tos: exportar a OGG `tento_cough_01..03` solo tras la decisión 1.

Captura o escucha: no hay escucha en esta auditoría. Todas las duraciones y niveles vienen de fichero (`audio/briefs/`, `audio/source/_generated/*.json`, `T-073`).

## 6. Resultado T-373 (Alfonso, 2026-12-17)

Generados con `generate_audio` sfx (4 candidatos por sonido, medium, cfg 1; semillas 3731–3734 para excavar y 3741–3744 para duda). Elegidos 3 por sonido por envolvente de energía, sin escucha. Normalizados a −30 LUFS (ebur128 con relleno de 2 s, referencia de foley de T-176); pico WAV −6 a −10 dBFS; TP del OGG por debajo de −1 dBTP. Sidecar de procedencia junto a cada WAV. Sin escucha: lo valida el CEO en el juego.

| Clip | Duración | WAV | OGG | Sidecar | Estado |
|---|---|---|---|---|---|
| `tento_dig_01` | 3,0 s | `audio/source/sfx/tento_dig_01.wav` | `game/assets/audio/sfx/tento_dig_01.ogg` | `audio/source/sfx/tento_dig_01.json` | Hecho, sin escucha |
| `tento_dig_02` | 3,0 s | `audio/source/sfx/tento_dig_02.wav` | `game/assets/audio/sfx/tento_dig_02.ogg` | `audio/source/sfx/tento_dig_02.json` | Hecho, sin escucha |
| `tento_dig_03` | 3,0 s | `audio/source/sfx/tento_dig_03.wav` | `game/assets/audio/sfx/tento_dig_03.ogg` | `audio/source/sfx/tento_dig_03.json` | Hecho, sin escucha |
| `tento_hesitate_01` | 2,5 s | `audio/source/sfx/tento_hesitate_01.wav` | `game/assets/audio/sfx/tento_hesitate_01.ogg` | `audio/source/sfx/tento_hesitate_01.json` | Hecho, sin escucha |
| `tento_hesitate_02` | 2,5 s | `audio/source/sfx/tento_hesitate_02.wav` | `game/assets/audio/sfx/tento_hesitate_02.ogg` | `audio/source/sfx/tento_hesitate_02.json` | Hecho, sin escucha |
| `tento_hesitate_03` | 2,5 s | `audio/source/sfx/tento_hesitate_03.wav` | `game/assets/audio/sfx/tento_hesitate_03.ogg` | `audio/source/sfx/tento_hesitate_03.json` | Hecho, sin escucha |

Pendiente: cableado en `audio.gd` y reproductores (después de la revisión del CEO). Tos (§3.3) no generada: espera la decisión 1 de la sección 4.
