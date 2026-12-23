# Revisión T-007c — mina, diorama e `icon_mine` (segunda revisión) — minesweeper3d

Carla Banks, directora de arte · 14-12-2026
Referencias: guía `art/style-guide/minesweeper3d/style-guide.md` (la subo a **v1.4** en esta revisión,
ver §4), brief 2D §D, primera revisión `T-007-T-009-review.md`, lecciones L-005 y L-014.
Tento queda fuera (T-021).

**Método y límites.** Solo he leído PNG: `_previews/mine.png`, `diorama.png`,
`diorama_board_closeup.png`, las demás previews de props y los tres iconos del HUD a 128 px.
No he abierto Blender ni GIMP (los usan Paco y Miri) y en esta sesión no tengo intérprete para
reescalar el icono. Por eso:
- **No he medido nada en los `.blend`.** No puedo confirmar con números que se quitaron las 288
  aristas afiladas de los tacos ni que se movieron las 4 piezas del diorama. Lo que digo sale de las
  imágenes. Los números que lo cierran los tiene que poner Paco en su informe (§1.3 y §2.3).
- **El icono a 32 px es una estimación** a partir del dibujo a 128 px (factor 4). La prueba en
  píxeles se hace cuando el tech-artist active los mipmaps (§3.3).

Como pide L-005, cada asset se revisa en dos partes: **A. Atractivo** y **B. Números**.

---

## Resumen

| Asset | Veredicto | Quién corrige | ¿Al tech-artist ya? |
|---|---|---|---|
| Mina `art/source/3d/props/mine.blend` | **Rechazado.** Se corrige sobre la misma malla, no se rehace | Paco (artista-3d) | No. Tras la corrección y una preview a cámara de juego |
| Diorama `art/source/3d/environment/diorama.blend` | **Aprobado con cambios** | Paco (artista-3d) | Sí, como **provisional**. La versión final sustituye al `.glb` |
| Icono `game/assets/ui/hud/icon_mine.png` | **Aprobado** a 48 px. A 32 px, **aprobado con condición**: mipmaps activados y comprobación en píxeles | Tech-artist (importación). Miri no tiene que tocarlo | Sí, el PNG ya está en su sitio |

Lo justo primero: el retoque que pedí en la primera revisión **está hecho** en los dos modelos. Los
tacos de la mina ya tienen sombreado suave (se ve el degradado del brillo) y el diorama está
retocado. Ahora el listón es el de Tento, el que pide el CEO, y con ese listón salen cosas que en la
primera pasada dejé correr. El fallo de no verlas antes es mío y está apuntado abajo como lección.

---

## 1. Mina — **Rechazado** (corrección acotada sobre la malla actual)

### 1.1 A. Atractivo

**Lo que funciona.** Es un disco oscuro con botón rojo y se reconoce como mina a la primera. El
botón en tronco de cono, con su anillo hundido alrededor, es lo mejor de la pieza: se lee como
«no lo toques». La proporción (más ancha que alta, unos 2,6 : 1) es la correcta.

**Lo que no está a la altura:**
1. **Silueta facetada.** El cuerpo tiene unos **16 lados**. A cámara de juego (45°, 10 m) la mina
   mide unos **110 px de ancho** a 1080p, así que cada lado mide unos 20 px y se ven los quiebros en
   el contorno y en el bisel superior (franjas planas en la preview). Es justo lo que prohíbe la
   guía §6.2: «madera torneada, no cristal facetado». El sombreado suave no lo arregla, porque la
   silueta siempre se ve.
2. **Parece una lata, no un juguete torneado.** La pared es casi vertical y el bisel superior es una
   sola faceta. Le falta la panza redondeada de una pieza torneada en madera. Ahora mismo, entre los
   tacos-tornillo y el cuerpo plano, tira a **mina militar**, y la guía §1 dice «minas de broma:
   juguetes redondos, nunca armas realistas». La narrativa las llama petardos de feria: tiene que
   dar más risa que miedo.
3. **Tacos mal asentados.** Están en la banda baja del bisel, no en el ecuador. Parecen tornillos
   pegados, son pequeños para la pieza y el de la derecha se mete en el cuerpo y sale recortado por
   el perfil. Su contorno de unos 6 lados también se ve facetado.

