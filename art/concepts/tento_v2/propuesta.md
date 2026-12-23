# Tento v2: propuesta de diseño (T-018)

Director de arte · 13-12-2026 · Para: director creativo (validación) → CEO (elige)

**Hoja visual:**
- `art/concepts/tento_v2/lineup.png`: las 3 direcciones en bloque, en 3/4 y de perfil, a la misma escala (1,40 m).
- `art/concepts/tento_v2/lineup_gamecam.png`: las 3 sobre losas de 1,9 m, vistas desde la cámara de juego (45°, 10 m). Fila de delante en 3/4 y fila de atrás de perfil. De izquierda a derecha: A, B y C.
- Fuente: `art/concepts/tento_v2/lineup_blockout.blend` (solo primitivas; no es un modelo).

Es un boceto de formas hecho con primitivas, no un modelo, y sirve para comparar siluetas y masas
de color. El acabado final (formas fundidas, sombreado limpio y caras con expresión) llega en la
fase de modelado. Las tres direcciones cumplen las restricciones del GDD §4: sin lámpara, sin gafas
y con una vara que no es un bastón. Las tres usan **solo colores que ya están en la paleta de la
guía v1.1**, así que no hace falta añadir ningún token.

---

## Lo que arreglan las tres direcciones respecto a la v1

| Fallo de la v1 | Regla en la v2 |
|---|---|
| El casco tapa la cara | El casco o el gorro va **detrás de la frente**, inclinado hacia atrás. Desde la cámara de juego se ven frente, ojos y hocico. |
| Hocico de bola pegada | El hocico es un **cono que nace de la cabeza** (la cabeza del topo *es* un cono). La nariz rosa remata el cono y no sobresale como una bola en un palo. |
| Ojos invisibles (punto negro sobre pelaje oscuro) | **Ojo crema `#FFF6DF` con pupila `#141014`.** Contraste de unos 9:1 contra el pelaje. Se puede parpadear escalando el párpado. |
| Cuerpo de cilindros | Masas grandes y redondas con cintura, y una pelvis que une las piernas. Se modela con subdivisión, no uniendo primitivas. |
| Manos sin forma | **Manos de pala enormes, rosas y giradas hacia fuera** (el rasgo real del topo), con 4 garras crema romas. Son el segundo rasgo de lectura. |
| No anda | Hay una cuenta de zancada por dirección (ver cada una) y se pide un ciclo de andar visible en Godot **antes** de aprobar la malla (L-002). |

---

## A · «Capataz»: el artificiero rechoncho

**Concepto:** un topo robusto y bonachón, jefe de cuadrilla, que lleva a la espalda un carcaj con las
banderas que va a plantar.

- **Proporciones:** unas **2,3 cabezas** de alto. Cabeza de 0,60 m con el casco, torso de 0,55 m y piernas de 0,30 m (la cadera a 0,32 m). Relación cabeza/cuerpo de 1 : 1,3.
- **Silueta:** una pera ancha (de 0,62 m en la barriga) con una cabeza cónica que apunta hacia delante. De espaldas se lee el **carcaj con 3 banderitas rojas** que asoman por encima del hombro, también desde la cámara alta.
- **Rasgos legibles a 10 m, por orden:**
  1. Casco naranja pequeño, tipo cuenco, inclinado 18° hacia atrás y con franja crema.
  2. Hocico cónico largo (0,30 m desde la cara) con punta rosa.
  3. Banderas rojas en la espalda.
  4. Palas rosas.
  5. Ojos crema.
- **Vestuario y vara:** chaleco azul corto con franja crema, carcaj de cuero `pal_curb` y banderitas `pal_flag_cloth`, iguales que la bandera del juego. Así el jugador ve cuántas le quedan (opcional: el carcaj se vacía). Vara estándar de la guía §7.6.
- **Paleta:**
  - Pelaje `#4A3F45`; barriga y base del hocico `#6E5F66`.
  - Palas, punta del hocico y nariz `#E8999A`; garras y ojos `#FFF6DF`; pupila `#141014`.
  - Casco `#E8772E`, chaleco `#355C7D`, carcaj `#5C3B26` y banderitas `#D93A2B`.
  - Vara: `#D9B37A`, `#9C3B2A` y `#B8C2C8`.
- **Personalidad y animación:** seguro, con peso y un punto de orgullo.
  - **Andar:** trote con mucho rebote de cadera, hombros que giran a la contra y el carcaj que rebota con retraso.
  - **Sondear:** planta los pies, acerca el hocico a la vara («escucha») y da un toc seco con las dos manos.
  - **Victoria:** golpea dos veces el suelo con la vara, saca pecho y mueve el hocico.
  - **Derrota:** cae de culo, las banderitas salen volando y estornuda humo.
