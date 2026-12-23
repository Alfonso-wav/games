# T-630 — Brief del humano diminuto («Merma», nombre provisional) · v2, hombre subterráneo

Johannes, director creativo · 2026-12-23 · Para Paco (`artista-3d`): **§ 6 → T-630.6b (volúmenes A/B); el resto → T-630.6c**
Historia: `design/narrative/T-630_humano_diminuto.md` · Estilo que manda: `art/style-guide/casa_steampunk/estilo_aprobado_v1.md` · Referencias: `art/reference/T-630/T-630.6a-referencias.md`

**Qué cambió (orden del CEO, 2026-12-23):** cuerpo y cara quedan aprobados; toda la ropa y el equipo pasan de «ropa de casa» a **excavador subterráneo steampunk posapocalíptico**, con casco con luz y herramienta de cavar. Quedan anuladas las reglas de la v1 «único mecanismo, el torno», «cabeza descubierta», «metal ≤ 20 %», «fondo ≤ 17 mm» y «se viste con lo que a la casa se le cae».

**En una frase:** un hombre de 48 años y 100 mm, medio sordo y quemado por el vapor, que cava bajo el jardín con máquinas hechas de lo que la tierra devuelve.

**La regla que lo sostiene todo:** el **cuerpo** es humano reducido (poros y arrugas a escala de él). Las **cosas** son del mundo grande (rosca, dibujo de neumático, hebilla y arañazos a tamaño real). Ese choque dice «mide 10 cm» aunque no haya nada al lado.

Medidas en mm reales. H = alto de la cabeza sin pelo = **14,3 mm**. Izquierda y derecha son **las suyas**. Tolerancia ±5 % salvo que se diga otra.

## 1. Cuerpo y cara: APROBADOS, no se rehacen

Se conserva la malla de `tiny_human_v3d`, su rig y sus proporciones (7,0 cabezas). Valores de control:

| Medida | mm | Medida | mm |
|---|---|---|---|
| Alto total, descalzo y sin casco | 100 ±1 | Ancho de hombros | 26 |
| Altura de ojos | 93 | Ancho de cintura | 17 |
| Altura de hombro | 82 | Fondo del pecho | 13,5 |
| Altura de entrepierna | 47 | Largo de mano / de pie | 11,5 / 15,5 |
| Ancho / fondo de cabeza | 9,2 / 11,2 | Nariz, desviada a su derecha | 4° ±1° |

- **Lado izquierdo, todo por la misma causa (vapor):** quemadura curada de la sien a la clavícula, con cordones de 0,2–0,4 mm y sin pelo; oreja al 60 %, pegada al cráneo, **de ese lado no oye**; en la mano faltan anular y meñique.
- **Expresión:** atención cansada. Adulto realista: ni cabeza ni ojos grandes.
- **Esqueleto neutro y simétrico** (L-103). No cojea: eso es de Tento.
- **Piel:** base `#9C7F6C`; nariz, nudillos y orejas `#8C655C`; cicatriz `#B39A8C`, rugosidad 0,35–0,45; mugre `#2A241D`. **Pelo** `#3F3A36`, canas `#8A847C`. **Ojo:** iris `#5E5A4E`, esclerótica `#B8B0A4`. Rugosidad de piel 0,50–0,65; frente y nariz 0,40.

**Retoques antiguos que siguen vivos (T-630.6c):** cordones de la quemadura más finos, brillo de la sien, cabeza a ≥ 80 px/mm (está en 77), dedos menos abiertos y manchas del rodete de lana. **Mueren:** el grumo de la coronilla (lo tapa el casco), los tirantes, el arco y las costuras del pecho. T-630.5h se cancela, salvo la venda (P2).

## 2. Postura

- **Reposo:** peso sobre la parte delantera de los pies, rodillas a 10–15°, espalda algo cargada. Cabeza girada 15–20° a su izquierda e inclinada 5°: adelanta el oído bueno. Mano izquierda sobre el torno, derecha libre.
- **Trabajo (A):** herramienta al frente, inclinada 20° hacia abajo, un pie adelantado y la culata contra el hombro derecho.
- **Idle (cuando toque):** respiración de 2–2,8 s; cada 4–10 s deja de respirar 1 s y **escucha**.

