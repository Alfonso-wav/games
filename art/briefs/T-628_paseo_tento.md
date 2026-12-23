# T-628 · Paseo de Tento por la casa steampunk: guion y brief (v2)

Autor: Johannes (director creativo) · 2026-12-22 · Identidad: `studio/IDENTIDAD.md`
Para: artista 3D (T-628.3), programador (T-628.4c), tech-artist (T-628.5), sonido.

> **Qué cambia respecto a la v1 (T-628.8, orden del CEO: que venga de fuera, entre, recorra la casa y cambie de cuarto).**
> - De 58 a **77 s**; de 5 a **4 planos** y 3 cortes. Se mantienen las etiquetas 1, 2a, 2b, 2c, 3, 4a, 4b y 5; el antiguo plano 3 es ahora el final del plano 2.
> - Se le ve llegar 13 s por el camino. La cámara **lo espera dentro**: la puerta se abre y lo descubre de frente.
> - **3 cambios de cuarto enteros en cámara, sin corte:** recibidor→estudio, estudio→recibidor y pasillo→dormitorio. En el estudio da una vuelta al cuarto.
> - La cámara deja de ir pegada a 1,6 m: óptica de 24 mm y nunca a menos de 2,1 m de Tento. Todas sus claves son puntos fijos de la casa.
> - Las tres puertas y el paso a la torre se **ensanchan** (Tento mide 0,97 m entre manos). Sin olfateo aditivo: solo `idle_limp` y `probe`.

**Idea.** Un topo viejo entra de noche en una casa que parece esperarle. Las luces se van apagando a su paso. 77 s, 4 planos, 3 cortes.

**Qué tiene que demostrar.** Que la luz rebota: el cuero y la manta rojos tiñen la pared, el latón refleja la sala y, cuando muere la bombilla, la luna sostiene la habitación ella sola.

**Demo técnica, fuera de canon.** La ficha de Tento prohíbe contar qué hay fuera del sótano. Sin rótulos, sin 0417, sin alusiones a la casa de empeños.

**No se rediseña nada.** Fachada, estudio y dormitorio están aprobados: mismos muebles, posiciones y materiales. Única excepción: el ancho de los huecos de paso (§ 2).

## 0. Datos de partida

- **Modelo de Tento:** el juego usa `game/assets/models/characters/tento_v31.glb`, desde `game/scenes/mole/mole.tscn`. No usar `mole_v2`.
- **Coordenadas:** las de la casa en Blender. X = este, Y = norte, Z = arriba, en metros. En Godot: `(x, z, -y)`.
- Medidas del exterior tomadas de la **v1** (`T-625.5_house.py`); las de los muebles, de las cajas envolventes de `art/source/3d/_previews/T-625.4/`. Antes de construir, contrastar puerta, ventanas y torre con la v2 (T-625.6). Si algo cambió, manda la v2 y se ajusta el recibidor.
- **Tento:** 1,40 m de alto y 0,97 m de ancho entre manos (medido por programación).
- **Los segundos de cruce y las longitudes suavizadas están calculados a mano (±0,3 s).** Los confirma la línea de tiempo. Mandan los cortes y los eventos.

## 1. Escaleta (77 s)

Óptica de 24 mm en todo el vídeo. A una distancia `d` se ven `0,84 × d` metros de alto: a 2,1 m caben 1,77 m, así que Tento entra entero. Cámara lenta, sin temblor. Tento nunca mira a cámara.

