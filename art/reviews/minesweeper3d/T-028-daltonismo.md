# T-028 — Prueba de daltonismo de los números 1–8 (glifos de neón v2.1)

**Revisora:** Carla Banks, directora de arte · 2026-12-14 · modo desarrollo
**Entradas:** `art/style-guide/minesweeper3d/style-guide.md` §B5.4 y `design/data/minesweeper3d/board.json`
(`number_colors` y `glyph_3d.dim_numbers` / `dim_energy`). Los dos coinciden.

**Veredicto: Rechazado tal como está. Propuesta: cambiar el 1 y el 4; el 6 y el resto se quedan.**
El problema no era el 6. El fallo grave es **1–4 en deuteranopía (ΔE00 ≈ 0,3, son el mismo color)**.
En protanopía caen también 1–4, 4–6 y 1–6. El 6 solo era el síntoma más visible.

---

## 1. Colores medidos (vigentes, guía v2.1)

| Nº | HEX | Familia | Nota |
|---|---|---|---|
| 1 | `#3D8BFF` | Azul | |
| 2 | `#1FD6A4` | Verde agua | |
| 3 | `#FF4632` | Rojo | |
| 4 | `#9A6BFF` | Violeta | |
| 5 | `#FF9F1C` | Ámbar | |
| 6 | `#FF4FC8` | Magenta | |
| 7 | `#EDE6D8` | Blanco hueso | |
| 8 | `#8C95A3` | Gris azulado | `dim_energy` 1,2 de 1,7 (70 % de emisión) |

## 2. Método

1. **sRGB a lineal:** `c = ((v/255 + 0,055) / 1,055)^2,4` (v > 10).
2. **Simulación:** Machado, Oliveira y Fernandes (2009), severidad 1,0, matrices aplicadas en RGB lineal.
   Los valores fuera de [0, 1] se recortan.
   - Protanopía `[[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216], [-0.003882, -0.048116, 1.051998]]`
   - Deuteranopía `[[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.011820, 0.042940, 0.968881]]`
   - Tritanopía `[[1.255528, -0.076749, -0.178779], [-0.078411, 0.930809, 0.147602], [0.004733, 0.691367, 0.303900]]`
3. **RGB lineal a XYZ (D65):** `X = 0,4124R + 0,3576G + 0,1805B`; `Y = 0,2126R + 0,7152G + 0,0722B`;
   `Z = 0,0193R + 0,1192G + 0,9505B`. **XYZ a CIELAB** con Xn = 0,95047 y Zn = 1,08883.
4. **ΔE00 (CIEDE2000, Sharma 2005)** con kL = kC = kH = 1: G, a′, C′, h′, SL, SC, SH, T y el término de
   rotación RT. **Ojo con RT:** en la zona azul-violeta (h′ ≈ 275°) RT ≈ −1,5 a −1,7 y quita mucho
   (en prot 4–6 baja el ΔE de ≈ 14 a 10,8). Por eso no basta con el ΔE76 para cribar los azules.
5. **Cribado:** ΔE00 ≥ ΔL′/SL siempre, porque los términos de croma y tono con RT (|RT| ≤ 2) nunca suman
   negativo. Los pares con ΔL′/SL ≥ 10, o con diferencias de croma o tono evidentes (tonos opuestos),
   van como «> 15» o «> 20» (cota). Calculé el ΔE00 completo en todos los pares que podían bajar de 12.

**Precisión.** Lo he calculado a mano, sin shell: raíces cúbicas y trigonometría con 4 o 5 cifras.
Error estimado: ±0,3 en L\*a\*b\* y **±0,5 en ΔE00**. Los fallos están lejos del umbral (0,3–8,2),
así que la decisión no depende de ese error. Los aprobados por poco (10–12) sí: hay que confirmarlos
con la captura (§6).

**Lo que no modela.** Se mide sobre el HEX, no sobre la imagen: falta el emisivo HDR 3–5, el tonemap,
el halo, la niebla y el charco de luz. El tonemap comprime la luminosidad de los glifos claros
(2, 5 y 7), así que los márgenes que dependen de ΔL\* serán menores en pantalla. El 8 va además con la
atenuación del 70 % aplicada en lineal (L\* 61,4 → 52,9).

### CIELAB por simulación (L\*, a\*, b\*)