## 3. Qué sale, qué se queda, qué entra

**Por qué parecía granjero:** el delantal de cuero con dos tirantes paralelos sobre un jersey gordo de ochos, el pantalón claro de raya con parche en la rodilla y las botas bajas de cordones. Son cuatro señales de campo juntas y a la vez ocupan casi toda la figura.

| Pieza v3d | Destino | Lo sustituye |
|---|---|---|
| Peto de cuero y los dos tirantes | **Sale** | Coraza de cámara de bicicleta y **una sola** correa diagonal |
| Jersey | **Sale**, salvo el rodete del cuello, más oscuro | Mangas de tela de paraguas |
| Pantalón de raya | **Sale** | Pantalón de lona encerada, liso, con rodilleras de neumático |
| Botas | Se reutiliza la horma | Caña alta de goma y suela de neumático |
| Botón del hombro | **Sale** | Hombrera, apoyo de la herramienta |
| Garfio (aguja curva) | **Sale**: compite con la herramienta | Gancho pequeño al final del hilo |
| Dedal | **Se queda y cambia de oficio** (A) | De caldero a gasógeno. En B no va |
| Torno e hilo | **Se quedan** | Latón más sucio: hoy parece oro |
| Cerillas y rascador | **Salen** | Rueda de mechero en la lámpara |

**Regla de los cacharros (sustituye a «el único mecanismo es el torno»).** Cada uno cumple cuatro cosas: hace algo bajo tierra, se reconoce de qué objeto sale, se ve de dónde le llega la energía y se ve por dónde se agarra. Todo engranaje toca a otro y mueve algo. Si una pieza no cumple las cuatro, se quita.

## 4. Piezas

**P1**, primer modelo · **P2**, después de que lo vea el CEO · **A/B**, solo en esa variante.

### Ropa

| # | Pieza | Origen | Medida (mm) | Material y HEX | Sitio y función | |
|---|---|---|---|---|---|---|
| 1 | **Coraza** | Cámara de bicicleta abierta, con un parche redondo pegado | Largo 36, grosor 1; parche Ø 12 | Goma `#232425`, roce `#55534E`, rugosidad 0,45–0,60 | Torso, sin mangas, cruzada y cerrada en su costado derecho con 4 grapas de papel de 10. Agua y piedras | P1 |
| 2 | **Rodete** | Puño de guante de lana | Alto 6, punto de 1,8–2,2 | Lana `#3F454B`, tierra en el borde | Cuello. Frena la tierra que cae | P1 |
| 3 | **Mangas** | Tela de paraguas, con el dobladillo a la vista | Grosor 0,4; atadas en muñeca y codo | Algodón encerado `#3A3D3A`, sin trama visible | Brazos. La tela resbala por la galería | P1 |
| 4 | **Pantalón** | Lona encerada de toldo, sin rayas | Grosor 0,7; hilo de 0,4 con poco contraste (L-475) | `#5A5344`, dobleces `#7A6A58` | Piernas, metido en las botas. 3–4 pliegues grandes por pierna, tiesos | P1 |
| 5 | **Rodilleras** | Cubierta de bicicleta, **dibujo real** | 12 × 13 × 2; tacos de 3 | Goma `#232425` | Rodillas, con dos tiras. Avanza a gatas | P1 |
| 6 | **Botas** | Cuero, caña de cámara y suela de cubierta | 17 × 7; caña hasta 24 del suelo; suela 2 | Cuero `#3D3029`, goma `#232425` | Pies. Agarran y no suenan | P1 |
| 7 | **Correaje** | Correa de reloj de pulsera estrecha, con agujeros y hebilla | Ancho 8, grosor 1; hebilla 10 × 8 | Cuero `#3D3029`, hebilla `#6E7072` | Cinturón y una diagonal, de hombro derecho a cadera izquierda. Canto y grano visibles: no es goma lisa | P1 |
| 8 | **Hombrera** | Lengüeta de zapato | 14 × 11 × 1,5 | Cuero `#3D3029` | Hombro derecho. Recibe la culata | P1 |
| 9 | **Venda** | Cinta de algodón | Ancho 5 | `#8F877A` sucio | Palma y muñeca izquierdas | P2 |

