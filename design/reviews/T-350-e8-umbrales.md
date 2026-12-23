# T-350 — E8 en el juego real: propuesta de umbrales (Kenji, game designer)

Estado: **propuesta, sin tocar la spec** (`design/specs/orox_v3_eyes.md` §3.5 sigue igual hasta que decida el CEO).
Identidad: `studio/IDENTIDAD.md` (lúgubre, luz de cine). Estilo: brief T-209 y guía §B5.4. El color del iris `#1A6EFF` no se toca.

Fuentes leídas: `game/tests/captures/T-244/{A_next,B_through}_e8.json`, `*_e8_core75.json`, las capturas `A_next.png` y `B_through.png`, `tools/lib/pipeline/cvd_e8_measure.py` y la libreta de Miriam (T-244.3). No he podido re-medir (sin Python en este encargo): las cifras nuevas salen de la aritmética de los JSON y quedan **por confirmar por Miriam** con una pasada de `cvd_e8_measure.py`.

## 1. Lo que dicen los datos (720p, cámara a 3,2 m)

Captura A = Orox junto al 4. Captura B = Orox atravesando el 4.

| Medida | Visión normal / deut / prot (A) | Límite actual |
|---|---|---|
| Núcleo del ojo (L\*) | 80,2–80,5 / 78,8–79,5 / 82,0–82,5 | ≥ 85 |
| Brillo máximo del glifo 4 (L\*) | 71,3–72,1 en las cuatro visiones | (sin límite) |
| Caída núcleo → anillo (mediana) | 46,7–48,7 | ≥ 60 |
| Caída del glifo → anillo | 67–68 | debe ser < 60 |
| Anillo del ojo (4–10 px), mediana | 31,4–35,8 | halo < 30 (P9) |
| Área mancha ojo / área glifo | 1,9–3,3 (A); 1,2–2,6 (B) | ≤ 0,04 |
| Ojo w/h | deut 0,77–0,83; normal y prot 0,52–0,56 | 0,80–1,25 |
| Glifo h/w | 1,20 | ≥ 1,50 |
| Distancia entre ojos | 35,4–35,5 px (A); 32,9–33,1 px (B) | interocular ± 3 |

Tres hallazgos que cambian el planteamiento:

1. **El anillo de 4–10 px de cada ojo no es halo: es la cara del robot.** Con ojos a 35 px de distancia y ~10 px de ancho, la corona cae sobre el visor y la cabeza, que leen L\* 31–36. Por eso la mancha L\* ≥ 30 mide 43×77 px (la banda vertical de la cabeza) y da w/h 0,52–0,56 en normal y prot. En deuteranopía la cabeza cae por debajo de 30 y el ojo mide 0,77–0,83, casi dentro de banda. Reducir el halo ayuda, pero no explica por sí solo el 2–3×.
2. **El 4 también da un salto grande (67) porque son LEDs sueltos sobre suelo casi negro.** El criterio «el tubo del 4 no da ese salto» venía de suponer un tubo continuo. El glifo mide 800 px lit sobre una caja de 55×66 = 3630 px: relleno 0,22. Los ojos están sobre la cara (anillo 32), así que su caída es *menor* que la del glifo. El criterio de caída está invertido en el juego real.
3. **El brillo máximo del 4 (72) es estable**; el del núcleo (79–82) queda 7–10 L\* por encima. Esa es la separación real por luminancia.

## 2. Criterio por criterio

