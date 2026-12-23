# T-045 · Audio de «El Cuarto de Abajo» (estilo DarkYneo, modo desarrollo)

Fuentes WAV en `audio/source/sfx/`, exportación OGG 44,1 kHz en `game/assets/audio/sfx/`.
SFX normalizados a pico -1 dBFS. Loops normalizados a -3 dBFS (sin mezclar aún con música).

## Tabla de eventos para la integración

| Fichero OGG | Evento / uso | Duración | Bucle | Prioridad | Notas |
|---|---|---|---|---|---|
| `room_ambience.ogg` | Ambiente de sala (AudioStreamPlayer 2D/bus SFX o Ambient, en bucle) | 23,5 s | Sí (crossfade 1,5 s ya aplicado) | Alta | Zumbido grave, goteo, tubería, aire de rejilla |
| `neon_buzz_loop.ogg` | Neón L4 / tubo de la sala, en bucle | 7,7 s | Sí (crossfade 0,3 s ya aplicado) | Media | Zumbido con chisporroteo |
| `crt_hum_loop.ogg` | Monitores CRT de la pared norte, en bucle | 7,6 s | Sí (crossfade 0,4 s ya aplicado) | Media | Zumbido de flyback con pitido alto suave |
| `neon_flicker.ogg` | Disuelto del glifo (neón que chisporrotea y muere) | 1,4 s | No | Media | Llamar a `Events` o al nodo del glifo al disolverse |
| `footstep_good_01/02/03.ogg` | `Events.footstep(&"good")`: pie bueno sobre baldosa mojada (elegir uno al azar, sin repetir dos seguidos) | 1,1–1,4 s | No | Alta | Se cargan 3 variaciones |
| `footstep_bad_01/02/03.ogg` | `Events.footstep(&"bad")`: pie malo, golpe blando | 0,25–1,1 s | No | Alta | Variación 01 muy corta; revisar si se oye a destiempo |
| `footstep_drag_01/02/03.ogg` | `Events.footstep(&"drag")`: arrastre del pie malo (marca nueva) | 1,2–1,3 s | No | Alta | Marca nueva, pedida en el encargo |
| `cane_strike_01/02/03.ogg` | Golpe de la muleta de hierro en la baldosa (al sondear o apoyar la vara) | 0,6–1,2 s | No | Alta | Sin marca propia en el encargo: evento sugerido `Events.footstep(&"cane")` o llamada directa de la vara |

## Mapeo a eventos (propuesta)

- Al andar: alternar pie bueno y pie malo. El pie bueno usa `&"good"`; el pie malo usa `&"bad"` y, si la pierna arrastra, `&"drag"` en el mismo paso.
- Vara al apoyarla o al sondear: `cane_strike_*`.
- Ambiente: `room_ambience` en bucle durante toda la ronda.
- Neón L4 y CRT: `neon_buzz_loop` y `crt_hum_loop` en bucle, bajo el ambiente.
- Disuelto del glifo: `neon_flicker` una vez.

## Importación en Godot (para el integrador)

Los OGG de bucle (`room_ambience`, `neon_buzz_loop`, `crt_hum_loop`) necesitan **Loop** activado en la importación del `.ogg`. Los `footstep_*`, `cane_strike_*` y `neon_flicker` van sin bucle.

## Integración (para Fernando, preparada por Miriam, tech-artist)

Bucles ya activados en los `.ogg.import` (`loop=true`). Bus nuevo `Ambience` (send a Master, 0 dB) añadido en `game/default_bus_layout.tres`; el editor lo mostrará al recargar el layout. Si no aparece, créalo a mano con ese nombre.

### Nodos, buses y volúmenes

