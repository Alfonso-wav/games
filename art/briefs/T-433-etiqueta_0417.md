# Brief T-433 — textura de la etiqueta «0417»

**Para:** artista 2D (GIMP). **Recibe después:** Paco (proyecta en el UV, T-391) y Miriam (integra). **Autor:** Johannes, 2026-12-18.
**Manda:** `art/briefs/T-391-can_0417.md` (§1 Etiqueta, §4, L8, L9). **Receta de apoyo:** `research/T-443-referencias-etiqueta_lata.md` (7 pasos). **Identidad:** `studio/IDENTIDAD.md` (lúgubre, hiperrealista, imperfecciones, un solo brillo en la lata: el barniz interior; la etiqueta es mate).

## 0. Choques con T-391 (gana T-391)

1. **300×407 no son píxeles.** Es el formato de lata (3" × 4 7/16", T-391 §1). T-443 lo usó como tamaño de textura con proporción 3,4:1: es incoherente (300×407 es vertical). Aquí: tira de **0,236 × 0,07 m** (perímetro Ø 0,075 × alto entre nervios, T-391 §4), proporción 3,37:1, y tope de textura 1024 px (T-391 §3).
2. **Rugosidad.** T-443 pide 0,70 en húmedo y 0,5 en pegamento. T-391 fija etiqueta 0,8–0,95, exterior ≥ 0,55 (L8) y «único brillo = barniz interior». Se usan los valores de §4 de este brief.
3. Si el UV real de Paco tiene otra proporción, avisa en el informe antes de pintar: manda su UV, escalado a las mismas reglas.

## 1. Tamaños y rutas

| Qué | Tamaño | Ruta |
|---|---|---|
| Trabajo (4×) | **4096 × 1216** px | `art/source/2d/textures/can_0417_label.xcf` (no pisa `can_0417.xcf`, que es del atlas de la lata) |
| Export albedo | **1024 × 304** px, sRGB 8 bit, reducido con Cubic | `game/assets/textures/can_0417_label_albedo.png` |
| Export rough | 1024 × 304, gris 8 bit, mismo recorte | `game/assets/textures/can_0417_label_rough.png` |

Eje U: la tira se enrolla entera. **Los dos bordes (u=0 y u=1) caen en la costura +X; el centro (u=0,5) es la cara −Y**, la que mira a cámara. Convención por defecto; Paco la confirma al proyectar.

## 2. Capas del .xcf (de abajo arriba)

1. `papel_base`: crema sucio, ruido de fibra (Paper 001 en Multiply ~40 %).
2. `papel_tono`: capa crema más oscura con máscara de Clouds (opacidad ~25 %).
3. `humedad`: Multiply #7A6A52, máscara de ruido, anillo oscuro en el borde de cada mancha.
4. `arrugas`: Overlay ~30 %.
5. `oxido`: Multiply, #6B3A1F centro / #9A5A2E borde. Solo bandas alta y baja y 2–3 chorreones.
6. `pegamento_solapa`: ámbar sucio #8A6A2E, en la zona despegada.
7. `solapa`: copia desplazada 2–3 px + sombra desenfocada 1,5 px (borde que levanta).
8. `texto_0417`: **capa propia**, tinta oscura con desgaste del 30 % de los trazos.
9. `mascara_proteccion`: rectángulo del texto + 10 % de margen; rebaja óxido y mancha al 30 % ahí (no a 0 %, que se vería recortado).
10. `mascara_borde`: máscara de alfa/contorno con el rasgado.

Capas espejo para `rough`: grupo `rough_*` con un gris por zona (§4).

## 3. Contenido

- Texto: **solo «0417»**, sans gruesa genérica, sin logos, marcas ni tipografía comercial. Centrado en u = 0,5 y en vertical.
- Resto de la tira: franjas de color apagado o nada. Prohibido cualquier símbolo reconocible.
- Zona despegada (solapa): en u 0,80–0,88 (≤ 87 px de ancho a 1024, equivale a ≤ 0,02 m), lejos del texto. Debajo asoma metal con pegamento, no papel.

## 4. Criterios medibles (autocomprobación)

Mide siempre en el export de 1024 × 304.

