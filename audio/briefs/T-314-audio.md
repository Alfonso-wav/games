# T-314 · Audio del gesto de chip de Orox (modo desarrollo)

Alfonso (sound-designer) · 2026-12-17 · Fuentes: encargo del Productor, `libretas/sound-designer.md`, `audio/CONVENCIONES.md`, lista de foley T-148.

Carácter: lúgubre, hiperrealista, cyberpunk. Ninguna pieza suena a plástico ni a dibujo animado. Todo es metal, lata y chatarra.

| Nombre (fichero) | Evento que lo dispara | Momento en el gesto | Duración | Carácter | Bucle | Prioridad |
|---|---|---|---|---|---|---|
| `orox_chip_take` | Los dedos metálicos de la mano izquierda agarran una pastilla pequeña de silicio | f8 a 30 fps = 0,267 s | 1–2 s | Pinza metálica de dedos de lata sobre una oblea pequeña y brillante. Roce fino y tintineo corto | No | Alta |
| `orox_chip_fit` | El chip entra deslizándose en la ranura del cinturón | f12 = 0,400 s | 1–2 s | Deslizamiento con fricción de acero cepillado y lata sucia. Frenada corta al asentarse | No | Alta |
| `orox_chip_click` | Enganche seco al encajar, con leve zumbido eléctrico al conectar | f13 = 0,433 s | 1–2 s | Clic metálico seco con rebote corto. Zumbido eléctrico bajo y sucio, no agudo | No | Alta |

Notas:
- Tiempos en la tabla = referencia para Fernando (T-309). Los ficheros no llevan el silencio previo; el evento dispara el fichero en su instante.
- Existen `sfx_chip_take` y `sfx_chip_seat` (T-273.3, de una versión anterior del gesto). Se generan nuevos porque los nombres y el carácter del brief son otros. Los antiguos quedan como respaldo y no se borran.
- Nivel de partida: pico WAV -12 dBFS en los tres (criterio de chips de T-198: lo sutil baja el pico antes que el volumen).
- Sin integración en escenas: Fernando cablea los eventos.
