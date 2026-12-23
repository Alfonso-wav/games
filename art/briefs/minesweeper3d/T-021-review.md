# Revisión T-021 — Tento v2, dirección A «Capataz»

> histórico; el casco quedó prohibido por GDD v4 §4.2, ver T-562

Director de arte (Carla Banks) · 14-12-2026

Referencias: brief `brief_tento_v2.md` v2.1 §6, guía `style-guide.md` **v1.3** §7.2–§7.4, concepto
`art/concepts/tento_v2/lineup.png` (columna A) y `propuesta.md` §A, lecciones L-001, L-002 y L-005.

---

## §1 — T-021.A2 · Atractivo de la malla en bloque (parte 1)

**Capturas revisadas** (`art/source/3d/_previews/tento_v2/`):

| Clave | Fichero |
|---|---|
| TC | `T-021.1_turnaround_color.png` |
| TM | `T-021.1_turnaround_matcap.png` |
| GB-t / GB-d | `T-021.1_gamecam_covered_back.png` / `T-021.1_gamecam_open_back.png` |
| G34-t / G34-d | `T-021.1_gamecam_covered_34.png` / `T-021.1_gamecam_open_34.png` |
| G34x2-t / G34x2-d | `T-021.1_gamecam_covered_34_x2.png` / `T-021.1_gamecam_open_34_x2.png` |

Las cifras en metros salen de TC (de perfil, 1,40 m ≈ 460 px, unos 329 px/m) y son aproximadas (±1 cm).

### Veredicto: **Rechazado**

Es mejor que la v1: se ve el casco, hay hocico-cono con punta rosa, ojos crema y una pera en vez de
cilindros. Pero **no tiene atractivo de nivel profesional**, y la pregunta 4 falla. Hoy es un prototipo
correcto, no un personaje con el que apetezca jugar. Hay tres cosas que lo hunden: la cara pone un gesto
que no es el suyo, la cabeza no tiene masa y la superficie se ve facetada y con bultos. Además no cumple
dos requisitos obligatorios del brief §2: hay polos en la axila y falta el loop diagonal del deltoides.

**¿Vuelve a concepto (L-001)?** No. La silueta a cámara de juego es la del concepto A: casco naranja
inclinado, hocico que apunta, pera ancha y carcaj. Lo que falla es la **ejecución**, no el diseño. Ahora
bien, L-001 también prohíbe empujar vértices sobre una base mala. Por eso **la malla del cuerpo se
rehace** desde el esqueleto de formas (Skin o subdivisión), con retopología nueva en cabeza, cuello y
hombros. Las piezas rígidas (casco, chaleco, carcaj, banderitas, ojos y vara) se reaprovechan y se
ajustan.

### Las 4 preguntas de atractivo

**1. ¿Se le ve la cara (ojos y hocico) desde la cámara de juego? — Parcial. No pasa.**
- GB-t y GB-d: de espaldas no se ve la cara, como cabe esperar. Solo asoma la punta rosa del hocico por
  delante del casco, unos 4 px a 640 px de ancho.
- G34-t, G34-d, G34x2-t y G34x2-d: se leen el hocico y los dos ojos crema. Pero a 1280 px el ojo mide unos
  10 px y el párpado le come la parte de arriba, así que se lee **ceñudo o preocupado**, no seguro y
  bonachón. En TC (3/4, derecha) el borde del párpado baja hacia el lado del hocico: es el gesto de
  enfado de los dibujos. En TC (frente) las pupilas miran hacia fuera, divergen, y el ojo parece
  asustado. Coincido con el Productor.
- TC (frente y perfil): el borde del casco toca lo alto del ojo (hay unos 0,015 m de frente). La guía
  pide «casco detrás de la frente». Hoy no hay frente.
- Las capturas «34» son **3/4 delantero**. El brief y la cámara de juego piden 3/4 **trasero**, que es
  como más se ve a Tento. Falta esa captura.

**2. ¿Se sabe hacia dónde mira? — Sí en 3/4 y débil de espaldas.**
- G34-* y G34x2-*: el hocico apunta con claridad. Bien.
- GB-*: solo la punta rosa que asoma por delante del casco y la vara dicen la dirección. Le falta una
  pista más: la nuca y el nervio del casco tienen que dibujar la dirección, porque el casco inclinado
  18° deja ver más nuca por detrás. Hoy el casco se lee casi como un disco simétrico desde arriba.

**3. ¿Se mueve con peso?** No aplica: todavía no hay animación. Se contestará en el hito de andar en
Godot (L-002).

**4. ¿Apetece jugar con él? ¿Parece del mismo diorama que el tablero? — No.**
- **Cabeza sin masa (TC frente y perfil, TM):** el cráneo mide unos 0,36 m de ancho a la altura de los ojos,
  frente a los 0,46 m del casco, y de la barbilla al pecho baja una columna de unos 0,28 m sin cambio de
  ancho. Parece un casco sobre un calcetín, no sobre una cabeza. En el concepto (`lineup.png`, A) el
  cráneo es una bola casi del ancho del casco y la garganta es corta.
- **Superficie (TM, TC):** el facetado del nivel 1 de subdivisión se ve en color, con triángulos oscuros
  en mejillas y hocico (TC frente). Brazos y piernas tienen anillos y bultos tipo «muñeco de neumáticos»
  (TM, las cuatro vistas). En la base del cuello hay un collar (TM frente y 3/4). Las sisas del chaleco
  tienen escalones (TC espalda y TM espalda) y la entrepierna tiene un parche liso (TM frente).