| # | Tiempo | Encuadre y cámara | Acción de Tento | Recorrido |
|---|---|---|---|---|
| **1. Llegada** | 0–13 s | General fijo desde el SO, a 1,3 m del suelo. Casa entera, con la torre | Entra en primer término y se aleja hacia la puerta: pasa del 19 % al 8 % del alto del cuadro. Cruza la cancela. Corte **antes** del primer peldaño | Recto: 13 m a 1,0 m/s = 13 s |
| **2a. Umbral** | 13–19 s | **Dentro**, en el recibidor a oscuras, frente a la puerta cerrada, a 4 m de Tento | Se oye el golpe de vara (`probe`, 14,0). Un segundo de nada. La puerta se abre sola (15,1–17,1) y lo descubre de frente, a contraluz del farol, con el camino por el que venía detrás. Echa a andar en 17,3 y **entra** hacia el 19,0 | Tramo A |
| **2b. Recibidor** | 19–24,8 s | **Sin corte.** Se aparta al este y lo deja pasar; acaba viendo a la vez a Tento y la puerta iluminada del estudio | Cruza el recibidor. **Cambio 1:** entra en el estudio hacia el 24,8 | Tramo A |
| **2c. Estudio** | 24,8–41 s | **Sin corte.** Entra tras él y se queda junto a la puerta: ve el cuarto entero mientras Tento lo rodea | Pasa ante el escritorio y se para junto al sillón rojo (31,8–36,4, `idle_limp`), con sillón y lámpara a la izquierda del cuadro. Suena el reloj. Sigue la vuelta hacia la puerta | Fin del A, parada, inicio del B |
| **3. Recibidor y torre** | 41–52,5 s | **Sin corte.** La cámara ha salido antes que él y lo espera en el recibidor; al pasar, lo deja ir | **Cambio 2:** sale del estudio hacia cámara. Cruza hacia el este y lo traga el hueco de la torre (~51,6). Corte **antes** de pisar el peldaño | Tramo B |
| **4a. Dormitorio** | 52,5–61,5 s | Cámara **dentro**, al fondo, en el eje del paso entre cama y aparador, mirando a la puerta. Desde el 57 gira unos 10° hacia la cama | Primero se le oye. **Cambio 3:** aparece y entra de frente hacia el 55,2. Se para a los pies de la cama (~57,3) | Tramo C |
| **4b. Se va la luz** | 61,5–68 s | **Sin corte.** Quieta. Cama, pared y Tento en cuadro | La bombilla parpadea 1,5 s y muere en el 63,0. Queda la luna. Tento no se sobresalta | Parado |
| **5. Cierre** | 68–77 s | **La misma cámara exacta del plano 1.** Donde estaba él no hay nadie | La puerta se cierra sola (68,4–70,0). Se apagan la ventana del recibidor (71,5), la de la planta alta sur (73,0) y la última, **la de la torre** (75,0): arriba había alguien. Queda el farol. Corte seco a negro | — |

En el plano 5 la ventana del dormitorio, en la fachada oeste, **ya está apagada**. Desde este ángulo casi no se ve: no hay que forzarla.

**Si sobra o falta tiempo:** se recorta primero el 1 (hasta 10 s, empezando más cerca de la casa) y luego el 5. El plano 2 no se parte: es la demostración.

### Recorridos de Tento

Cada plano empieza su propio tramo; ninguno cruza un corte.

| Tramo | Puntos (x, y) | Longitud y tiempo |
|---|---|---|
| **Llegada** (z 0, `walk_limp`, 1,0 m/s) | (-1,2, -20,0) → (-1,2, -7,0) | 13,0 m, sin rampas = **0 → 13,0** |
| **Espera** (z 0,6) | Parado en (-1,2, -5,25), rumbo norte. Desde ahí la vara toca el porche | 13,0 → 17,3 |
| **A** (z 0,6, `walk_limp_slow`, 0,65 m/s) | (-1,2, -5,25) (-1,2, -3,4) (-1,0, -1,7) (-1,0, 0,6) (-1,1, 1,9) (-1,9, 2,5) (-2,6, 2,2) (-2,6, 1,6) | 9,5 m; suavizada ≈9,3 m = 14,5 s. **17,3 → ≈31,8** |
| **B** (z 0,6, 0,65 m/s) | (-2,6, 1,6) (-2,6, 0,9) (-1,9, 0,35) (-1,0, 0,3) (-1,0, -1,2) (0,2, -1,9) (2,4, -2,3) (3,8, -2,9) (3,8, -4,5) | 10,7 m; suavizada ≈10,1 m = 15,7 s. **36,4 → ≈52,1** |
| **C** (z 3,9, 0,65 m/s, sin rampa de entrada) | (0,8, 2,1) (0,8, 1,2) (0,3, 1,06) (-0,5, 1,06) (-1,4, 1,15) | 3,1 m; suavizada ≈3,0 m = 4,8 s. **52,5 → ≈57,3** |

- La vuelta al estudio es un bucle: se para y arranca con el mismo rumbo (sur). Nunca gira en el sitio.
- El tramo B debe terminar **antes de 52,3**. Si la línea de tiempo da más, se adelanta la salida hasta 36,0; no se acelera el paso.