| Sonido | Nodo | Bus | volume_db | Notas |
|---|---|---|---|---|
| `room_ambience` | `AudioStreamPlayer` (autoplay) | Ambience | -6 | En el nodo raíz del nivel, durante toda la ronda |
| `neon_buzz_loop` | `AudioStreamPlayer3D` en el tubo L4 (o `2D` si la escena es 2D) | Ambience | -12 | Bucle; `max_distance` ~8 m, atenuación inversa |
| `crt_hum_loop` | `AudioStreamPlayer3D` por monitor de la pared norte (o uno central) | Ambience | -14 | Bucle; `max_distance` ~6 m |
| `neon_flicker` | `AudioStreamPlayer3D` en el glifo, `play()` al disolverse | SFX | -6 | One-shot |
| `footstep_good_01..03` | `AudioStreamPlayer` (o 3D en el pie) | SFX | -6 | Ver aleatorización |
| `footstep_bad_01..03` | idem | SFX | -6 | Ver aleatorización |
| `footstep_drag_01..03` | idem | SFX | -9 | Ver arrastre |
| `cane_strike_01..03` | `AudioStreamPlayer3D` en la punta de la vara | SFX | -5 | Ver cane |
| `cane_strike_soft_01..03` | Alternativa a `cane_strike_*` (más suave: paso bajo a 4 kHz y -3 dB). Fernando elige una familia al integrar | SFX | -5 (ajustar de oído) | Pico resultante cerca de -9 dBFS por el filtro y el -3 dB; no se normaliza de nuevo |

Los loops van a -3 dBFS de fuente, por eso bajan más en el bus. Ajustar de oído; el ambiente debe quedar siempre bajo los pasos.

### Aleatorización (3 variaciones, tono ±5 %)

Usar un `AudioStreamRandomizer` por familia (`good`, `bad`, `drag`, `cane`) con las 3 variaciones como streams, `playback_mode = Random (No Repeats)` (no repite dos seguidos) y `random_pitch = 1.05` (equivale a ±5 %; ajustar `random_volume_offset_db` a 1,0 para algo de variación de nivel). Un solo `AudioStreamPlayer` por familia reproduce el randomizer. Alternativa en código: array de 3 streams, evitar el último índice, `pitch_scale = randf_range(0.95, 1.05)`.

### Cane: evento nuevo o llamada directa

Recomendación: evento nuevo `Events.footstep(&"cane")`, mismo gestor de audio que el resto de marcas, para que todo el sonido de pasos cuelgue de un solo sitio y la animación solo emita marcas. La vara emite la marca en el frame de apoyo/sondeo (`cane` en la pista de método de la animación). Si Ingeniería prefiere no ampliar `Events`, la vara llama directamente a su propio `AudioStreamPlayer3D`; funcionalmente es igual. Decide el gameplay-programmer.

### Arrastre en la marca `drag`

El pie malo emite `&"bad"` y, si la pierna arrastra, `&"drag"` en el mismo paso: ambos suenan a la vez (el golpe blando y el arrastre debajo). `drag` mide 1,2-1,3 s, más que un paso: si llega otro `drag` antes de acabar, no cortar; usar un player propio (o `max_polyphony = 2`) para que el rabo del anterior se solape. Volumen 3 dB menos que `bad` para que sea textura, no golpe. `footstep_bad_01` es muy corto (0,25 s): revisar sincronía en pruebas.

## Cine (T-049s)

Fuentes en `audio/source/sfx/`, OGG 44,1 kHz en `game/assets/audio/sfx/`. Todo SFX, pico -1 dBFS, sin voces ni toses (la voz del Contable es tecleo y lápiz, nunca voz). Sin loops en este paquete: todos son one-shots. Asignación a planos de `design/narrative/minesweeper3d/T-049-cine.md`:

| Fichero OGG | Plano o tarjeta | Uso | Duración | Notas |
|---|---|---|---|---|
| `chapter_cut_01.ogg` | Apertura plano 12 · T1 `EL CUARTO DE ABAJO` | Golpe grave de corte seco al entrar la tarjeta | 2,0 s | Transitorio en el fotograma 0 (silencio inicial recortado). Cola de sala corta |
| `chapter_cut_02.ogg` | Apertura plano 4 · T2 `UNA HORA ANTES` | Golpe de corte seco al entrar la tarjeta | 2,3 s | Mismo uso para T3, T4 y T5 (alternar 01/02 sin repetir dos seguidos) |
| `stamp_house_01.ogg` | Derrota plano 5 y victoria plano 5 (tampón de `defeat_*` / `victory_*`) | Golpe de sello en el fotograma de aparición del tampón | 0,9 s | Impacto en el fotograma 0 del tampón (sincronía de B10.3) |
| `stamp_house_02.ogg` | Igual que `stamp_house_01`, alterna | Variación del sello | 0,9 s | Sin repetir dos seguidos |
| `typewriter_key_01..04.ogg` | Versión original (0,23–0,37 s). Solo para pruebas; en línea usar `typewriter_key_short_*` | Un golpe por carácter, elegido al azar sin repetir | 0,2–0,4 s | Se solapan a 45 ms (B10.3) |
| `typewriter_key_short_01..04.ogg` | Voz del Contable: `cine_signature`, `defeat_final` y líneas de tarjeta final (B10.3: 1 carácter cada 45 ms). Recortadas a 0,11 s, ataque intacto, fundido de salida de 15 ms, pico -1 dBFS, 44,1 kHz | Un golpe por carácter, elegido al azar sin repetir | 0,11 s | Sin solape a 45 ms; sustituyen a `typewriter_key_*` en la línea |
| `typewriter_return.ogg` | Final de cada línea del Contable: campanilla más retorno de carro | Una vez al terminar la línea | 1,5 s | **Sin escucha**: el generador da dos candidatos y no se han oído. Se exporta el v1 (`audio/source/_generated/typewriter_return_raw_v1.wav`, v2 en la misma carpeta). Fernando lo valida o lo descarta |
| `crt_power_on.ogg` | Apertura plano 11 (CRT M5 `APUESTAS ABIERTAS`) y primer encendido de los CRT | Clic, zumbido que sube, pitido alto | 4,0 s | Clic en el fotograma 0. Sin bucle |
| `pencil_sign.ogg` | Derrota plano 5 y victoria plano 5, firma `— el Contable` a lápiz | Trazo de lápiz al escribir la última línea | 1,5 s | Sale junto al texto a lápiz |
| `defeat_drain.ogg` | Derrota plano 1 (fogonazo de carga, corte a negro) | Zumbido que se apaga con chasquido de relé | 3,0 s | Puede sonar bajo el fogonazo; el relé cae en el corte a negro |

Aviso de integración (Fernando, T-049i):
- Tecleo: ya hay versiones recortadas, `typewriter_key_short_01..04.ogg` (0,11 s), que caben en 45 ms por carácter. Usar estas en línea. Las `typewriter_key_0N` quedan como referencia.
- Final de línea: `typewriter_return.ogg` (campanilla y retorno), sin escucha; validar antes de usar.
- Las tarjetas T1–T5 cortan el ambiente 0,1 s (B10 maqueta M1): el ambiente se para en el propio golpe, no hace falta fundido.
- No hay música en este paquete. La apertura corta a seco al plano 12.

### Cine T-049s3 · planos (actualización, sound-designer)

Ficheros nuevos en `game/assets/audio/sfx/`, fuentes en `audio/source/sfx/`. Sin escucha del autor: validación de oído pendiente de integración.

| Fichero OGG | Plano | Uso | Duración | Notas |
|---|---|---|---|---|
| `tinnitus_loss.ogg` | Apertura plano 1 (pitido de oído tras el fogonazo) y derrota plano 1 (oído tocado) | Seno 4 kHz + armónico débil 8 kHz (-21 dB), ataque 20 ms, apagado exponencial | 3,0 s | Un solo sonido para los dos usos (T-056a) |
| `ear_ring.ogg` | Variante de `tinnitus_loss` (alternativa generada) | Tono agudo de oído, apagándose | 4,0 s | Generado; se usa solo si `tinnitus_loss` queda corto |
| `crowd_murmur_loop.ogg` | Apertura planos 1–9 (murmullo de arriba) | Murmullo indistinto de sala de apuestas a través de hormigón, pasos y silla | 16,5 s | Bucle con crossfade de 1,5 s (seam sin corte). Sin voces inteligibles. Corta en el plano 10 (toc) |
| `cam_beep_01.ogg` / `cam_beep_02.ogg` | Apertura plano 6 (CAM 2 · REC, pitido cada segundo) | Bip electrónico corto con siseo de cinta | 1,0 s | Dos variaciones; alternar sin repetir |
| `hinge_rust.ogg` | Apertura plano 5 (bisagra de la compuerta) y victoria plano 2 (chirrido de la puerta) | Chirrido corto de bisagra oxidada y golpe seco al parar | 2,0 s | Transitorio en el fotograma 0 |
| `coin_wet_tile.ogg` | Apertura plano 11 (moneda antes de `APUESTAS ABIERTAS`) | Moneda que cae y rueda sobre baldosa mojada | 2,0 s | Sin escucha |

### Cine T-049s5 · derrota (sound-designer, sin escucha)

Ficheros nuevos en `game/assets/audio/sfx/`, fuentes en `audio/source/sfx/`. Pendientes de que Kenji cambie `sfx_unconfirmed` a `sfx` en `cine_shots.json`.