- **Banderitas (GB-t, GB-d, TC espalda):** están cruzadas en diagonal, se solapan entre ellas y con el
  casco, y desde arriba se ven de canto. A cámara de juego se quedan en una mancha roja de unos 8 px junto
  al hombro izquierdo. Son el rasgo 3 de la guía y el que une al personaje con la mecánica, y hoy no se
  leen.
- **Palas (TC frente):** unos 0,14 m de ancho frente a los 0,18 m que pide la guía. No son «enormes» y
  apenas llegan a ser manos.
- **Diorama:** la paleta plana y el naranja contra el verde de la losa encajan. El acabado no: el tablero
  es de piezas limpias con bisel, y el personaje tiene facetas y bultos. No parece de la misma caja de
  juguetes.

### Cambios para el artista-3d (T-021.1, nueva entrega)

Medidas según la guía **v1.3** (§7.2 y §7.3 actualizadas hoy con este rechazo). Todo se comprueba en
captura, no en el viewport.

**A. Malla del cuerpo: se rehace (no parche)**
1. Se parte del esqueleto de formas y se rehace la retopología de **cabeza, cuello, hombros y axilas**.
   Brazos, torso y piernas se pueden reaprovechar solo si salen limpios en el matcap (punto A5).
2. **Hombro:** 3 loops más el **loop diagonal del deltoides** (de la axila a lo alto del hombro). **0 polos
   en la axila**: los polos de 5 lados van al lateral del torso bajo el chaleco, a ≥ 0,06 m de la axila.
   Entregar una captura en wireframe del hombro (frente y espalda).
3. **Cráneo:** ancho ≥ 0,40 m a la altura de los ojos (≥ 87 % del casco). Nuca en curva continua hasta
   los hombros. **Garganta ≤ 0,12 m** de alto visible de perfil (hoy unos 0,28 m). Sin collar ni anillo
   en la base del cuello: los 2 loops del cuello no tienen que marcar relieve.
4. **Hocico:** se mantiene en 0,30 m, inclinado 5–10° hacia arriba. Que la punta rosa se vea como el final
   del cono, sin aristas pentagonales de frente (TC frente).
5. **Superficie:** subdivisión de nivel 2 antes de aplicar, o los loops equivalentes, dentro de los 2.900
   triángulos del cuerpo. Sombreado suave en todo el cuerpo, **sin «Smooth by Angle»**. En el matcap a
   2400 px de ancho no se ve ninguna arista interior, y la silueta de cabeza y barriga no tiene tramos
   rectos de más de 0,04 m. **Sin anillos ni bultos en brazos y piernas**: el contorno del brazo y de la
   pierna baja de forma continua del hombro a la muñeca y de la cadera al tobillo, y solo hay un cambio
   de curvatura en codo y rodilla.
6. **Entrepierna:** con los mismos loops que la cadera (pliegue bajo el glúteo) y sin parche liso.
7. **Palas:** 0,18 m de ancho × 0,16 m de largo, giradas 30° hacia fuera, con 4 garras crema de 0,04 m
   bien separadas (hoy se juntan en TC perfil).

**B. Cara y gesto (lo que más pesa en el atractivo)**
8. **Ojos:** Ø 0,085 m y pupila Ø 0,042 m. **Pupilas giradas 10–15° hacia delante**, que miren por el
   hocico. En G34x2 el ojo tiene que medir ≥ 13 px.
9. **Párpado en reposo:** tapa el 10–15 % de arriba del ojo con el borde **horizontal o con la esquina
   exterior hasta 8° más baja**. Prohibido que baje la interior, porque se lee enfado.
10. **Mejilla:** un abultamiento de pelaje bajo cada ojo que tape el 10 % de abajo, para que el ojo sonría.
    Es lo que le da el «bonachón y orgulloso» de la propuesta A.
11. **Casco:** se mantienen los 18° hacia atrás, pero sube y retrocede hasta dejar **≥ 0,035 m de frente**
    de pelaje entre el borde y lo alto del ojo, vista de frente. Ancho ≤ 0,46 m.

**C. Chaleco y carcaj (piezas rígidas)**
12. **Chaleco:** carcasa a 0,015–0,02 m de la piel. Sisas con un borde continuo, sin escalones (TC espalda).
13. **Carcaj:** sobre el omóplato izquierdo, el lado contrario a la vara, inclinado ≤ 20°. La boca queda a
    la altura del hombro.
14. **Banderitas:** tela de 0,14 × 0,10 m, **≥ 0,25 m por encima del hombro**, con el plano de la tela de
    cara a la espalda (se ve entera desde detrás), en abanico de ±12° y sin cruzarse ni solaparse con el
    casco desde GB. En GB-t, a 640 × 420 px, tienen que verse **tres triángulos rojos separados de ≥ 6 px
    de alto cada uno**, recortados contra la losa o el chaleco y no contra el casco.

**D. Capturas de la próxima entrega** (además de las del brief §5)
15. Las 8 de esta entrega, más **3/4 trasero a cámara de juego** (tapada y destapada, a 640 y a 1280 px).
16. **Primer plano de la cara** en color, de frente y en 3/4, a 512 px de alto.
17. **Prueba de reposo:** una copia desechable (`mole_v2_block_posetest.blend`, que no es el rig ni se
    entrega a animación) con los brazos bajados unos 60° y la vara en la mano. Captura a cámara de juego
    en 3/4 trasero. En T-pose el atractivo solo se puede juzgar a medias.