### Cámara

Interiores a z 1,55 abajo y 5,15 arriba. Posición y mirada en **puntos fijos**, nunca relativas a Tento.

| t | Posición (x, y) | Mira a (x, y, z) | A Tento |
|---|---|---|---|
| 0–13 y 68–77 | (-4,0, -28,0), z 1,3 | (0, -4,0, 5,9) | 8,5 → 21 m |
| 13,0–18,5 | (-0,4, -1,3) | (-1,2, -5,0, 1,45) | 4,0 m |
| 20,0 | (0,6, -1,6) | (-1,2, -3,6, 1,45) | 2,7 m |
| 21,5 | (1,6, -1,9) | (-1,1, -2,6, 1,45) | 2,8 m |
| 24,8 | (0,6, -2,6) | (-1,0, -0,5, 1,45) | 2,6 m |
| 27,0 | (-0,6, -1,7) | (-1,05, 0,95, 1,45) | 2,7 m |
| 29,5 | (-0,75, -0,35) | (-1,65, 2,3, 1,45) | 2,8 m |
| 31,8–36,4 | (-0,75, 0,2) | (-2,9, 1,2, 1,4) | 2,3 m |
| 38,5 | (-0,5, -1,1) | (-2,1, 0,5, 1,45) | 2,3 m |
| 39,8 | (0,1, -1,8) | (-1,35, 0,3, 1,45) | 2,5 m |
| 41,0 | (0,2, -3,0) | (-1,0, -0,5, 1,45) | 2,8 m |
| 42,5 | (-0,6, -3,75) | (-0,75, -1,35, 1,45) | 2,4 m |
| 43,5 | (-1,25, -3,65) | (-0,2, -1,6, 1,45) | 2,3 m |
| 46,0 | (-1,4, -3,0) | (1,45, -2,1, 1,45) | 3,0 m |
| 50,0–52,5 | (-1,45, -2,3) | (3,8, -3,6, 1,4) | 5,2 m |
| 52,5–57,0 | (-4,6, 1,25) | (-0,2, 1,1, 4,8) | 4,5 → 3,2 m |
| 59,5–68,0 | (-4,6, 1,25) | (-1,7, 1,65, 4,7) | 3,2 m |

- **Lo que no se negocia:** ≥2,1 m a Tento, cuerpo entero al cruzar cada puerta y la puerta reconocible en cuadro. Las claves se pueden mover hasta 0,4 m para lograrlo.
- Al salir la cámara del estudio (37–40 s), la jamba puede tapar a Tento como mucho 1 s seguido.

## 2. Planta

```
PLANTA BAJA (suelo z 0,6)                       PLANTA ALTA (suelo z 3,9)
        ventana N
  +------[====]----------+                       +-----------------+
  |      escritorio      |                       | baul  CAMA  arm.|
  | estant.  <--<--.  rel|   no se               V       roja      | pasillo
  | SILLON  P      ^     |   construye           |cam ->    T4 <-- /  1,6 m
  | lampara  '-->--+     |                       |  aparador       |
  +-------------/ /------+-------------+         +-----------------+
  no se  |     RECIBIDOR               |         V = ventana O (luna)
  ve     |   7,5 x 3,5 m   -->-->--.   |         P = parada junto al sillon
  +------+----/ /-----[==]---------|  |--+
             porche              | TORRE |
               ^                 | arranque
               camino            +-------+
```

