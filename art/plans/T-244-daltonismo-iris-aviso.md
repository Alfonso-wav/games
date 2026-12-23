# T-244 — Iris de Orox frente al violeta del 4 con daltonismo

**Versión 1.0 · 2026-12-16** · Director creativo (Johannes) · Modo desarrollo.
Origen: riesgo de T-209.2 (Miriam, tech-artist), `game/tests/captures/T-209.2/T-209.2_values.json`.
Entradas: `design/specs/orox_v3_eyes.md` §3.5, `art/briefs/orox/T-209-orox-v3.md` («Distinción de color»),
`art/style-guide/minesweeper3d/style-guide.md` §B5 y §B1.3 L5, `art/reviews/minesweeper3d/T-028-daltonismo.md`,
`studio/IDENTIDAD.md`. Lo recibe el Productor (posible D-NNN).

**Restricción fija:** el iris no cambia de color (`#1A6EFF`, núcleo `#C8E4FF`; orden del CEO: azul neón intenso).

## 1. El problema, medido

Recalculado con Machado 2009 (severidad 1,0), mismo método que `tools/lib/pipeline/cvd_check.py`. Coincide con Miriam.

| Visión | L\* iris | L\* violeta 4 | ΔL\* | ΔE00 iris–4 | ΔE00 núcleo–4 |
|---|---|---|---|---|---|
| Normal | 50,2 | 41,6 | 8,6 | **17,8** | 42,2 |
| Deuteranopía | 49,7 | 45,1 | 4,6 | **6,1** | 38,8 |
| Protanopía | 55,2 | 48,3 | 7,0 | **9,5** | 37,3 |
| Tritanopía | 55,9 | 44,1 | 11,9 | 15,0 | 39,3 |

- El rango permitido del iris empeora en su extremo bajo. `#1A60FF` da 2,9 en deuteranopía y 6,4 en protanopía. `#2A78FF` da 9,0 y 12,0.
- El **núcleo** está a ≥ 37 de ΔE00 del 4 en todas las visiones. El fallo está solo en el **anillo del iris y el halo**.
- En el juego, el anillo es la parte que menos se ve: L50 = 7–10 en la captura, frente a un núcleo de L\* 97–99 (T-209.2, `annulus_L50` y `core_L`).
- Conclusión: el par se confunde **en tono**, no en lectura. La regla actual (ΔE00 ≥ 10 también con deuteranopía) pide al color algo que el color no puede dar sin cambiar el iris.

## 2. Dónde aparece el violeta `#6B2DFF` y qué comunica

| Dónde | Qué es | Qué comunica |
|---|---|---|
| `design/data/minesweeper3d/board.json` → `number_colors."4"` (copia en `game/data/`) | Color emisivo del número 4 | **Cuatro minas alrededor**: el número frío más peligroso. Es la cifra más alta de la escala fría (1 claro, 6 medio, 4 oscuro) |
| Guía de estilo §B5.4 | Glifo 3D: tubo de neón sucio con forma de dígito, 0,9 m de alto, marco metálico, giro frenado de ≈ 2,2 s por vuelta, emisivo 3–5 y **sin parpadeo** salvo al encenderse | Lo mismo, leído en vertical sobre la losa abierta |
| Guía de estilo §B1.3 L5 y §B5.3 | Decal aditivo de su color en la losa (charco de radio 0,8 m) que se queda al 100 % aunque Orox atraviese el glifo | El número sigue en el suelo cuando el glifo se disuelve |
| Spec `orox_v3_eyes.md` §3.5 y brief T-209 | Solo como color prohibido para el iris | — |

No hay otro uso de `#6B2DFF` en `design/`, `art/` ni `game/`. «Violeta de aviso» quiere decir aquí **el 4**: el violeta no es una alerta de interfaz aparte.

**Dónde podrían cruzarse de verdad.** El ojo es una pareja de puntos de Ø 3,4 cm a la altura de la cabeza de Orox, en movimiento. El 4 es un dígito de 0,9 m que gira sobre una losa, más un charco de 1,6 m de diámetro en el suelo. Los dos únicos momentos de riesgo son:
- Orox atraviesa un 4: el glifo se disuelve al 15 % y el ojo queda dentro del charco violeta.
- La vista «Mirar» desde lejos: el ojo es un punto pequeño y el charco, una mancha.

Ninguno de los dos hace perder información de juego: el número no está en el ojo. El riesgo es de **ruido** (un jugador daltónico ve un punto «del color del 4» moviéndose por el tablero), no de error de deducción.

## 3. Opciones (ninguna toca el color del iris)

### A. Forma y escala como criterio principal (recomendada)

La distinción ya existe por forma; falta escribirla como criterio medible en lugar del ΔE00 en daltonismo.

- **Criterio nuevo E8 (sustituye a «ΔE00 ≥ 10 también con deuteranopía» frente al 4).** Medir en `game_cam` a 3,2 m, con la captura pasada por la simulación de deuteranopía y de protanopía:
  - **Escala:** la mancha emisiva del ojo (píxeles con L\* ≥ 30, halo incluido) ocupa ≤ 1/25 del área del glifo 4 más cercano en la misma captura.
  - **Forma:** la mancha del ojo tiene relación de aspecto entre 0,8 y 1,25 (un punto). El glifo, ≥ 1,5 de alto/ancho cuando mira a cámara.
  - **Firma de luminancia:** el centro del ojo es un núcleo de L\* ≥ 85 con el anillo al menos 60 L\* por debajo (hoy 97,6 frente a 7–10). El ojo se lee como «punto blanco con aro»; el tubo del 4 no tiene ese salto en un radio de 4–10 px.
  - **Pareja:** siempre dos puntos a la distancia interocular del brief v3, salvo oclusión.