18. Wireframe de hombro y axila (punto A2).

### Lo que está bien y no se toca
- La paleta y los materiales planos, que son los tokens de la guía.
- La silueta de pera, la barriga clara que asoma bajo el chaleco y la franja crema.
- El hocico-cono con punta rosa, que no es la «bola pegada» de la v1.
- El casco naranja con nervio y franja, que se lee bien desde arriba (GB).
- La correa del carcaj cruzando el pecho.

### Siguiente revisión
Con la nueva entrega se repite la parte 1 sobre las capturas de D. Si pasa, se miden los números (parte 2)
y el animador puede empezar T-021.A3 (rig). **Hasta entonces no se rigea:** rigear esta malla sería
repetir L-001.

---

## §2 — T-021.A2, segunda vuelta · Malla rehecha T-021.A1b (Paco)

Director de arte (Carla Banks) · 14-12-2026 · Lecciones aplicadas: L-005, L-014, L-019 y L-021.

**Capturas revisadas** (`art/source/3d/_previews/tento_v2/`, prefijo `T-021.A1b_`): `turnaround_color`
(TC), `turnaround_matcap` (TM), `face_closeup_color` (FC), `face_gamecam_34front` / `_34back` (FG34 /
FG34b), `gamecam_covered_back` (GB-t), `gamecam_covered_34back_x2` (G34bx2-t), `gamecam_open_34_x2`
(G34x2-d), `wire_shoulder` (WS), `gamecam_posetest_covered_34back` / `_back` (PT34b / PTb), más el resto
de la serie a x1 y x2. Escala de TC: 1,40 m ≈ 535 px, unos **382 px/m** (±1 cm).

### Veredicto: **Aprobado con cambios**

Ahora sí es un personaje. La malla nueva es limpia (WS: todo quads, flujo continuo del hombro al torso,
sin estrella en la axila). La cabeza tiene masa y se apoya en el cuerpo, no en un palo. El casco deja
frente y, a cámara de juego, la lectura es la buena: casco naranja, hocico que apunta, carcaj y tres
banderitas rojas separadas. En la prueba con los brazos bajados (PT34b) apetece moverlo. **No es un
fallo de base:** los cambios se hacen sobre esta misma malla.

Lo que falta es poco, pero pesa en la cara, y la cara es lo que vende al personaje: **las mejillas se leen
como ojeras**. Hoy el gesto es «cansado y tímido», no «bonachón y orgulloso».

### Parte 1 — Las 4 preguntas de atractivo

**1. ¿Se le ve la cara desde la cámara de juego? — Sí. Pasa.**
- G34x2-d: los dos ojos crema, las pupilas y la punta rosa se leen. El ojo cercano mide unos 18 px.
- G34bx2-t y FG34b (3/4 trasero, el ángulo real): asoman el hocico con su punta rosa, el borde del ojo
  y el brillo. Es suficiente para saber que tiene cara y hacia dónde va.
- FC: hay franja de frente entre el borde del casco y el ojo. Cumple.

**2. ¿Se sabe hacia dónde mira? — Sí. Pasa.** De espaldas (GB-t, PTb) la punta rosa asoma por delante
del casco y el nervio del casco marca el eje. En 3/4 el hocico manda.

**3. ¿Se mueve con peso?** Sigue sin aplicar hasta el hito de andar en Godot (L-002). PT34b, con los
brazos bajados y la vara en la mano, tiene buena masa de pera y buen apoyo.

**4. ¿Apetece jugar con él? ¿Es del mismo diorama? — Sí, con dos defectos.**
- **Mejillas (FC, FG34, TC frente y 3/4):** son dos bolas separadas, **más oscuras que el pelaje**, con
  un borde de sombra completo. No empujan el ojo hacia arriba: el blanco sigue siendo una elipse entera
  y la mejilla cuelga debajo. El resultado es una bolsa bajo el ojo, que se lee como cansancio. Junto al
  párpado superior grueso, el gesto queda triste. Es el defecto que más pesa.
- **Facetas del casco (FC, FG34b, G34bx2-t):** el contorno del casco se ve poligonal, con unos 20 lados.
  A x2 mide unos 85 px de ancho, así que entra en la regla de §6.2 y L-019 (más de 60 px pide ≥ 32 lados).
  El tablero es de piezas torneadas limpias y el casco es el rasgo n.º 1: tiene que ser la pieza más
  limpia del personaje.
- El cuerpo en TM ya es liso: no hay anillos de neumático, collar ni parche en la entrepierna. Bien.

### Parte 2 — Números (pasa la parte 1, así que se miden)

