# Revisión T-007 (3D) y T-009 (2D) — minesweeper3d

Director de arte · 13-12-2026 · Encargo T-005b
Referencias: `art/style-guide/minesweeper3d/style-guide.md` **v1.1** y `art/briefs/minesweeper3d/brief_3d.md`
**v1.1** (corregidos en este mismo encargo), `brief_2d.md` v1.0 y `design/reviews/minesweeper3d/T-004-review.md`.

**Método.**
- **3D:** abrí cada `.blend` en Blender 5.3 en solo lectura (no se guardó nada) y medí con script las
  cotas, los triángulos, los n-gons, los materiales con su HEX, el sombreado y el origen. Después
  revisé las capturas de `_previews/` y rendericé vistas propias con `look`.
- **2D:** abrí los PNG y medí con script las dimensiones, los colores, la pureza de la máscara, la
  altura de los glifos y el encaje del anillo. También analicé la tabla `cmap` de la fuente.
- **Daltonismo:** GIMP respondía a `check_server`, pero el resto de llamadas fallaron porque el
  permiso se pide a la oficina y la oficina no respondía (`fetch failed`). No pude usar el filtro de
  visualización de GIMP. Repetí la prueba con la simulación de Machado 2009 (severidad 1,0) y medí
  ΔE en CIELAB. Ver §3.

---

## Resumen: qué pasa ya al tech-artist

| Asset | Fichero | Veredicto | ¿Al tech-artist ya? |
|---|---|---|---|
| Losa tapada | `art/source/3d/board/tile_covered.blend` | **Aprobado** | Sí |
| Losa destapada | `art/source/3d/board/tile_open.blend` | **Aprobado** | Sí |
| Bandera | `art/source/3d/props/flag.blend` | **Aprobado** | Sí |
| Bordillo (recto y esquina) | `art/source/3d/board/curb.blend` | **Aprobado** (nota de exportación) | Sí |
| Plataforma de salida | `art/source/3d/board/start_platform.blend` | **Aprobado** | Sí |
| Mina | `art/source/3d/props/mine.blend` | **Aprobado con cambios** (menor) | Tras el retoque |
| Diorama | `art/source/3d/environment/diorama.blend` | **Aprobado con cambios** (menor) | Tras el retoque |
| Tento | `art/source/3d/characters/mole.blend` | **Rechazado para rig** (se corrige sobre la malla actual, no se rehace) | No. Pasa al animador cuando se apruebe |
| Glifos 1–8 | `game/assets/textures/tile_glyphs_albedo.png` | **Aprobado** | Sí |
| Cruz de bandera errónea | `game/assets/textures/tile_cross_albedo.png` | **Aprobado** | Sí |
| Fuente Fredoka | `game/assets/ui/fonts/Fredoka.ttf` | **Aprobado** con condiciones de integración | Sí (ver notas) |
| Icono de mina | `game/assets/ui/hud/icon_mine.png` | **Rechazado** | No. Hasta que se redibuje, el HUD puede usar el actual como provisional |
| Icono de bandera | `game/assets/ui/hud/icon_flag.png` | **Aprobado** | Sí |
| Icono de reloj | `game/assets/ui/hud/icon_clock.png` | **Aprobado** | Sí |
| Placa | `game/assets/ui/hud/panel_plaque.png` | **Aprobado** | Sí |
| Placa pequeña | `game/assets/ui/hud/panel_chip.png` | **Aprobado** | Sí |
| Tecla | `game/assets/ui/hud/keycap.png` | **Aprobado** | Sí |
| Cinta de victoria | `game/assets/ui/hud/ribbon_victory.png` | **Aprobado** | Sí |
| Cinta de derrota | `game/assets/ui/hud/ribbon_defeat.png` | **Aprobado** | Sí |
| Anillo «mantén R» | `game/assets/ui/hud/hold_ring_track.png` y `hold_ring_fill.png` | **Aprobado** | Sí |

---

## 1. Decisión: el conflicto entre la A-pose y el ancho ≤ 0,70 m

El artista-3d tiene razón: el brief v1.0 era imposible de cumplir. Con hombros a unos ±0,26 m y brazos
de 0,45 m a 45°, la A-pose mide entre 0,9 y 1,2 m de ancho. El modelo mide 0,99 m y es correcto.
**La regla nueva (guía §7.2, «Regla de anchura») es esta:**

1. **Pose de rig (A-pose, en el `.blend` de modelado):** no tiene límite de anchura. Se mantienen
   los brazos a 45° y de 0,45 m. **El 0,99 m actual es válido.**
