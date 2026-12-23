# T-209 — Orox v3: rediseño de forma, material y ojos (Johannes, director creativo)

> histórico; el casco quedó prohibido por GDD v4 §4.2, ver T-562

**Tarea madre:** T-209 (orden del CEO, 2026-12-16). **Brief:** T-209.1. **Modo:** desarrollo.
**Manda sobre:** `art/briefs/minesweeper3d/T-145.1-orox.md` (v2), en todo lo que este brief toca. El resto del v2 sigue vigente.
**Estilo que aplica:** `studio/IDENTIDAD.md` (lúgubre, hiperrealista, luz de cine, imperfección; los shaders son arte).
Donde este brief choque con la guía de estilo (`art/style-guide/minesweeper3d/style-guide.md` §A3.1, §A3.4, §A3.5 reglas 9–12 y §B11), **para Orox manda este brief**.
**Entradas:**
- `research/knowledge/T-211-orox-v3.md` (Carlos). Hay que leerlo. Sus valores son inferencias que mide la prueba T-209.2.
- `art/reference/orox/T-209-referencias.md`.
- `art/briefs/minesweeper3d/T-153-sockets.md`.
- `design/narrative/minesweeper3d/characters/orox.md`.
- Lecciones L-076, L-128, L-184, L-185, L-188, L-211, L-214, L-215, L-217, L-221 y L-222.

**Retoque T-231 (2026-12-16):** incorpora `research/knowledge/T-226-traje-oscuro-pliegues.md` (Carlos). Cambios marcados «T-231» en §2.3, §3.1, §3.2, §3.3, §6.1, §7 y en la nota de cambios final.

**Pendiente:** al escribir este brief, la hoja `art/source/3d/_previews/T-209.0-forma.png` de Paco no existía. Si llega, solo sirve de punto de partida y la mide el criterio F de §6.

## Orden del CEO, punto por punto

Cada punto de la orden tiene su cláusula medible.

| # | Orden del CEO (literal) | Cláusula | Se mide en |
|---|---|---|---|
| C1 | «debe ser negro y de colores oscuros» | Albedo del traje en sRGB 22–34 (L\* 7–13). Ninguna pieza pasa de sRGB 40, salvo el desgaste. La saturación de cada pieza es ≤ 12 %. | §3.1, M1–M3 |
| C2 | «que refleje la luz mucho menos» | Roughness de la tela entre 0,82 y 0,95. `metallic_specular` entre 0,25 y 0,35. Sin clearcoat. Ningún brillo especular del traje pasa de L\* 45 en una captura de juego. | §3.2, M4–M5 |
| C3 | «que tenga TEXTURA» | El traje necesita ≥ 4 capas de imperfección y un mapa de detalle de tejido. Se mide con la σL\* de un recorte, a la cámara de juego y en el retrato. | §3.3, M6–M7 |
| C4 | «no redondeado… ni cuadrado; curvas realistas» | Curvatura variable sobre la anatomía, con radios de arista mínimos y máximos. Se prueba que no sea ni globo ni caja. | §2, F1–F6 |
| C5 | «ojos… ESFERAS INCRUSTADAS, como ojos reales» | Cada ojo es una esfera de Ø 0,058 m hundida en su cuenca, con una córnea aparte y su brillo de luz. | §4.1–4.2, E1–E4 |
| C6 | «brillo tipo neón azul intenso» | El iris emisivo azul mide entre `#1A60FF` y `#2A78FF`, con energía 3–4, y su núcleo está casi blanco, con energía 6–8. La emisión debe superar al menos 2 veces el umbral del glow. | §4.3, E5–E7 |
| C7 | «que contrastará mogollón con el resto» | El núcleo del ojo tiene L\* ≥ 85 con el traje en L\* ≤ 18 (ΔL\* ≥ 65). La razón de luminancia es ≥ 20:1. | §4.4, E8 |

## 1. Qué cambia respecto a v2 y por qué

**El diagnóstico.** El v2 tradujo «no redondito» como «cajas y cuñas», y la guía lo convirtió en ley con estas reglas:
- §A3.5 reglas 9–12: no se permitía un arco constante de más de 40°, el bisel era ≤ 0,012 m y había pliegues de cuña.
- §B11: la cabeza era un bloque facetado.

Así salió un muñeco cuadrado. El ojo era una almendra plana sin sombreado (sin esferas, §7.2.7), así que se leía como una pegatina. Carlos ha medido además que su emisión era de 1,15, por debajo del umbral del glow (1,4 en `dark_room` y 1,5 en `lighting`). **El ojo no podía brillar en ninguna escena.**

El albedo no estaba lejos: `#26272C` está en el rango físico. Lo que faltaba era otra cosa: menos brillo, textura y una forma creíble.

**Cláusulas del v2 que se anulan para Orox:**

| Dónde (v2 / guía) | Qué decía | Queda |
|---|---|---|
| T-145.1 §0, fila «redondito» | Prohibido lo redondeado, se resolvía con cajas | Anulada. Sustituida por §2 |
| T-145.1 §2 | Cabeza de bloque facetado, torso en trapecio, dedos cuadrados, pliegues en Z y puntera de cuña | Anulada. Sustituida por §2 |
| T-145.1 §3.1–3.3 | Cajas y cuñas, radios máximos de 0,012/0,006/0,008/0,003 m, arco ≤ 40° y ≥ 14 esquinas | Anulada. Sustituida por §2.3 |
| T-145.1 §4 y guía §A3.1 | Suelo de sRGB 30 para no metales | Para Orox, el suelo baja a sRGB 22 (§3.1) |
| T-145.1 §2, §4, §4.1, §5 y §7.2.7 | Ojo en almendra plana de 0,085 × 0,045 m, flecha ≤ 0,005 m, unshaded, 300 tris, sin esferas | Anulada. Sustituida por §4 |
| T-145.1, rendija de 0,30 × 0,075 m hundida 0,015 m | Una sola rendija para los dos ojos | Anulada. Cada ojo tiene su cuenca y sus párpados de tela (§4.1) |
| Guía §A3.4 | «Cabeza grande con planos y aristas» | Para Orox, «cabeza grande con cráneo legible bajo tela» |
| Guía §A3.5, reglas 9–12 (forma), y prueba de la esfera | Cuñas, escalones y arco máximo | Para Orox, sustituidas por §2.3. Las reglas de roughness de §A3.5 siguen, endurecidas en §3.2 |
| Guía §B11, «Ojos azul entero emisivo sin blanco, pupila ni iris» | Ojo plano | Anulada. Ojo esférico con iris, núcleo y córnea (§4) |
| T-145.1, criterios O1–O11 y J | Medían la versión anterior | Sustituidos por §6 |