| Pieza | Colocación y medida | Se construye |
|---|---|---|
| **Estudio** (existe) | Origen de la sala en (-2,4, 1,85, 0,6). Interior x -4,9..0,1; y -0,4..4,1. Puerta S: hueco x **-1,60..-0,35** | Entero |
| **Recibidor** (nuevo) | x -2,6..4,9; y -4,1..-0,6; techo 3,0 m. Usa la pared S del estudio (0,2 m) como fondo. Tabique nuevo en x -2,6 | Entero, sobrio: friso y papel del estudio, perchero vacío y un tubo de cobre, pegados a la pared. Nada más |
| **Puerta principal** | Hueco x **-1,85..-0,60**; z 0,6..2,7. Hoja **separada**, bisagra al oeste, abre 95° hacia dentro | Hoja, marco y hueco real en el muro |
| **Hueco a la torre** | x **3,2..4,4**; alto 2,1 m, en el muro S. Sin hoja. No se ve desde fuera | Sí |
| **Escalera** (nueva) | Dentro de la torre, primer peldaño en y -4,9. Son 18 contrahuellas de 0,183 m (3,3 m) | **Solo 6 peldaños** y barandilla; el resto, a negro |
| **Pasillo alto** (nuevo) | x 0,0..1,6; y -1,0..2,5; techo 3,0 m | Solo ese tramo, cerrado y oscuro |
| **Dormitorio** (existe) | Origen de la sala en (-2,55, 2,0, 3,9). Interior x -4,9..-0,2; y -0,1..4,1. Puerta E: hueco y **0,40..1,65** | Entero |
| **Terreno y camino** | Suelo continuo hasta y -32, a los lados hasta fuera de cuadro. Camino legible en x -1,2 desde y -20 | Barro y losas que ya existen, prolongados |
| Cuarto al oeste del recibidor, zona este, trastero, buhardilla | — | **No.** Cerrados y opacos |

**Puertas: ≥1,15 m libres con la hoja abierta.**
- Con 0,97 m entre manos, Tento rozaba las de 0,90 m. Los huecos nuevos son de 1,25 m y la hoja abierta ocupa unos 0,07 m: quedan ≈1,18 m, unos 10 cm por lado.
- Sobre plano caben. La del estudio crece hacia el oeste, por pared libre de muebles. La del dormitorio crece hacia el norte y queda a 0,53 m del armario (y 2,18). **Pendiente del artista 3D:** friso, enchufes o tubos en esas paredes.
- La puerta principal cambia la fachada aprobada (0,25 m más ancha, misma altura). **Pendiente del artista 3D:** encajarla con el marco, el farol y el porche de la v2.
- **Hojas interiores ya abiertas a 95° y quietas.** Hoy están a 38° (estudio) y 42° (dormitorio) y cierran el paso. Bisagras: estudio en x -0,35, hacia dentro; dormitorio en y 0,40, hacia el pasillo. La única que se mueve es la principal.

**Paso entre muebles** (medido sobre las cajas envolventes; Tento, 0,49 m a cada lado de su eje):

| Lugar | Libre |
|---|---|
| Tento – escritorio (y 3,30) | 0,3 m |
| Tento – sillón (x -3,40), en la parada | 0,3 m |
| Cámara – hoja abierta del estudio | 0,3 m |
| Cama (y 1,78) – aparador (y 0,69) | 1,09 m: demasiado justo. Tento **se para antes**, en x -1,4; ahí solo está la cámara |

Las cajas grises tienen tres muebles desplazados. Valores reales: sillón hasta x -3,40, aparador hasta y 0,69, pie de cama en y 1,78.

**Pendiente de medir por el artista 3D:** alto de Tento con lo que lleva a la espalda (si pasa de 1,70 m, la cámara se aleja a 2,4 m); hueco de la cancela (nominal 1,8 m, con estacas torcidas); losas del camino, que hoy sobresalen 6 cm y hundirían el pie: dejarlas a ras (≤1 cm).

**Continuo de verdad (sin trampa):** porche, puerta, recibidor, estudio y vuelta al recibidor; pasillo y dormitorio.
**Con corte:** peldaños del porche (1→2), subida de la escalera (3→4a), salida de la casa (4b→5). Así no hace falta animar escaleras.

**Quitar de las salas al montarlas:** los planos de cielo y siluetas tras las ventanas y las cajas de pasillo falso tras las puertas. Los vidrios emisivos de la ventana N del estudio, la O del dormitorio y la S del recibidor (x 0,95..2,15) pasan a hueco con vidrio transparente. El resto sigue como está.

## 3. Luz

Regla: **cada luz tiene un objeto que la justifica.** Fuera `fill_ceiling`, `moon_window`, `corridor_glow` y cualquier luz «hero» de Tento. Sin niebla volumétrica: la profundidad sale del contraste entre estancias. Temperaturas orientativas; manda el HEX.