| Criterio (guía v1.4, §7.2–§7.3) | Pide | Medido (Paco / Carla en captura) | Resultado |
|---|---|---|---|
| Presupuesto total | ≤ 4.500 con vara | 3.996 sin vara + 200 de vara = 4.196 | Cumple |
| Axila | 0 polos | Valencia 4; WS sin estrellas visibles | Cumple |
| Loop del deltoides | Diagonal | 20° (WS, panel derecho) | Cumple |
| Cráneo a la altura de los ojos | ≥ 0,40 m | 0,42–0,43 m; TC frente unos 0,45 m con mejillas | Cumple |
| Garganta de perfil | ≤ 0,12 m | 0,09 m; TC perfil sin collar | Cumple |
| Ojo en G34x2 | ≥ 13 px | Cercano 18 × 14 px; lejano 11 × 13 px | Cumple: el criterio era el ojo cercano y el lejano sale escorzado |
| Pupila / ojo | 0,042 / 0,085 (0,49) | FC: unos 28 / 60 px (0,47) | Cumple |
| Pupilas hacia delante | 10–15°, sin divergir | FC: convergen hacia el hocico | Cumple |
| Párpado | 10–15 %, sin bajar la esquina interior | FC y FG34: horizontal o con la exterior apenas más baja | Cumple, pero se adelgaza (cambio 2) |
| Frente visible | ≥ 0,035 m | 0,048 m | Cumple |
| Banderitas en GB-t | ≥ 6 px, separadas, sin tocar el casco | 9 / 8 / 8 px, ≥ 3 px de separación | Cumple |
| Carcaj | Omóplato izquierdo, ≤ 20°, boca a la altura del hombro | TC espalda: unos 15°, boca a la altura del hombro | Cumple |
| Palas | 0,18 m, giradas 30° | TC frente: unos 0,155 m proyectados (0,18 × cos 30° = 0,156) y 4 garras | Cumple |
| **Contorno del casco** | ≥ 32 lados (§6.2, L-019) | Unos 20 | **No cumple** (cambio 3) |
| **Bigotes** | 2 por lado, Ø 0,015 × 0,09 m (§7.2) | No están en ninguna captura | **No cumple** (cambio 4) |
| **Pies** | 0,20 × 0,12 m | TC perfil: unos 0,15–0,16 m de largo | **Revisar** (cambio 5) |
| **Alcance de las banderitas** | Dentro del círculo de 0,55 m (§7.2) | TC espalda: la punta exterior queda a unos 0,62 m del eje | **No cumple** (cambio 6) |
| Contraste ojo y hocico ≥ 3:1 | En Godot | Pendiente: lo mide Miriam con cuentagotas en la integración provisional | Pendiente |

### Decisiones abiertas de Paco

- **Brillo `pal_cream` en los ojos: se queda.** Le da vida a la mirada y a cámara de juego es 1–2 px. No
  añade material (ya está `pal_cream`). Condición: un solo brillo por ojo, en el cuadrante superior y del
  mismo lado en los dos ojos, como ahora.
- **Mejillas como objeto aparte: no.** Se unen a la malla del cuerpo (cambio 1). Como objeto rígido no
  pueden aplastarse contra el ojo al sonreír y dejan una línea de intersección. Si para Yumiko hace falta
  deformarlas, mejor que estén en la malla que va a pesar.
- **Correa en bandolera: aprobada.** Cruza el pecho del hombro izquierdo a la cadera derecha y dice
  «lleva algo a la espalda» también de frente.

### Cambios para Paco (T-021.A1c, sobre esta malla y antes del rig)

**Cara (gesto)**
1. **Mejillas dentro de la malla del cuerpo**, del mismo material y valor que el pelaje `pal_mole_fur`
   (±5 % de valor con cuentagotas sobre FC), **sin borde oscuro**: solo sombreado suave. Cada mejilla sube
   y tapa el **10–15 % de abajo del blanco del ojo**, de forma que el borde inferior visible del blanco
   sea una **curva cóncava hacia arriba** (el ojo «sonríe»). En FC no se ve ningún contorno cerrado
   alrededor de la mejilla.
2. **Párpado superior:** grosor visible ≤ 0,012 m por encima del blanco (hoy es un reborde grueso que
   hace de ceja triste). Se mantiene el 10–15 % de cobertura y el borde horizontal.

**Rígidos**
3. **Casco con ≥ 32 lados** de contorno, también en la franja `pal_cream` y en el borde. El presupuesto
   del casco puede subir de 300 a 450 triángulos, a cuenta del margen (total ≤ 4.500 con vara).
4. **Bigotes:** 2 por lado, Ø 0,015 m × 0,09 m, `pal_mole_fur_light`, rígidos al futuro hueso `snout`,
   saliendo de los lados del cono a un tercio de la punta y abiertos 15–25° hacia atrás. Presupuesto
   ≤ 100 triángulos. En G34x2-d tienen que verse como trazos de ≥ 1 px. No tienen que tapar ni el ojo
   ni la punta rosa en FC ni en FG34.
5. **Pies:** se miden en vista ortográfica de lado. Si miden menos de 0,19 m de largo (±5 % de 0,20 m),
   se alargan hacia delante hasta 0,20 m, sin tocar la cadera ni el tobillo.
6. **Banderitas:** se reduce la inclinación hacia fuera hasta que la punta exterior quede **≤ 0,50 m del
   eje del cuerpo** vista de espaldas, con el abanico de ±12°. Tienen que seguir cumpliendo en GB-t:
   tres triángulos de ≥ 6 px, separados y sin tocar el casco. Si no caben las dos cosas, manda GB-t y
   se me avisa con la medida.

**Capturas de comprobación** (solo estas, prefijo `T-021.A1c_`): `face_closeup_color`,
`face_gamecam_34front`, `turnaround_color` y `gamecam_covered_back`, más la tabla de cuentas de
triángulos por pieza en el informe.

### Qué pasa ahora

- **No hay tercera revisión completa.** Reviso las 4 capturas de A1c en una pasada corta. Lo único que
  juzgo a ojo es el gesto (cambio 1); el resto es lista de comprobación.
