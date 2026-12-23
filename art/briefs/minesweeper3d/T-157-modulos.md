# T-157 — Brief general de los módulos de chipeo de Orox (Carla Banks, directora de arte)

Norma común de **todos** los módulos. Los hace el artista-3d (Bruno). No define módulos concretos:
la lista la fija Kenji (game-designer) en T-145.7 y rellena la tabla de §9.

**Identidad:** `studio/IDENTIDAD.md`. Lúgubre, cyberpunk de taller, imperfecto, nada infantil, Little Nightmares en luz y
materia. Un módulo es tecnología vieja atada con cordón a un traje de tela negra, no un gadget de juguete.
**Estilo que manda:** `art/style-guide/minesweeper3d/style-guide.md` §B11 y §B11.1, §A3.5 (mate, nada redondito),
§A5.1 y §A5.2. Orox: `art/briefs/minesweeper3d/T-145.1-orox.md` §4.1 y §5. Sockets: `T-153-sockets.md`.
**Referencias:** `research/reference/minesweeper3d/T-154-referencias.md`. Inspirarse, no copiar.
**D-017 (CEO):** cada módulo da **una capacidad jugable y un aspecto**. La capacidad la decide Kenji; el aspecto, esta norma.

## 1. Qué es y para qué sirve
Pieza de 3–8 cm que Orox gana al resolver un puzzle y que se acopla a uno de los 6 sockets. Dice al jugador dos cosas
sin texto: qué puede hacer ahora (por la silueta) y cuánto ha avanzado (por los puntos azules en la oscuridad).

## 2. Las cinco reglas (T-154), con cifras

| # | Regla | Cifra y prueba |
|---|---|---|
| R1 | **Un solo acento, `#2364FF` (`ms_orox_eye`)** | Superficie emisiva ≤ **6 cm²** y < **15 %** de la cara visible del módulo. Energía siempre **menor** que la de los ojos (§6). Suma de todos los módulos ≤ 2 × superficie de los ojos (T-145.1). Ningún otro color emite |
| R2 | **Lectura a 100 px por silueta** | Forma-base propia por capacidad (caja, cilindro, cuña, anillo, disco…). Sin texto ni iconos. Prueba en §8.2. No hay dos módulos con la misma silueta |
| R3 | **Mismo vocabulario de montaje en los 6 sockets** | Siempre: cincha por rejilla cosida + parche de anclaje + **2 a 4 tornillos** + cable corto con lazadas de cordón. Ver §4 |
| R4 | **Mate, usado y reparado** | Rugosidad **0,6–0,9** en todo salvo el desgaste de aristas (≥ 0,40 solo ahí). Dos materiales por pieza (goma o tela + metal sin brillo) |
| R5 | **Tamaño y jerarquía** | **3–8 cm** en su lado mayor. **Máximo 3 niveles de detalle** (silueta, línea de panel, tornillos y cable). Nada tapa los ojos. La sien lleva la pieza más pequeña |

## 3. Forma, tamaño y envolvente
- Lado mayor **3–8 cm**. Cuanto más rara o potente la capacidad, más cerca de 8; nunca más (decisión de Kenji dentro de ese rango).
- Envolvente máxima por socket (§B11.1 de la guía, manda sobre este brief si chocan): espalda 0,30 × 0,36 × 0,22 m; antebrazos
  0,14 × 0,07 × 0,05; sien 0,08 × 0,06 × 0,04; cinturón 0,12 × 0,10 × 0,07; espinilla 0,07 × 0,12 × 0,04. El módulo no tiene
  que llenarla: llena menos de lo que cabe.
- **Nada redondito (§A3.5):** facetas y cuñas de arista dura; radio de bisel ≤ 1,5 mm; ningún arco de silueta > 40°.
  Un cilindro es un prisma de ≥ 8 lados con aristas marcadas, no una esfera ni una cápsula lisas.