| Estancia | Fuentes | Qué demuestra |
|---|---|---|
| **Exterior** (1, 2a, 5) | Luna `8FAAD6` (muy fría), dirección hacia la luz (-0,85, -0,30, 0,43). Farol de gas `FFC27A` (~3.300 K) junto a la puerta. Ventanas `FF9A45` (~2.400 K) | Sombra suave del farol en el porche; frío y cálido sobre el pelo |
| **Recibidor** (2a, 2b, 3) | Ninguna lámpara propia. Farol por la puerta abierta, claridad del estudio por la suya y algo de luna por la ventana S | **Luz indirecta pura:** al abrirse la puerta, el cuarto se aclara solo. Antes, la rendija de luz del estudio da la forma |
| **Estudio** (2c) | Lámpara de gas `FFC27A` a 1,30 m, como principal. Bombilla `FF9A45` a 2,15 m, más floja. Ventana N sin luna directa: solo azul de cielo | **Rebote rojo** del sillón en friso y pared; **reflejo de la sala** en el latón del reloj; penumbra ancha bajo el escritorio |
| **Torre** (3) | Ninguna. Se come a Tento | Negro real, con caída gradual |
| **Dormitorio, bombilla** (4a) | Bombilla `FF9A45` a 2,15 m; la luna ya entra, tapada por ella | Sombras cálidas; latón de la cama |
| **Dormitorio, luna** (4b) | **Solo la luna** por la ventana O. Cae sobre la cama | La manta roja tiñe la pared y el costado de Tento; latón frío. La prueba reina |

- **Tento** se separa del fondo por contraluz de fuentes reales. Si no se lee, se mueve a Tento o a la cámara hasta 0,3 m, sin bajar de 2,1 m entre ambos; no se añade una luz.
- **Exposición:** se fija por plano. En el 2, alta en el recibidor, baja al entrar en el estudio (27,0–29,5) y vuelve a subir al salir (39,0–41,0), siempre en transición suave. En el 4b **no se compensa el apagón**: que se note.
- **2a:** la puerta tiene que empezar en penumbra legible, no en negro. Se tiene que saber que miramos una puerta antes de que se abra.
- **Riesgo:** estelas del reductor de ruido con el pelo, la vara y el apagón. Si en T-628.1 se elige un trazado sin conexión (vídeo renderizado cuadro a cuadro), decirlo en la entrega: no se presenta como tiempo real.

## 4. Animaciones de Tento

| Necesidad | Clip | Estado |
|---|---|---|
| Andar lento | `walk_limp_slow` (30 f, 0,65 m/s) | Existe |
| Andar en el plano 1 | `walk_limp` (20 f, de autor a 1,275 m/s); a 1,0 m/s, reproducir a 0,78× | Existe |
| Reposo (2a, 2c, 4a, 4b) | `idle_limp` (108 f) | Existe |
| Golpe en el umbral | `probe` | Existe. Con Tento en y -5,25 la vara toca el porche |
| Arrancar y parar | Mezcla de 0,25 s, parando con la vara apoyada | Sin clip nuevo |
| Olfateo, escaleras, abrir puerta, girar en el sitio | — | **No hacen falta** con este montaje. `idle_sniff_add` es de otro rig: no se usa |

La vara va siempre en la mano derecha y la pierna mala es la izquierda. Puerta, bombilla y ventanas las anima el programador por tiempo.

## 5. Sonido

Sin música. Tento no respira, no tose, no jadea.

- **Existe:** `footstep_bad/good/drag`, `cane_strike_soft`, `probe_tap`, `hinge_rust`, `relay_click` (muerte de la bombilla), `neon_flicker` (parpadeo), `room_ambience`.
- **Por crear** (comprobar antes si ya hay algo): viento nocturno en bucle, vapor lejano en tubería, tictac del reloj de engranajes, 3 crujidos de tablón, portazo grave de madera.
- **Pasos:** exterior, los actuales; interior, los mismos con una capa de crujido. No se graban de nuevo.
- **La casa se oye por cuartos:** en el 13,0 el viento pasa de golpe a oírse desde dentro, sordo, y vuelve a abrirse con la puerta (15,1). El tictac asoma en el recibidor, llena el estudio y se queda atrás al salir. En el 4a los pasos llegan por el pasillo antes que Tento.
- **Tres silencios que mandan:** tras el golpe de vara (14,1–15,1), al morir la bombilla (63,0; solo el viento) y al apagarse la torre (75,0; nada; corte).

## 6. Criterios de aceptación