| # | Criterio | Valor |
|---|---|---|
| E1 | Altura de las cifras | **106–130 px** (35–43 % del alto). Ancho total del bloque «0417» ≤ 31 % de la tira (u 0,35–0,65) |
| E2 | Legible al 25 % | Reduce a **256 × 76** (cifras ≈ 27 px). Se leen las 4 cifras sin dudar y ninguna pierde más de 1/3 de su trazo |
| E3 | Contraste de cifras | Tinta sRGB **35–55** (L* ≈ 14–20) sobre papel de **≥ 150**; ΔL* ≥ 45 |
| E4 | Papel | Media de zonas limpias sRGB **150–185**; ningún píxel de papel > **215**; tono cálido (R > G > B, R−B 15–45). Manchas hasta 90 como mínimo |
| E5 | Óxido | Cubre 5–15 % de la tira, sobre todo en el 15 % alto y bajo. Colores #6B3A1F / #9A5A2E |
| E6 | **Sin óxido sobre las cifras** | 0 píxeles de capa `oxido` con opacidad > 30 % dentro del rectángulo del texto + 10 % |
| E7 | Desgaste del texto | Falta material en ≈ 30 % de los trazos (±10), pero **ninguna cifra pierde un trazo completo** |
| E8 | Rasgado asimétrico | El lado u=0 pierde ≥ **2×** más área de borde que el u=1 (o al revés). Peor lado: ≥ 5 muescas de > 3 px, profundidad máx. 8–20 px. Mejor lado: ≤ 5 px. Sin simetría especular |
| E9 | Rough: papel | **0,82–0,95** (gris 209–242) |
| E10 | Rough: húmedo | **≥ 0,80** (gris ≥ 204), más bajo que el papel limpio solo en 0,02–0,05 |
| E11 | Rough: pegamento y metal visto | **0,60–0,70** (gris 153–179). Nunca < 0,55 (L8). Nada de 0,35–0,5: es el barniz del interior |
| E12 | Rough: óxido y tinta | Óxido 0,85 (217). Tinta del texto plana **0,90** (230), sin variación |
| E13 | Albedo y rough coinciden | Mismo tamaño, mismo recorte y la silueta del rasgado idéntica al píxel |
| E14 | Alfa | Fuera del rasgado, alfa 0. El PNG de albedo tiene canal alfa y el rough no |

## 5. Licencias permitidas

| Fuente | Uso | Condición |
|---|---|---|
| CC0: ambientCG Paper 001, Poly Haven Rust Coarse 01 y Rusty Metal 03, Screwy Lightbulb Paper Textures | Sí | Sin atribución, pero se listan en el informe |
| **Majcher — Stained Papers 2024 (CC-BY 4.0)** | Sí, para arrugas y manchas de agua | Atribución obligatoria: «Majcher, Stained Papers 2024, CC-BY 4.0» en el informe y en el nombre de la capa del .xcf |
| TextureCan Paper 0013 «Sticker Residue» (CC0, confirmado en texturecan.com/terms/, T-447) | Sí | Sin atribución, pero se lista en el informe. Antes de usarla, comprobar que no lleve texto ni logo de marca (aviso de la propia web) |
| Unsplash (4 fichas: Callaway, Luo, Brandt, Spratt), OpenGameArt (403), Superhive, fotos sin licencia | Solo mirar | Punteros visuales: no entran en la textura. La de Annie Spratt es Unsplash+ (de pago): no se descarga |

## 6. No hacer

- No poner óxido, mancha ni rasgón sobre «0417».
- No lo dejes perfecto, simétrico ni limpio. No más de 1 solapa.
- No dar brillo: nada de rough < 0,55 en toda la tira.
- No tocar `can_0417_albedo.png`, `_normal`, `_rough` (atlas de Paco) ni el .blend.

## 7. Entrega

Los dos PNG, el .xcf y una **hoja de contacto** (1 imagen) con: tira completa, «0417» al 100 %, «0417» al 25 % y el rasgado de ambos lados. Informe con los valores E1–E14 medidos y las fuentes usadas. Si GIMP no responde, para y dilo (no inventes que existe nada).