- **Sien (`socket_temple_R`):** pieza más pequeña (3–4 cm), siempre por detrás de la línea de los ojos, sin pasar el borde de
  la capucha. Si sale 1 mm sobre la silueta de la capucha, se rehace.
- **Nada tapa los ojos** en ninguna de las 6 vistas de la prueba (§8). El derrame azul no cuenta como tapar.
- **Los 3 niveles de detalle** (y solo esos): 1) silueta, 2) línea de panel (hendidura de 0,5–1 mm), 3) tornillos y cable.
  Todo lo demás (arañazos, poros, fibra) va al normal map, no a geometría.

## 4. Vocabulario de montaje (R3), igual en los 6 sockets
1. **Parche de anclaje:** rectángulo de tela distinta a la del traje, cosido a la zona del socket con puntada regular en negro
   o gris ceniza (`dy_ash`/`dy_soot`), nunca hilo claro. Es el «puerto vacío» de T-145.1 con el módulo ya puesto. Margen
   visible alrededor del módulo ≥ 4 mm.
2. **Cincha:** correa tejida de 6–10 mm que atraviesa una rejilla cosida de 2 × 2 ojales (estilo PALS) y cierra con un broche.
   Solo existe la rejilla de ese módulo; sin rejilla decorativa.
3. **Tornillos:** de **2 a 4** por módulo (cabeza ≥ 3 mm para que se lea), uno distinto del resto (cambiado, otro tono de
   `dy_iron`). Nunca 1 ni 5+.
4. **Cable:** 1 cable de 4–6 cm por módulo hacia el traje, atado con **lazadas de cordón** cada 8–12 mm (4–6 lazadas), nudo
   inicial y final recortados. Sin bridas. Funda rota en un punto como mucho.
5. **Reparado:** un detalle de reparación por módulo (cinta Kapton ámbar sucia de menos de una uña, o un parche cosido encima).
   La cinta es apoyo, nunca acento: ocupa < 1 cm² y no se ilumina.
6. **Asimetría propia:** cada módulo tiene un defecto distinto (abolladura, tornillo cambiado, cincha torcida).

**Origen y ejes (T-153):** origen en el **centro de la cara de contacto** (plano Y = 0), el módulo crece hacia +Y, +Z = «arriba»
del módulo, escala 1, transformaciones aplicadas. **Sin corrección de ejes** en el glb (la única, +90° en X, la hace
`AttachModule.attach()`). Sin pesar al cuerpo: el módulo no lleva huesos ni deformación.

## 5. Presupuesto de triángulos (LOD0)
El presupuesto total de módulos de Orox es **12.000 triángulos** (§B11.1; base 28.000, total ≤ 40.000). Se reparte por socket
y es **techo, no objetivo**: apunta al 60–80 %.

| Socket | Techo LOD0 | Objetivo | LOD1 (≥ 6 m) |
|---|---|---|---|
| `socket_back` | 3.000 | 1.800–2.400 | ≤ 1.000 |
| `socket_forearm_L` / `socket_forearm_R` | 2.000 cada uno | 1.200–1.600 | ≤ 700 |
| `socket_belt_L` | 2.000 | 1.200–1.600 | ≤ 700 |
| `socket_temple_R` | 1.500 | 900–1.200 | ≤ 500 |
| `socket_shin_L` | 1.500 | 900–1.200 | ≤ 500 |

- Los 6 techos suman 12.000. Un módulo que pase de su techo se recorta; no se pide prestado a otro socket.
- Triángulos, no cuadriláteros, contados con modificadores aplicados.
- LOD1 obligatorio (≈ 35–40 % del LOD0, sin tornillos ni lazadas, conservando silueta). Sin LOD2.
- Cable y lazadas: ≤ 16 lados de sección máx. 6 en la distancia; las lazadas son geometría solo si caben en el presupuesto;
  si no, normal map.

## 6. Texturas, materiales y emisivo
**Texturas** (nivel «Héroe» §A5.2, ≥ 2.048 px/m; todo se ve a < 3 m):