- **Zancada:** con la cadera a 0,32 m, el paso natural es de unos 0,5 m. A 4 m/s serían 8 pasos/s, que es frenético. **Hace falta bajar la velocidad a unos 3 m/s y animarla como trote** (6 pasos/s, pasable con rebote) o mantener los 4 m/s como carrerita con fases en el aire.
- **Presupuesto:** unos 4.500 triángulos.
  - Cuerpo 2.900, con el hocico y las palas en la misma malla.
  - Casco 300, chaleco 400, carcaj y banderas 300, ojos 100 y vara 200.
  - Hasta 10 materiales.
- **Topología:**
  - Malla del cuerpo única, hecha con subdivisión y aplicada, con simetría en X.
  - 3 loops en hombros (con un loop diagonal en el deltoides), codos (con cuña interior), caderas (con pliegue bajo el glúteo) y rodillas.
  - 2 loops en muñecas, tobillos y cuello, y 3 a lo largo del hocico, más un anillo en la base de la nariz.
  - Los ojos son mallas aparte dentro de una cuenca, con párpado de pelaje (hueso `lid`).
  - Casco, chaleco, carcaj y vara son piezas rígidas pegadas a un hueso, así que no hay que pesarlas.
- **Riesgo:** depende de una buena deformación de hombros y cadera en una malla con piel. Es la apuesta más expresiva y la que más oficio pide.

## B · «Zahorí»: el sondeador espigado

**Concepto:** un topo alto y delicado, casi un bailarín, que sondea como quien afina un instrumento:
su vara acaba en un diapasón que «escucha» el temblor.

- **Proporciones:** unas **3 cabezas**. Cabeza de 0,47 m con el gorro, torso de 0,45 m y piernas largas de 0,48 m (la cadera a 0,50 m). Relación cabeza/cuerpo de 1 : 2.
- **Silueta:** vertical y estrecha (0,45 m), con hocico muy largo y fino (0,36 m), gorro cónico con pompón y **bufanda naranja** cuya cola ondea detrás. Es la única dirección con piernas que se leen como piernas.
- **Rasgos legibles a 10 m:**
  1. Gorro y bufanda naranjas, que forman una mancha en dos niveles.
  2. Hocico-aguja.
  3. Piernas largas oscuras.
  4. Vara con horquilla.
- **Vestuario y vara:** gorro de lana `#E8772E` con franja crema y pompón `#FFF6DF`, bufanda `#E8772E` y chaqueta corta acampanada `#355C7D` con franja crema. Vara con diapasón metálico `#B8C2C8` en el extremo de la empuñadura (no en la punta).
- **Paleta:** la misma que A, sin carcaj. El naranja pasa del casco al gorro y la bufanda.
- **Personalidad y animación:** precisa, curiosa y elegante.
  - **Andar:** paso largo de puntillas, con el hocico por delante como una brújula y la bufanda con retraso.
  - **Sondear:** levanta una pierna en equilibrio, golpea, se acerca el diapasón a la oreja y el temblor sube por la vara.
  - **Victoria:** una pirueta con la vara.
  - **Derrota:** se derrumba como una marioneta a la que le cortan los hilos, con el gorro tapándole los ojos.
- **Zancada:** con la cadera a 0,50 m, el paso es de unos 0,8 m. A 4 m/s son 5 pasos/s, un trote ligero y natural. **Es la única que anda bien a la velocidad actual sin tocar el diseño de juego.**
- **Presupuesto:** unos 4.000 triángulos. Cuerpo 2.400, gorro 250, bufanda 450 (con 3 huesos de cadena para la cola), chaqueta 400, ojos 100, vara con diapasón 250 (hay que subir el límite de la vara de 200 a 250).
- **Topología:** como A, más 3 loops en la rodilla porque la pierna larga se ve doblar. La cola de la bufanda lleva 6 loops transversales para 3 huesos.
- **Riesgos:**
  - **Cambia el GDD:** el casco se convierte en gorro. Lo tiene que aprobar el director creativo.
  - A 10 m pierde masa: es la más fina de las tres y, en la captura de juego, la que menos ocupa.
  - Se aleja de «juguete rechoncho de madera» hacia «muñeco articulado».

## C · «De cuerda»: el topo de juguete de madera

**Concepto:** Tento es literalmente un juguete de cuerda de madera torneada. Las piezas son rígidas,
tiene la cabeza en una clavija y una llave de cuerda en la espalda que gira mientras anda.

- **Proporciones:** unas **2 cabezas**. Cabeza de 0,55 m con el casco pintado, cuerpo-huevo de 0,72 m y piernas-taco de 0,12 m sobre zapatos de madera. Relación cabeza/cuerpo de 1 : 1,5.
- **Silueta:** huevo azul con una bola encima, el casco naranja **pintado** como un cuenco sobre la cabeza y la **llave de cuerda** en la espalda, visible de perfil y desde arriba. Es la silueta más compacta y redonda.
- **Rasgos legibles a 10 m:**
  1. Cúpula naranja grande con franja crema.
  2. Ojos grandes pintados en crema, los más visibles de las tres.
  3. Hocico torneado con cuenta rosa.
  4. Llave que gira.
  5. Palas-disco rosas.