### 1.2 B. Números (de la primera revisión, no remedidos)
448 triángulos (límite antiguo 500), 0,40 m de alto (límite 0,45), Ø 1,05 m con tacos y tres
materiales con su token. Todo correcto. El problema es la forma, no la ficha.

### 1.3 Cambios exactos (Paco)
La guía v1.4 sube el presupuesto de la mina a **800 triángulos** para poder hacerlo. Con 15 minas
reveladas al perder son 12.000, y la escena sigue bajo 40.000, porque el diorama real gasta 3.332 de
sus 12.000.

1. **Contorno de 32 lados** en el cuerpo (regla nueva de la guía §6.2). Rehaz el cuerpo como
   revolución de un perfil, con el mismo alto (0,40 m con el botón) y el mismo Ø de cuerpo.
2. **Perfil torneado** (de abajo arriba): base con radio de 0,03 m; pared con **panza convexa**,
   0,03 m más ancha a media altura que abajo; hombro superior redondeado de **radio 0,06 m en 3
   segmentos**; tapa ligeramente abombada (0,015 m en el centro). Nada de paredes rectas.
3. **Tacos:** los 8 **en el ecuador**, en el punto más ancho de la panza, repartidos cada 45°.
   Semiesferas achatadas un **25 % más grandes** que ahora, de **12 lados × 4 anillos**, hundidas un
   40 % en el cuerpo. Ninguno puede atravesar el cuerpo ni salir recortado por el perfil.
4. **Botón:** 24 lados. Mantén la forma y el anillo hundido.
5. Mantén las marcas de afilado solo en el anillo hundido del botón. En el resto, «Smooth by Angle» a
   30°.
6. Mantén los 3 materiales (`pal_mine_body`, `pal_mine_stud` con M 0,6 / R 0,4 y `pal_mine_button`).
   **No añadas colores:** el icono del HUD ya está aprobado con estos tres.

**Entrega para cerrar (L-005 y L-014):**
- Preview en color a **cámara de juego (45°, 10 m)** con la mina sobre `tile_open` y otra sobre una
  losa con la cara en `pal_tile_boom`, las dos con una losa tapada al lado como escala.
- Preview de cerca, como la actual, y otra **desde atrás en 3/4** (la cámara sigue a Tento, así que el
  jugador también las ve de espaldas).
- En el informe: triángulos (≤ 800), número de lados del cuerpo (32), alto total y número de aristas
  afiladas que quedan.

**Criterio de aprobación:** en la preview a cámara de juego no se ve ningún quiebro en el contorno,
los 8 tacos están en el ecuador y la pieza se lee como juguete de madera, no como un arma.

---

## 2. Diorama — **Aprobado con cambios**

### 2.1 A. Atractivo

**Lo que funciona.** La idea de maqueta se entiende: un bloque de césped con el corte de tierra a los
lados y las piedras incrustadas en el corte, que es un detalle muy bueno y hay que conservarlo. El
lápiz gigante es lo mejor del fondo: hexagonal, bien afilado y con la escala que vende el juguete.
Las toperas con su agujero se leen.

**Lo que no está a la altura:**
1. **La mesa no se lee como mesa.** `pal_table` `#A8784E` y `pal_soil` `#8A5A3B` dan **1,5 : 1** de
   contraste. En `diorama.png`, la mesa y la capa de tierra del corte son la misma mancha marrón y el
   bloque parece hundido en un barrizal, no apoyado sobre una mesa. Eso rompe la ficción de la guía
   §9 («maqueta sobre una mesa»). Además, la mesa es un plano liso y sin fin, sin ningún rasgo de
   madera.
2. **Las matas de hierba son ruido.** En `diorama.png` son motas de 1 o 2 px y a cámara de juego van
   a ser aún más pequeñas. Un detalle que no se lee ensucia (pilar 1).
3. **Arista viva en el borde del césped.** El bloque corta a 90° entre el césped y el corte. Todo el
   juego tiene bisel y bordes redondeados (losas, bordillo, mina), y el bloque más grande de la
   escena no lo tiene.
4. **No puedo juzgar la composición final.** Las dos previews enseñan el diorama sin losas, sin
   bordillo y sin plataforma, y la regla y el dado no salen en ningún plano. No apruebo el conjunto
   hasta verlo montado (ver entrega).