2. **Pose de juego (`idle` y `walk`), que mide el animador:** cuerpo con brazos ≤ 0,80 m. Todo, vara
   incluida, cabe desde arriba en un círculo de radio 0,55 m, porque el borde de la losa vecina está
   a 0,95 m del centro. Solo `probe`, `flag`, `victory` y `defeat` pueden salir de él.
3. La cápsula de colisión (r = 0,3 m) es de jugabilidad: los brazos y la vara pueden salir de ella.

El brief 3D v1.1 y el brief de animación v1.1 ya lo recogen.

---

## 2. Revisión 3D

### 2.1 Losa tapada — `tile_covered`: **Aprobado**
52 triángulos (límite 80). Huella de 1,90 × 1,90 m, de z = −0,10 a +0,05 y origen en z = 0, como pide
el brief. Materiales `pal_tile_lid` `#4E8B8A` y `pal_tile_lid_side` `#3B6B6A` exactos, con R 0,75 y
M 0. El bisel superior atrapa la luz. Se distingue de la abierta por valor y por altura.

### 2.2 Losa destapada — `tile_open`: **Aprobado**
20 triángulos (límite 60). Cara superior plana a z = 0,0 y fondo a −0,10. `pal_tile_open` y
`pal_tile_open_side` exactos.

### 2.3 Bandera — `flag`: **Aprobado**
178 triángulos (límite 250). Alto de 1,10 m exacto. Tela de 0,55 × 0,40 m hacia +X, con grosor y
ondulación, hija de `flag_mast`. Peana de Ø 0,30 × 0,06 m. Cuatro materiales con su token exacto.

### 2.4 Bordillo — `curb_straight` y `curb_corner`: **Aprobado**
28 y 68 triángulos (límites 60 y 80). Recto de 2,00 × 0,30 × 0,25 m y poste de 0,30 × 0,30 × 0,30 m.
`pal_curb` y `pal_curb_cap` exactos.
- **Nota de exportación (obligatoria):** en el `.blend`, `curb_corner` está en x = 2,0. Hay que
  exportar cada pieza con la ubicación del objeto en (0, 0, 0), o el poste saldrá desplazado 2 m.

### 2.5 Plataforma de salida — `start_platform`: **Aprobado**
97 triángulos (límite 300). Cara superior a z = 0,05, con 1 mm de relieve en franjas y flecha. La flecha
apunta a +Y. Franjas `pal_platform_stripe` / `pal_ink` y fondo `pal_platform`. Se distingue de
cualquier losa.

### 2.6 Mina — `mine`: **Aprobado con cambios** (menor)
448 triángulos (límite 500). Alto de 0,40 m (límite 0,45) y Ø 1,05 m con los tacos. Tres materiales
exactos, y `pal_mine_stud` con M 0,6 y R 0,4 como pide la guía. Se lee como «disco oscuro con botón
rojo» y conserva la silueta de mina que pidió el director creativo.

**Cambio:**
1. Los 8 tacos se ven facetados porque sus aristas están marcadas como afiladas (`sharp_edge`, 288
   aristas en total). Quita la marca de afilado en las aristas de los tacos para que tengan
   sombreado suave (guía §6.2: «madera torneada, no cristal facetado»). Las aristas afiladas del
   bisel del cuerpo pueden quedarse.

### 2.7 Diorama — `diorama`: **Aprobado con cambios** (menor)
3.332 triángulos (límite 12.000) y props de fondo de 264 (límite 4.500). Zona de `pal_board_joint`
exacta: x ∈ [−10, 10], y ∈ [−12, 10], con la celda de salida incluida. Césped a z = −0,10, corte en
tres capas hasta −3,0 y mesa a −3,0. Siete toperas (5–7) y 14 matas (10–15). Lápiz de 38,7 m, regla y
dado, todos a más de 25 m del centro. Se entiende «maqueta sobre una mesa».

**Cambios:** la guía pide nada a menos de 1,5 m de la cara exterior del bordillo, que está en ±10,3 m
y alrededor de la plataforma en x ∈ [−2,3, 0,3], y ≥ −12,3. Hay que mover estos elementos:

| Elemento | Centro actual (x, y) | Distancia al bordillo | Mover a (x, y) |
|---|---|---|---|
| Mata de hierba | (−11,8, −9,5) | 1,4 m | (−12,2, −9,5) |
| Mata de hierba | (11,8, 9,0) | 1,4 m | (12,0, 9,0) |
| Mata de hierba | (10,5, −11,5) | 1,2 m (esquina SE) | (11,2, −12,2) |
| Topera Ø 1,0 m | (−12,2, −4,0) | 1,4 m | (−12,4, −4,0) |