- **Yumiko (T-021.A3) empieza el rig cuando yo dé por buena la A1c.** Los cambios 1, 2 y 5 tocan la malla
  del cuerpo, y pesar antes sería tirar trabajo. Los cambios 3, 4 y 6 son piezas rígidas y no
  bloquean.
- **Miriam (L-021)** puede meter ya la A1b en el juego como provisional y sustituirla por la A1c sin
  más trámite. En esa integración mide el contraste del ojo y de la punta rosa (≥ 3:1) con cuentagotas
  en Godot y lo anota.

---

## §3 — T-021.A2c, pasada corta · Retoques A1c (Paco)

Director de arte (Carla Banks) · 14-12-2026

**Capturas revisadas** (`art/source/3d/_previews/tento_v2/`, prefijo `T-021.A1c_`): `face_closeup_color`
(FC), `face_gamecam_34front` (FG34), `turnaround_color` (TC) y `gamecam_covered_back` (GB-t).

### Veredicto: **OK para rig (T-021.A3), con nota**

Yumiko puede empezar el rig. Antes de pesar, Paco hace los dos ajustes de la nota (N1 y N2). Son cambios
de parámetro, sin cambiar la topología. No hace falta otra revisión mía: Paco los comprueba con una sola
captura FC contra los criterios de abajo y se la pasa a Yumiko.

### Gesto (lo que juzgo a ojo)

**Mejora clara.** Las ojeras ya no están. La mejilla está dentro de la malla, tiene el mismo valor que el
pelaje y no tiene contorno cerrado (FC). El hocico claro con los bigotes dibuja media sonrisa en TC
frente. Ya es **bonachón**. El casco de 36 lados es ya la pieza más limpia del personaje (FC y FG34).

**Todavía no es «orgulloso».** Hay dos causas, y las dos son culpa de la letra de §2, no de Paco:

- **La curva de la mejilla está al revés.** Yo escribí «cóncava hacia arriba» (U), y una U sigue el
  borde natural del ojo, así que el blanco sigue siendo una elipse entera. Lo que hace sonreír al ojo es
  el **arco ∩**: la mejilla empuja el centro del borde inferior hacia arriba y el blanco se queda en media
  luna. Paco ya avisó de que es un parámetro.
- **Las pupilas miran abajo.** En FC y FG34 están en el cuadrante inferior interior, y la mirada cae al
  suelo. Esa mirada es tímida, de «perdón». A cámara de juego (FG34) se suma al reborde gris de encima
  del blanco y el gesto se lee **preocupado**. Un capataz orgulloso mira al frente.

### Nota para Paco (antes de pesar y sin cambiar la topología)

- **N1. Mejilla en ∩:** el borde inferior visible del blanco sube en el centro. Cobertura del **15 %** en
  el centro del ojo y de cerca del 5 % en las esquinas. En FC, el blanco tiene que leerse como media luna
  y no como elipse. El número de vértices tiene que ser el mismo que en A1c, para que el peso no se pierda.
- **N2. Pupilas al frente:** se mantiene la convergencia de 10–15° hacia el hocico, pero el centro de la
  pupila sube a la **altura media del blanco visible** (hoy está en el tercio inferior). El brillo sigue
  arriba y del mismo lado en los dos ojos.
- Si N1 cambiara la topología, Paco lo hace igual antes de que Yumiko pese y me avisa en el informe.

### Números (lista de comprobación)

| Criterio | Pide | Medido (Paco / Carla en captura) | Resultado |
|---|---|---|---|
| Mejilla (cobertura) | 10–15 % y sin contorno | 14 %, mismo valor que el pelaje y sin borde (FC) | Cumple. La forma pasa a ∩ (N1) |
| Párpado | 10–15 % y ≤ 0,012 m | 10 % y capa de 1,5 mm | Cumple |
| Casco | ≥ 32 lados | 36 lados y 444 triángulos (≤ 450) | Cumple. Contorno limpio en FC y FG34 |
| Frente | ≥ 0,035 m | 0,043 m | Cumple |
| Bigotes | 2 por lado, 0,015 × 0,09 m, sin tapar ojo ni punta | Medidas exactas. En FC salen por detrás de la punta rosa y no la tapan | Cumple |
| Pies | 0,20 m ±5 % | Planta de 0,200 m. Silueta a 2 cm de 0,18 m | Cumple |
| Alcance de las banderitas | ≤ 0,50 m | 0,492 m | Cumple |
| Banderitas en GB-t | ≥ 6 px, separadas y sin tocar el casco | 8 / 8 / 9 px con 3 px de separación. En GB-t se recortan contra la losa y el chaleco | Cumple |
| Presupuesto | ≤ 4.500 con vara | 4.418 | Cumple. **Quedan 82 triángulos**: N1 y N2 no pueden añadir ninguno |

### Decisión: abanico de las banderitas

**Se aprueba ±6,75° (7,5 / 14 / 21°) y sustituye a los ±12°.** En §2 dije que, si no cabían las dos
cosas, mandaba GB-t, y GB-t cumple. En TC espalda el abanico se lee como tres banderas ordenadas, no
como un haz, y que no toquen el casco vale más que los grados. Actualizo el criterio: «abanico de 6–12°
que cumpla GB-t».

### Siguiente

