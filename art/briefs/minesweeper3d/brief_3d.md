# Brief 3D — minesweeper3d (MVP)

> **T-562: alineado a GDD v4 §4.2** (Tento sin casco, chaleco, gafas ni linterna; arnés de cuero, tubo de lata y etiqueta).
>
> **OBSOLETO PARA TENTO (T-021.A0, 13-12-2026).** El apartado G (Tento) está descartado (v1, L-001,
> L-005), vara incluida. Para el personaje manda `art/briefs/minesweeper3d/brief_tento_v2.md`. El resto
> de apartados (A–F y H: losas, mina, bandera, bordillo, plataforma, diorama) sigue vigente.

Versión 1.1 · T-005b · Director de arte → **artista-3d**
Cambios en la v1.1: apartado G (Tento) reescrito, sin lámpara, con hocico protagonista, regla de
anchura y agarre de la vara. Las correcciones concretas sobre el modelo actual están en
`art/reviews/minesweeper3d/T-007-T-009-review.md`.
Lee antes: `art/style-guide/minesweeper3d/style-guide.md` (paleta, presupuestos y convenciones de los
§3, §6 y §10). Todo lo que no se repite aquí está en la guía.

## Reglas comunes a todos los assets

- **Herramienta:** Blender. Un `.blend` por asset en `art/source/3d/<categoria>/`.
- **Exportación:** `.glb` en `game/assets/models/<categoria>/`, con +Y arriba, transformaciones
  aplicadas, materiales incluidos y sin cámaras ni luces.
- **Materiales:** colores planos. Principled BSDF con el color base del token; el nombre del material
  es el token (`pal_tile_lid`, etc.). Roughness 0,75 y Metallic 0 salvo las excepciones de la guía (§6.2).
- **Sombreado:** suave con «Smooth by Angle» a 30°. Bisel en las aristas duras (1–2 segmentos).
- **Origen:** centro de la base, en el punto de apoyo, salvo que se diga otra cosa.
- **Frente:** mira a −Y en Blender. El norte del tablero es +Y.
- **Nada de texturas de imagen.**
- **Orden de producción recomendado:** losas → bandera → mina → bordillo y plataforma → topo → diorama.
  Las losas desbloquean al programador antes que nada.

**Referencias de tono (no de copia):** piezas de juegos de mesa de madera, juguetes de madera
torneada y pintada, maquetas de tren, cortes de terreno de libros de texto.

---

## A. Losa tapada — `tile_covered`

- **Fuente:** `art/source/3d/board/tile_covered.blend`
- **Exportado:** `game/assets/models/board/tile_covered.glb`
- **Qué es:** la tapa pintada de una losa sin sondear. Hay 100 en pantalla.
- **Medidas:** huella de 1,90 × 1,90 m. Cara superior a **z = +0,05**, cara inferior a **z = −0,10**
  (grosor de 0,15 m). Bisel redondeado de 0,04 m en las 4 aristas superiores. Origen en el centro de
  la huella a z = 0 (el nivel de la losa abierta), **no** en la base.
- **Detalle:** solo forma. Opcional: una hendidura de dedo muy suave (0,01 m de profundidad) en el
  centro de la tapa si no sube de los 80 triángulos. Nada que compita con el resaltado.
- **Materiales:** cara superior `pal_tile_lid`; laterales y bisel inferior `pal_tile_lid_side`.
- **Presupuesto:** ≤ 80 triángulos.
- **Aprobación:** a 10 m y 45° se distingue de la losa abierta por valor y por altura; la arista
  superior biselada atrapa luz; origen y cotas exactos (se miden en Blender).

## B. Losa destapada — `tile_open`

- **Fuente:** `art/source/3d/board/tile_open.blend`
- **Exportado:** `game/assets/models/board/tile_open.glb`
- **Qué es:** la madera clara de debajo. Sobre ella el programador pone el glifo del número.
- **Medidas:** huella de 1,90 × 1,90 m. Cara superior a **z = 0,0** y perfectamente plana (el glifo
  va a z = +0,005). Inferior a z = −0,10. Bisel de 0,02 m en las aristas superiores. Origen en el
  centro a z = 0.
- **Materiales:** cara superior `pal_tile_open`; laterales `pal_tile_open_side`.
- **Presupuesto:** ≤ 60 triángulos.
- **Nota:** la losa de la mina detonada es este mismo modelo con el material cambiado a
  `pal_tile_boom` (lo hace el tech-artist). No hagas una variante.
- **Aprobación:** cara superior plana sin vértices interiores que hundan el glifo; valor claro que
  contrasta con la tapada.

## C. Mina — `mine`