| Mapa | `socket_back` | Resto de sockets |
|---|---|---|
| Albedo (sRGB) | 1.024² | 512² |
| Normal (RGTC/BC5) | 1.024² | 512² |
| ORM (R = AO, G = rugosidad, B = metal) | 1.024² | 512² |
| Máscara emisiva (R8, lineal) | 256² | 256² |

- Un atlas por módulo, sin tileado. Mipmaps activos, VRAM Compressed (BC7) en albedo y ORM. 4 mapas por módulo.
- Los normales se hornean de un high-poly o de detalle esculpido; ahí viven los arañazos y la fibra (nivel de detalle 4, sin geometría).
- Fuente: `art/source/3d/characters/orox_modules/<nombre>.blend`. Texturas junto al glb: `<nombre>_albedo.png`,
  `_normal.png`, `_orm.png`, `_emit.png`.

**Materiales (máx. 2 slots por módulo; reutilizar los de Orox):**

| Slot | Material | Contenido | Rugosidad |
|---|---|---|---|
| 1 | `ms_orox_module` (nuevo, instancia por módulo) | Goma/tela + metal sin brillo. Base `dy_soot` `#1C1D21`, hasta un gris ceniza algo más claro. Desgaste en aristas con `dy_iron`; óxido o cobre viejo (`dy_copper_old`) solo en tornillos y cable | **0,6–0,9** (pintura y goma 0,70–0,90; metal gastado 0,60–0,75; borde pulido de arista ≥ 0,40, máx. 10 % de la superficie) |
| 2 | `ms_orox_module_accent` (nuevo) | Único emisivo, color `ms_orox_eye` `#2364FF`, borde `ms_orox_eye_edge` `#0B2A7A` | 0,5 (el vidrio del piloto), sin sombreado |

`ms_orox_tape` de T-145.1 se reutiliza para la cinta ámbar si procede (va en el slot 1, no en el emisivo).

**Emisivo (R1):**
- Color `#2364FF`, núcleo algo más claro en el centro del punto o la línea y degradado hacia `#0B2A7A`.
- **Energía activo: 1,0–1,4.** Los ojos son 2,0–2,5 (T-145.1 §4.1): el módulo nunca supera el 60 % de la energía de los ojos.
  Con `glow_hdr_threshold` 1,2 el halo del módulo es mínimo o nulo, y es lo que queremos: la lectura la da el núcleo, no el borde.
- **Reposo/inactivo (Kenji: capacidad lista o gastada):** 0,3–0,5. Es la misma geometría y el mismo color, solo cambia la energía.
  **Apagado 0** solo si el socket está vacío (el puerto no emite).
- Superficie emisiva ≤ 6 cm² y < 15 % de la cara visible. Forma: punto de 3–5 mm de diámetro, o línea de 1–2 mm de ancho; nunca un panel.
- **Es un emisivo, no una luz:** sin `OmniLight3D` por módulo. Si hiciera falta teñir el traje, lo hace lookdev con la luz de los
  ojos o un decal (T-145.1 §4.1). Sin parpadeo propio (el tic es del ojo derecho). Pulso permitido: ±10 % a 0,5 Hz al cambiar de estado.
- Sin texto, glifos ni pantallas (a 100 px son ilegibles).
- Referencia de emisivos pequeños en props: **ArtStation no se pudo abrir (403)**; no hay fuente leída. Si el artista la
  encuentra, la apunta en `art/reference/minesweeper3d/T-157-referencias.md`. Mientras tanto manda la cifra de arriba, que se valida en §8.

## 7. Formato y rutas
- Exportado: `game/assets/models/characters/orox_modules/<nombre>.glb` (snake_case, inglés, sin tildes). Fuente: `art/source/3d/characters/orox_modules/<nombre>.blend`.
- Escala 1 unidad = 1 m. Un módulo por glb. Un solo mesh por LOD (`<nombre>` y `<nombre>_LOD1`).
- No hay empties `_viz` en el glb (T-153). `game/assets/models/modules/` es solo para tests.