- **Paco:** N1 y N2, una captura FC y entrega directa a Yumiko.
- **Yumiko (T-021.A3):** empieza el rig sobre la A1c con N1 y N2 aplicados. Va después de Paco y no a la vez,
  porque solo puede haber una instancia de Blender abierta.
- **Pregunta 3 (¿se mueve con peso?):** se juzga en el primer ciclo de andar en Godot (L-002).

---

## §4 — T-021.A8 · Modelo de detalle `mole_v2.blend` (Paco, A7)

Director de arte (Carla Banks) · 14-12-2026 · Solo PNG, sin abrir Blender (T-025).

**Capturas revisadas** (`art/source/3d/_previews/tento_v2/`, prefijo `T-021.A7_`): `turnaround_color` (TC),
`turnaround_matcap` (TM), `gamecam_covered_back` (GB), `gamecam_covered_34back` (G34),
`gamecam_covered_34back_x2` (G34x2), `gamecam_open_back` (GO), `face_closeup_color` (FC),
`face_gamecam_34front` (FG34), `face_gamecam_34back` (FGB) y `face_gamecam_34back_filmic` (FGB-AgX).
FC y TC los he ampliado ×4 en GIMP (sin guardar) para mirar ojos, garras y dobladillo.

### Veredicto: **Aprobado con cambios. M1 bloquea el traspaso a Yumiko (A9); el resto, no**

El modelo de detalle mantiene la silueta aprobada, a cámara de juego es mejor que el bloque y el chaleco
cumple la condición de A4. Pero tal como se entregó, **los ojos no tienen pupila**: el disco de la pupila
se ve en crema brillante, igual que el blanco (FC ampliada: un octógono claro con el brillo en diamante
encima y ni un píxel oscuro). Eso rompe la pregunta 2 de la parte 1 («¿se sabe hacia dónde mira?») y le
quita la mirada al personaje. No es un fallo de forma, porque la geometría de la pupila está ahí. Es una
asignación de material, así que no se vuelve a concepto (L-001 no aplica): se corrige en minutos y por
eso mido la parte 2.

### Parte 1 — Atractivo

| Pregunta | Respuesta | Dónde lo veo |
|---|---|---|
| 1. ¿Se le ve la cara desde la cámara de juego? | **Sí.** Ojo crema, hocico y punta rosa por delante del casco, en G34x2 y FGB. El casco no tapa nada | G34x2, FGB |
| 2. ¿Se sabe hacia dónde mira? | **No, como se entregó.** Sin pupila oscura, el ojo es una bola blanca: de cerca se lee ciego y, a cámara de juego, solo como un punto claro. Con M1 se vuelve a «sí», porque el disco ya está colocado al frente y converge hacia el hocico (N2 aplicado) | FC, FG34 |
| 3. ¿Se mueve con peso? | Se juzga en A9 y en Godot (L-002) | — |
| 4. ¿Apetece jugar con él? ¿Es del mismo diorama? | **Sí.** Pera, casco de esmalte con su franja, vara y banderitas: un juguete de madera pintada sobre el tablero. En G34x2 es lo que más se lee de la escena | G34x2, GB, GO |

Lo que mejora respecto al bloque: el contorno del torso y de las piernas en TM ya no tiene los triángulos
oscuros de §1, el casco sigue siendo la pieza más limpia y la franja crema del dobladillo dibuja la cintura
de la pera de espaldas (GB, G34x2), que es justo lo que quería.

### Parte 2 — Números

| Criterio | Pide | Medido (Paco / Carla en captura) | Resultado |
|---|---|---|---|
| Presupuesto | ≤ 4.500 con vara | 4.490 | Cumple. **Quedan 10 triángulos**: ningún retoque de esta revisión puede añadir ni uno |
| Materiales | ≤ 10 por objeto | ≤ 3 por objeto; 10 tokens en el personaje con `pal_cream_gloss` | Cumple |
| N-gons | 0 | 0 (declarado) | Cumple |
| UVs | Sin solapes | Sin solapes (declarado). No se puede comprobar con PNG: lo confirma la tech-artist al importar | Cumple, pendiente de confirmar al importar |
| Holgura del chaleco (A4, decisión 1) | ≥ 0,03 m en los dos loops inferiores, sobre todo detrás e izquierda | 0,033 / 0,031 m | Cumple. La prueba de verdad es A9: 0 cruces en 3/4 trasero en `idle`, `walk` y `run` |
| Silueta | La del bloque aprobado | IoU 0,98–0,99; en TC/TM coincide a ojo | Cumple |
| Banderitas a cámara de juego | ≥ 6 px, separadas y sin tocar el casco | En GB y G34x2 se ven tres, separadas y sin tocar el casco | Cumple |
| Casco sin tapar los ojos | Frente visible | FC y FG34: franja de pelaje entre el casco y el ojo | Cumple |
| Matcap limpio | Sin facetas que se lean | Limpio, salvo el contorno de la barriga y la cadera de perfil (R2) | Cumple con nota (R2) |
| Contraste del ojo | Pupila/blanco 17 : 1 (§7.4) | Pupila/blanco ≈ 1 : 1 (la pupila es crema) | **No cumple → M1** |

### Riesgos que declara Paco

- **Contorno de la barriga y la cadera facetado de perfil:** se ve en TM perfil (tramos rectos en la parte
  baja de la barriga y en el glúteo) y, más suave, en TC. A cámara de juego no se ve. Se acepta con R2,
  sin añadir geometría.
