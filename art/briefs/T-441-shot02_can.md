# T-441 — Nota de dirección: plano Shot02_Can (apertura, plano 2)

**Autor:** Johannes (director creativo), 2026-12-18. **Decide:** el Productor. **Ejecuta:** Miriam (tech-artist).
**Identidad:** `studio/IDENTIDAD.md`. Little Nightmares para la escala y la luz, Tarantino para el plano detalle y el montaje, y un toque cyberpunk en el óxido y la luz fría de la compuerta.
**Entradas leídas (sin tocar `game/`):** `game/scenes/cine/cine_stage.tscn` (nodos `Shot02_Floor`, `Shot02_FloorFill` y `Shot02_Can`), `design/data/minesweeper3d/cine_shots.json` (`s02_floor`), `design/narrative/minesweeper3d/T-049-cine.md` §2 y §3, `design/specs/minesweeper3d/T-003-core.md` (§T.5 y la tabla de nombres: «Carga = lata oxidada con fulminante»), `art/briefs/T-391-can_0417.md` y la captura `game/tests/captures/T-049y-w/s02_floor_lata.png`.
**Referencias:** `art/reference/minesweeper3d/T-441-referencias.md`.

## 1. Qué cuenta la lata en este plano

El plano 2 es el **después** de la derrota: la apertura empieza por el final. Tento está tumbado junto a la compuerta y, en primer término, una lata abierta humea. Esa lata es **la carga que estalló**: la misma que nombra el remate de la derrota («Esa lata sí estaba.»). Es la pistola humeante del plano. Dice «esto es lo que te ha tumbado» sin una palabra.

La lata 0417 cuenta otra cosa: **el cobro de la casa**. Es el lote de la deuda de Tento. Baja colgada de un gancho en la primera victoria, se para, cobra y sube **vacía** (§T.5). Nunca se posa en el suelo, nunca humea y no queda en la sala después de R.

**¿La 0417 lo cuenta mejor o peor? Peor.**
1. **Mezcla dos objetos con dos ideas.** La lata-carga es la derrota; la lata 0417 es la deuda. Con el montaje de Tarantino, un objeto vale por lo que se le ha unido (ver la nota sobre *Jackie Brown* en las referencias). Si la 0417 aparece humeando en la derrota, en la primera victoria el jugador verá bajar «la lata que explotó» y el cobro perderá su sentido.
2. **Contradice sus propias reglas.** Según §T.5 la 0417 está vacía, cuelga de un asa y no se queda en el suelo. Posada y humeando, rompe las dos cosas, y el asa sin gancho no se justifica en cuadro.
3. **El 0417 ya está plantado.** El plano 8 (`Shot08_Tag`, primer plano de la etiqueta del cuello, «LOTE 0417») ya planta el número en la apertura. Plantarlo dos veces resta en lugar de sumar.
4. **Escala.** La 0417 es un formato 300 × 407 (Ø 0,078 m y cuerpo de 0,113 m). El *placeholder* es de 1 kg (0,153 × 0,131 × 0,161 m). A 1,2 m de la cámara, la 0417 ocupa un 30 % menos de alto de cuadro (13 % frente a 18 %) y la etiqueta pasa de «1 KG» a cifras de unos 30 px a 1080p. Se leería, pero más pequeña y sin ganar nada.

Lo único a favor sería la rima: ver el número de la deuda en el arma. Es tentador, pero confunde. La rima ya la hacen la etiqueta del cuello (plano 8) y el libro de M3 (plano 3, DEBE 3.172).

## 2. Encuadre, distancia y altura (estado actual, que se mantiene)

| Parámetro | Valor | Fuente |
|---|---|---|
| Cámara | `Shot02_Floor` en (10,35; 0,38; −0,70), mirando al sur (la compuerta al fondo), con un contrapicado de ≈ 2° | tscn, línea 37 |
| Óptica | FOV vertical 40° (cámara de `main.tscn`; `cine_director.gd` usa el FOV de la cámara) | tscn y script |
| Lata | `Shot02_Can` en (9,8; 0,05; 0,32), a **1,21 m** de la cámara y a 0,33 m por debajo del objetivo, ≈ 19° fuera del eje, en el **tercio inferior izquierdo** | cálculo con el tscn |
| Composición | Lata en primer término abajo a la izquierda, Tento tumbado detrás en el centro y la compuerta al fondo. Fija, sin movimiento: aguanta | `s02_floor`, T-049-cine §2 |

Con Tento ya tumbado (T-381, `defeat_loop`), la captura de referencia está desfasada (es de cuando estaba sentado). Hay que comprobar que la lata **no tapa la cabeza** de Tento tumbado, porque ahora está más baja en cuadro.

## 3. Luz