**Lo que no cambia** es el concepto de T-145: un personaje pequeño, entero de negro, con la cabeza cubierta y en el que solo se ven los ojos azules, «chipeado» con módulos. Ver §5.

## 2. Silueta y forma: «curva realista intermedia»

### 2.1 La regla en una frase

Orox es **tela técnica ceñida sobre una anatomía real**. Donde hay hueso (cráneo, cejas, pómulos, hombros, codos, rodillas, nudillos), la tela se tensa y la curva se cierra. Donde hay carne o hueco (nuca, sienes, cintura, corva), la tela se afloja y la curva se abre. La forma sale de esa alternancia.

No hay superficies de radio constante (eso es un globo) ni planos paralelos largos (eso es una caja).

Referencias en `art/reference/orox/T-209-referencias.md`: pasamontañas técnico con costuras *flatlock*, paneles de neopreno y rejilla.

### 2.2 Medidas, con el rig de v2 como base

Las proporciones se quedan dentro de ±3 % del v2 para reutilizar el rig y los clips (§5).

| Parte | v2 | v3 | Cómo cambia la forma |
|---|---|---|---|
| Altura total | 1,40 m | 1,40 m (±0,02) | Igual. Incluye la punta de la capucha (D-020) |
| Cadera | 0,42 m | 0,42 m (±0,01) | Igual |
| Cabeza (ancho × alto × fondo) | 0,56 × 0,50 × 0,46 | 0,53–0,56 × 0,48–0,51 × 0,46–0,49 | Ovoide de cráneo, no bloque (detalle abajo) |
| Hombros | 0,42 | 0,40–0,42 | Curva de deltoides y clavícula. El izquierdo queda 0,02 m más bajo, igual que en v2 |
| Torso | 0,34 de alto, en trapecio | 0,34 de alto | Caja torácica que se estrecha hacia una cintura de 0,26–0,28 m. Encorvado 5–8° (D-020) |
| Brazos | 0,38 | 0,38 | Finos, con el codo marcado: la sección se estrecha un 15–20 % en la articulación |
| Manos | 0,10 | 0,10 | Guante de neopreno con dedos cilíndricos que se estrechan, nudillos en relieve de 2–4 mm y pliegues de flexión |
| Pies | 0,17 × 0,08 | 0,17 × 0,08 | Pie envuelto con suela de goma de 6–8 mm, puntera curva y arrugas de flexión. Nada de *tabi* (pie con el dedo gordo separado): se lee como ninja reconocible, prohibido |

**Cabeza.** La capucha y la máscara se quedan, pero ceñidas: la tela deja leer el cráneo.
- La tela se tensa sobre:
  - el arco superciliar, que sobresale 0,010–0,018 m sobre las cuencas
  - los pómulos
  - el occipital
  - el ángulo de la mandíbula
- La sien se hunde 0,006–0,012 m.
- La punta trasera baja de la capucha (D-020) es de tela blanda y cae por su peso. Su radio de punta es de 0,015–0,03 m: ni cono ni gorro.
- Por la ficha narrativa, la capucha puede bajar sobre los ojos. Ver la *shape key* `hood_low` en §4.1.

Carlos (T-211) propone «cabeza sin capucha ninja». **No se adopta en este brief**: contradice el concepto de T-145, que el CEO no ha cambiado. Queda como opción para que la decida el CEO en T-209.6:
- (a) Capucha ceñida que deja leer el cráneo. Es la que define este brief y la que recomiendo.
- (b) Cabeza sin capucha, con un gorro o casco técnico que deja el cráneo a la vista.

En ningún caso se ve una cara ni una máscara ninja reconocible.

### 2.3 Reglas de forma medibles

Sustituyen a §A3.5, reglas 9–12, para Orox. Se miden en las 5 vistas de la hoja de forma: frente, perfil, espalda, 3/4 trasero y cabeza.

| # | Regla | Valor |
|---|---|---|
| F1 | Ningún tramo recto en la silueta | ≤ 0,08 m de largo. Excepciones: los bordes de cinta, la suela y los módulos |
| F2 | Ningún arco de radio constante | ≤ 60° (la curvatura cambia a lo largo de la silueta) |
| F3 | Radio de los bordes de los paneles de tela y de las costuras | 0,004–0,010 m. No hay aristas vivas (< 0,002 m) salvo el corte en crudo del neopreno, de 3–4 mm de grosor |
| F4 | Pliegues | Cresta blanda de radio 0,010–0,025 m y profundidad de 0,004–0,012 m. Hay ≥ 3 pliegues de compresión en cada codo, rodilla, ingle y axila. Los pliegues de tensión irradian desde el hombro y la cadera. Nada de cuñas ni zigzag regular |
| F5 | Prueba de que no es un globo | La silueta de la cabeza de frente y de perfil se aparta de su elipse de mejor ajuste en ≥ 4 % de su tamaño, en al menos 3 zonas (ceja, pómulo, mandíbula u occipital) |
| F6 | Prueba de que no es una caja | No hay dos caras planas opuestas mayores de 0,06 × 0,06 m con una desviación de sus normales < 3°. Ninguna vista tiene ≥ 4 esquinas de silueta con un ángulo < 120° |

