# Brief de VFX, shaders e iluminación — minesweeper3d (MVP)

Versión 1.0 · T-005 · Director de arte → **tech-artist**
Lee antes: `art/style-guide/minesweeper3d/style-guide.md` (§2 legibilidad, §3.4 colores reservados,
§4 números, §5 estados, §6.3 iluminación). Datos: `design/data/minesweeper3d/board.json`.

Todo se construye en Godot 4.8. Escenas y recursos en `game/` según la arquitectura del
gameplay-programmer. Nombres propuestos abajo; si la arquitectura usa otra carpeta, manda la suya.

**Referencias de tono (no de copia):** humo de colores de petardos de feria, explosiones de dibujos
animados clásicos (nube redonda, estrellitas), polvo de serrín en un taller de juguetes.

---

## A. Resaltado de la losa objetivo

- **Ficheros:** `game/assets/shaders/tile_highlight.gdshader` y escena
  `game/scenes/vfx/tile_highlight.tscn` (un `MeshInstance3D` con un plano de 2,0 × 2,0 m).
- **Aspecto:**
  - Marco de **0,08 m** de ancho que sigue el borde de la losa (huella de 1,9 m) con esquinas
    redondeadas de radio 0,06 m, emisivo, sin sombreado y sin proyectar sombra.
  - Velo interior del mismo color al **12 %** de opacidad. En la losa abierta nunca debe ocultar el
    número: el glifo va por encima en el orden de dibujo, o el velo se limita a la tapa.
  - Altura: a y = 0,052 sobre la losa tapada y a y = 0,002 sobre la abierta (por debajo del glifo, que va
    a 0,005). El programador pasa el estado; el shader no lo calcula.
- **Estados** (parámetros del shader, colores tomados de `board.json` `highlight_colors`):

| Estado | Color | Comportamiento |
|---|---|---|
| `normal` | `#FFD23F` | Pulso senoidal de 1,2 Hz; energía de emisión entre 1,5 y 2,5 |
| `flagged` | `#FF5A3C` | Fijo, energía 2,0, sin pulso |
| `blocked_flash` | `#FF5A3C` | Sube a energía 3,0 y vuelve al estado anterior en 0,15 s (`blocked_flash_s`) |

- Cambio de losa objetivo: el resaltado salta de inmediato (sin interpolar de posición). Opcional: un
  «pop» de escala de 1,08 a 1,0 en 0,08 s.
- **Aprobación:** con la cámara por defecto y también a 70° y 14 m se ve al instante cuál es la losa
  objetivo, incluida la diagonal; en losa abierta el número se sigue leyendo; normal y con bandera se
  distinguen sin dudar.

## B. Shader de los números y de la cruz

- **Ficheros:** `game/assets/shaders/tile_glyph.gdshader`.
- **Entrada:** `game/assets/textures/tile_glyphs_albedo.png` (atlas 4 × 2 de 256 px) y
  `tile_cross_albedo.png` (256 px), del artista-2d. Son máscaras: relleno blanco, halo negro.
- **Salida:** `color = mix(halo_color, fill_color, tex.r)`, `alpha = tex.a`. `halo_color` =
  `#FFF6DF`; `fill_color` = el color del número (guía §4.2 v1.1, **definitivos**; el 2 es `#00695C` y el 6
  `#9C2F8F`; `board.json` `number_colors` debe actualizarse con esos valores). Para la cruz, `fill_color` = `#2B2A33`.
- **Render:** `unshaded`, transparencia con alpha scissor o prepass (sin ordenar 100 quads
  transparentes), sin sombras, filtro lineal con mipmaps y anisotropía. Quad de 1,25 m (glifos) o 1,4 m
  (cruz). La rotación en pasos de 90° la hace el programador girando el nodo.
- **Rendimiento:** un solo material con parámetros por instancia (`instance uniform`) para la celda
  del atlas y el color, de modo que las 100 losas compartan material.
- **Aprobación:** los colores en pantalla coinciden con los HEX de la guía (cuentagotas sobre una
  captura, ±3 por canal); los números se leen igual al sol y a la sombra del topo; sin bordes
  pixelados ni parpadeo de mipmaps a 8 m.

## C. Explosión cómica

- **Ficheros:** `game/scenes/vfx/explosion_pof.tscn` (y los recursos de partículas y malla que necesites
  en `game/assets/vfx/`).