### 2.8 Tento — `mole`: **Rechazado para rig**

La base es buena y se conserva: altura de 1,402 m, cuerpo de bolo, piernas cortas, manos de pala de
0,16 m, chaleco con bolsillos y franja, ojos de punto, 3.348 triángulos y 10 materiales con su token.
**No se rehace: se corrige sobre esta malla.** Se rechaza porque lleva lámpara (incumple el GDD
v1.1 §4), porque el hocico no se lee en la silueta de juego y porque la topología no está lista
para el rig.

Medidas actuales: punta de la nariz en y = −0,413, borde del ala en y = −0,356 (la nariz solo asoma
0,057 m), nariz de Ø 0,116 m, cara en y ≈ −0,20, 143 n-gons en `mole_body` (tobillos, caderas,
hombros, codos y cuello) y vara vertical con la empuñadura entre 0,35 y 0,585 m desde la punta.

**Cambios exactos, en este orden:**

**A. Quitar la lámpara (casco, `mole_helmet`)**
1. Borra la isla de la lámpara: 32 caras, entre y −0,325 y −0,17 y entre z 1,249 y 1,351, delante y
   arriba de la cúpula.
2. Borra también la franja crema vertical de la frente con su círculo, y el dibujo crema en zigzag de
   la coronilla. En la frente no queda nada.
3. Pon una sola franja reflectante horizontal `pal_cream` de 0,04 m de alto alrededor de la cúpula,
   justo encima del ala.

**B. Nuevo rasgo de silueta: casco con muesca y nervio (guía §7.3)**
4. **Muesca del hocico:** recorta delante del ala una U centrada de 0,16 m de ancho y 0,06 m de fondo,
   con las esquinas redondeadas. Fondo de la muesca en y ≥ −0,30 m. El resto del ala no cambia.
5. **Nervio central:** añade una cresta naranja (`pal_helmet`) de 0,06 m de ancho y 0,025 m de alto
   de delante atrás por el centro de la cúpula. La altura total con el nervio no puede pasar de
   1,43 m.
6. Ensancha la cúpula de 0,58 a 0,62 m (solo en X e Y, sin subir la altura) para compensar el volumen
   que se pierde con la lámpara.

**C. El hocico como protagonista (`mole_body`, guía §7.2 y §7.4)**
7. Alarga el morro hasta que la punta de la nariz quede en **y ≤ −0,46 m** (0,26 m desde la cara),
   con una ligera inclinación hacia arriba (unos 10°). El centro de la nariz se queda a z ≈ 1,0–1,05,
   por debajo del ala.
8. Nariz en bola de **Ø 0,14 m**, más gruesa que la punta del morro.
9. Color: la base del morro en `pal_mole_fur_light` y los **0,12 m delanteros del morro más la nariz
   en `pal_mole_skin`** (hocico rosa, como pide narrativa).
10. Pon **3 loops** a lo largo del morro para el hueso `snout`.
11. **Bigotes:** 2 por lado, cilindros de Ø 0,015 × 0,09 m en `pal_mole_fur_light`, como islas
    cerradas dentro de `mole_body`. Salen de los lados del hocico, en la transición de pelo a rosa,
    hacia atrás y afuera a 30°.

**D. Brazos y manos**
12. Los brazos se quedan como están: A-pose a 45° y unos 0,45 m de largo. La anchura de 0,99 m es
    válida (ver §1).
13. **Garras romas:** las 4 garras de cada mano tienen que ir paralelas en el borde delantero de la
    pala, no convergiendo en punta. Miden 0,045 m de largo, Ø 0,025 m en la base y tienen la punta
    redondeada. Ahora son conos afilados.
14. **Mano izquierda:** abierta en pala, con 2 loops en la base de cada garra para que pueda
    cerrarse.

**E. Vara y agarre (`mole_stick`, guía §7.6)**
15. Rehaz el despiece de la vara desde la punta: punta cónica `pal_stick_metal` de 0 a 0,12 m;
    abrazadera `pal_stick_metal` de 0,12 a 0,15; madera `pal_stick_wood` de 0,15 a 1,22;
    **empuñadura** `pal_stick_grip` (Ø 0,05) de 1,22 a 1,47; y tapón redondeado `pal_stick_metal` de
    1,47 a 1,50. Ahora la empuñadura está cerca de la punta y hay metal hasta 0,6 m.
16. **Mano derecha cerrada en puño** sobre la empuñadura: palma `pal_mole_skin` contra la vara, 4
    garras curvadas alrededor y un canal interior de Ø 0,05 m. Sin huecos y sin que la vara atraviese
    los dedos. Es la única asimetría permitida.