**Modelado.** Las técnicas recomendadas vienen de T-211, puntos 12–13:
- Subsurf de nivel 1–2 con *loops* de apoyo solo donde hay costura o borde de pieza. No uses un nivel 3 uniforme: da un redondeado de juguete.
- Los pliegues se drapean con *cloth sim* en Blender sin interfaz y luego se esculpen.
- Se hornean desde un objeto de esculpido aparte, nunca directo desde el Multires.
- Método de horneado: Cycles en Blender sin interfaz (`blender -b`). La prueba T-223 (Paco, artista 3D) confirma que funciona en 5.3.1 con normal TANGENT y AO, en *selected-to-active* con *cage*. Base: `art/source/3d/_tests/T-223/bake_cube_test.py` (ver también `research/knowledge/T-220-bake-headless.md`).
- Las costuras *flatlock* llevan geometría real de 1–2 mm de alto en la cabeza, los hombros y la espalda. Son lo que se lee a 3,2 m.
- **T-231 (T-226 §1.5): `cage_extrusion` de 0,02–0,03 m** en el horneado selected-to-active. Debe quedar por encima de la profundidad máxima de pliegue de F4 (0,012 m) más holgura. Con menos salen manchas en las cavidades; con más, rayos que atraviesan el brazo o el torso. Se hornea por partes (cabeza, torso, brazo, pierna), se comprueba a ojo y el script es reentrante (sin nodos duplicados al repetirlo; D-024b).
- **T-231 (T-226 §1, P4) — nota, no criterio:** en el objeto de esculpido, la cresta de un pliegue necesita ≤ 2,5 mm de lado de malla (≥ 4 vértices a lo ancho de una cresta de radio 10 mm). Es una inferencia de Carlos sin medir. Si la malla no llega, se cambia a Crease con Pinch ~0,5 o a Pinch, en vez de forzar Draw Sharp. Se apunta en el `.json` de T-209.3 el lado real usado; lo que se exige es F4 (radio de cresta 0,010–0,025 m), no la densidad.
- **T-231 (T-226 §3, P3): Sheen del Principled de Blender a 0** en todos los materiales de Orox. Godot 4.x no tiene lóbulo sheen y la hoja de forma mentiría sobre lo que verá el juego. El *sheen* del traje en Godot lo hace solo el `rim` (§3.2).

**Presupuesto.**
- Base: ≤ 28k tris, ojos incluidos. Se mantiene el de v2.
- Con módulos: ≤ 40k tris.
- Ojos y córneas: ≤ 1,6k tris en total.

## 3. Materiales

### 3.1 Albedo: negro de verdad, con matices (C1)

Para Orox, el suelo de la guía (§A3.1, sRGB 30) baja a **sRGB 22**. El rango físico de Carlos (T-211, punto 7) da sRGB 35–50 para un negro medido con carta. Bajamos a propósito, porque lo pide el CEO. La legibilidad no se compra con albedo: se resuelve con el contraluz, el rim y el desgaste (L-188, T-146e, INSIDE).

| Material (nombre en Blender y en Godot) | Pieza | Albedo sRGB | Matiz (saturación ≤ 12 %) | Roughness | `metallic_specular` | Rim (Godot) |
|---|---|---|---|---|---|---|
| `ms_orox_cloth` | Traje de punto técnico: torso, brazos y piernas | 24–30 (`#18191C`–`#1E1F22`) | Gris azulado, 4–8 % | 0,85–0,95 | 0,25–0,32 | 0,20–0,35, tint 0,5 |
| `ms_orox_knit` | Capucha y máscara: punto elástico fino | 26–32 | Neutro, ≤ 5 % | 0,82–0,92 | 0,25–0,32 | 0,25–0,35, tint 0,5 |
| `ms_orox_neoprene` (nuevo) | Paneles de máscara, rodilleras y guantes | 28–34 | Neutro, ≤ 4 % | 0,72–0,82 | 0,28–0,35 | 0–0,15 |
| `ms_orox_leather` (sustituye a `ms_orox_tape`) | Refuerzos de hombro, codo y cinturón | 26–34 | Pardo, 6–12 % | 0,68–0,80 | 0,30–0,35 | 0 |
| `ms_orox_rubber` | Suela y bordes de los puertos | 22–28 | Neutro | 0,70–0,80 | 0,30 | 0 |
| `ms_orox_mesh` (nuevo) | Rejilla en la nuca y los costados | 22–28, con los huecos más oscuros | Neutro | 0,88–0,95 | 0,25 | 0,3 |
| `ms_orox_thread` | Costuras | 34–40 | Neutro | 0,85–0,95 | 0,3 | 0,3 |

**T-231 — Decisión de criterio: se mantiene el rango 22–34 (tela 24–30).** Carlos (T-226, fuente 7) mide un cuero negro real en ≈ sRGB 35 y avisa de que los pliegues pueden desaparecer en `dark_room`. Aun así no subo el rango, por tres razones:
1. La orden del CEO es literal: «negro y colores oscuros» y «refleje mucho menos». 35 es lo que mide un cuero negro real, pero el CEO ha pedido más oscuro que lo real.
2. La identidad manda: «el miedo viene de lo que casi no se ve» y «zonas negras de verdad». Un traje de L\* 13–15 que se pierde en la sombra y se lee por el contraluz y el ojo es el efecto buscado (L-188).
3. La legibilidad de los pliegues no se compra con albedo sino con normal horneada, luz rasante, rim ≤ 0,35 y polvo en las cavidades (+2–3 L\*). Subir el albedo aplanaría el contraste ojo/traje de C7 (ΔL\* ≥ 65).