- **Fuente:** `art/source/3d/props/mine.blend`
- **Exportado:** `game/assets/models/props/mine.glb`
- **Qué es:** mina de broma, juguete redondo. Aparece sobre la losa abierta al perder.
- **Forma:** un «flan» o seta achatada: cuerpo redondeado de Ø 1,00 m y 0,30 m de alto, con un anillo
  de 8 tacos redondos alrededor del ecuador y un **botón rojo** abombado arriba (Ø 0,22 m, 0,10 m de
  alto). Alto total ≤ 0,45 m. Simpática, nada realista: sin cables, sin textos, sin símbolos de
  peligro.
- **Origen:** centro de la base, a z = 0 (se apoya sobre la losa abierta).
- **Materiales:** `pal_mine_body`, `pal_mine_stud`, `pal_mine_button`.
- **Presupuesto:** ≤ 500 triángulos.
- **Aprobación:** a 10 m se lee como «disco oscuro con botón rojo» sobre la losa clara; no tapa más de
  una losa; tono de juguete.

## D. Bandera — `flag`

- **Fuente:** `art/source/3d/props/flag.blend`
- **Exportado:** `game/assets/models/props/flag.glb`
- **Qué es:** la marca que el jugador pone sobre una losa tapada.
- **Forma:** peana de madera redonda (Ø 0,30 m, 0,06 m de alto), mástil de madera (Ø 0,05 m) y tela
  triangular o banderín de 0,55 m de ancho y 0,40 m de alto con una ligera ondulación fija (3–4
  segmentos). Un círculo crema `pal_cream` en el centro de la tela, por las dos caras. **Alto total
  1,10 m.** La tela apunta hacia +X.
- **Origen:** centro de la base de la peana, a z = 0. El programador lo coloca sobre la tapa a
  y = 0,05.
- **Materiales:** `pal_flag_cloth`, `pal_cream`, `pal_stick_wood`, `pal_flag_base`.
- **Presupuesto:** ≤ 250 triángulos.
- **Separación de piezas:** la tela es un objeto aparte, hijo del mástil (para un posible balanceo
  procedural). Todo va en el mismo `.glb`.
- **Aprobación:** a 10 m se lee como bandera roja desde las 4 vistas de cámara; la tela tiene
  grosor o doble cara (no desaparece de canto); no supera 1,10 m.

## E. Bordillo — `curb_straight` y `curb_corner`

- **Fuente:** `art/source/3d/board/curb.blend` (los dos objetos en el mismo fichero)
- **Exportado:** `game/assets/models/board/curb_straight.glb` y `game/assets/models/board/curb_corner.glb`
- **Qué es:** el borde bajo que encierra el tablero y la plataforma de salida. Lo monta el programador
  por piezas, así que deben encajar sin huecos.
- **`curb_straight`:** 2,00 m de largo (eje X) × 0,30 m de ancho × 0,25 m de alto. Se coloca con la base a
  y = −0,10 y su cara superior queda a +0,15 sobre la losa abierta (dato `curb_height_m` de
  `board.json`). Remate superior redondeado con bisel de 0,04 m. Origen en el centro de la cara
  inferior.
- **`curb_corner`:** poste de 0,30 × 0,30 m y 0,30 m de alto (asoma 0,05 m sobre el bordillo), con
  remate redondeado tipo pomo. Origen en el centro de la base. Sirve para esquinas exteriores e
  interiores (las del entrante de la plataforma).
- **Materiales:** `pal_curb` (cuerpo) y `pal_curb_cap` (remate superior y pomo).
- **Presupuesto:** ≤ 60 y ≤ 80 triángulos.
- **Aprobación:** 10 rectos + 1 esquina por lado montan un tablero de 20 m sin solapes visibles.
- **Al exportar:** cada pieza a su `.glb` con la ubicación del objeto en (0, 0, 0). En el `.blend`,
  `curb_corner` está desplazado a x = 2 para verlo al lado del recto. Si se exporta así, el poste sale
  desplazado 2 m.

## F. Plataforma de salida — `start_platform`

- **Fuente:** `art/source/3d/board/start_platform.blend`
- **Exportado:** `game/assets/models/board/start_platform.glb`
- **Qué es:** la casilla donde empieza el topo, fuera del tablero y frente al borde sur.
- **Medidas:** huella de 1,90 × 1,90 m, cara superior a z = +0,05 (al nivel de la losa tapada, para que
  la transición sea plana), inferior a z = −0,10. Origen en el centro a z = 0.