| Nº | Normal | Deuteranopía | Protanopía | Tritanopía |
|---|---|---|---|---|
| 1 | 58,7 / 15,4 / −64,5 | 56,2 / 15,8 / −67,3 | 62,3 / 10,6 / −58,6 | 62,5 / −29,2 / −19,5 |
| 2 | 76,7 / −54,3 / 12,8 | 74,4 / −1,2 / 8,5 | 80,0 / −2,4 / 19,8 | 77,7 / −46,6 / −5,1 |
| 3 | 57,9 / 68,2 / 52,7 | 63,4 / −5,6 / 57,8 | 47,7 / −3,7 / 38,5 | 53,7 / 81,3 / 38,8 |
| 4 | 56,7 / 50,6 / −67,4 | 56,4 / 15,4 / −66,4 | 57,3 / 13,0 / −66,8 | 58,1 / 3,2 / −18,1 |
| 5 | 73,6 / 27,4 / 73,8 | 76,7 / −6,8 / 73,4 | 68,6 / −5,7 / 71,3 | 69,9 / 45,1 / 20,3 |
| 6 | 62,5 / 76,8 / −26,5 | 66,7 / 3,2 / −18,9 | 55,6 / 7,4 / −40,6 | 60,5 / 69,5 / 9,1 |
| 7 | 91,5 / 0,4 / 7,6 | 91,7 / −1,1 / 7,8 | 91,1 / −1,0 / 7,5 | 91,4 / 4,4 / 2,4 |
| 8 | 61,4 / −0,3 / −8,5 | 61,1 / 1,4 / −8,7 | 61,9 / 1,2 / −8,1 | 61,5 / −5,8 / −2,9 |
| 8 al 70 % | 52,9 | 52,7 / 1,3 / −7,8 | 53,4 / ≈1 / ≈−7 | ≈53 |

## 3. Tabla ΔE00, paleta vigente (28 pares × 4 visiones)

En **negrita**, los fallos (< 10). «c» = cota del cribado. 8\* = con la atenuación del 70 %.

| Par | Normal | Deuter. | Protan. | Tritan. |
|---|---|---|---|---|
| 1–2 | > 20 c | > 20 c | > 20 c | > 12 c |
| 1–3 | > 20 c | > 20 c | > 20 c | > 20 c |
| **1–4** | 19,4 | **0,3** | **4,8** | > 15 c |
| 1–5 | > 20 c | > 20 c | > 20 c | > 20 c |
| **1–6** | > 20 c | > 15 c | **8,2** | > 20 c |
| 1–7 | > 20 c | > 20 c | > 20 c | > 20 c |
| 1–8 | > 20 c | > 20 c | > 20 c | > 15 c |
| 2–3 | > 20 c | > 15 c | > 20 c | > 20 c |
| 2–4 | > 20 c | > 20 c | > 20 c | > 13 c |
| 2–5 | > 20 c | > 15 c | > 15 c | > 20 c |
| 2–6 | > 20 c | 22,9 | > 20 c | > 20 c |
| 2–7 | > 15 c | 11,6 | 10,6 | > 15 c |
| 2–8 | > 15 c | 18,7 | > 15 c | > 20 c |
| 3–4 | > 20 c | > 20 c | > 20 c | > 20 c |
| 3–5 | > 15 c | 11,0 | > 15 c | > 15 c |
| 3–6 | > 20 c | > 20 c | > 20 c | 13,5 |
| 3–7 | > 20 c | > 20 c | > 20 c | > 20 c |
| 3–8 | > 20 c | > 20 c | > 15 c | > 20 c |
| 4–5 | > 20 c | > 20 c | > 20 c | > 20 c |
| **4–6** | > 20 c | > 15 c | **7,5** | > 20 c |
| 4–7 | > 20 c | > 20 c | > 20 c | > 20 c |
| 4–8 | > 20 c | > 20 c | > 20 c | 14,8 |
| 5–6 | > 20 c | > 20 c | > 20 c | 13,1 |
| 5–7 | > 20 c | > 15 c | > 20 c | > 20 c |
| 5–8 | > 20 c | > 20 c | > 20 c | > 20 c |
| 6–7 | > 20 c | > 15 c | > 20 c | > 20 c |
| **6–8** | > 20 c | **7,9** (8\*: 14,4) | 15,7 | > 20 c |
| 7–8 | > 20 c | > 20 c | > 20 c | > 20 c |

**Mínimos:** normal 19,4 (1–4) · deuteranopía **0,3** (1–4) · protanopía **4,8** (1–4) · tritanopía 13,1 (5–6).

**Diagnóstico.** El 1 (azul), el 4 (violeta) y el 6 (magenta) se diferencian sobre todo en el canal
rojo, que es justo lo que pierden protanopes y deuteranopes. Están en la misma línea de confusión.
Para un deuteranope, el violeta del 4 es **exactamente** el azul del 1: el rojo que tiene de más
se compensa con el verde que le falta. En protanopía, los tres quedan como «azul» separados solo por
5–7 L\*. Lo que sobrevive en esas visiones es el eje azul-amarillo y la luminosidad. Así que la
solución es **escalonar la luminosidad dentro de la familia fría**, no cambiar de tono.

T-027 midió para el 6 ΔE 9,4 (deuter.) y 6,4 (protan.). Era la paleta de antes y se midió sobre la
captura. Coincide con lo de ahora: el 6 cae frente al 8 en deuteranopía y frente al 1 y al 4 en
protanopía. El 1–4 no salió entonces porque los colores eran otros.

## 4. Decisión

Una escalera de luminosidad en los fríos: **1 claro, 6 medio, 4 oscuro**. Se cambian dos HEX:

| Nº | Antes | **Ahora (v2.2)** | Familia | Por qué encaja con el neón sucio |
|---|---|---|---|---|
| 1 | `#3D8BFF` | **`#2FA8FF`** | Azul cielo eléctrico | El azul de tubo de argón: más claro y más cian. Sigue siendo «el 1 es azul» |
| 4 | `#9A6BFF` | **`#6B2DFF`** | Violeta UV | El tubo de luz negra. Más profundo y más oscuro: el neón de cuarto trasero, muy de la estética |
| 6 | `#FF4FC8` | sin cambios | Magenta | Se queda en medio de la escalera |
| 8 | `#8C95A3` | sin cambios | Gris azulado | **La atenuación al 70 % pasa a ser obligatoria:** separa el 6 del 8 |

### ΔE00 de los pares afectados con la propuesta

| Par | Normal | Deuter. | Protan. | Tritan. |
|---|---|---|---|---|
| 1′–4′ | > 20 c | ≥ 17,9 c | > 20 c | > 20 c |
| 1′–6 | > 20 c | 14,0 | 12,5 | > 20 c |
| 4′–6 | > 20 c | > 20 c | 10,8 | > 20 c |
| 6–8\* | > 20 c | 14,4 | > 15 c | > 20 c |
| 1′–2 | > 20 c | > 20 c | > 20 c | 10,7 |
| 1′–8 | > 15 c | > 15 c | > 15 c | ≈ 15 |
| 4′–8 | > 20 c | > 15 c | > 20 c | > 13 c |
| Resto de pares con 1′ o 4′ | > 15 c | > 15 c | > 15 c | > 15 c |

CIELAB nuevos: 1′ = normal 66,4 / −2,9 / −52,2 · deuter. 63,7 / 11,7 / −55,5 · protan. 70,2 / 7,5 / −46,0 ·
tritan. 69,9 / −35,2 / −16,5. 4′ = normal 41,6 / 72,3 / −92,3 · deuter. 45,1 / 40,5 / −84,7 ·
protan. 48,3 / 34,4 / −81,4 · tritan. 44,1 / −10,2 / −30,2.

**Resultado: ningún par baja de ΔE00 10 en ninguna visión.** Mínimo nuevo: 10,6 (protan. 2–7).

Descartado:
- **Mover el 6 a rosa (`#FF4F9A`).** En deuteranopía se vuelve gris neutro: ΔE ≈ 7 frente al 2. Peor.
- **Aclarar el 6 (`#FF66D8`).** Arregla 6–8 sin la atenuación (11,1), pero en protanopía lo pega al 1
  (≈ 5,5).
- **Un violeta UV más claro (`#7A3CFF`).** Prot 4–6 baja a 8,9 por el término RT.

### Refuerzo de forma
La forma del dígito ya es la señal principal. El color es redundante y no se le pide más. No añado
formas nuevas (un modo daltónico sigue fuera del MVP). Solo dos reglas para no romper la escalera:
- **El 4 no se compensa con energía.** Si look-dev sube el `display_gain` del 4 para que «brille como
  los demás», devuelve el 4 al L\* del 1 y deshace el arreglo. En la captura, el 4 tiene que quedar
  **≥ 15 L\* por debajo del 1** con la simulación de deuteranopía.
- **El 8 conserva su atenuación** (`dim_numbers: [8]`, `dim_energy` ≤ 1,2). Sin ella, 6–8 vuelve a 7,9.

## 5. Petición a diseño (game-designer) → `board.json`

En `number_colors`:
- `"1": "#3D8BFF"` → **`"1": "#2FA8FF"`**
- `"4": "#9A6BFF"` → **`"4": "#6B2DFF"`**

Nota para `_note`: «T-028: 1 y 4 cambian por daltonismo (1–4 deuteranopía ΔE00 0,3). Antes v2: 3D8BFF, 9A6BFF».
En `glyph_3d` no cambia nada, pero `dim_numbers: [8]` pasa a ser **obligatorio por accesibilidad**.
Conviene decirlo en `_dim_note`.

## 6. Riesgos y verificación pendiente

- **Aprobados por poco (10–12):** protan. 2–7 (10,6), tritan. 1′–2 (10,7), protan. 4′–6 (10,8), deuter.
  3–5 (11,0) y deuter. 2–7 (11,6). Con el error de ±0,5 y el tonemap, alguno puede caer en pantalla.
  2–7 y 3–5 dependen solo de ΔL\*, que el tonemap comprime en los glifos claros.
- **Contraste del 4′ sobre el HEX:** 3,3 : 1 frente a `dy_void`. F1a (≥ 4,5 : 1) se mide en la captura
  con la emisión 3–5, donde pasa de sobra (≈ 8 : 1 con energía 3). Hay que comprobarlo en `C01`.
- **Verificación en Godot (la próxima vez que se hagan capturas):** `C01` y `C05` pasadas por GIMP
  > Ver > Filtros de visualización > Visión deficiente del color (las tres). Se mide el ΔE00 sobre el
  píxel central del tubo. Si un par de §6 baja de 10, se arregla con la energía de ese par, nunca
  cambiando la familia.

— Carla Banks, directora de arte