Pero el riesgo es real, así que queda como **criterio medible con salida de emergencia**:
- **Medida donde se ve el juego (T-231):** M6 se mide **a 3,2 m, a la cámara de juego** en `dark_room`, nunca a 1,1 m ni en Blender. Se miden dos recortes de 48 × 48 px: la espalda y una zona de pliegues (codo, axila o cintura). Ambos deben dar σL\* ≥ 2,0 (§3.3). A 1,1 m (M7) la textura se lee casi siempre y no demuestra nada sobre 3,2 m.
- **Salida de emergencia, solo para `ms_orox_cloth` y `ms_orox_knit`:** si a 3,2 m la σL\* de la zona de pliegues queda < 2,0 con los pliegues ya a su profundidad máxima (0,012 m) y `normal_scale` 1,0, se sube el albedo de esa tela en pasos de +2 sRGB hasta **38 como máximo** (L\* ≈ 15, mediana del traje aún ≤ 18 de E8). Antes de subirlo se agotan, en este orden: (1) polvo y desgaste en las cavidades, (2) detalle de tejido, (3) luz rasante de la prueba. Subir `rim`, `metallic_specular` o `normal_scale` **no** vale como remedio (T-226 §3). El techo de 38 solo lo cambia el CEO. Malla y goma se quedan en 22 (T-226, riesgo 1).
- T-209.2 prueba la tela en 24 y 32 (ya previsto) y **también en 38**, solo como muestra de referencia para ver cuánto se gana, y lo apunta en el `.json`. Si hace falta usarla, el tech-artist lo anota en el informe y el Productor avisa al CEO en la revisión in-game.

- Hay un tono distinto por pieza (T-211, punto 7) para romper el «todo negro». Entre piezas contiguas, ΔL\* va de 1,5 a 4: se nota, pero no se raya.
- El desgaste puede subir hasta +6 sRGB sobre su pieza. Va en los cantos, los codos, las rodillas y las yemas.
- Los puertos de los sockets pasan de `dy_soot #1C1D21` al rango de `ms_orox_rubber`.

### 3.2 Brillo: refleja mucho menos (C2)

- Ningún material del traje tiene clearcoat, anisotropía ni `metallic` > 0.
- Roughness:
  - Mínimo absoluto: **0,55**, solo en el desgaste del cuero y la goma, y en ≤ 5 % de la superficie.
  - Sin desgaste, el mínimo es el de la tabla.
- El `metallic_specular` por defecto de Godot es 0,5 y **no se usa**. El techo es 0,35.
- El rim de Godot es nuestro *sheen* (T-211, punto 9; T-226 §3 lo confirma: Godot 4.x no tiene lóbulo sheen): ≤ 0,35. El CEO pide menos reflejo, así que el rim solo dibuja el borde a contraluz, nunca el frente. El `rim` por defecto de Godot es 1,0 y hay que bajarlo a mano.
- **T-231 (P1, criterio con condición):** `rim_tint` 0,5 por defecto. Si en la captura de juego del frente el traje muestra un velo gris (M4 o M5 incumplidos por el rim), `rim_tint` sube hasta **0,85**: el rim se tiñe del albedo oscuro y dibuja solo el borde. Se prueba antes de bajar el rim a cero. Rango permitido del tint: 0,5–0,85. El valor final lo fija T-209.2 en su `.json`.
- **T-231 (P2): `backlight`.** En Godot 4.x `backlight` es un **Color**, no un float, y no hace nada sin `backlight_enabled = true`. (El «backlight 0,1–0,2» de T-211, punto 9, era un error: se anula.) Solo se usa en `ms_orox_knit` (el ala fina de la capucha), con un color casi negro, ≈ (0,02, 0,025, 0,035), y únicamente si T-209.2 demuestra que lo necesita. Queda **desactivado** en cloth, neoprene, cuero, goma y malla. Cualquier backlight de color claro lava el traje (T-226 §3, causa c).
- **T-231 (P3):** Principled con Sheen = 0 en Blender (§2.3).
- Medida M4: en la captura de juego con la luz principal de `dark_room`, ningún píxel del traje (máscara sin ojos ni módulos) pasa de **L\* 45**. Antes el límite era L\* 70.
- Medida M5: los píxeles del traje por encima de L\* 30 son **≤ 3 %**.

### 3.3 Textura que se ve (C3)

A 3,2 m, un píxel de 1080p cubre unos 2,8 mm. En el retrato C02, a 1,1 m, cubre unos 0,95 mm. Por eso la textura se diseña en dos escalas.

**Macro (se lee a la cámara de juego):**
- Costuras *flatlock* de 4–6 mm en geometría y en normal.
- Paneles de tono distinto (ΔL\* 1,5–4).
- Polvo acumulado en la parte alta y dentro de los pliegues: roughness 0,95 y +2–3 L\*.
- Desgaste en cantos y codos: roughness −0,15 a −0,25, sin bajar del mínimo de §3.2.
- Bolitas (*pilling*) en las axilas y la entrepierna.
- Remiendo cosido en el hombro izquierdo: es el defecto del v2 y se mantiene.

**Micro (se lee en el retrato y en los primeros planos):**
- Mapa de detalle de tejido tileable (`detail_enabled` de Godot, T-211, punto 11). Es una normal de punto o tafetán con un paso de 1,5–3 mm, más una variación de albedo de ±2 L\*.
- La resolución efectiva es ≥ 8192 px/m: una tesela de 1024² a 8 repeticiones por metro.

**Imperfección.** Cumple §A3.2 con ≥ 4 capas distintas: polvo, desgaste, *pilling*, manchas de grasa junto a los puertos y remiendos.

**Resolución:**
- ≥ 2048 px/m en la cabeza y las manos.
- ≥ 1024 px/m en el resto del cuerpo.
- Los mapas son albedo, normal (horneada del esculpido) y ORM. Pueden ir en dos juegos de 2048² o en uno de 4096².

**Medidas:**
- **M6 (T-231, precisada):** a la cámara de juego (**3,2 m**, `dark_room`), la σL\* del traje en un recorte de 48 × 48 px es ≥ 2,0 y ≤ 7: se ve, pero no es ruido. Se miden **dos** recortes: la espalda y una zona de pliegues (codo, axila o cintura). Los mipmaps aplanan la normal a esa distancia (T-226, riesgo 2): por eso la normal se importa sin pérdida (L-079) y el detalle de tejido va a ≥ 8 repeticiones por metro. Si no se cumple, aplica la salida de emergencia de §3.1.
- **M7:** en el retrato C02, un recorte de 64 × 64 px de la capucha tiene una σL\* ≥ 3,0, y al menos el doble que el mismo recorte en v2. Paco mide el v2 como base en T-209.3.