- **Vestuario y vara:** peto azul `#355C7D` pintado sobre el huevo con franja crema, babero de pelo claro `#6E5F66`, zapatos `#5C3B26`, llave `#D9B37A` con eje `#B8C2C8`, cuello de clavija `#D9B37A` y vara estándar.
- **Paleta:** la misma, con más superficie de azul y naranja y menos pelaje oscuro. Contrasta con la losa por color más que por valor, así que hay que verificarlo en Godot con la luz real.
- **Personalidad y animación:** tenaz e incansable, de cuerda.
  - **Andar:** un bamboleo de lado a lado sobre los zapatos, con pasitos y saltito, mientras la llave gira.
  - **Sondear:** la cabeza gira sobre la clavija hacia la losa y la vara baja con un clac mecánico.
  - **Victoria:** gira sobre sí mismo como una peonza.
  - **Derrota:** salta en piezas, que se recolocan con un muelle, y queda sentado con la llave parada.
- **Zancada:** las piernas de 0,12 m no dan zancada. **Se anima como un juguete:** bamboleo con avance continuo, de 4 a 6 balanceos por segundo, y los pies no tienen que «pisar» (no hay patinaje que esconder, porque el juguete se desliza). Funciona a cualquier velocidad.
- **Presupuesto:** unos 3.000 triángulos en 12–14 piezas rígidas. Vara 200, llave 150. Hasta 10 materiales.
- **Topología:** **no hay piel que pesar.** Cada pieza (cabeza, hocico, cuerpo, brazo, pala, pie, llave) es una malla cerrada que va al 100 % a un hueso. El único deformable es el hocico, con 3 loops. Es la opción con menos riesgo técnico para un equipo que anima por script.
- **Riesgos:**
  - Puede parecer «demasiado simple» si las piezas no se acaban con mimo: bisel, torneado y pintura con borde.
  - La expresión facial se limita a los ojos pintados (se pueden cambiar con una textura de párpados, que sería la primera textura del personaje).
  - Hay que reescribir el «pisa blando» de la ficción: con zapatos de madera ya no se justifica por las patas almohadilladas. Una alternativa es que pesa poco porque es de madera.

---

## Comparación rápida

| | A · Capataz | B · Zahorí | C · De cuerda |
|---|---|---|---|
| Lectura a 10 m (mi lectura de `lineup_gamecam.png`) | Buena. Las banderas de la espalda la distinguen | Media. Es la más fina | La mejor. Gran masa naranja y ojos visibles |
| Encaja con «diorama de madera pintada» | Bien | Regular | Perfecto |
| Anda a 4 m/s sin tocar el diseño | No (pide 3 m/s o carrerita) | Sí | Sí (bamboleo) |
| Riesgo técnico de rig y deformación | Alto (piel) | Alto (piel y cadena) | Bajo (piezas rígidas) |
| Expresividad | La más alta | Alta (cuerpo) | Media (cuerpo y piezas) |
| ¿Hay que cambiar el GDD? | No | Sí (gorro en lugar de casco) | Ajustar «pisa blando» |
| Triángulos | ~4.500 | ~4.000 | ~3.000 |

## Referencias de calidad (solo de nivel, no para copiar)

- ***A Short Hike*:** personaje low-poly muy pequeño en pantalla que se lee por una o dos masas de color y por una animación con mucho rebote.
- ***Tunic*:** cámara alta y alejada, con un personaje que se lee por silueta y por un color de acento.
- ***Untitled Goose Game*:** colores planos sin texturas, con un encanto que sale casi todo de la animación y la actitud.
- ***Lil Gator Game*:** proporciones de juguete, ojos grandes legibles y andares con exageración y retraso.
- **Juguetes de cuerda y figuras de madera torneada** (de tipo Waldorf o Erzgebirge), como referencia de materiales para C.

De ellas tomamos el nivel de acabado, no las formas ni los personajes.

## Recomendación

**Recomiendo A · «Capataz», con C · «De cuerda» como plan B técnico.**

Por qué A:
1. Mantiene los tres rasgos del GDD (casco, hocico y vara), así que el diseño de juego no cambia.
2. Es la más expresiva para las cuatro animaciones que pide narrativa: escuchar con el hocico, el doble golpe de vara y caer de culo.
3. El carcaj de banderas une el personaje con la mecánica y le da una lectura de espaldas, que es como más se le ve desde la cámara.