| Fichero OGG | Plano | Uso | Duración | Notas |
|---|---|---|---|---|
| `tento_breath_01.ogg` | Derrota plano 2 (`tento_breath`, J 2,0 s) | Respiración nasal corta y entrecortada de Tento tumbado, con silbido al final de la espiración. Sin voz humana | 3,0 s | Variación 1 de 2. Alternar con 02 sin repetir |
| `tento_breath_02.ogg` | Igual que `tento_breath_01` | Variación 2 de la respiración | 3,0 s | Sin escucha: validar que no suene a voz |
| `relay_click.ogg` | Derrota plano 1 (chasquido de relé al cortar, cae en el negro) | Relé eléctrico viejo que corta la corriente: clic seco | 0,45 s | Transitorio en el fotograma 0 (silencio inicial recortado). Generado, no sacado de `defeat_drain`. Sin escucha |

Cambio en `typewriter_return.ogg`: el v1 exportado tenía cola a -47 dB y pico de dos muestras en -1 dBFS. Sustituido por el v2 con fundido de 5 ms de entrada y 30 ms de salida (cola a -60 dB). Análisis objetivo (RMS, picos, arranque y cola), no escucha. Validar antes de usar.

### Presión adaptativa T-056a (capas de `audio_pressure`, spec V.13)

Cuatro capas de 16,000 s exactos (768000 muestras a 48 kHz), 60 bpm en 4/4, tonalidad Re, bucle sin clic (crossfade de 0,5 s ya aplicado, empieza en la muestra 0). OGG 48 kHz en `game/assets/audio/sfx/`, fuentes WAV 48 kHz en `audio/source/sfx/`. Normalizadas a -3 dBFS de pico (regla de loops). Importar en Godot con Loop activado.

| Fichero OGG | Capa (spec V.13) | Contenido | Duración | Notas |
|---|---|---|---|---|
| `amb_pressure_l0_room.ogg` | L0 `room` (siempre) | Sala vacía, zumbido de bombilla 50 Hz, goteo lejano | 16,000 s | Subida de +25,6 dB desde el original (muy bajo); el nivel de Godot (-8 dB) debe calibrarse de oído |
| `amb_pressure_l1_drone.ogg` | L1 `drone` | Bordón grave en Re, un ciclo de movimiento por bucle | 16,000 s | |
| `amb_pressure_l2_pulse.ogg` | L2 `pulse` | Latido seco, un golpe por beat (60 bpm) | 16,000 s | 16 golpes por bucle |
| `amb_pressure_l3_strain.ogg` | L3 `strain` | Cuerdas metálicas tensas, tritono sobre Re, glissando lento | 16,000 s | |
| `tinnitus_loss.ogg` | Evento `tinnitus_loss` | Seno 4 kHz + armónico débil 8 kHz, 3 s | 3,000 s | Compartido con el pitido de la apertura |

Pendiente: la comprobación de bucle sin clic y la calibración de niveles por capa son de oído (sin escucha del autor). Godot debe activar Loop en las cuatro capas.

### Murmullo de sala T-049s4 (sound-designer, sin GPU)

`crowd_murmur_loop.ogg` pasa de 44,1 kHz / 16,5 s a **48 kHz / 16,000 s exactos (768000 muestras)**, igual que las capas de presión. Fuente: `audio/source/sfx/crowd_murmur_loop.wav` (44,1 kHz, sin tocar), remuestreada con ffmpeg (`-ar 48000`). Máster de bucle en `audio/source/sfx/crowd_murmur_loop_48k.wav`.

- Bucle: crossfade equal-power de 0,5 s (24000 muestras) con la cola de la fuente (muestras 768000–792000), en vez del crossfade de 1,5 s que decía la tabla. La fuente tenía 16,5 s; el bucle nuevo conserva el material de la cola y no pierde la transición.
- Bordes: el primer y último 5 ms están a -35 dB y -34 dB (sin clic de arranque ni de cola). Pico global -2,8 dB; el OGG va a q6 de Vorbis.
- Verificación ffprobe del OGG: `vorbis`, 48000 Hz, 2 canales, duración 16,000 s. Máster WAV: 48000 Hz, 16,000 s.
- Sin escucha del autor: el sello de bucle y la mezcla con las capas de presión se validan de oído al integrar.
- Godot: al reimportar, el `.ogg.import` debe llevar Loop activado (lo hace el integrador).