## 4. Ojos: esferas incrustadas y neón azul

### 4.1 Geometría (C5)

| Elemento | Medida |
|---|---|
| Esfera del ojo (iris y núcleo) | Ø **0,058 m** (±0,004). Unos 22 px de diámetro a la cámara de juego |
| Separación entre centros | 0,15 m (±0,01). Centros a 0,55 de la altura de la cabeza, como en v2 |
| Hundimiento | Entre el 35 % y el 45 % del diámetro queda detrás del borde de la cuenca. El vértice de la córnea queda entre 0 y 4 mm por detrás del plano ceja–pómulo, así que el ojo no rompe la silueta de perfil |
| Cuenca | Modelada en la máscara de tela o neopreno. El borde tiene un radio de 0,004–0,008 m y la tela se tensa hacia dentro |
| Abertura visible (párpados de tela) | 0,050–0,056 m de ancho y 0,030–0,040 m de alto. El párpado superior (capucha) tapa el 15–25 % de la esfera. El inferior tapa el 5–10 % |
| Córnea | Cáscara aparte de radio 1,03·r. Malla propia con ≤ 400 tris por ojo |
| Rotación | Sin huesos nuevos. La esfera cuelga de `head` y la mirada se resuelve en el shader (desplazamiento del iris, opcional). Si hacen falta huesos de ojo, el rig pasa de 36 a 38 huesos: consultar al Productor antes |

**Párpados y *shape keys*.** Las expresiones mueven la tela de los párpados, nunca la esfera. Se mantienen los nombres de v2 para que no se rompan los clips ni el código:
- `eye_blink`: parpadeo invertido, de abajo arriba, según la ficha narrativa.
- `eye_squint_L` y `eye_squint_R`.
- `eye_wide`, `eye_angry`, `eye_sad` y `eye_tic`.
- Nueva: `hood_low`, la capucha baja 0,010–0,018 m sobre los ojos al concentrarse.

### 4.2 Córnea y brillo (C5)

- **Material `orox_cornea_L` / `orox_cornea_R`** (StandardMaterial3D):
  - transparencia alpha, con alpha del albedo 0,05–0,12
  - roughness 0,05–0,15 (hasta 0,3 si el reflejo del entorno lava el neón, L-059)
  - `metallic_specular` 0,5 y clearcoat 1,0 / 0,05
  - **Sin** `refraction` de pantalla (T-211, punto 2)
- **Iris bajo la córnea.** La sensación de profundidad viene del shader: desplazamiento con `refract()` usando el IOR 1,376 contra un plano detrás de la córnea. La idea es de godotshaders/digital_human, sin copiar código.
- **Prioridad del iris:** primero el anillo límbico oscuro y el núcleo; el paralaje después (a 22 px apenas se ve).
- **Medida E3:** en el retrato C02 y en el primer plano, la luz principal deja en la córnea un **brillo especular blanco neutro** de 2–6 px a 1,1 m.
  - El brillo tiene L\* ≥ 90 y saturación ≤ 10 %, para distinguirlo del azul del iris.
  - No está en el centro del iris: queda desplazado hacia la luz.
  - Es lo que separa «ojo real» de «pegatina».
- **Medida E4:** de perfil, la córnea se ve como un casquete curvo, con su borde iluminado por el contraluz.

### 4.3 Neón azul intenso (C6)

El material de la esfera **se llama `orox_eye_L` / `orox_eye_R`**. Es un ShaderMaterial y conserva el nombre por L-222: OroxEyeTic busca la superficie por nombre.

| Zona | Tamaño (sobre el Ø de la esfera) | Color de emisión | Energía |
|---|---|---|---|
| Esclerótica | Fuera del iris | Albedo negro brillante bajo la córnea, sin emisión | 0 |
| Anillo límbico | 2–3 mm en el borde del iris | Oscuro: emisión × 0,2 | — |
| Iris (halo) | Ø 0,032–0,036 m (≈ 60 %) | `#1A6EFF` (rango `#1A60FF`–`#2A78FF`, tono 215–225°). Lineal ≈ (0,10, 0,45, 1,0), como en T-211 | **3,0–4,0** |
| Núcleo «pupila de luz» | Ø 0,010–0,014 m | `#C8E4FF`, blanco azulado | **6–8** |

**Reglas de emisión:**
- El albedo de la esfera es negro y la energía se ajusta después (L-214).
- Bajo AgX, más energía solo desatura. Por eso, la medida E6 exige que el **anillo del iris** siga azul en la captura: tono 210–235° y saturación HSV ≥ 55 %. El núcleo sí puede quemarse a casi blanco: eso da el aspecto de neón (L-076).
- El parámetro `core_scale` del shader va de 0,7 a 1,3 y sirve para entrecerrar o dilatar con las expresiones.
- **Uniforms fijados por código (T-209.6a).** El material de ojo v3 debe exponer estos nombres exactos: `iris_energy` (reposo 3–4), `core_energy` (reposo 6–8) y `core_scale`.

**Distinción de color.** Se mantiene la del v2: el iris está a ΔE00 ≥ 10 del número 1 (`#2FA8FF`) y del número 4 (`#6B2DFF`), también con simulación de deuteranopía. Comprobar con `#1A6EFF` y con los dos extremos del rango.

**Bloom.**
- El pico de emisión supera el `glow_hdr_threshold` de la escena al menos 2 veces: 1,4 en `dark_room` y 1,5 en `lighting`.
- **No se baja el umbral global** del glow. Si hace falta más halo, se sube `glow_intensity` hasta 0,6 como máximo, y eso lo decide Miriam o el CEO.
- **Medida E7:** el halo visible mide 4–10 px de radio alrededor del ojo a la cámara de juego (3,2 m). En C02 no pasa de 1,5 veces el diámetro del ojo.

**Distancia.**
- A 4,5 m el ojo no puede perder el bloom (T-211, punto 5).
- Miriam elige uno de dos remedios: escalar la energía × 1–2 entre 2,4 y 4,5 m, o un *sprite* aditivo *billboard* de 6–10 cm detrás del ojo (L-128: la emisión de un Decal ignora el alfa).