### Equipo común

| # | Pieza | Origen | Medida (mm) | Material y HEX | Sitio, función y energía | |
|---|---|---|---|---|---|---|
| 10 | **Torno e hilo** | Carrete, rueda y trinquete de reloj de bolsillo | 12 × 8 × 6; rueda Ø 6; manivela 7; hilo Ø 0,5 con gancho de corchete de 6 | Latón `#6F5E3C`, roce `#9A8048`; lino `#8A7F6C` | Cadera izquierda. Arrastra la tierra hacia atrás y le baja por los pozos. **A mano**; el trinquete sujeta lo que sus tres dedos no pueden | P1 |
| 11 | **Geófono** | Tapa de reloj de pulsera con membrana de papel encerado; tubo de funda de cable | Ø 10 × 3; tubo Ø 1,2 | Acero `#6E7072`, membrana `#8F877A`, tubo `#232425` | Pecho izquierdo; el tubo sube a su **oreja derecha**. Lo apoya en la pared y oye los pasos de Tento. **Sin energía: es acústico** | P1 |

### Casco y luz

| # | Pieza | Origen | Medida (mm) | Material y HEX | Energía | |
|---|---|---|---|---|---|---|
| 12A | **Casco casquillo** | **Casquillo de bombilla E14**, boca abajo y aplastado a óvalo; arriba quedan el vidrio negro y el contacto | 12,6 × 15,3; rosca de 6 de alto (2 vueltas, paso 2,8) + vidrio 2,5 + contacto 0,8. Forro de fieltro 1 | Latón `#6F5E3C`, vidrio `#1F2022`, fieltro `#4A4640`; una abolladura en el lado derecho | — | P1 A |
| 13A | **Lámpara de carburo** | Reflector: corchete de presión de abrigo. Boquilla: punta de aguja. Chispa: rueda de mechero | Reflector Ø 8 × 2,5; rueda Ø 5; llama 2,5; sale 5 por delante | Acero `#8C8F93`, empañado; hollín arriba | Gas por el tubo del gasógeno | P1 A |
| 14A | **Gasógeno** | El **dedal** ya hecho, cúpula arriba, base cerrada, con válvula de bicicleta | Dedal 22 × Ø 17; válvula Ø 4 × 6; tubo Ø 2 | Metal `#6E7072`; cal `#A8A498` en la junta; tubo `#232425` | Espalda, 6 a su izquierda. Agua arriba, carburo abajo: al gotear, sale gas y calor. La válvula regula el goteo y, con él, la llama | P1 A |
| 15A | **Cartuchos** | 2 **fusibles de vidrio** de 5 × 20 | 5 × 20 | Vidrio, tapas `#6E7072`, carburo `#777570` | Cinturón, costado derecho. Recambio. Uno a medias | P1 A |
| 12B | **Casco de cuero** | Punta de dedo de guante de jardín, endurecida con cera; dos varillas de paraguas en cruz | 11,8 × 14 × 7 | Cuero `#3D3029`, varilla `#6E7072` | Sin orejeras: no es gorro de aviador | P1 B |
| 13B | **Lámpara eléctrica** | Bombilla «grano de trigo» de maqueta en el mismo corchete | Bombilla Ø 3 × 6; reflector Ø 8 | Vidrio, acero `#8C8F93` | Dos hilos de cobre trenzados `#7A5B44` | P1 B |
| 14B | **Dinamo** | **Motor de juguete** usado al revés, con muelle y corona de despertador | 25 × 20 × 15; corona Ø 12, piñón Ø 5, manivela 9 | Chapa `#6E7072`, bobina `#7A5B44` por la ventanilla | Espalda. Da cuerda; el muelle gira el motor y enciende la luz | P1 B |