- **Se mantiene** ΔE00 ≥ 10 frente al 4 en visión normal (hoy 17,8) y frente al 1 en las cuatro visiones (mínimo 13,8).
- **Suelo del núcleo:** el núcleo nunca baja de L\* 85 a cámara de juego, ni en la derrota (núcleo × 0,45) ni en el valle del tic. Si en la derrota baja, se acepta solo durante la secuencia de §5.3, que ya es lectura de «avería» y no convive con la lectura del tablero.
- **Rango del iris:** se cierra la tolerancia a `#1A6EFF`–`#2A78FF` (se quita `#1A60FF`–`#1A6DFF`, que baja a 2,9 de ΔE00). **El color de referencia no cambia**; solo se recorta la tolerancia del lado violeta.
- **Coste:** solo texto y una medida. Ningún asset nuevo.

### B. Pulso exclusivo de los ojos (refuerzo temporal)

Los números no parpadean nunca (§B5.2). Los ojos respiran siempre (spec §4). Se blinda esa separación como regla del juego:

- **Regla de canal:** ningún emisivo de lectura (números 1–8 y sus decals) varía de energía en reposo; la variación de su L\* en 6 s de vídeo es ≤ 1. El latido es exclusivo de los ojos y de las balizas (rojo, 0,5 Hz, sin cruce con el azul).
- **Medida en los ojos:** en `idle`, la luminancia media del halo (corona de 4–10 px) oscila con ΔL\* pico a valle ≥ 3 a 0,25 Hz (periodo 4 s). Si no llega, la amplitud de `idle` pasa de 0,06 a 0,08 en `design/data/orox_eyes.json`.
- **Límites:** nunca más de 3 subidas por segundo (fotosensibilidad, como §5.3 de la spec) y sin tocar los estados `probe`/`flag`, donde el ojo deja de respirar a propósito (amplitud 0,02).
- **Por qué solo es refuerzo:** con AgX el núcleo está saturado y el pulso apenas se nota en él; un jugador que mira una captura fija no tiene esta pista. Sirve en movimiento, no sustituye a A.
- **Coste:** una medida en vídeo y, como mucho, un número en el JSON.

### C. Bajar la luminancia del 4 (descartada)

- Con el 4 a 0,5 × de luz lineal, el par iris–4 sube a ΔE00 16,5 (deuteranopía) y 20,7 (protanopía).
- **Pero** toca la paleta de lectura que T-028 validó. El 4 pasaría a ser el número más tenue justo siendo el más peligroso de los fríos, lo que invierte su sentido. Además, se acercaría al 8 atenuado, cuyo par con el 6 ya depende del brillo, y pondría en riesgo F1a (glifo ≥ 4,5 : 1 frente a su fondo).
- La guía §B5.4 ya prohíbe compensar el 4 con energía. Un personaje no puede degradar la lectura del tablero.

## 4. Recomendación

**A + B.** A cambia el criterio para medir lo que de verdad separa ojo y número (forma, escala, núcleo blanco), y cierra la tolerancia del iris por el lado violeta. B blinda el latido como firma exclusiva de los ojos. C se descarta.

Encaja con la identidad: un ojo de neón que respira y un número que se queda quieto como un rótulo muerto. Tensión por contraste de comportamiento, no por color.

**Decisión para el CEO (si el Productor la abre como D-NNN):** aceptar que, en daltonismo, el iris frente al 4 se valida por forma, escala y núcleo (criterio E8) en lugar de por ΔE00, manteniendo el color del iris. Opciones: A+B (recomendada), solo A, o C.

## 5. Quién lo aplica

| Paso | Puesto | Qué | Dónde |
|---|---|---|---|
| 1 | `director-creativo` | Sustituir «Distinción de color» por E8, cerrar el rango del iris a `#1A6EFF`–`#2A78FF` y añadir la regla de canal (B) a §B5.4 | `art/briefs/orox/T-209-orox-v3.md`, `art/style-guide/minesweeper3d/style-guide.md` |
| 2 | `game-designer` | Actualizar §3.5 de la spec con E8 y la regla de canal; criterio 12.11 de pulso; si hace falta, `idle.amp` 0,06 → 0,08 | `design/specs/orox_v3_eyes.md`, `design/data/orox_eyes.json` |
| 3 | `tech-artist` (`model: sonnet`, es medida) | Hoja de contacto con `game_cam` normal, deuteranopía y protanopía, con Orox junto a un 4 y atravesándolo; medir E8 y el ΔL\* del pulso en 4 s de vídeo. Comprobar que el material final cumple el rango cerrado | `game/tests/captures/T-244/` |
| 4 | CEO | Revisión in-game de la hoja de contacto | `production/decisiones.json` |

Ningún paso necesita código nuevo. Si la medida del paso 3 falla E8 por escala (halo demasiado grande en deuteranopía), el remedio es reducir el halo (`glow_intensity` o el sprite de distancia de T-209.5), nunca el color.
