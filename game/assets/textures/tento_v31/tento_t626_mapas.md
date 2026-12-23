# Tento T-626.1: mapas de pelaje (para el shader de T-626.2)

Todos los mapas comparten el UV del cuerpo de Tento (`Tento_game`, mismo UV que flow, density y tip). Fila 0 de la imagen = v 1.

## Mapas nuevos en grises (2048, 8 bits, un canal L)

| Fichero | Contenido | Lectura |
|---|---|---|
| `tento_t626_hairdir.png` | Dirección del pelo en espacio tangente (UV). | `0` = fuera de isla UV. Resto: `a = ((v - 0.01) / 0.99 - 0.5) * 2*PI` (radianes, rango -PI..PI), dirección `(cos a, sin a)` en (u, v). Es `atan2(fy, fx)` del campo del `flow`. Cargar en Lossless, sin sRGB ni mipmaps agresivos (el ángulo salta en +-PI). |
| `tento_t626_hairdens.png` | Densidad suave 0..1, sin grano. | Calvas y cicatrices = 0; piel desnuda (hocico, orejas, patas) baja; lomo y flancos altos. Media 0.54. |
| `tento_t626_strand.png` | Patrón de mechones finos orientado según el flujo (LIC). | 0..1; sirve para modular alfa de las capas del shell o rugosidad. |

## Mapas existentes reescritos (mismo nombre, mismo uso)

| Fichero | Tamaño | Canales |
|---|---|---|
| `tento_v31d_albedo.png` | 4096 | sRGB. Pelaje casi negro (media 15/255) con variación marrón-negra, puntas sutiles, suciedad, cicatrices y calvas. Piel desnuda conservada y oscurecida. |
| `tento_v31d_orm.png` | 4096 | R = AO, G = rugosidad (0.45..0.99, media 0.79), B = metálico 0. Lineal. |
| `tento_v31d_normal.png` | 4096 | Normal OpenGL (Y+) con relieve de mechones y trenzas sobre la normal anterior. Lineal. |
| `tento_v31d_tip.png` | 2048 | Tinte de puntas, mismo uso que antes. |
| `tento_v31c_leg_density.png` | 2048 | R = densidad (modulada por calvas, cicatrices y zonas apelmazadas), G = id de mechón (sin cambios). |

`tento_v31_flow.png` (RG dirección, B apelmazado, A longitud) no se ha tocado.

## Cartas de pelo (geometría en el glb)

- Objeto `Tento_fur_cards` dentro de `tento_v31.glb`: 740 cartas, 2960 triángulos, hijo del mismo esqueleto (33 huesos), pesos copiados del vértice más cercano del cuerpo.
- Material `tento_fur_cards` exporta con `alphaMode MASK` (corte 0.5) y doble cara. Atlas: `tento_t626_cards_atlas.png` (1024x512 RGBA, 4 columnas de mechón). En el UV de las cartas v 0 = raíz y v 1 = punta.
- `lookdev_tento.gd` sobreescribe materiales: hay que dejar `Tento_fur_cards` con su material (alpha scissor, doble cara, sombra opcional) y no pasarlo por el shell.

## Notas para T-626.2

1. El albedo ya es casi negro. `fur_color #4A403C` uniforme lo aclararía: bajar `fur_color` a un tono casi negro (aprox. #1C1816) o multiplicar por 1.
2. Usar `hairdir` para orientar los fins y el peinado del shell; `hairdens` para el recorte de capas; `strand` para el alfa fino.
3. Importación en Godot: albedo sRGB con compresión VRAM; normal como Normal Map; `orm` lineal; `flow`, `density`, `hairdir`, `hairdens` y `strand` en Lossless sin mipmaps (o mipmaps sin sRGB).
4. El `.glb` pesa 44 MB: embebe copias a 2048 de albedo, orm y normal (las de 4096 viven solo en esta carpeta).