### 2.2 B. Números
De la primera revisión: 3.332 triángulos (límite 12.000), props de fondo 264 (límite 4.500), zona de
juntas exacta, siete toperas y 14 matas. **Las 4 reubicaciones** (3 matas y 1 topera a ≥ 1,5 m del
bordillo) **no se pueden verificar en un PNG.** Las doy por pendientes de confirmar, no por hechas.

### 2.3 Cambios exactos (Paco)
1. **Mesa:** cambia el color de `pal_table` a **`#C49A6C`** (guía v1.4; contraste con la tierra 2,3 : 1).
   Añade **tablones**: ranuras de 0,06 m de ancho y 0,03 m de fondo cada **5 m**, a lo largo de X. Son
   geometría, no textura, y caben de sobra en el presupuesto. Si la cámara llega a verlo, que la mesa
   tenga **canto** (borde redondeado de 0,3 m) en vez de un plano sin fin.
2. **Matas:** o crecen o se quitan. Hay que pasar a **6–8 matas** de **0,35–0,5 m de alto**, cada una
   de **3 a 5 hojas** anchas y redondeadas en `pal_grass_dark`, agrupadas junto a las toperas y en las
   esquinas del bloque. Siempre a ≥ 1,5 m del bordillo y fuera del lado de la plataforma.
3. **Bisel del bloque:** redondea la arista superior del bloque (césped con corte) con un radio de
   **0,15 m en 2 segmentos**. El césped dobla el canto y el corte empieza debajo.
4. Confirma en el informe las coordenadas finales de las 4 piezas movidas en la primera revisión.

**Entrega para cerrar:**
- Una captura **montada** a cámara de juego: diorama, las 100 losas tapadas, el bordillo, la
  plataforma y un cilindro de 1,4 m como Tento. Desde la cámara inicial (detrás de la plataforma) y
  desde el lado contrario. Si es más fácil en Godot, que la haga el tech-artist con los `.glb`
  provisionales.
- Un plano general donde se vean el lápiz, la regla y el dado.

**Criterio de aprobación:** en la captura montada se distinguen sin dudar mesa, corte y césped; las
matas se leen como matas; ningún prop toca el bordillo; el entorno queda por detrás del tablero en
la jerarquía de valor (guía §2.1).

**Importación:** el tech-artist puede importar el diorama actual como **provisional** para no frenar
T-012. Los cambios no afectan al origen ni a la escala.

---

## 3. Icono de mina `icon_mine.png` — **Aprobado** a 48 px · **condicionado** a 32 px

### 3.1 A. Atractivo
El redibujo es exactamente lo que pedí: **3/4 frontal**, disco ancho, tacos solo en el ecuador
(4 de frente y 2 recortados por los lados) y botón rojo abombado con brillo. Ya no parece una rueda
dentada. Pegado a la bandera y al reloj, parece del mismo set: mismo contorno `ui_ink`, colores
planos y un solo brillo. Coincide con la mina 3D y con la corrección del §1, porque esta no cambia
colores ni número de tacos.

### 3.2 B. Números
128 × 128 px, paleta del brief §D (`#2B2A33`, `#8C8C96` y `#D93A2B`). El tamaño de 32 px sale de
`game/scenes/ui/hud.tscn`, donde los iconos van a 48 × 48: a una ventana de 1280 × 720 bajan a 32.
Estimación a 32 px (128 ÷ 4), medida a ojo sobre el dibujo:
- Botón rojo de unos **5 × 4 px**: se ve. Es el rasgo que identifica el icono.
- Tacos de unos **3–4 px**, con huecos de 1,5 px entre ellos. Al límite, pero gris `#8C8C96` sobre
  `#2B2A33` da 4,3 : 1 y se separan.
- Contorno de 6 px que se queda en **1,5 px**. Aguanta solo si la reducción es buena (ver §3.3).
- El anillo gris alrededor del botón desaparece a 32 px. No importa.

### 3.3 Condición para aprobarlo a 32 px (tech-artist, no Miri)
`game/assets/ui/hud/icon_mine.png.import` tiene **`mipmaps/generate=false`**, y lo mismo pasará con
la bandera y el reloj. Si reduces de 128 a 32 sin mipmaps, el filtro lineal solo mezcla 2 × 2 píxeles
de cada 4 × 4: el contorno sale punteado y los tacos parpadean al cambiar el tamaño de la ventana.
Es un fallo de importación, no del dibujo:
1. Activa **`mipmaps/generate=true`** en los tres iconos del HUD (y en las placas, la tecla y las
   cintas, por coherencia), y pon `texture_filter` = **Linear Mipmap** en sus `TextureRect` o en el
   nodo raíz del HUD. Ya estaba en las notas de la primera revisión («filtro lineal con mipmaps en
   toda la UI»). Ahora la guía v1.4 §8 lo dice explícitamente.