**Luz de contacto.**
- Una OmniLight3D sin sombras por cabeza, hija de `head`:
  - rango 0,25–0,35 m y energía 0,3–0,8
  - color del iris
  - **solo en la capa «hero»**
- Ilumina la cuenca y el ala de la capucha.
- Prueba de «nada más ilumina la sala» (T-037.8): con la luz encendida y apagada, el decorado no cambia más de ΔL\* 1.

**Tic del ojo izquierdo (T-191).**
- Se conservan:
  - el intervalo, de 4 a 11 s
  - la duración, de 0,35 s
  - el factor de emisión, × 0,5
- El mínimo de 0,575 queda obsoleto. Ahora el mínimo es la mitad de la energía elegida, y puede caer por debajo del umbral del glow: el apagón del halo es el efecto.

### 4.4 Contraste ojo y cuerpo (C7)

**Medida E8** a la cámara de juego (3,2 m) y en C02, en `dark_room`:

| Medida | Valor |
|---|---|
| L\* del núcleo | ≥ 85 |
| L\* del anillo del iris | 55–75, con E6 |
| Mediana de L\* del traje en una banda de 5 cm alrededor de la cuenca | ≤ 18. El azul de la luz de contacto cuenta |
| Mediana de L\* del traje en todo el cuerpo | ≤ 18 |
| ΔL\* entre el núcleo y la mediana del traje | ≥ 65 |
| Razón de luminancia relativa entre el núcleo y la mediana del traje | ≥ 20:1 |
| Silueta contra la losa clara `ms_tile_base` con contraluz | ΔL\* ≥ 35 (se mantiene la de v2; L-188) |

## 5. Qué se queda

- **Concepto (T-145):**
  - es pequeño y va entero de negro
  - lleva la cabeza cubierta y solo se le ven los ojos azules
  - va «chipeado» con módulos
  - cumple la silueta C «Punta» de D-020
- **Escala:** 1,40 m y 2,5 cabezas, con la cadera a 0,42 m. Carlos sugiere hacerlo más grande, pero el CEO no lo ha pedido en esta orden: no se cambia.
- **Sockets (T-153 y adenda T-153c):**
  - Se mantienen los 7 huesos, con los mismos padres, ejes, longitud de 0,05 m, `use_deform = false` y `align_roll`.
  - Los `_viz` siguen ocultos y se exporta con `use_visible=True` y `export_def_bones=False`.
  - La única corrección de +90° en X sigue en `AttachModule.attach()`.
  - Los puertos se recolocan sobre la nueva superficie. El socket sale a ≤ 0,003 m de la tela y su +Y sigue la normal local, con ±5° de tolerancia.
  - Las envolventes de los módulos (§B11.1) no cambian. El acento emisivo de cada módulo sigue en ≤ 6 cm² y la suma de los acentos es ≤ 2 veces el área visible de los ojos. Con los ojos nuevos, esa área es mayor.
- **Rig y clips:**
  - Se reutilizan los 36 huesos y los clips `idle` (90 f), `walk` (16 f, 0,968 m/s) y `run` (12 f, 2,25 m/s), si las proporciones quedan dentro de ±3 % de las de v2.
  - Hay que comparar las diferencias de la pose de reposo (L-211, L-215 y L-217).
  - Si alguna proporción se sale de rango, Paco lo avisa antes de seguir: no se rehacen clips en este encargo.
- **Rutas:**
  - La fuente nueva es `art/source/3d/characters/orox_v3.blend`. El v2 queda como copia, intacto.
  - Se exporta al **mismo** `game/assets/models/characters/orox_block_rig.glb`, con el uid intacto.
- **Narrativa:**
  - se expresa con el parpadeo, el brillo y la inclinación de la cabeza
  - parpadea de abajo arriba
  - no se le ve la cara
  - se mantienen el hombro izquierdo bajo con su remiendo y el tic del ojo
- **Notas de la prueba de horneado (T-223):**
  - Los criterios de los mapas horneados se miden sobre los texels cubiertos por la isla UV, no sobre toda la imagen.
  - El criterio de AO no vale para un cubo convexo (no hay oclusión que medir): se prueba con un saliente o se mide sobre el Orox.

## 6. Criterios de aceptación

### 6.1 Autocomprobación del autor, antes de entregar

| ID | Criterio | Quién lo mide |
|---|---|---|
| F1–F6 | Reglas de forma (§2.3), en la hoja de forma de 5 vistas | Paco |
| P1 | Altura de 1,40 ± 0,02 m, cadera a 0,42 ± 0,01 m y proporciones dentro de ±3 % de v2 | Paco |
| P2 | ≤ 28k tris en la base (ojos incluidos) y ≤ 1,6k en ojos y córneas | Paco |
| M1–M3 | Albedo y saturación de §3.1. Muestreo de los mapas exportados: el p50 por material dentro de su rango y ningún píxel fuera de la imagen > sRGB 40, salvo la máscara de desgaste | Paco |
| M4–M5 | Brillo especular del traje ≤ L\* 45 y ≤ 3 % de píxeles > L\* 30, a la cámara de juego | Miriam |
| M6–M7 | Textura: σL\* **a 3,2 m** entre 2,0 y 7 en la espalda y en una zona de pliegues (T-231), y en C02 ≥ 3,0 y ≥ 2 veces la del v2 | Miriam (captura) y Paco (base del v2) |
| B1 (T-231) | Horneado: `cage_extrusion` 0,02–0,03 m, por partes, script reentrante y sin rayas en las cavidades. Sheen = 0 en todos los Principled. Lado de malla de la cresta apuntado en el `.json` (nota, no se exige) | Paco |
| E1–E2 | Esfera de Ø 0,058 m hundida un 35–45 %, abertura de 0,050–0,056 × 0,030–0,040 m | Paco |
| E3–E4 | Brillo de córnea blanco de 2–6 px a 1,1 m con L\* ≥ 90, y casquete visible de perfil | Miriam |
| E5 | Emisión ≥ 2 veces el umbral del glow en `dark_room` y en `lighting` | Miriam |
| E6 | Anillo del iris con tono 210–235° y saturación ≥ 55 % en la captura | Miriam |
| E7 | Halo de 4–10 px de radio a 3,2 m, sin perderse a 4,5 m | Miriam |
| E8 | Contraste de §4.4 | Miriam |
| R1 | El glb conserva el uid, los 7 sockets y las *shape keys* de §4.1. El orden de las superficies se apunta en el JSON de la hoja (L-221). Los clips se reproducen sin saltos | Paco (export) y Pablo (integración) |
| T1 | El juego arranca, el log tiene 0 errores y los tests pasan (base: 271/271) | Gameplay |