- **Duración total:** 1,2 s; se lanza en el centro de la losa objetivo.
- **Capas:**
  1. **Destello** (`fx_flash` `#FFFFFF`): esfera o billboard que crece de 0,3 a 2,0 m y desaparece en
     0,1 s.
  2. **Nube de humo de colores:** 14–20 «bolas» de humo low-poly (icoesfera de 1 subdivisión, ≤ 80
     triángulos, sombreado suave) en `fx_smoke_pink` `#F49AC1`, `fx_smoke_mint` `#8FD9B6`,
     `fx_smoke_lilac` `#B9A3E3` y `fx_smoke_lemon` `#FFE27A`. Salen en semiesfera, crecen con un rebote
     de dibujo animado hasta un radio total de unos **2,5 m** y una altura de unos **3 m**, y se
     encogen y desaparecen entre 0,6 y 1,2 s. Material sin sombreado o con sombreado muy suave; sin
     transparencia ordenada costosa (disolución por escala o dither).
  3. **Estrellitas y astillas:** 8–12 partículas pequeñas (estrella de 5 puntas plana en `pal_cream`
     y astillas en `pal_tile_lid`) que saltan en arco y caen al suelo.
  4. **Anillo de onda** plano en el suelo en `pal_cream`, de 0,5 a 3,0 m en 0,25 s.
- **Restos:** la losa detonada cambia su material a `pal_tile_boom` `#F2A38C` y quedan 3–4 bolas de humo
  pequeñas que se disuelven en 2 s. Los restos usan **solo** `fx_smoke_pink`, `fx_smoke_mint` y
  `fx_smoke_lilac`, **nunca** `fx_smoke_lemon` (review T-004: un amarillo quieto se confunde con el
  resaltado `fx_target`). Si las bolas de restos salen de la misma nube, fíltralas por color.
- **Cámara:** la sacudida ya está en `board.json` (0,15 m, 0,25 s); no la dupliques en el VFX.
- **Prohibido:** fuego realista, chispas naranjas tipo pólvora, humo negro, escombros oscuros o
  cualquier cosa que lea como daño. Ni rojo intenso (choca con banderas y con el aviso de bloqueo).
- **Presupuesto:** ≤ 64 partículas vivas y ≤ 3 draw calls nuevas.
- **Aprobación:** a 10 m se lee como «¡pof!» de juguete, colorido y gracioso; no tapa la cara del topo
  en el f12 de `defeat`; aguanta 60 fps.

## D. Polvillo al abrir una losa

- **Fichero:** `game/scenes/vfx/tile_dust.tscn`
- **Aspecto:** 6–10 motas de serrín (cuadrados o discos planos de 0,05–0,1 m) en `pal_tile_open`
  `#EBD9B4` y `pal_tile_open_side` `#CDB98C` que saltan desde las juntas de la losa hasta 0,3 m y caen
  en 0,4 s.
- **Cascadas:** una cascada puede abrir más de 60 losas en 0,45 s. Usa **un único sistema de
  partículas compartido** al que se le emiten ráfagas en cada posición (`emit_particle`), con tope de
  **20 ráfagas** por cascada (las demás losas se abren sin polvo) y ≤ 200 partículas vivas.
- **Aprobación:** el polvo acompaña sin tapar números; una cascada grande no baja de 60 fps.

## E. Iluminación y entorno de la escena

Monta la luz según la guía §6.3 en un `WorldEnvironment` y un `DirectionalLight3D` reutilizables
(por ejemplo `game/scenes/environment/lighting.tscn`):
- Sol `#FFF1DC`, energía 1,0, elevación 50°, desde el suroeste; sombras suaves y distancia máxima de
  40 m.
- Cielo procedural: arriba `#CFE3F0`, horizonte `#F4E3C8`. Luz ambiental del cielo con energía 0,5.
- SSAO a 0,5. Tonemapping lineal o Filmic suave con exposición 1,0. Sin niebla en el tablero.
- Importa los `.glb` del artista-3d con materiales fusionados por nombre de token (un `.tres` por token
  en `game/assets/materials/`), para que las 100 losas compartan material.
- **Aprobación:** una cara iluminada de cada color de la paleta queda a ±10 % de su valor HEX en la
  captura; la sombra del topo no oscurece los números (son unshaded).

---

## Entrega y revisión

Captura desde la cámara por defecto de cada estado de losa (tapada, objetivo normal, objetivo con
bandera, destapada con los 8 números, bandera errónea, mina detonada) y una tira de 6 frames de la
explosión. El director de arte revisa y escribe `art/briefs/minesweeper3d/<ID>-review.md`.

**Dependencias:** A, C, D y E pueden empezar ya con placeholders. B necesita los glifos del artista-2d.
La importación de modelos necesita los `.glb` del artista-3d.