**Cómo se sujeta.** El peso va en una banda de cuero de 1,5 mm por la nuca. El barbuquejo (1,2 mm) abraza la oreja derecha con dos ramales; en la izquierda no hay oreja donde sujetarse, así que baja **por detrás** del muñón. No pisa la mejilla quemada. En la sien izquierda, el fieltro sobresale 1 mm del borde para no rozar la cicatriz.
**La cara se ve.** El borde delantero queda a 0,30 H bajo la coronilla, por encima de las cejas; el reflector nunca baja de z = 95,5. Oreja derecha y quemadura, a la vista. El tubo o cable cae por la nuca con 6–8 mm de holgura para girar la cabeza.

**Luz.** Color según la guía; manda el HEX. No sumar además un ajuste de temperatura.

| | A, carburo | B, dinamo |
|---|---|---|
| Color | `#FFC68A` (≈ 3.500 K) | `#FFBE86` (≈ 3.400 K) |
| Haz | Cono total de 60°, borde blando | Cono total de 40°, borde más marcado |
| Intensidad | A 0,3 m, sobre una pared, la **misma luminancia que la luz cálida principal de un cuarto**. A 1 m queda en ~1/10 | 70 % de A |
| Alcance útil | 1,2 m | 1,0 m |
| Derrame a la cara | 10 %, desde la llama, radio 0,15 m: se le leen ceja, nariz y pómulo | 5 % |
| Vida | Temblor irregular de ±6 % | Cae al 40 % cuando se acaba la cuerda |

Entregar un vacío `lamp_socket` en el foco del reflector, mirando al frente, y la llama o filamento como material emisivo aparte.

### Herramienta principal

| # | Pieza | Origen | Medida (mm) | Material y HEX | |
|---|---|---|---|---|---|
| 16A | **Barrena** | Espiral de **sacacorchos**, movida por el tambor de cuerda y dos ruedas de un despertador. Culata: medio carrete de madera | Total 62. Espiral 30 × Ø 9, paso 10. Tambor Ø 14 × 6; corona Ø 8 y piñón Ø 3 en ángulo recto; manivela plegable 9. Culata 12 de ancho | Acero `#3A3D42`, filo `#8C8F93`; latón `#6F5E3C`; madera `#5C5043` | P1 A |
| 16B | **Zarpa** | Cuatro púas de un **tenedor de postre**, cortadas y dobladas, sobre una férula de cuero | Total 48 × 18 × 8; púas 26, separadas | Acero `#6E7072`, puntas `#8C8F93`; cuero `#3D3029` | P1 B |

- **Barrena, energía:** da cuerda con la manivela; el muelle gira la corona, la corona el piñón y el piñón la espiral. Él solo empuja, con el hombro o, tumbado, con los pies.
- **Barrena, agarre:** la izquierda **no soporta peso**: pulgar, índice y corazón pinzan un asa lateral de Ø 2,5 × 9, y una tira de cuero al antebrazo aguanta el giro. La derecha va en la empuñadura trasera, con el índice en el fiador que suelta el muelle.
- **Barrena, guardada:** a la espalda, 10 mm a su derecha, inclinada 15°, **espiral arriba**; asoma 12–15 por encima del hombro derecho. Aro de cuero arriba y gancho abajo. Manivela plegada.
- **Zarpa, energía y agarre:** mueve el brazo entero; se ata al antebrazo izquierdo con dos hebillas y los tres dedos cierran sobre un travesaño interior. Le devuelve la mano que perdió, en forma de pata de topo.
- **Zarpa, guardada:** en el mismo sitio, púas arriba, asoma 12.
- Las dos son **objetos separados**, con origen en el agarre de la mano que manda (derecha en A, izquierda en B). La espiral, la corona, el piñón y las manivelas, con pivote propio en su eje.