**Condición:** hay que hacer una prueba de andar en Godot con la malla en bloque **antes** de modelar
el detalle (regla L-002). Si con nuestro pipeline de animación (T-019) la malla con piel no deforma
bien en hombros y cadera en esa prueba, pasamos a C sin discutirlo: con piezas rígidas no hay pesos
que puedan fallar, y es la que mejor encaja en el diorama. B me gusta por cómo anda, pero es la que
peor se lee a 10 m y obliga a cambiar el GDD.

**Pendiente para el game-designer (con cualquier opción menos C):** revisar la velocidad de 4 m/s.
Para un personaje de 1,40 m con piernas cortas, unos 3 m/s (20 m en unos 7 s) se ven mejor y siguen
cumpliendo el pilar 4.

---

## Por qué falló el Tento v1

Lo escribo como responsable: la guía §7, el brief G y la revisión T-007 son míos.

### Brief y guía (las causas de fondo)

1. **Lo especifiqué en centímetros, no en imagen.** La guía §7 fija hasta la garra (0,045 m), pero no
   había ninguna imagen objetivo. El artista cumplió los números y nadie había definido el aspecto.
2. **Varios fallos venían escritos en el brief:**
   - Pedí «nariz en bola de Ø 0,14 m, más gruesa que la punta del morro»: es exactamente la «bola pegada».
   - Pedí «ojos de punto de Ø 0,03 m» en `#141014` sobre pelaje `#4A3F45`, un contraste de menos de 2:1. Los ojos invisibles estaban diseñados así.
   - Pedí un casco de 0,62 m de ancho sobre una cabeza de 0,5 m y con ala, que por fuerza tapa la cara desde una cámara alta.
3. **Una restricción imposible** (ancho ≤ 0,70 m en A-pose) y otra que nadie comprobó: piernas de 0,35 m
   a 4 m/s suponen unos 8 pasos por segundo. **«El bicho no anda» empieza en esa cuenta**, que nadie hizo.

### Proceso

4. **No hubo fase de concepto.** Se pasó del texto a modelar con Python a base de primitivas (de ahí el
   «cuerpo de cilindros»).
5. **En la revisión decidí «no se rehace, se corrige sobre esta malla».** Fueron 22 parches sobre una
   base mala (L-001).
6. **La animación iba al final de la cadena** y el juego mostró una cápsula hasta el último momento.
   Nadie vio a Tento moverse antes de que lo viera el CEO (L-002).

### Revisión

7. **Revisé números, no atractivo.** Medí triángulos, n-gons, cotas y HEX, y escribí que «la base es buena»
   sin hacerme las preguntas que importan: ¿se le ve la cara?, ¿se sabe hacia dónde mira?, ¿apetece jugar con él?
8. **Las siluetas a cámara de juego eran negras.** Comprobaban la forma, pero no si los ojos y el hocico
   se leían en color, y tampoco cómo era el sombreado.
9. **No pedí comprobar el sombreado.** Con «Smooth by Angle» sobre polos y n-gons salen las manchas que se ven en el chaleco y las piernas.

### Herramientas

10. Los agentes modelan con scripts, sin escultura ni ojo humano en el viewport. Unir primitivas con
    scripts da siempre un resultado de cilindros y bolas. Las formas orgánicas hay que construirlas con
    subdivisión, Skin modifier o metaballs con remallado, y luego retopología. Cada paso se comprueba con
    una captura en matcap.

### Reglas para que no se repita (propuestas a producción, para `production/lecciones.md`)

- **R1. Imagen antes que números.** Ningún brief de personaje sin una lámina aprobada: lineup de
  siluetas y turnaround en color. Las medidas del brief son tolerancias alrededor de esa imagen, no el diseño.
- **R2. Prueba de legibilidad en color.** Captura **en color** a cámara de juego, junto a la losa, antes
  de aprobar. Los rasgos de la cara (ojos y dirección del hocico) necesitan al menos 3:1 de contraste
  con lo que tienen alrededor. Se calcula y se anota en el brief.
- **R3. Cuenta de locomoción en el brief.** Altura de cadera, zancada, pasos por segundo y velocidad
  de juego. Si salen más de 6 pasos/s, o se cambia el diseño o se pide al game-designer que cambie la velocidad.
- **R4. Revisión en dos partes.** Primero el atractivo: tres preguntas (¿cara visible?, ¿dirección
  legible?, ¿se mueve con peso?) contestadas con capturas. Después los números. Si falla el atractivo,
  se rechaza sin medir.
- **R5. Construcción orgánica.** Prohibido construir un personaje uniendo primitivas. Se usa
  subdivisión o Skin con retopología, se revisa el sombreado con matcap y se exigen 0 n-gons antes de la primera revisión.
- **R6. Andar en Godot antes que detalle** (L-002) **y volver a concepto si falla la silueta** (L-001).