17. **Colocación:** vara horizontal a lo largo de Y, con la punta hacia −Y (delante) y el centro de la
    empuñadura en el centro del puño. Delante sobresalen 1,345 m y detrás 0,155 m. Ahora está vertical,
    apoyada en el suelo, y la mano no la agarra.
18. **Origen** de `mole_stick` en el centro de la empuñadura (a 1,345 m de la punta), con rotación y
    escala aplicadas.

**F. Topología (`mole_body`)**
19. **0 n-gons:** pasa a quads los 143 n-gons de 5 a 9 lados en tobillos (z ≈ 0,1), caderas
    (z ≈ 0,3–0,4), hombros y codos (z ≈ 0,6–0,8) y cuello (z ≈ 1,0–1,1). Los triángulos solo se toleran
    en la coronilla y en las plantas.
20. Mantén los 3 loops en las articulaciones y los 2 del cuello, y el mirror aplicado.

**G. Entrega para la segunda revisión**
21. Capturas de frente, perfil, espalda, 3/4 y **cenital**, y dos siluetas negras desde la cámara de
    juego (45°, 10 m) junto a una losa de 1,9 m: una **de perfil** y otra de 3/4 frontal. En la de
    perfil, la nariz tiene que separarse claramente del ala.
22. En el informe: triángulos (≤ 5.000, vara ≤ 200), materiales (≤ 10), punta de la nariz en y,
    fondo de la muesca en y, altura total y número de n-gons (0).

Cuando lo apruebe, el modelo pasa al **director creativo**, que según la tabla de riesgos del GDD v1.1
revisa el modelo antes de animarlo, y después al animador (T-008).

---

## 3. Prueba de daltonismo (glifos)

**Método.** No pude usar el filtro de GIMP (ver «Método» arriba). Simulé protanopia, deuteranopia
y tritanopia con las matrices de Machado, Oliveira y Fernandes (2009, severidad 1,0) sobre los HEX
de la guía y medí ΔE CIE76 entre todos los pares. La lámina resultante está en
`art/reference/minesweeper3d/number_colors_cvd_machado.png` (filas: normal, protanopia,
deuteranopia, tritanopia). Coincide con lo que ya se veía en la prueba del artista-2d
(`art/source/2d/textures/tile_glyphs_cvd_test.png`).

**Resultado con los colores de la v1.0: no pasa.**
- Deuteranopia: el **2 y el 6 dan el mismo gris** (ΔE 2,6), y el 2–8 y el 6–8 quedan a ΔE 9,4 y 11,7.
- Protanopia: el **2 y el 8** quedan a ΔE 6,2.
- La guía v1.0 daba el 6 por «más oscuro» que el 2, pero simulados tienen el mismo L* (42 frente a 44).

**Decisión (guía v1.1 §4.2, colores definitivos):** el 2 pasa a `#00695C` y el 6 a `#9C2F8F`. El
resto no cambia. Con estos colores, el par más débil en cualquier tipo de visión sube a **ΔE 11,5**
(el 3–5 con protanopia, separado por valor). El 2 gana contraste: 6,1 : 1 sobre el halo y 4,8 : 1
sobre la losa. **La textura de los glifos es una máscara y no hay que volver a exportarla.**

**Pendiente fuera de arte:** cambiar el 2 y el 6 en `design/data/minesweeper3d/board.json`,
`game/data/minesweeper3d/board.json` y la tabla de `design/specs/minesweeper3d/T-003-core.md`.

---

## 4. Revisión 2D

### 4.1 Glifos — `tile_glyphs_albedo.png`: **Aprobado**
1024 × 512 px, con un atlas de 4 × 2 en el orden correcto. Máscara limpia: el 97,1 % de los píxeles
opacos es blanco o negro puro, y el resto es antialiasing. Altura de los dígitos entre 200 y 201 px
(78 % de la celda) y halo de unos 16 px, igual en los ocho. El 1 lleva pie y pico y el 7 no tiene
barra. Al 12 % (`tile_glyphs_12pct_test.png`) se leen los 8 sin dudar.
- **Recomendado, no bloquea:** el 3 (en el centro) y el 5 (en el remate inferior) tienen una pequeña
  contraforma cerrada en forma de lágrima. Al 12 % no molesta, pero si se retoca la fuente,
  mejor abrirlas.
- **Recomendado, no bloquea:** regenera `tile_glyphs_preview.png` y `tile_glyphs_cvd_test.png` con el
  2 `#00695C` y el 6 `#9C2F8F` para que el material de referencia coincida con la guía.