**Silueta (A):** casquillo roscado con la llama delante, espiral sobre el hombro derecho, cúpula del dedal abajo a la izquierda. Ninguna simétrica.

### Desgaste con causa

| Qué | Dónde | Por qué | HEX |
|---|---|---|---|
| Barro húmedo | Suelas, puntera y puntas de la herramienta | Lo último que ha tocado | `#3B3029`, rugosidad 0,30–0,45 |
| Barro seco, cuarteado | Rodilleras, espinillas, antebrazos y codos; en placas, no en pintura uniforme | Avanza a gatas | `#7A6A58`, rugosidad 0,90 |
| Tierra suelta | Hombros, copa del casco, pliegue del rodete | Cae del techo | `#5C5043` |
| Hollín | Borde del casco sobre la llama y mitad alta del reflector (A) | La llama tizna hacia arriba | `#1F2022` |
| Cal | Junta y chorretón bajo el gasógeno (A) | Residuo del carburo mojado | `#A8A498` |
| Metal rozado | Manivelas, filo, fiador | Mano y tierra. **Es el único metal que brilla** | `#9A8048`, `#8C8F93` |
| Cara | Tierra en frente y mejilla derecha; una franja más limpia bajo el casco | Se seca con la manga | `#5C5043`, ≤ 15 % de la cara |

Barro seco: 20–30 % de las piernas, ≤ 10 % del torso. **El rojo sigue siendo del estandarte de Tento.** Aquí no hay ninguno.

## 5. Presupuesto

El total actual es 39.870, y no consta un desglose fiable por pieza. **Primer paso de T-630.6b: contar por malla** y apuntarlo. Topes nuevos:

| Bloque | Triángulos | Bloque | Triángulos |
|---|---|---|---|
| Cuerpo, sin la piel tapada | 13.500 | Gasógeno y tubo / dinamo y cable | 3.000 |
| Ropa (1–6) | 11.000 | Torno, hilo y gancho | 2.000 |
| Casco y lámpara | 3.500 | Geófono y cartuchos | 1.500 |
| Herramienta | 4.500 | Correaje y hombrera | 1.000 |
| | | **Total sin pelo** | **≤ 40.000** |

- La v2 del cuerpo tenía 13.276. Si el actual pasa de 13.500, el exceso sale de la piel bajo coraza, botas y casco, nunca de la cara ni de las manos.
- **Pelo ≤ 6.000 aparte** (hoy 7.312): se quitan las tarjetas que tapa el casco. Quedan sienes, nuca y barba. Se guarda la cabeza completa en el `.blend`.
- Rosca, dibujo de neumático y dedal: relieve grande en malla solo donde rompe la silueta; el resto, en normal.
- Texturas: cabeza ≥ 80 px/mm, resto del cuerpo ≥ 36; ropa y equipo ≥ 25, en dos atlas de 2.048². Vidrio en material aparte. Albedo, normal y ORM.
- GLB a escala real: cuerpo de 0,100 m, pivote en el suelo, frente a −Y en Blender.

## 6. T-630.6b: dos variantes para que el CEO elija

| | **A. «Carburo» (recomendada)** | **B. «Dinamo»** |
|---|---|---|
| Casco y luz | Casquillo de bombilla con llama | Cuero y varillas con bombilla |
| Espalda | Dedal-gasógeno | Motor de juguete |
| Herramienta | Barrena de sacacorchos | Zarpa de tenedor |
| Se lee como | Minero con una máquina | Hombre que se ha hecho topo |
| Riesgo | Casco alto: que no parezca chistera | La zarpa puede leerse como arma |

**Recomiendo A.** La espiral dice «excavar» en negro y a distancia, y la llama es calor y peligro para un hombre ya quemado. Además aprovecha el dedal y es silenciosa mientras alumbra; la dinamo zumba, y él vive de no hacer ruido.
**Se pueden cruzar:** casco y espalda van juntos; la herramienta es independiente (A con zarpa, B con barrena).