- **Diseño:** madera clara `pal_platform` con un marco de franjas diagonales alternas
  `pal_platform_stripe` / `pal_ink` de 0,15 m de ancho y una **flecha** grande pintada
  (`pal_platform_stripe`) que apunta a **+Y** (norte, hacia el tablero). Franjas y flecha como
  geometría coplanaria o con 1 mm de relieve, sin texturas.
- **Presupuesto:** ≤ 300 triángulos.
- **Aprobación:** se distingue a simple vista de cualquier losa; la flecha apunta al tablero.

## G. Tento, el topo humanoide con su vara — `mole`

- **Fuente:** `art/source/3d/characters/mole.blend`
- **Exportado:** no exportes el personaje. El animador crea el rig en este mismo `.blend` y exporta
  `game/assets/models/characters/mole.glb` con las animaciones. Tú entregas la malla lista para rig.
- **Diseño:** sigue la guía §7 al pie de la letra (proporciones, vestuario, silueta, vara,
  restricciones y paleta). Resumen: topo de juguete de 1,40 m, cuerpo de bolo, piernas cortas, manos
  de pala con 4 garras romas, **hocico largo y rosa con nariz en bola** (el rasgo principal), bigotes,
  ojos de punto, **cabeza al descubierto (sin casco)**, **arnés de cuero** con tubo de lata y etiqueta
  del lote (`tento_tag_label`), y vara de 1,50 m.
- **Prohibido (GDD v4 §4.2):** casco, chaleco, gafas de cualquier tipo, lámpara o linterna, y nada
  que convierta la vara en un bastón (guía §7.6 y §7.7).
- **Pose:** **A-pose** con los brazos a 45° bajo la horizontal, las palmas hacia abajo, las piernas
  rectas y algo separadas (pies a 0,20 m entre sí) y las garras de la mano izquierda ligeramente
  separadas. La mano derecha va cerrada sobre la vara (ver «Vara»). Mirando a −Y. Pies apoyados en
  z = 0. Origen en el suelo, entre los pies.
- **Anchura:** en esta pose no hay límite (se esperan 0,90–1,20 m con brazos). El límite de
  ≤ 0,80 m y el círculo de radio 0,55 m se miden en la pose `idle` y son trabajo del animador (guía
  §7.2, «Regla de anchura»).
- **Topología lista para rig:**
  - Una sola malla para el cuerpo (cabeza, torso, brazos y piernas) con al menos 3 loops en codos,
    rodillas, hombros, caderas, muñecas y tobillos, 2 en el cuello y **3 a lo largo del hocico** (para
    el hueso `snout`). Cada garra de la mano izquierda lleva 2 loops en la base para poder cerrarse.
  - El **arnés** (con tubo y etiqueta) y la **vara** son objetos aparte (se pegan rígidos a un hueso o se
    pesan fácil). La nariz, los ojos y los bigotes pueden ir en la malla del cuerpo (los bigotes como
    islas cerradas).
  - Malla cerrada, **0 n-gons en el cuerpo** (los triángulos se toleran en la coronilla y en las
    plantas), normales hacia fuera, sin vértices sueltos.
  - Simetría en X (el modificador Mirror ya aplicado al entregar). La única asimetría permitida es la
    mano derecha cerrada.
- **Vara:** objeto `mole_stick`, de 1,50 m y Ø 0,04 m, con el despiece de la guía §7.6 (punta 0–0,12,
  abrazadera 0,12–0,15, madera, empuñadura 1,22–1,47 y tapón 1,47–1,50 m, medido desde la punta).
  - **Mano derecha** modelada cerrada en puño sobre la empuñadura: palma `pal_mole_skin` contra la vara,
    las 4 garras curvadas alrededor y un canal interior de Ø 0,05 m. Sin huecos visibles entre la mano
    y la vara, y sin que la vara atraviese los dedos.
  - **Colocación en la A-pose:** con la palma hacia abajo y el brazo a 45°, el canal del puño queda
    paralelo al eje Y. La vara va **horizontal a lo largo de Y, con la punta metálica hacia −Y**
    (delante) y el centro de la empuñadura en el centro del puño. Delante del puño sobresalen
    1,345 m y detrás 0,155 m. No toca el suelo y no hace falta.
  - **Origen** del objeto en el centro de la empuñadura (a 1,345 m de la punta), con rotación y
    escala aplicadas.
  - La mano izquierda va abierta, en pala. El animador la cierra sobre la madera con `fingers.L`.
