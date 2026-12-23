# Brief 2D y UI — minesweeper3d (MVP)

Versión 1.0 · T-005 · Director de arte → **artista-2d**
Lee antes: `art/style-guide/minesweeper3d/style-guide.md` (§3 paleta, §4 números, §8 HUD).
Textos: `design/narrative/minesweeper3d/ui_text.json` (no los pintes en las imágenes: van como texto
de Godot con la fuente que entregues).

## Reglas comunes

- **Herramienta:** GIMP. Un `.xcf` por pieza, con capas con nombre.
- **No es pixel art:** bordes antialiasados. En Godot se usa filtro lineal (díselo al tech-artist en tu
  informe).
- **PNG RGBA de 8 bits**, fondo transparente y medidas exactas (múltiplos de 4).
- Colores solo de la paleta. El contorno de la UI es `ui_ink` `#3B2C24`.
- **Estilo:** placas y fichas de madera pintada en crema, esquinas redondeadas, contorno oscuro y
  sombra corta. Formas simples, sin degradados fuertes (como mucho un brillo plano en la parte de
  arriba, al 10 %).

**Referencias de tono (no de copia):** fichas y marcadores de juegos de mesa de madera, carteles
pintados a mano de juguetería, señalética infantil.

---

## A. Glifos de los números 1–8 (textura del mundo)

- **Fuente:** `art/source/2d/textures/tile_glyphs.xcf`
- **Exportado:** `game/assets/textures/tile_glyphs_albedo.png`
- **Formato:** atlas de **1024 × 512 px**, 4 columnas × 2 filas de celdas de **256 × 256**.
  Fila 1: `1 2 3 4`; fila 2: `5 6 7 8`. Cada dígito centrado en su celda y derecho (la parte de arriba
  del dígito hacia arriba en la imagen).
- **Codificación (importante):** no lleva los colores finales. Es una máscara:
  - **Relleno del dígito en blanco puro `#FFFFFF`.**
  - **Halo en negro puro `#000000`**, de un grosor del 8 % de la altura del dígito (unos 16 px),
    alrededor de todo el contorno.
  - Fondo transparente. Alfa = relleno + halo, con antialiasing en el borde exterior.
  - El shader del tech-artist pinta el relleno con el color del número (`board.json`) y el halo con
    `ui_cream` `#FFF6DF`.
- **Forma (guía §4.3):** sans redondeada muy gruesa (trazo ≥ 18 % de la altura), contraformas
  grandes y abiertas, el 1 con pie y pico, el 7 sin barra. Altura del dígito: 80 % de la celda
  (unos 205 px); el resto es margen. Mismo grosor y altura visual en los 8.
- **Fuente tipográfica:** puedes partir de la misma fuente OFL del HUD y retocar a mano, o dibujarlos.
- **Previsualización para revisión:** exporta también `art/source/2d/textures/tile_glyphs_preview.png`
  (1024 × 512) con los colores finales de la guía §4.2 y el halo crema, sobre un fondo `#EBD9B4` (la
  losa abierta). No va al juego.
- **Aprobación:**
  - En la previsualización reducida al 12 % (unos 30 px por dígito, el tamaño aproximado a 8 m) se leen
    los 8 sin dudar.
  - La previsualización pasada por el filtro de visión deficiente del color de GIMP (protanopia,
    deuteranopia y tritanopia) sigue siendo legible (guía §4.2, pares de riesgo).
  - Máscara limpia: solo blanco, negro y transparente (salvo el antialiasing de los bordes).

## B. Cruz de bandera errónea (textura del mundo)

- **Fuente:** `art/source/2d/textures/tile_cross.xcf`
- **Exportado:** `game/assets/textures/tile_cross_albedo.png`
- **Formato:** 256 × 256 px, misma codificación que los glifos (relleno blanco, halo negro,
  transparente). El shader pinta el relleno en `#2B2A33` (`pal_ink`) y el halo en crema.
- **Forma:** aspa de dos trazos gruesos (20 % del lado) con extremos redondeados que ocupa el 80 % de
  la imagen. Se ve encima de la tapa con la bandera delante, así que debe asomar por los cuatro brazos.
- **Aprobación:** se lee como «error» a 10 m sobre la losa tapada `#4E8B8A`.

## C. Fuente del HUD

- **Exportado:** `game/assets/ui/fonts/<nombre_de_la_fuente>.ttf` (u `.otf`) con su `OFL.txt` al lado.
- **Requisitos:** licencia OFL u otra libre que permita incluirla en el juego. Sans redondeada y
  gruesa (por ejemplo Fredoka, Baloo 2 o Nunito Black). Debe tener `¡ ¿ ñ á é í ó ú ü` y los dígitos de
  ancho fijo (tabulares) o casi, para que el cronómetro no baile. Comprueba si tiene `−` (U+2212) y
  dilo en tu informe.
