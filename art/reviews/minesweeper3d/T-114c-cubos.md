# T-114c — Revisión de los números de cubos (T-114b)

Revisora: Carla Banks, directora de arte. Una ronda, modo desarrollo. Identidad: `studio/IDENTIDAD.md`.
Capturas revisadas: `production/capturas/t114b/t114b_juego.png`, `t114b_numeros_3_5_8_1_7.png`, `t114b_cerca.png`.

## Veredicto: APROBADO CON CAMBIOS

**Lo que funciona.** La fuente 5×7 con esquinas mordidas se lee a la primera. A cámara de juego los «1» son
pixel art con volumen, no TextMesh. Los laterales de chapa oscura separan bien los cubos con luz rasante. El
jitter de 0,012 m se nota de cerca sin romper el plano. La geometría se queda como está: ni bisel ni neón en
el borde (ver más abajo).

**Lo que falla.**

1. **La cara de cada cubo es un azulejo, no una luz.** La emisión es un relleno plano: el shader no tiene SDF
   con cubos y `healthy = core`. Por eso se ve mate, como pide Ximena, y además rima con los azulejos blancos
   de la pared del fondo. A media distancia el número parece hecho de baldosas de baño, no de píxeles
   encendidos. Falta un gradiente dentro de cada píxel y alguna imperfección entre píxeles.
2. **Las capturas no prueban el color.** En `t114b_numeros_3_5_8_1_7.png`, el 3, el 5, el 8, el 1 y el 7 tienen
   la misma cara azul hielo, y los cinco charcos son azules. El código (`tile.gd:225` y `:234`) pasa
   `number_color` por número, así que lo más probable es que la escena de prueba le pasara a todos el color del
   1. Según `board.json`, el 3 debería salir rojo `#FF4632`, el 5 naranja `#FF9F1C`, el 7 hueso `#EDE6D8` y el
   8 gris `#8C95A3` atenuado. **El 8 no es rojo.** Si en el juego real el 8 sale rojo, es un bug de color y no
   una cuestión de estilo. Hay que volver a capturar antes de dar el color por bueno.

## Decisión: ¿neón en el borde, emisión, bisel u otra cosa?

- **Neón en el borde de cada cubo: NO.** Un 8 tiene 20 cubos, es decir, 80 aristas brillando. Se convierte en
  una rejilla de contornos que a 6 m vibra y se come la silueta del dígito. Además, el neón ya lo tienen los
  glifos de rótulo (L-174, `dy_emissive_glyph` v4–v6). Si cada cubo fuera un tubo, se mezclarían dos lenguajes.
- **Bisel: NO.** Redondear las aristas lleva el cubo hacia el juguete o el caramelo. Las esquinas vivas y
  mordidas son la chapa industrial que buscamos.
- **SÍ, otra cosa: píxel de panel LED viejo.** Cada cara frontal es una celda con un marco negro fino y una luz
  que cae del centro al borde, con un núcleo algo más caliente. Cada píxel tiene una intensidad algo distinta
  y alguno está medio muerto. Es tecnología barata y gastada, cyberpunk sucio: se sigue leyendo como pixel art
  y deja de leerse como baldosa.

## Ajustes (4)

| # | Qué | Valores | Tipo |
|---|---|---|---|
| 1 | **Máscara de celda en la cara frontal** (rama nueva de `dy_emissive_glyph`, solo con cubos). Usa la UV 0..1 que `VoxelGlyph._quad` ya genera por cara. Marco: `cell_frame = 0.09` (fracción del lado) en `casing_color` y `casing_roughness`, sin emisión. Caída: `smoothstep(cell_frame, cell_frame + cell_soft)` con `cell_soft = 0.10`; el borde de la luz queda al `0.55` del centro. Núcleo: `core_whiten = 0.18` en un radio de `0.30` del lado, para que el blanco no se coma el color. Uniforms nuevos: `use_cell_mask` (bool), `cell_frame`, `cell_soft`, `cell_core_radius`. | ver celda | **Shader nuevo (Opus)** |
| 2 | **Imperfección por píxel**, en la misma rama. El id del cubo sale de `floor(VERTEX.xy / cell_m)`, con un uniform `cell_m` que pasa `tile.gd`. Variación: `cell_var = 0.12` (±12 %). Píxel medio muerto: `dead_cell_ratio = 0.05` a `dead_cell_level = 0.5` y sin parpadeo; es determinista por número, como el jitter. **Límite:** `cell_var` como mucho 0,12, `dead_cell_level` como poco 0,5 y nunca dos píxeles muertos en el mismo dígito, para que el 8 atenuado conserve su diferencia de brillo con el 6 (T-028). | ver celda | **Shader nuevo (Opus)**, mismo encargo que el 1 |
| 3 | **Hueco entre cubos**: `glyph_3d.voxel_gap` de 0,10 a **0,13**. Con el marco del ajuste 1, la rejilla negra se lee a cámara de juego sin partir el trazo. El jitter `voxel_jitter_m` se queda en 0,012. | 0,10 → 0,13 | **Parámetro (Sonnet)** |
| 4 | **Recaptura con color real** (no toca nada del juego): la misma fila con 1·2·3·4·5·6·7·8 y su `number_colors`, a cámara de juego y de cerca, más una tercera captura con el 6 y el 8 juntos pasada por un filtro de deuteranopía (Machado 1.0). Máximo 3 capturas (R5). | — | **Parámetro (Sonnet)** |

Orden: primero el 4 con el shader actual, para descartar el bug de color. Después el 1 y el 2 en un solo encargo
de Opus (`lookdev-artist`). Por último el 3 junto con la recaptura final.

## Pregunta del hito: ¿el 8 atenuado se distingue del 6 con deuteranopía?

**Sí, sobre el papel. Falta confirmarlo con la captura del ajuste 4.**

Cálculo con la simulación de Machado (deuteranopía al 100 %) en RGB lineal, multiplicado por la energía del
shader:

| | Color | Simulado (lineal) | Luminancia Y × energía |
|---|---|---|---|
| 6 | `#FF4FC8` × 1,7 | (0,30, 0,36, 0,55): lavanda azulada | 0,36 × 1,7 = **0,62** |
| 8 | `#8C95A3` × 1,2 (dim) | (0,27, 0,29, 0,36): gris pizarra | 0,29 × 1,2 = **0,35** |

- **Brillo:** el 6 emite unas **1,75 veces** más luminancia que el 8. Tras AgX la diferencia se comprime, pero
  queda claramente por encima del umbral: el 6 se ve encendido y el 8 apagado.
- **Tinte:** al simulado del 6 le queda algo de croma azul (B/G ≈ 1,5) y el 8 es casi neutro (≈ 1,24). Es una
  ayuda pequeña, no hay que confiar en ella.
- **Forma (la defensa principal):** en esta fuente 5×7 el 6 y el 8 difieren en 4 de 7 filas. El 6 tiene abierto
  el cuadrante superior derecho (`.#...` y `#....`) y el 8 lo tiene cerrado (`#...#`). Con cubos esa diferencia
  es más clara que en Fredoka.
- **Riesgo:** el ajuste 2 no puede apagar el 8 más de lo previsto ni encender el 6 de menos. Por eso los
  límites de `cell_var` y `dead_cell_level`. Sigue vigente la regla de T-028: el 8 se queda en `dim_numbers`
  y `dim_energy` no sube hasta igualar al resto.

Si la captura filtrada no deja el par claro a cámara de juego, la corrección es bajar `dim_energy` de 1,2 a
**1,0**. Es un parámetro (Sonnet) y no hace falta tocar la paleta.