- **UVs:** desplegado limpio sin solapes del cuerpo (aunque hoy no lleve textura).
- **Materiales (10 como máximo):** `pal_mole_fur`, `pal_mole_fur_light`, `pal_mole_skin`,
  `pal_mole_claw`, `pal_mole_eye`, ~~`pal_helmet`~~, `pal_cream`, ~~`pal_vest`~~ (retirados, T-570: sin casco ni chaleco), `pal_stick_wood`,
  `pal_stick_metal`, `pal_stick_grip` (la vara puede compartir `pal_stick_wood` y sumar las
  otras dos; si te pasas de 10, une `pal_mole_claw` con `pal_cream`).
- **Presupuesto:** ≤ 5.000 triángulos en total, de los que la vara ≤ 200.
- **Entrega para revisión:** render o captura del viewport de frente, perfil, espalda, 3/4 y
  **cenital**, y dos siluetas negras desde la cámara de juego (45°, 10 m) junto a una losa de 1,9 m:
  una con Tento **de perfil** y otra de 3/4 frontal.
- **Aprobación:**
  - Altura de 1,40 m ± 0,03 sin vara, medida a la coronilla.
  - A-pose: brazos a 45° y de 0,45 m. No se mide anchura (guía §7.2).
  - Sin casco, chaleco, lámpara, gafas ni nada en la frente. Cabeza al descubierto.
  - Punta de la nariz en y ≤ −0,46 m. En la silueta de perfil desde la cámara de juego, la nariz
    se separa claramente de la frente.
  - En silueta se reconocen el hocico con la nariz en bola, el arnés y la vara.
  - Garras romas, sin puntas afiladas.
  - Vara con el despiece de §7.6, en el puño derecho y con el origen en el centro de la empuñadura.
  - Sin rasgos de género marcados ni parecido con personajes existentes.
  - Topología: loops en articulaciones y en el hocico, 0 n-gons en el cuerpo, A-pose limpia.
  - Lectura sobre la losa tapada: pelaje oscuro contra valor medio, arnés de cuero y hocico rosa
    visibles.
  - ≤ 5.000 triángulos (vara ≤ 200) y ≤ 10 materiales.

## H. Diorama (entorno) — `diorama`

- **Fuente:** `art/source/3d/environment/diorama.blend`
- **Exportado:** `game/assets/models/environment/diorama.glb`
- **Qué es:** el escenario que rodea el tablero (guía §9). Todo en un objeto raíz con hijos.
- **Coordenadas:** centro del tablero en el origen; tablero en x, y ∈ [−10, 10]; celda de salida
  centrada en (−1, −11) (guía §10).
- **Contenido:**
  1. **Bloque del diorama:** cara superior de 32 × 32 m con césped `pal_grass` a **z = −0,10**. Dentro, como
     caras coplanarias del mismo bloque (sin z-fighting), la zona del tablero de 20 × 20 m y la celda
     de salida (x ∈ [−2, 0], y ∈ [−12, −10]) en `pal_board_joint`: es el fondo que se ve por las juntas.
     Laterales del bloque hasta z = −3,0 con el corte en 3 capas onduladas (`pal_soil`,
     `pal_soil_dark`, `pal_rock`) y alguna piedra incrustada.
  2. **Toperas:** 5–7 montículos de tierra `pal_soil` (Ø 0,8–1,4 m) y 10–15 matas de hierba
     `pal_grass_dark` en el césped, **a más de 1,5 m del bordillo** para no tapar el borde del tablero.
  3. **Mesa:** plano de 120 × 120 m en `pal_table` a z = −3,0, con una veta suave modelada (2–3
     tablones con junta) y bordes fuera de cámara.
  4. **Props gigantes de fondo:** 2 o 3, a más de 25 m del centro: un lápiz tumbado `pal_prop_blue`
     (unos 40 m), una regla `pal_prop_cream` y un dado de madera. Desaturados en la práctica por la
     distancia. Nunca dentro del radio de la cámara (14 m + margen) alrededor del tablero.
- **Presupuesto:** ≤ 12.000 triángulos en total, de los que props de fondo ≤ 4.500.
- **No incluye:** losas, bordillo ni plataforma (son piezas aparte), ni luces, ni cielo.
- **Aprobación:** desde cualquier punto de cámara permitido (30–70°, 6–14 m, girando 360°) el
  entorno no compite con el tablero; la zona oscura coincide con las cotas; se entiende «maqueta
  sobre una mesa» y el corte de tierra se ve desde las inclinaciones bajas.

---

## Entrega y revisión

Al terminar cada asset, deja el `.blend` y el `.glb` en sus rutas e indica en tu informe el número de
triángulos y los materiales de cada uno. El director de arte revisa con capturas del viewport y
escribe `art/briefs/minesweeper3d/<ID>-review.md`. **Primera entrega pedida:** las dos losas y la
bandera, para que el programador integre cuanto antes.