| Criterio | Qué pasa | Dónde se arregla | Propuesta |
|---|---|---|---|
| Pareja (35 ± 3 px) | Pasa en A y B | Nada | Se mantiene. En B queda a 0,5 px del borde (32,9 frente a 32,4): conviene `--eye-tol 3,5` solo si hay oclusión parcial. |
| Núcleo ≥ 85 | 79–82,5 | **Umbral** | El núcleo `#C8E4FF` vale L\* 89,4 como color, pero a 720p con AgX, bloom y reducción de resolución son 3–6 px y se promedian con el entorno. Alcanzar 85 exigiría subir emisión (el ojo se vuelve una linterna) o cambiar el color: **no**. Propuesta: núcleo ≥ **77** en normal y daltonismo, **y** núcleo − brillo máximo del glifo ≥ **5 L\*** en la misma captura (relativo, independiente del tonemap). Mínimos medidos: 78,7 y 7,2: pasa con margen de 1,7 y 2,2. |
| Caída núcleo → anillo ≥ 60 | 47 | **Umbral** (se elimina como puerta) | Mide el contexto (cara iluminada), no el ojo. Se deja como dato informativo. Si Miriam reduce la luz sobre la cara, mejorará sola. |
| Glifo sin salto (< 60) | El 4 da 67 | **Umbral** (se elimina) | Premisa falsa para LEDs sueltos. Sustituir por el relleno (ver «Forma»). |
| Escala ≤ 0,04 con L\* ≥ 30 | 1,2–3,3 | **Mixto** | Con halo + cara en la máscara no se llega ni quitando el halo: el glifo lit ocupa 800 px, el 4 % son 32 px, y el núcleo de un ojo ya pasa de eso. Propuesta: medir el **área de la mancha del núcleo** (máscara L\* ≥ 65, sin cara ni halo) y exigir ≤ **0,15** del área lit del glifo; el halo lo acota P9 (anillo < 30), que ya existe. Pasa si el núcleo ocupa ≤ 120 px por ojo (un disco de 12 px de diámetro). A ojo en `A_next.png` cada ojo mide unos 14×8 px: ~90 px, dentro. **A confirmar con la máscara 65.** |
| Forma del ojo (w/h 0,80–1,25) | 0,52–0,83 | **Umbral/método** | El número es razonable para una mancha de núcleo; lo que falla es la máscara (L\* ≥ 30 incluye la cabeza). Misma máscara 65 que la escala. Si el núcleo sale horizontal (ojos rasgados del brief v3, w/h ~1,5–1,7), ampliar la banda a **0,80–1,80**: lo que importa es que no se parezca a un glifo vertical (h/w ≥ 1,2). `eig_ratio` ≤ 1,25 pasa a ≤ 1,9 en la misma línea. **Dejo [DECISIÓN PENDIENTE: banda final tras la re-medida de Miriam].** |
| Forma del glifo (h/w ≥ 1,50) | 1,20 | **Umbral** | El glifo es un 4 de LEDs, plano y vertical, visto desde una cámara elevada: la elevación acorta la altura (con ~30° de picado, cos 30° ≈ 0,87; 1,4 × 0,87 ≈ 1,2). La cámara es de juego, no se toca. Además el aspecto **no discrimina**: el ojo en deuteranopía da h/w 1,21–1,29 y el glifo 1,20. Se retira como puerta y se sustituye por **relleno**: píxeles lit / caja envolvente del objeto. Glifo 0,22 (800/3630); ojo ≥ 0,70 (1650/2236, 2419/3311). Criterio nuevo: relleno del glifo ≤ 0,40 **y** relleno del ojo (máscara 65) ≥ 0,55. |

### Justificación perceptiva (por qué el ojo se distingue del 4 en daltonismo)

En deuteranopía y protanopía el iris azul y el violeta del 4 se aproximan en tono; lo que sobrevive es luminancia, forma y tiempo. A 720p el jugador discrimina por cuatro señales redundantes, y basta con que se cumplan **tres**:

1. **Pareja simétrica** a 35 px, a la altura de una cabeza: el 4 es un objeto único. Pasa en todas las capturas. Es la señal más fuerte (agrupación gestáltica: dos puntos = ojos).
2. **Mancha sólida frente a rejilla de puntos**: el ojo es un blob continuo (relleno ≥ 0,55); el 4 son LEDs separados (relleno 0,22). Se ve a distancia sin necesitar color.
3. **Luminancia absoluta**: el núcleo está 7–10 L\* por encima del punto más brillante del 4. Es una diferencia pequeña (alrededor de 3–5 veces la diferencia mínima perceptible entre parches adyacentes), por eso es refuerzo y no la señal principal; con puntos pequeños y separados la diferencia umbral sube.
4. **Pulso a 0,25 Hz** (P1, ≥ 4 L\* en daltonismo): el 4 no respira (variación ≤ 1 L\*, P3). Solo se ve en movimiento.

Por eso no se exige que el núcleo llegue a 85: 85 era un suelo teórico para garantizar luminancia frente a un 4 que, medido, no pasa de 72. Un núcleo ≥ 77 con margen relativo ≥ 5 L\* respeta la función del criterio.

## 3. Qué se pide al juego (Miriam, `tech-artist`)

No toca el color del iris ni el multiplicador del núcleo. Una sola cosa, razonada:

- **Bajar la luz azul que el ojo vuelca sobre la cara** (`glow_intensity` y/o el sprite de distancia, §3.5 «si falla por escala»), hasta que la mediana del anillo de 4–10 px quede ≤ **28 L\*** en visión normal (hoy 31–36; P9 pide < 30). Es lo que hace que la caída núcleo→anillo suba y que la máscara L\* ≥ 30 se encoja.
- **Riesgo conocido** (libreta del investigador): menos halo = menos amplitud de pulso. P1 pide ≥ 4 L\* en daltonismo. Miriam debe medir ambos a la vez; si chocan, manda P1 (el pulso es la señal 4) y se acepta el anillo en 30–32.
- Re-medir con máscara 65 y confirmar los números de la sección 2 (escala, forma, relleno).
- La cámara de juego no se cambia para el criterio; solo para la **captura** E8 se puede usar una vista algo más alta (>35° de picado) que devuelva el h/w del glifo a ≥ 1,4 si se quiere conservar el criterio de aspecto como dato. Hecho con la cámara de test, no la del juego.

## 4. Captura B (atravesando el 4): qué criterios no aplican

En B el glifo se disuelve (en `B_through.png` solo queda un LED de 63 px y el charco del decal): lo que mide el script como «glifo» es el charco (área 937–2082, w/h 1,5–1,64, anillo 36–40).

| Criterio | En B |
|---|---|
| Pareja | **Aplica** (33 px, dentro por 0,5 px) |
| Núcleo (≥ 77) | **Aplica** (78,7–82,3) |
| Forma del ojo | **Aplica** (con máscara 65) |
| Núcleo − brillo del glifo ≥ 5 | **No aplica** (no hay glifo; el brillo máximo medido es el charco, 42–45) |
| Escala ojo/glifo | **No aplica** (denominador = charco) |
| Relleno del glifo, forma y salto del glifo | **No aplica** |
| Caída núcleo → anillo | **No aplica** (informativa) |

B sirve para probar que el ojo sigue leyéndose sin su vecino; A prueba la separación entre ambos. Pasa E8 si A cumple todo y B cumple Pareja, Núcleo y Forma del ojo.

## 5. Borrador de pregunta al CEO (no registrada; el Productor la pasa a `decisiones.json`)

**Título:** Cómo medimos que los ojos de Orox no se confunden con el 4 si no se distinguen por color

**Contexto (llano):** Hemos medido en el juego real, a 720p, cómo se ven los ojos de Orox frente al número 4 para una persona con daltonismo. La pareja de ojos sale bien y el ojo es siempre más brillante que el 4 (unos 8 puntos). Pero las reglas que escribimos en papel eran más estrictas de lo que el juego puede dar a esa resolución: piden un brillo del ojo (85) que sale en 79–82, y comparan el tamaño del ojo con una mancha que incluye parte de la cabeza del robot. Esto no es un fallo de color; el color del ojo no se toca.

**Pregunta:** ¿Qué hacemos con esas reglas?

- **A (recomendada): Medir el ojo por su punto brillante y bajar un poco la luz azul sobre la cara.** Reglas realistas (núcleo ≥ 77, 5 puntos más brillante que el 4, mancha sólida frente a puntos sueltos, pareja de ojos). Miriam reduce un poco el resplandor del ojo sobre la cara y re-mide. El juego casi no cambia; el pulso se conserva. Es lo que defiendo: mantiene la identidad (ojos que brillan en la oscuridad) y la regla sigue siendo comprobable.
- **B: Solo relajar los números, sin tocar el juego.** Lo más rápido. Riesgo: la mancha seguirá incluyendo parte de la cabeza y dependeremos de una máscara frágil; los resultados de escala y forma saldrán justos.
- **C: Cumplir las reglas originales cambiando el juego.** Hay que quitar casi todo el resplandor del ojo y subir su brillo. El ojo pierde el halo que lo hace inquietante, el pulso casi desaparece y se pierde una señal para daltónicos. No lo recomiendo.

**Bloquea:** cierre de T-246 / T-244.3 (criterio E8) y T-275 (serie de pulso).

## Pendiente / abierto

- **[DECISIÓN PENDIENTE]** Opción A/B/C del CEO.
- **[DECISIÓN PENDIENTE]** Banda final de w/h del ojo tras la re-medida con máscara 65.
- Spec §3.5 (criterio E8 y P9) por editar solo con la decisión.