## 8. Prueba de aceptación (obligatoria para cada módulo y para el conjunto)
Capturas en modo desarrollo: **2 vistas** como mínimo, a cámara de juego.

**8.1 Orox a 3 m con 3 módulos, con y sin rim.**
- Escena: Orox de frente y de 3/4, **cámara a 3,0 m**, 1920 × 1080, **3 módulos puestos a la vez** (uno de espalda o antebrazo,
  uno de los restantes y la **sien**), tonemapper AgX, glow por defecto de la guía (§A2.2 v2.4). Mismo encuadre y misma posición
  de cámara en las dos tomas.
- **Toma A con rim** (contra del plano de juego, §A2.3 T1) y **toma B sin rim** (solo clave + relleno de ambiente).
- Pasa si, en las dos tomas:
  1. Los 3 puntos azules se ven como puntos, **más tenues que los ojos** (luminancia máx. de un acento ≤ 60 % de la del ojo en la captura)
     y los ojos siguen siendo lo más brillante del personaje.
  2. En la toma A la silueta de cada módulo se separa del cuerpo por el rim; en la B el módulo **no se pierde**: se lee por su
     punto azul y su parche. Ningún módulo desaparece en el negro.
  3. Ningún módulo cruza la línea de los ojos ni la silueta de la capucha; la sien se ve **más pequeña** que los otros dos.
  4. Ningún emisivo tiñe visiblemente el traje (la luz azul del traje viene solo de los ojos).
  5. La suma de superficies azules no supera el doble de la de los ojos (≈ 108 cm²; con 3 módulos de 6 cm² queda en ≈ 18 cm²).
- Rechazo directo: un módulo con halo mayor que el de los ojos, o que a 3 m parezca un adorno de color.

**8.2 Silueta a 100 px.** Cada módulo, solo y de perfil, con su lado mayor a **100 px**, en negro sobre gris medio (L\* 50) y desenfocado
(gaussiano 2 px). Junto a los demás módulos de la lista de T-145.7: cada uno se distingue de los otros en < 2 s. Si dos se confunden, se rediseña el
menos grande.

**8.3 Comprobaciones de ficha** (se miden, no se juzgan a ojo): triángulos ≤ techo y LOD1 ≤ límite; lado mayor 3–8 cm; 2–4 tornillos; rugosidad
dentro de 0,6–0,9 salvo bordes; 1 cable con 4–6 lazadas; emisivo ≤ 6 cm² y energía 1,0–1,4; origen en la cara de contacto; sin rotación de glb.

## 9. Tabla plantilla (la rellena Kenji con T-145.7; yo no invento módulos)

| ID | Nombre del módulo | Socket | Capacidad jugable (D-017) | Forma-base (silueta) | Lado mayor (cm) | Triángulos objetivo | Textura | Brief propio | Responsable |
|---|---|---|---|---|---|---|---|---|---|
| M-01 | | | | | | | | | |
| M-02 | | | | | | | | | |
| M-03 | | | | | | | | | |
| M-04 | | | | | | | | | |
| M-05 | | | | | | | | | |
| M-06 | | | | | | | | | |

Reglas de reparto: el módulo de **sien** y el de **espinilla** son los más pequeños; **espalda** el más grande. Un módulo por socket a la vez
(T-154). La silueta de Kenji se pide en la forma, no en el tamaño.

## 10. Criterio de revisión (mío)
Un módulo se aprueba con las 5 reglas cumplidas, §8 pasada y los números de §5–6 en la ficha. Se rechaza con: dos acentos, un color nuevo, brillo limpio de
fábrica, texto o icono, más de 3 niveles de detalle, más de 4 tornillos o cualquier cosa que tape un ojo. Cada módulo tendrá su brief
`art/briefs/minesweeper3d/T-157.n-<nombre>.md` cuando exista la lista de Kenji.