- **Faldón del chaleco, unos 2,8 cm por lado:** se acepta. Lo que asoma es el dobladillo, a la altura de
  la barriga, no la parte más ancha del personaje, que son los brazos. En TC frente se lee como un faldón
  corto de peto, que le va al capataz. Condición: Yumiko sigue midiendo ancho ≤ 0,89 m y radio ≤ 0,58 m
  en A9 con la malla nueva.
- **AgX en lugar de Filmic:** se acepta. Blender 5.3 no tiene Filmic y lo que manda es el tonemap de Godot
  (§6.3.5). En FGB-AgX no hay quemados: el brillo del casco queda pequeño y definido. El naranja pierde
  algo de saturación respecto a FGB, que es lo típico de AgX. En Godot se comprueba con R4/R9, no aquí.

### Materiales con luz realista (D-001)

Las capturas son de Blender con un cielo plano, no la luz de Godot. Los valores finales los pone la
tech-artist por token en Godot (§6.3.7). Juzgo si el modelo está preparado para que esa luz funcione.

- **Esmalte (casco, ~~`pal_helmet`~~ 0,35; historial, token retirado en T-570):** bien. Hay un brillo pequeño y definido arriba a la derecha (FC
  y FGB) que da volumen al cuenco sin quemar. Es lo que pide R4.
- **Pelaje (`pal_mole_fur` 0,90):** bien. Mate y sin brillo de plástico en ninguna captura. En Blender
  queda plano de volumen. Es lo esperable sin clave ni contra, y el criterio A3 (ΔL\* 10–25) se mide en
  Godot con `07_tento_34`.
- **Barniz (carcaj, `pal_curb` 0,40):** en estas capturas no se ve brillo, sale marrón mate. No se
  corrige en Blender (§6.3.7: «en Blender da igual»), pero queda como **comprobación obligatoria en
  Godot**: el carcaj tiene que mostrar un filo de brillo en `07_tento_34`. Si no sale, es por geometría
  (prisma de pocas caras, sin bisel que coja luz) y se habla antes de tocar la roughness.
- **Ojos (`pal_cream_gloss` 0,15):** el brillo funciona. Hay un reflejo por ojo, del mismo lado en los
  dos, y da vida. Hoy brilla sobre crema y apenas se ve. Con la pupila negra (M1) será lo que más luzca
  de la cara.
- **Crema pintada (`pal_cream` 0,45):** **confirmado.** Es un poco más mate que el esmalte (0,35) para
  que la franja del casco y el dobladillo no se quemen bajo la clave (R7), y un poco más brillante que la
  tela (0,85) para que se lea como pintura sobre la pieza. En FGB y FGB-AgX la franja queda clara sin
  reventar. Lo paso a la guía §6.3.7.
- **Metal de la vara (1,0):** la punta coge el azul del cielo, como debe ser. Bien.
- **Tela del chaleco (0,85):** mate. Bien.

### Decisión: `pal_cream_gloss`

**Aprobado.** Ojos (blanco) con 0,15 / metallic 0 / specular 0,6, separado de `pal_cream` (franjas y
garras, 0,45). Es exactamente el caso que preveía §6.3.7. Lo añado a la guía §3.2, §6.3.7 y §7.3. La
pupila sigue siendo `pal_mole_eye`, con los mismos valores PBR que el blanco.

### Cambios

**M1 · Pupila en `pal_mole_eye` (bloquea A9; lo hace Paco antes de pasarle el fichero a Yumiko).**
- Asigna `pal_mole_eye` (`#141014`) a las caras del disco de la pupila en los dos ojos. Solo cambia el
  material: sin tocar vértices, topología ni triángulos.
- Comprobación con **una captura FC** a la misma cámara que esta entrega (`T-021.A7b_face_closeup_color.png`):
  - Pupila oscura: mediana de sus píxeles ≤ `#302830`, y el brillo especular encima, en la mitad
    superior de la pupila.
  - Pupila/blanco ≥ 3 : 1 con cuentagotas (el objetivo de §7.4 es 17 : 1 en albedo).
  - Centro de la pupila a la altura media del blanco visible y desplazado hacia el hocico (N2).
- Paco se pasa los tres puntos y entrega la FC junto al fichero. Yo la miro en la revisión de A9; no
  hace falta otra vuelta mía antes. Si no cumple alguno de los tres, Yumiko no empieza.

**R1 · Borde inferior del ojo (no bloquea; se puede hacer después de A9).** En FC ampliada, el borde donde
la mejilla corta el blanco tiene dos muescas de 2–3 px (dientes de sierra) en cada ojo, y el borde casi
recto hace que el blanco se lea más como un rectángulo redondeado que como la media luna de N1. Mueve los
vértices de la mejilla de debajo del ojo (sin añadir ni quitar ninguno) para que el borde sea un arco ∩
continuo, sin muescas, y el centro quede 2–3 px más alto que las esquinas en FC.

**R2 · Contorno de la barriga y la cadera de perfil (no bloquea; antes de la exportación final).** Relaja
los vértices de los loops existentes en la parte baja de la barriga y en el glúteo (Smooth Vertices o a
mano, sin loops nuevos, porque quedan 10 triángulos). Criterio en TM perfil: ningún ángulo entre tramos
consecutivos del contorno mayor de 15°. Mover vértices después de pesar no rompe la transferencia de A9.