**Alcance de la fase:** volúmenes limpios sobre el cuerpo v3d, HEX plano y rugosidad, sin texturas ni UV. Ropa común en los dos, como volumen. Los triángulos de esta fase no cuentan, salvo el recuento inicial.
**Hoja del CEO, misma cámara y luz para A y B:**
1. Frente, perfil derecho y 3/4 trasero, con la herramienta guardada.
2. 3/4 delantero con la herramienta empuñada, donde se vea la mano izquierda.
3. Retrato desde su lado izquierdo, con casco.
4. **A oscuras, solo con la luz del casco**, a 0,3 m de una pared de tierra. Sin relleno.
5. Siluetas negras a 200 px, una al lado de la otra.

Luz de 1–3: cálida `#FFBE86` y relleno frío `#8FAAD6`. Cámara **a su altura**: en picado parece un juguete.

## 7. Criterios de aceptación

**Volúmenes (T-630.6b)**
1. Cuerpo y cara sin cambios: 100 ±1 mm sin casco; con casco, ≤ 106 mm en A y ≤ 104 en B.
2. Piezas 10–16 de cada variante presentes y a su medida ±5 %.
3. Retrato de frente: las dos cejas, los ojos y la nariz sin tapar; de su lado izquierdo, quemadura visible en sien baja, mejilla y cuello.
4. Silueta a 200 px, 3/4 trasero: se distinguen casco con lámpara, herramienta y bulto de la espalda. **A 60 px** aún se distingue la herramienta.
5. Cabe en su galería: torso con equipo guardado, sin brazos, ≤ 40 de ancho × 38 de fondo. La diagonal (55) pasa por un tubo de Ø 60. Sustituye al paso por rendijas de 18.
6. Mano izquierda: los tres dedos tocan el asa o el travesaño (hueco ≤ 0,2 mm) y no la atraviesan.
7. Vista a oscuras: la pared iluminada se lee, y se reconocen ceja, nariz y pómulo sin otra luz.

**Modelo definitivo (T-630.6c)**
8. ≤ 40.000 triángulos sin pelo y densidades de § 5, medidas en textura (L-484).
9. Ruedas dentadas: A, 3 (torno, corona, piñón); B, 3 (torno, corona, piñón). El trinquete toca su diente y corona y piñón engranan, con hueco ≤ 0,1 mm. Ninguna más. La rueda de mechero (A) no cuenta: es chispa.
10. Metal visible ≤ 35 % de la superficie, de frente y de espalda; latón y cobre juntos ≤ 12 %. Metal brillante (rugosidad < 0,35), solo en zonas de roce.
11. Albedo no metálico entre sRGB 30 y 240 y saturación ≤ 35 %.
12. Sin atravesamientos visibles en reposo, trabajo y a gatas. Equipo a ≤ 0,3 mm de la ropa donde apoya (L-487).
13. Cabeza girada ±25°: ni el tubo se estira ni el casco toca el rodete.
14. Llama o filamento, lo único con L* > 98, y ≤ 0,5 % del cuadro.
15. Hoja: las vistas 1–4 más una **junto al pie de Tento**, cámara a 50 mm del suelo.

## 8. Errores a evitar

- **Granjero otra vez:** delantal, tirantes paralelos, raya, punto gordo a la vista, sombrero.
- **Disfraz steampunk:** gafas de aviador, chistera, chaleco con reloj, engranajes pegados, latón dorado y limpio.
- **Muñeco:** cabeza grande, piel de plástico, tela que cae como en una persona.
- **Traje:** descartado por el CEO. Nada de solapas ni prendas de sastre.
- **Lo ya visto en gente diminuta:** alfiler como espada, dedal o cáscara de nuez como casco, hoja como capa.
- **Soldado o villano:** la herramienta no es un arma. Se guarda con cuidado y está gastada por la tierra.
- **Mendigo de postal:** es ordenado; todo está remendado y en su sitio.
- **Barro como pintura marrón uniforme:** tapa los materiales y mata la lectura.