2. Captura el HUD a **1280 × 720** y recorta los tres iconos a tamaño real (32 px, sin ampliar).

**Criterio de aprobación a 32 px:** en la captura a 1280 × 720, botón rojo visible, al menos 3 tacos
separados y contorno continuo, sin puntos. Si no pasa con mipmaps, entonces sí le pediré a Miri una
versión ajustada a mano para 32 px (`icon_mine_32.png`, contorno de 2 px) y lo mismo para la bandera
y el reloj, para que el set siga siendo coherente. Hoy no hace falta.

---

## 4. Cambios en la guía (v1.4, ya aplicados)
- §3.1 `pal_table` `#A8784E` → **`#C49A6C`**.
- §6.1 mina 500 → **800** triángulos.
- §6.2 regla nueva: piezas torneadas de más de 60 px a cámara de juego, **≥ 32 lados**; piezas
  pequeñas, ≥ 12.
- §8 iconos: mipmaps obligatorios y aprobación también a 32 px.

**Para el Productor:** el tech-artist tiene que cambiar el color del material compartido de la mesa
en Godot si ya lo creó con `#A8784E`.

---

## T-007d — Tercera revisión (T-007f, Carla Banks, 2026-12-14)

Juzgada solo con PNG de `art/source/3d/_previews/` (`mine_T007d_*`, `diorama_T007d_*`), con la luz
realista de T-027 v5.

### Mina — **Aprobado**
- A cámara de juego (`_game`, `_game_boom`) el contorno es limpio y sin quiebros. Los 8 tacos están
  en el ecuador y se leen como remaches de juguete. La panza se nota en `_close_back34` y la pieza
  parece un juguete torneado, no un arma. Sobre `pal_tile_boom` el cuerpo oscuro destaca bien.
- 790 tris ≤ 800, 32 lados y 3 materiales. Cumple §1.3.
- **Acepto las concesiones** (tacos de 12×3, hombro en 2 tramos, sin tapa inferior). Las facetas de
  los tacos solo se ven en los primeros planos (`_close`). A 10 m ocupan unos pocos píxeles. Si
  algún día hay un plano cercano de la mina (cinemática al perder), se reabre.

### Diorama — **Aprobado con cambios** (3 cambios, ninguno bloquea T-007g)
Ya se cumple: mesa, corte y césped se distinguen sin dudar (`_wide`), el tablero manda en la
jerarquía de valor, ningún prop toca el bordillo y el lápiz, la regla y el dado están en plano.

1. **Ranuras de la mesa: sí, ensánchalas.** Ahora no se ven (`_table_close` y `_wide`), así que no
   aportan nada. Pasa a **0,12 m de ancho × 0,06 m de fondo**, cada 5 m, con un bisel de **0,02 m**
   en los dos labios para que pille brillo. Sin color nuevo y sin textura.
2. **Toperas: contorno de ≥ 32 lados** (guía §6.2: miden más de 60 px a cámara de juego). En
   `_game_start`, abajo a la derecha, se ven unos 10 lados con caras planas: cristal facetado al lado
   de una mina torneada. Hazlas por revolución, con «Smooth by Angle» a 30°. Coste estimado: menos de
   2.000 tris más; el diorama sigue por debajo de 12.000.
3. **Matas: puntas redondeadas.** Se leen como matas a cámara de juego (`_game_opposite`), pero las
   hojas acaban en pincho (`_tufts_close`). Eso contradice el brief («anchas y redondeadas») y el
   lenguaje de juguete. Las puntas deben medir **≥ 40 % del ancho máximo de la hoja**, con 2 vértices
   en la punta en vez de 1. Mantén el número, el alto y `pal_grass_dark`.

**Entrega para cerrar:** las mismas `_game_start` y `_table_close`, más una captura de Godot de
Miriam (T-007g) desde la cámara inicial, con el SSAO del juego, para confirmar que las ranuras se ven.
Si el número 1 sigue sin verse en Godot, se quitan las ranuras: un detalle que no se lee, sobra.