- **No hay que descargar nada de fuentes dudosas:** solo de Google Fonts o del repositorio oficial de
  la fuente.

## D. Iconos del HUD

Dibujados a **128 × 128 px** (se muestran a 48–64). Contorno `ui_ink` de 6 px, colores planos de la
paleta, misma forma que su versión 3D.

| Icono | Fuente | Exportado | Descripción |
|---|---|---|---|
| Mina | `art/source/2d/ui/icon_mine.xcf` | `game/assets/ui/hud/icon_mine.png` | Mina de juguete vista de 3/4 frontal: disco `pal_mine_body` `#2B2A33`, tacos `#8C8C96`, botón rojo `#D93A2B`. Junto al contador de minas |
| Bandera | `art/source/2d/ui/icon_flag.xcf` | `game/assets/ui/hud/icon_flag.png` | Bandera roja `#D93A2B` con el círculo crema, mástil `#D9B37A` y peana `#5C3B26`. Para la pista de controles |
| Reloj | `art/source/2d/ui/icon_clock.xcf` | `game/assets/ui/hud/icon_clock.png` | Temporizador de cocina o reloj de bolsillo de juguete: esfera `ui_cream`, aro `ui_accent` `#E8772E`, dos agujas `ui_ink`. Junto al cronómetro |

**Aprobación:** a 48 px se reconoce cada icono; los tres parecen del mismo set (mismo contorno,
mismo grosor, misma luz).

## E. Placas (paneles 9-slice)

| Pieza | Fuente | Exportado | Medidas |
|---|---|---|---|
| Placa genérica | `art/source/2d/ui/panel_plaque.xcf` | `game/assets/ui/hud/panel_plaque.png` | 96 × 96 px, márgenes 9-slice de 32 px en los cuatro lados |
| Placa pequeña (contador, cronómetro y pistas) | `art/source/2d/ui/panel_chip.xcf` | `game/assets/ui/hud/panel_chip.png` | 64 × 64 px, márgenes de 24 px |

- Fondo `ui_cream`, esquinas de radio 16 px (12 en la pequeña), contorno `ui_ink` de 4 px y sombra
  `ui_ink` al 35 % desplazada 6 px hacia abajo dentro de la propia imagen (cuenta en los márgenes).
- Con estas dos piezas se montan en Godot los paneles de **victoria** (unos 720 × 280), **derrota**
  (igual) y **pausa** (unos 560 × 260), el contador, el cronómetro y la pista de controles. El texto lo
  pone Godot.
- **Distintivo de victoria y derrota:** una cinta o banderín decorativo de 256 × 64 px para colocar
  sobre el borde superior del panel:
  - `game/assets/ui/hud/ribbon_victory.png` en verde azulado `#00796B` con un pequeño destello crema.
  - `game/assets/ui/hud/ribbon_defeat.png` en bermellón `#C93C20` con una nubecilla de humo de color.
  - Fuentes en `art/source/2d/ui/ribbon_victory.xcf` y `ribbon_defeat.xcf`.
- **Aprobación:** al estirar el 9-slice a 720 × 280 no se deforman las esquinas ni la sombra.

## F. Barra circular de «mantén R»

- **Fuente:** `art/source/2d/ui/hold_ring.xcf`
- **Exportados:** `game/assets/ui/hud/hold_ring_track.png` y `game/assets/ui/hud/hold_ring_fill.png`
- **Formato:** 128 × 128 px cada uno (se muestran a 64 px, el `hold_bar_diameter_px`). Anillo de 16 px
  de grosor a 128 px.
  - `track`: anillo `ui_cream` al 60 % con contorno `ui_ink` de 3 px.
  - `fill`: el mismo anillo, relleno de `ui_accent` `#E8772E`, sin contorno, para un
    `TextureProgressBar` en modo radial que empieza arriba y gira en el sentido de las agujas del reloj.
- **Aprobación:** el relleno encaja exactamente dentro del contorno del track.

## G. Pista de controles

No lleva imágenes nuevas: se monta con `panel_chip` + texto de `ui_text.json` + `icon_flag`.
Si quieres, añade `game/assets/ui/hud/keycap.png` (64 × 64, 9-slice de 20 px): una tecla de madera crema
con contorno para envolver «WASD», «R», «F» o «Esc». Fuente `art/source/2d/ui/keycap.xcf`.

---

## Entrega y revisión

Orden recomendado: **glifos y cruz primero** (desbloquean el tablero), luego fuente, iconos, placas y
anillo. En tu informe, la lista de ficheros con sus medidas. El director de arte revisa con
`get_image_bitmap` y escribe `art/briefs/minesweeper3d/<ID>-review.md`.