**R3 · Garras romas (no bloquea; antes de la exportación final).** En TC frente las cuatro garras de la
pala izquierda (y las del puño) acaban en punta de aguja. La guía §7.2 dice **romas**, y unas puntas
afiladas le quitan lo bonachón en cualquier primer plano (`victory`). Achata la punta: escala a 0,4 el
vértice o el anillo final de cada garra hacia su base, sin cambiar la topología. Largo de 0,04 m ±5 %.
En TC frente tienen que leerse como gotas y no como espinas.

**No se reabre:** el casco (incluido el nervio, que de cerca se ve en tramos pero ya se aprobó en §3), el
abanico de las banderitas, el carcaj ni las proporciones.

### Siguiente

- **Paco:** M1 y la captura FC → entrega a Yumiko. R1–R3 cuando le toque Blender otra vez, antes de la
  exportación final. Puede hacerlos después de A9, porque solo mueve vértices.
- **Yumiko (A9):** empieza cuando la FC de M1 cumpla. Mantiene los criterios de A4 (decisión 1: 0 cruces
  del cuerpo sobre el chaleco en 3/4 trasero) y vuelve a medir ancho y radio con el faldón nuevo.
- **Tech-artist (en Godot):** valores de `pal_cream` y `pal_cream_gloss` en §6.3.7; comprobar el brillo
  del carcaj y el contraste del ojo en `07_tento_34` y en `04b`.

---

## §5 — T-021.A9r · Traspaso del rig al modelo de detalle (Yumiko, A9)

Director de arte (Carla Banks) · 14-12-2026 · Solo PNG, sin abrir Blender. Capturas `T-021.A9_walk`, `_run`,
`_hem_idle_walk_run` y `_pose_1/4/6` (las poses 2, 3 y 5 se fían a los números declarados).

### Veredicto: **OK para A11 y A12/A13. Ningún cambio bloquea**

### Atractivo en movimiento

- **Peso:** sí. En la tira del dobladillo la pera baja y sube con cada apoyo, y en `run` f5 el talón sale
  de debajo del culo con el cuerpo cargado encima. Se mueve como un muñeco macizo, no como un globo.
- **Vida:** sí. Las banderitas y la vara dibujan el rebote a cámara de juego, el brazo libre balancea y
  en `run` f4–f5 la pala asoma por fuera de la silueta. Eso le da ritmo.
- **Lectura a cámara de juego:** sí. Casco, franja crema y chaleco se leen en todos los frames de `walk`
  y `run`. Las piernas apenas se ven desde arriba, así que el paso lo cuentan el casco y las banderas.
  Para este plano es lo correcto.
- **M1 cumplido:** en las poses 1, 4 y 6 la pupila es oscura y la mirada se lee. La pregunta 2 de §4
  vuelve a «sí».
- **Nota (no bloquea, para el pulido de A12/A13):** en `run` de perfil (fila 3) el torso va casi recto.
  Inclínalo 6–10° hacia delante para separarlo más del `walk`. Se comprueba en Godot (L-002).

### Números

| Criterio | Pide | Declarado / visto | Resultado |
|---|---|---|---|
| Chaleco sin cruces (A4) | 0 en 3/4 trasero en idle, walk, run y 6 poses | 0. En la tira del dobladillo, el filo crema es continuo en los 11 frames, sin pelaje por encima | Cumple |
| Deltoides / cadera | ≥ 0,82 / ≥ 0,85 | ≥ 0,82 / ≥ 0,85 | Cumple. En la sentadilla (4) la cadera no se pellizca |
| Anchura de walk | ≤ 0,8925 m | 0,892 m | Cumple, pero **con 0,5 mm de margen**: tras R2/R3 o tras cualquier retoque de brazos, se vuelve a medir |
| Patinado de pies | — | 0,8 cm | Se acepta. A cámara de juego no se ve |
| Garra en idle | Sin atravesar | Brazo derecho separado 1,4 cm | Se acepta. No se nota en la silueta del idle. Si R3 acorta la garra, se pueden recuperar esos 1,4 cm |

### Decisión: el parpadeo (riesgo de Yumiko)

**Paco no modela un párpado.** Con 2 triángulos de margen no sale un párpado por ojo, y gastar el
presupuesto en eso nos deja sin margen para R1–R3. **`blink` se hace por squash, sin geometría nueva:**

- Es un shape key (o un hueso por ojo, lo que Yumiko prefiera para el rig) que aplasta en vertical el
  blanco y la pupila hasta un 10 % de su altura, hacia el arco inferior del ojo (el ∩ de R1). La tira del
  párpado baja a la vez y tapa la raya que queda.
- Es la lectura de juguete pintado: el ojo «se apaga» en una línea oscura y no hace falta un párpado
  de piel.
- **Criterio:** en el frame de cierre, a FG34 y a FC no queda crema del ojo de más de 1 px de alto. El
  cierre dura 3–4 frames (1 de bajada, 1–2 cerrado y 1 de subida). Ningún vértice del ojo sale de la
  órbita en el aplastamiento.
- Si en FC el ojo aplastado se lee como un guion blanco y no como ojo cerrado, Yumiko para y me lo
  enseña antes de seguir.

### Siguiente

- **Yumiko:** A11 (sondeo, bandera y `blink` según la decisión anterior) y A12/A13. Inclinación de `run`
  en el pulido.
- **Paco:** R1–R3 cuando tenga Blender. Después, Yumiko vuelve a medir la anchura de walk (margen de 0,5 mm).