**Artista 3D (T-628.3)**
1. Salas en los orígenes del § 2, con error ≤1 cm. Ventanas de sala y de fachada alineadas a ≤3 cm.
2. Puerta principal, estudio, dormitorio y paso a la torre: **≥1,15 m de ancho libre con la hoja abierta** y ≥2,0 m de alto. Suelo con resaltes ≤1 cm en todo el recorrido, camino incluido.
3. Hoja de la puerta principal como objeto aparte, pivote en la bisagra, 0–95° sin atravesar nada. Hojas interiores fijas a 95°.
4. Casa estanca: sin rendijas entre muros, techo y suelo, ni caras coplanares. Prueba: con todas las luces apagadas menos la luna, solo entra luz por las ventanas y la puerta abierta.
5. Muros con grosor real (≥0,15 m), normales correctas y texturas PBR horneadas. Latón: metálico 1, rugosidad 0,2–0,45 con variación.
6. Bombillas, lámpara de gas, farol y cristales de las ventanas que se apagan: materiales u objetos separados, para poder apagarlos uno a uno.
7. En el plano 1 no se ve el borde del terreno.

**Programador (T-628.4c)**
1. Escena propia en `game/`, sin tocar `main.tscn`. Arranca sola, dura 77 s ±1 s y se repite sin estado roto (puerta cerrada, luces encendidas, Tento en su sitio). Cortes en 13,0, 52,5 y 68,0.
2. `tento_v31.glb` con sus aletas de pelo. `use_orox = false`: ni el modelo, ni las luces, ni los zumbidos de Orox en la escena. Sin interfaz ni marcas de juego.
3. Los pies no patinan: velocidad real y del clip con diferencia ≤5 %.
4. El plano 2 es continuo (39,5 s, 0 cortes). La cámara no se acerca a <0,2 m de ninguna superficie ni atraviesa nada, y va a <2 m/s y <60 °/s.
5. **Tento se ve entero:** distancia de cámara ≥2,1 m en todo el vídeo y Tento ≤85 % del alto del cuadro. En los cruces de las puertas (~19,0, ~24,8, ~41,0 y ~55,2) están en cuadro el cuerpo completo y el hueco de la puerta.
6. Tento no atraviesa muebles, jambas ni hojas en ningún tramo. Ningún tramo sigue andando en un corte, salvo la llegada, que acaba justo en el 13,0.
7. Eventos a ±0,1 s, con su sonido a la vez: `probe` 14,0; puerta 15,1–17,1 y 68,4–70,0; parpadeo 61,5; bombilla 63,0; ventanas 71,5, 73,0 y 75,0. 0 errores en el log.

**Tech-artist (T-628.5)**
1. 0 luces sin objeto que las justifique y 0 niebla volumétrica.
2. **Rebote medible:** en 2c y 4b, en la pared neutra a ≤0,5 m del rojo, el cociente R/G es ≥10 % mayor que con el sillón o la manta en gris. Se entrega el par de capturas.
3. En 2c, el latón del reloj refleja la lámpara o la ventana de forma reconocible **si entra en cuadro**. Si no entra, se demuestra con el latón de la cama en 4a.
4. Tras el apagón, imagen estable en ≤0,5 s. La luminancia media cae entre 60 y 85 %, y Tento y la cama se siguen leyendo.
5. Legibilidad: en todo plano, diferencia de L* ≥12 entre el borde de Tento y su fondo en al menos media silueta. Excepción: el final del 3, cuando desaparece.
6. Negros con detalle salvo en la torre: ≤25 % del cuadro por debajo de L* 3 en los planos interiores. Excepción: 2a antes de abrirse la puerta. Blanco quemado solo en las llamas y el filamento.
7. Sin estelas visibles en la vara ni en el pelo a velocidad normal, ni ruido que hierva en las paredes.
8. Vídeo a 1920×1080 y 30 fps como mínimo. **Una hoja de contacto** con 1, 2a, 2b, 2c, 3, 4a, 4b y 5, más la comparación con y sin path tracing de 2c y 4b.

**Sonido**
1. Los pasos caen en sus contactos: ±1 frame a 30 fps. Paso malo, bueno y arrastre se distinguen sin mirar.
2. Los bucles no dejan costura audible. Pico ≤-1 dBFS.