### 6.2 Lo que ve el CEO en su revisión en el juego (T-209.6)

Una **hoja de contacto** de 6 paneles hecha con la herramienta de T-163, en `production/capturas/T-209_orox_v3.png`. Cada panel lleva la mediana, el p10 y el p90 de L\*. Los paneles con ojo llevan además el L\* del núcleo y el tono del anillo.

1. **Juego, 3/4 trasero a 3,2 m** en `dark_room`. Es la vista que el CEO más va a ver.
2. **Juego, de frente a 3,2 m**: ojos y bloom contra el traje.
3. **Retrato C02 a 1,1 m**, cabeza en 3/4: cráneo bajo la tela, cuencas y brillo de la córnea.
4. **Primer plano de un ojo a 0,5 m**: la esfera, la córnea, el limbo y el núcleo.
5. **Perfil contra la losa clara con contraluz**: silueta, con la curva sin ser ni globo ni caja.
6. **Textura**: un recorte de la espalda y de la capucha a 1,1 m.

Además, va el juego ejecutándose para que el CEO lo vea en movimiento: el parpadeo, el tic y la marcha.

En la misma revisión, el Productor plantea al CEO la opción de capucha de §2.2: (a) se mantiene, que es lo recomendado, o (b) cabeza sin capucha. Tiene que registrarla como D-NNN en `production/decisiones.json`.

## 7. Desglose en subtareas

Investigar antes de implementar (D-024b): la prueba mínima va antes de modelar.

| ID | Puesto (modelo) | Qué hace | Entradas | Entregables | Criterio | Siguiente |
|---|---|---|---|---|---|---|
| **T-209.2** | tech-artist, Miriam (**opus**: shader nuevo) | **Prueba mínima: un ojo suelto en `dark_room`.** Esfera de Ø 0,058 m con su córnea, el shader `orox_eye` (iris, núcleo, limbo y `refract`) y la OmniLight de contacto. Al lado, 3 muestras de 0,3 × 0,3 m de los materiales candidatos del traje (cloth, knit y neoprene), con la tela en dos albedos: los extremos 24 y 32 (T-231: más una muestra de referencia a 38 para la salida de emergencia de §3.1, y la prueba de `rim_tint` 0,5 y 0,85 y del backlight de la capucha según §3.2) Hoja de contacto a **3 distancias: 0,5, 1,1 y 3,2 m** (más 4,5 m solo para el ojo) | Este brief §3–4, T-211 puntos 1–11, L-076, L-128, L-214 | `game/shaders/characters/orox_eye.gdshader`, `game/tests/T-209.2/eye_test.tscn` y `game/tests/captures/T-209.2_ojo_hoja.png` con su `.json`: L\* del núcleo, tono del anillo, radio del halo, L\* y σ de las muestras | E3, E5–E7 y M4–M5 sobre las muestras. **Fija los valores finales** de energía, roughness y rim dentro de los rangos del brief y los apunta en el `.json` | Paco (T-209.3) y Pablo |
| **T-209.3** | artista-3d, Paco (sonnet, `high`; Blender sin interfaz) | **Forma y ojos.** `orox_v3.blend` a partir del v2: cabeza con cráneo bajo la tela, cuencas, párpados y *shape keys* (§4.1), cuerpo con curvas anatómicas (§2), costuras en geometría y esferas con córnea. Transfiere el rig y los pesos y compara la pose de reposo. Hoja de forma de 5 vistas. **Fase a:** forma y retopo. **Fase b:** esculpido de los pliegues (*cloth sim* y esculpido) y horneado de la normal y el AO. Si pasa de ~60 llamadas, se parte (T-025) | Este brief §2, §4.1 y §5, T-153 y su adenda, T-211 puntos 12–13, `.json` de T-209.2, L-211, L-215, L-217 y L-221 | `art/source/3d/characters/orox_v3.blend`, `art/source/3d/_previews/T-209.3_orox_v3_forma.png` con su `.json` (F1–F6, P1–P2, E1–E2, σ base del v2 y orden de superficies) | F1–F6, P1–P2, E1–E2 y R1 (sockets y *shape keys*) | Paco (T-209.4) |
| **T-209.4** | artista-3d, Paco (sonnet) | **Texturas PBR.** Albedo, normal y ORM con las ≥ 4 capas de imperfección y la tesela de detalle de tejido de 1024². Valores de §3.1 y del `.json` de T-209.2 | `orox_v3.blend`, este brief §3 | Texturas en `game/assets/textures/characters/orox_v3_*` (`_albedo`, `_normal`, `_orm` y `orox_weave_detail_*`), con sus fuentes en `art/source/2d/textures/` si llevan pintado. Hoja de materiales | M1–M3 y M7 en el retrato de Blender | Miriam (T-209.5) |
| **T-209.5** | tech-artist, Miriam (sonnet: montaje y ajuste) | **Materiales en Godot y exportación.** Exporta al mismo glb con el uid intacto. Materiales de §3, ojo de T-209.2 en el modelo, córneas, luz de contacto en la capa hero y remedio de distancia del bloom. Tabla del orden de las superficies del glb viejo y del nuevo (L-221) | Salida de T-209.3, T-209.4 y T-209.2 | `game/materials/characters/orox_*.tres`, `orox_eye_L/R` (ShaderMaterial), `orox_cornea_L/R`, `game/assets/models/characters/orox_block_rig.glb` y la tabla de superficies en el informe | M4–M6, E3–E8 en la escena de juego y R1 | Pablo (T-209.6a) |
| **T-209.6a** | gameplay-programmer, Pablo (**sonnet**: cableado) | **Integración.** OroxEyeTic con el material nuevo: lo busca por el nombre `orox_eye_L` y multiplica la emisión del shader (el parámetro uniforme en vez de `emission_energy`). Overrides por índice de superficie según la tabla de T-209.5. Comprobar los 7 sockets con `AttachModule`, las *shape keys* y los clips. Tests | Informe de T-209.5, `game/scripts/mole/orox_eye_tic.gd`, L-221 y L-222 | Scripts y escenas que se toquen, y tests actualizados | T1, el tic visible y R1 | Productor (T-209.6) |
| **T-209.6** | Productor | **Revisión del CEO en el juego** con la hoja de contacto de §6.2 y la D-NNN de la capucha | Todo lo anterior | Hoja `production/capturas/T-209_orox_v3.png` y la «Revisión in-game» en `production/decisiones.json` | Aprobado del CEO o sus notas, que van directas al autor | Documentador (lote) |