- **Clave:** la bombilla L1 cálida (#FFB46B, ≈ 2.700–3.000 K), desde arriba y por detrás de la cámara, más `Shot02_FloorFill` (mismo tono, energía 2,8, +1 stop al suelo). Sin cambios.
- **Contraluz (lo que falta):** un filo **frío** desde la compuerta del fondo que recorte el borde de la tapa y el hombro de la lata contra el negro. Mismo color que el rebote frío de la derrota 3 (`End_D3_SlabBounce`, #99B8E6, ≈ 7.000 K). Así la carga se recorta en la oscuridad por la luz que recibe a propósito, no porque la sala esté iluminada de forma plana (regla 5 de la identidad). Es el toque cyberpunk del plano: cálido delante y frío sucio detrás.
- **Humo:** hoy es blanco cálido de vapor de comida (rampa 0,80/0,76/0,70, alfa 0,22). Es el humo de una carga que acaba de estallar, así que debe ir a **gris hollín**: el tono medio de la rampa a ≈ 0,55/0,52/0,48 con el mismo alfa. Recibe la clave cálida por un lado y el filo frío por el otro.

## 4. Tiempo en pantalla y corte

- La lata está en cuadro los **5,0 s** del plano (`s02_floor.dur_s`), de 0:04 a 0:09. No hay plano nuevo: el total de la apertura (39 s, `board.json`) no se toca.
- El humo ya se mueve en el fotograma 0 (`preprocess = 3,0`): sin arranque visible.
- **Corte seco** a `s03_ledger` (M3, DEBE 3.172). La lata humeante corta a la cifra: causa y factura, sin transición. Ese corte es el chiste negro del plano, y no se toca.

## 5. Qué tiene que leer la cámara

**Con la lata-carga actual (opción recomendada):**
- La etiqueta desteñida con «1 KG» de cara a la cámara (±20°).
- El borde abierto de la tapa con el brillo cálido de L1.
- El humo subiendo y saliendo del cuadro por arriba a la derecha.

**Solo si se elige cambiar a la 0417 (opción B, no recomendada):**
- **Tapa doblada:** la silueta de la tapa a 95–100° tiene que recortarse contra el fondo con el contraluz frío. Si no se recorta, no existe.
- **«0417»:** la normal de la cara −Y de Blender (+Z del glb en Godot) a ≤ 15° del eje lata–cámara, y las cifras de ≥ 24 px de alto a 1080p.
- **Óxido:** visible en la costura y el filo con la clave rasante. Que no se empaste en negro (L* del óxido ≥ 18).
- **Asa:** el arco completo en cuadro y sin cortar por el borde. Sin gancho, el asa queda colgando de la nada: otro motivo para no hacer el cambio.
- **Sin humo:** la 0417 llega vacía. Habría que borrar `Steam`, y el plano perdería su verbo.

## 6. Criterios para la revisión in-game del CEO (opción A)

Captura a cámara de juego en `s02_floor`, a 1920 × 1080, en t = 2,5 s del plano.

| # | Criterio | Medida |
|---|---|---|
| C1 | La lata está en el tercio inferior izquierdo | El centro de la lata entre el 15 y el 40 % del ancho y por debajo del 65 % del alto |
| C2 | La lata no tapa la cabeza ni el hocico de Tento tumbado | 0 px de solape entre la caja de la lata y la cabeza de Tento en la captura |
| C3 | Tamaño en cuadro | El alto de la lata ocupa entre el 15 y el 22 % del alto del cuadro |
| C4 | Se lee «1 KG» | Texto de ≥ 24 px de alto, con la etiqueta a L* 35–50 sobre un suelo a L* ≤ 20 |
| C5 | Filo frío | El borde de la tapa o el hombro contrario a la clave tienen un filo azulado (b* < 0) de ≥ 2 px de ancho, y el fondo detrás sigue a L* ≤ 12 |
| C6 | Humo gris hollín | El humo tiene un croma C* ≤ 8 (no amarillea) y alfa ≤ 0,22, y sale del cuadro por arriba |
| C7 | Brillo de la tapa | El punto más brillante de la lata, a L* ≤ 75: no quema |
| C8 | Corte | Corte seco a `s03_ledger` a los 5,0 s ± 1 frame, sin fundido |

## 7. Recomendación

**Cambiar a la 0417: NO.** El plano 2 se queda con la lata-carga (`can_peach_syrup.glb`), y la 0417 se queda en su sitio: el cobro de la primera victoria (§T.5).

Lo que hay que tocar (un solo encargo corto, **tech-artist con `model: sonnet`**, unas 10 llamadas y una hoja de contacto):
1. Comprobar el encuadre con Tento tumbado (C1–C3). Si la lata tapa la cabeza, moverla en X hacia la izquierda de cuadro, como mucho 0,15 m, sin cambiar la cámara.
2. Añadir el contraluz frío: un `SpotLight3D` con `cine_shot_light.gd` y `shot_marker = Shot02_Floor` (patrón de `End_D3_SlabBounce`), con color #99B8E6, sin sombra ni niebla, limitado a la lata (C5).
3. Pasar el humo a gris hollín (C6).
4. Girar la lata, si hace falta, para que «1 KG» mire a cámara (C4).

**gameplay-programmer:** nada. No hay código: `cine_shots.json` y `cine_director.gd` no cambian.

**Aviso para el Productor:** el brief T-391 dice que la 0417 «sustituye a» `can_peach_syrup.glb`. Esa sustitución vale **solo** para `tento_can_scene.gd`. El glb del *placeholder* **no se borra**: lo usa `cine_stage.tscn` (`ExtResource 1_can`). Si algún día se quiere unificar la lata-carga del plano con la carga del tablero (`mine.glb`), será una decisión aparte de esta.