### 4.2 Cruz — `tile_cross_albedo.png`: **Aprobado**
256 × 256 px, máscara blanca y negra limpia, brazos redondeados y unos 20 % de grosor. Asoma por los
cuatro brazos detrás de la bandera.

### 4.3 Fuente — `Fredoka.ttf`: **Aprobado**, con condiciones de integración
Tiene `¡ ¿ ñ Ñ á é í ó ú ü` y sus mayúsculas, y también `−` (U+2212), así que se puede usar el signo
menos tipográfico. Licencia OFL junto al fichero. Medido en la propia fuente:
- **Es una fuente variable** (`wght` de 300 a 700, `wdth` de 75 a 125) y por defecto es **Light (300)**.
  En Godot hay que usar un `FontVariation` con **`wght` 600** para el HUD y **700** para los títulos.
  Si no, el texto sale fino y no cumple la guía §8.
- **Los dígitos no son tabulares** y no tiene la función `tnum`. Las anchuras varían: el «1» mide 396
  unidades y el resto entre 524 y 608. Para que el cronómetro no baile, cada dígito va en una celda de
  ancho fijo (el ancho del «0» al tamaño de uso). Es tarea de programación, no de arte.

### 4.4 Icono de mina — `icon_mine.png`: **Rechazado**
Colores y contorno correctos, pero está dibujado **en planta**, visto desde arriba, y el brief pide
**3/4 frontal**. En planta, el disco con 8 tacos alrededor parece una **rueda dentada**, el icono
universal de «ajustes», y a 48 px no se lee como mina, que es lo que pide el criterio de aprobación.

**Cambios:** redibújalo en vista 3/4 frontal, como la mina 3D vista desde unos 30°:
- disco achatado `#2B2A33`, más ancho que alto (proporción de unos 3 : 1);
- tacos `#8C8C96` solo en el ecuador, donde se ven: 4 o 5 de frente y los de los lados recortados
  por el perfil;
- botón rojo `#D93A2B` abombado encima, centrado;
- contorno `ui_ink` de 6 px, 128 × 128 px y el mismo brillo que el icono de bandera.

Compruébalo a 48 px junto al reloj y la bandera. Hasta que esté, el HUD puede usar el actual como
provisional.

### 4.5 Icono de bandera — `icon_flag.png`: **Aprobado**
Paleta exacta (`#D93A2B`, `#D9B37A`, `#5C3B26` y círculo crema) y contorno de 6 px. Se reconoce a
48 px y coincide con la bandera 3D.

### 4.6 Icono de reloj — `icon_clock.png`: **Aprobado**
Esfera `ui_cream`, aro `ui_accent` y agujas `ui_ink`. Mismo set que la bandera.

### 4.7 Placas — `panel_plaque.png` (96 px) y `panel_chip.png` (64 px): **Aprobado**
Fondo `#FFF6DF`, contorno `#3B2C24` de 4 px y sombra dentro de la imagen. En la prueba 9-slice a
720 × 280 (`art/source/2d/ui/panel_plaque_9slice_test.png`) no se deforman ni las esquinas ni la
sombra.

### 4.8 Tecla — `keycap.png`: **Aprobado**
64 × 64 px, crema con canto de madera `#D9B37A` y contorno. Encaja con las placas.

### 4.9 Cintas — `ribbon_victory.png` y `ribbon_defeat.png`: **Aprobado**
256 × 64 px. La de derrota usa solo rosa, menta y lila en la nube, sin limón, igual que los restos de
humo. La de victoria mantiene `#00796B`: es su color de brief y no depende del número 2, así que no
cambia.

### 4.10 Anillo «mantén R» — `hold_ring_track.png` y `hold_ring_fill.png`: **Aprobado**
128 × 128 px. El track tiene contorno de 3 px, crema al 60 % de alfa en los píxeles 3–18 y contorno
interior. El fill ocupa exactamente los píxeles 3–18 (16 px) en `#E8772E`, así que encaja justo
dentro del contorno.

---

## 5. Notas para otros departamentos (fuera de `art/`)

- **Diseño / ingeniería:** actualizar `number_colors` (2 → `#00695C`, 6 → `#9C2F8F`) en los dos
  `board.json` y en la spec T-003.
- **Diseño:** `design/specs/minesweeper3d/T-003-core.md`, en la línea de `defeat_fall`, dice «gafas o
  casco torcidos». Tento no lleva gafas (GDD v1.1 §4), así que debe decir solo «casco torcido».
- **Tech-artist:** filtro lineal con mipmaps en toda la UI y en los glifos (no es pixel art).
  `FontVariation` `wght` 600 y 700. Exportar `curb_corner` en el origen.
