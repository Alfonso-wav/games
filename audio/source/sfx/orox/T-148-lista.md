# T-148 · Lista de foley de Orox

Alfonso (sound-designer) · 2026-12-15 · Modo desarrollo · Fuentes: `design/narrative/minesweeper3d/characters/orox.md` (§4 tabla de estados, §4 defecto del ojo izquierdo), `design/gdd/minesweeper3d/gdd.md` (v3, §10 audio).

Regla de carácter: Orox **no tose, no jadea, no habla**. Su voz es lo mecánico y lo textil. Ningún sonido de respiración. Ningún sonido que suene a dibujo animado (nada de «boing», campanillas ni pitidos de juguete).

Formato de salida: WAV fuente 48 kHz en `audio/source/sfx/orox/`, OGG en `game/assets/audio/sfx/orox/`. Pico de OGG ≤ -1 dBTP (regla de T-094b). Nivel de partida: pico WAV -1,5 dBFS, en línea con `footstep_good_*` y `footstep_drag_*`.

| Nombre (fichero) | Evento que lo dispara | Duración útil | Carácter | Bucle | Prioridad |
|---|---|---|---|---|---|
| `orox_step_wet_01` | Cada paso de Orox sobre baldosa hidráulica húmeda (andar y correr no existe; solo andar sigiloso) | 0,30 s | Pisada pequeña, blanda y contenida. Apoyo de talón con agua y arena fina en la baldosa. Sin chasquido ni eco | No | Alta (se oye en cada paso) |
| `orox_cloth_rustle_01` | Roce de la tela negra al agacharse, al girar y al encoger el cuerpo (estados Miedo y Concentración) | 0,70 s | Tela mate, de trapo viejo y varias capas, rozando contra sí misma. Sin satén ni seda | No | Media |
| `orox_eye_blink_01` | Parpadeo de los dos ojos (reposo cada 4–7 s; miedo, 2–3 parpadeos rápidos). Para el ojo izquierdo, el integrador retrasa esta capa 2 fotogramas (≈ 67 ms a 30 fps), como el parpadeo | 0,45 s | Zumbido electrónico corto y sucio, con una cola de chisporroteo bajo. Tono bajo y ruidoso, no un pitido. Nada de brillo agudo | No | Media |
| `orox_chip_seat_01` | Encaje de un módulo en la ranura de la nuca (victoria del puzzle, corte seco de instalación, §6 de la ficha) | 0,25 s | Clic mecánico metálico, seco y con un rebote corto. Sensación de conector de segunda mano: rozadura y cierre duro. Sin reverb | No | Alta (es el premio del puzzle) |

Notas para la integración (no se conecta nada en esta tarea):
- Los pasos son **simétricos** en este lote. La asimetría de Tento (pierna buena y mala) no aplica a Orox. Si el artista-3d quiere una pisada más torpe al tropezar con su tela, sería un sonido nuevo, no un ajuste de estos.
- Sin capa de zumbido continuo de ojos en este lote: el zumbido sostenido de Orox, si se necesita, va en una tarea aparte con bucle y crossfade (regla de T-045/T-073a).
- Sin sonidos de derrota ni victoria propios: la caída y el encendido de ojos de la tabla de estados los decide el integrador con estos cuatro cuando el modelo exista.

Duraciones finales (entregadas, medidas en el fichero): `orox_step_wet_01` 0,42 s · `orox_cloth_rustle_01` 0,90 s · `orox_eye_blink_01` 0,30 s (el parpadeo real dura ~0,19 s) · `orox_chip_seat_01` 0,36 s (clic + rebote a +0,14 s). Las cifras de la tabla de arriba eran de partida; mandan estas.

Pendiente de decisión (CEO / gameplay-programmer): cuántos pasos distintos por superficie (de momento se entrega 1 variación de paso, la mejor de 3 candidatos). Pendiente de escucha: el parpadeo tiene la misma energía de pico que el resto pero es más denso (media -17 dB frente a -26 dB de la tela); si en partida suena fuerte, se baja en el bus de SFX de Godot, no en el fichero.