**Paralelo y bloqueos:**
- T-209.2 (Godot) y T-209.3 fase a (Blender sin interfaz) pueden ir a la vez. Sin embargo, los valores de material de T-209.4 esperan al `.json` de T-209.2.
- Un solo editor de Godot a la vez. T-196b y T-207 siguen en pausa hasta T-209.6.

## 8. Notas de cambios T-231 (2026-12-16)

Retoque del brief con los hallazgos de `research/knowledge/T-226-traje-oscuro-pliegues.md` (Carlos). La identidad (lúgubre, hiperrealista) y las órdenes del CEO para el Orox v3 siguen intactas: negro y colores oscuros que reflejen mucho menos luz y con textura, curvas intermedias realistas y ojos como esferas incrustadas en neón azul intenso.

| Cambio | Fuente (T-226) | Dónde | Tratamiento |
|---|---|---|---|
| `backlight` es un Color y exige `backlight_enabled = true`; se anula el «0,1–0,2» de T-211 punto 9. Solo en `ms_orox_knit`, casi negro, si T-209.2 lo pide | §2 (tabla), §3 causa c, P2 | §3.2 | Criterio condicionado |
| Godot no tiene lóbulo sheen y el `rim` lo sustituye; Sheen = 0 en el Principled de Blender | §3, P3 | §2.3 y §3.2, fila B1 de §6.1 | Criterio |
| `cage_extrusion` 0,02–0,03 m, por encima de la profundidad máxima de pliegue (0,012 m), horneado por partes y script reentrante | §1 punto 5 | §2.3, fila B1 de §6.1 | Criterio |
| `rim_tint` hasta 0,85 si aparece velo gris, antes de bajar el rim a cero | §3, P1 | §3.2 | Criterio con condición medible (M4/M5 en el frente) |
| Lado de malla ≤ 2,5 mm en la cresta | §1 punto 3, P4 (inferencia sin medir) | §2.3 | Nota: se apunta el valor real; se exige F4, no la densidad |
| Albedo 22–34 se mantiene (tela 24–30); M6 se mide a 3,2 m en dos recortes; salida de emergencia hasta 38 solo en tela y punto, y muestra de referencia a 38 en T-209.2 | §5 riesgos 1 y 2, fuente 7 | §3.1, §3.3, §6.1, §7 | Criterio medible con justificación de identidad |

**Discrepancias entre este brief y `game/materials/characters/orox_v3_cloth.tres` (T-218), para el tech-artist:**
1. `metallic_specular = 0.4` supera el techo del brief (≤ 0,35; tela 0,25–0,32). Bajarlo a 0,30.
2. `rim = 0.45` supera el máximo (0,20–0,35 para tela). Bajarlo a 0,30 como punto de partida. `rim_tint = 0.5` es correcto; sube hasta 0,85 solo con velo gris (§3.2).
3. No hay `detail_enabled` ni mapa de detalle de tejido (§3.1 lo exige). Lo cubre T-209.4 y T-209.5.
4. `roughness = 1.0` por la textura del canal 0 vale solo si el mapa queda entre 0,85 y 0,95. Comprobarlo al reexportar.
5. Sin `backlight` ni clearcoat: correcto para tela. No añadirlos.

## Para T-209.5 (Miriam, tech-artist) — rim de la tela, fijado en T-353 (2026-12-17)

- **Valor fijado: `rim = 0.30` en `ms_orox_cloth`** (rango del brief 0,20–0,35; `rim_tint = 0.5`). Techo duro 0,35: nada de 0,45. Motivo: el rim es el *sheen* del traje y la identidad pide trapo negro mate y lúgubre (luz de cine tipo Little Nightmares: el borde se insinúa a contraluz, el frente no brilla). La legibilidad en la oscuridad ya la dan la normal, la luz rasante y el polvo (§3.1), y subir el rim no vale como remedio (T-226 §3). En T-218 no consta ningún motivo para subirlo: el 0,45 era el valor de partida sin ajustar.
- **Estado del `.tres`:** `game/materials/characters/orox_v3_cloth.tres` ya lleva `rim = 0.3` y `metallic_specular = 0.3` (guardado 2026-12-16 22:54, posterior a T-218). **No hay nada que cambiar en el rim**; solo comprobarlo al montar T-209.5 y no volver a 0,45 al reexportar. La lista «Discrepancias» de §8 queda cerrada en los puntos 1 y 2.
- Si en la captura de juego de frente aparece velo gris, se actúa con `rim_tint` (hasta 0,85, §3.2) antes de tocar el rim; el rim nunca sube de 0,35 sin orden del CEO.
- `ms_orox_knit` 0,25–0,35, `neoprene` 0–0,15, `leather` y `rubber` 0, `mesh` y `thread` 0,3: según la tabla de §3.1.
