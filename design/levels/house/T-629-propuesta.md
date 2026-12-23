# La casa steampunk como nivel jugable — propuesta (T-629.1)

Kenji, diseño de juego · 2026-12-23 · Para aprobación del CEO. El aspecto del vídeo (D-086) no se toca.
Las medidas salen de los planos de la casa. Lo marcado con (e) es estimación mía, sin probar.

## 1. Qué se juega

Lo mismo que ya sabe hacer Tento: golpear el suelo con la vara, leer el número y lanzar banderas. Pisar sigue sin hacer estallar nada. Cambian el sitio y el tamaño de la losa: **1 m en vez de 2 m**, porque con las de 2 m en el recibidor solo caben 3 y no hay puzle.

| Enfoque | Cómo es | A favor | En contra |
|---|---|---|---|
| **A. Cuarto a cuarto (recomendado)** | Cada estancia es un tablero pequeño bajo la madera. Al limpiarla, la casa abre la siguiente | Mismas reglas; se construye y se aprueba por cuartos; cada cuarto tiene su luz | Tableros pequeños: pueden salir fáciles |
| **B. Un solo tablero** | Recibidor y estudio unidos; los muebles son huecos y los números cuentan a través de la puerta | Puzle más rico | El juego solo admite tableros rectangulares sin huecos: hay que programarlo |
| **C. Abrir camino** | No se limpia todo, solo hasta la salida | Más tensión de avance | Cambia la regla de victoria, y la puerta del estudio queda casi enfrente de la entrada: se cruzaría en unas 3 losas |

**Recomiendo A**: es el camino más corto a algo jugable y conserva el ritmo del vídeo. Si el primer cuarto sale demasiado fácil, pasamos a B sin tirar nada del arte.

## 2. Recorrido

| Tramo | Tablero | Qué pasa |
|---|---|---|
| **Llegada** | — | El plano exterior del vídeo. Tento sube al porche, golpea y la puerta se abre sola. Ahí empieza el control |
| **1. Recibidor** (7,5 × 3,5 m) | 7 × 3 = 21 losas, 4 minas (e) | Aprendes que la madera también esconde minas. Al terminar se abre el estudio |
| **2. Estudio** (5,0 × 4,5 m) | 5 × 4, menos muebles: unas 14 (e) | Muebles, vapor y reloj; menos sitio para moverse. Al limpiarlo se enciende la luz de la torre: ya puedes subir |
| **Escalera** | — | Pausa. Tento entra en la torre y corte seco al piso de arriba, como en el vídeo |
| **3. Dormitorio** (4,7 × 4,2 m) | 4 × 4, menos muebles: unas 10 (e) | **A mitad del tablero muere la bombilla.** Se acaba con la luna y los números encendidos |
| **Final** | — | Exterior. Se apagan las ventanas una a una; la última, la de la torre. Arriba había alguien |

Si fallas, repites ese cuarto, no la casa entera. Duración: **6–10 minutos** la primera vez (e).

Qué sostiene cada cuarto: el recibidor enseña, el estudio aprieta, el dormitorio quita la luz.

## 3. Qué hay y qué falta

He comprobado que los ficheros de «ya existe» están en el proyecto; no los he probado dentro de la casa.

| | Ya existe y se reutiliza | Falta |
|---|---|---|
| **Arte** | Casa por fuera y por dentro, Tento, bandera, mina, puerta con bisagra, luces con nombre propio | Tablas de suelo sondeables (tapada y abierta) que no rompan el aspecto aprobado. Solo si no queremos el corte seco: 12 de los 18 peldaños y Tento subiendo escaleras |
| **Código** | Reglas del buscaminas (admiten otros tamaños de tablero y de losa, y minas colocadas a mano), vara, bandera, cámara, reinicio, paseo con apagado de luces | Paredes y muebles que frenen a Tento; tablero dentro de la casa; losas ocupadas por muebles (estudio y dormitorio); paso de un cuarto a otro; cámara para interiores; vista «Mirar» para techo bajo; luz en directo |
| **Sonido** | Viento, vapor, reloj, crujidos, portazo, bisagra, golpe de vara, mina, victoria y derrota | Golpe de vara sobre madera: hueca y maciza |

## 4. Riesgos

1. **El aspecto en directo (el mayor).** El vídeo se calculó fotograma a fotograma, a unos 0,26 s cada uno. Así no se puede jugar. No sé cuánto se acercará la versión en directo hasta la prueba técnica.
2. **Tableros pequeños.** Con 21 losas o menos, el puzle puede quedarse en un trámite. Solo se sabe jugando.
3. **Cámara.** Hoy va entre 2,4 y 4,5 m por detrás de Tento, y los cuartos miden de 3,5 a 5 m de fondo: chocará con las paredes. En el vídeo cada posición se colocó a mano.
4. **Vista «Mirar».** Es una cámara de techo para una sala de 16 m de alto. Aquí el techo del recibidor está a 3 m y no abarca el cuarto entero.
5. **Tento ocupa casi una losa** (0,97 m de mano a mano) y las puertas dejan 1,18 m. Números, banderas y mina están pensados para losas de 2 m.
6. **Historia y escala.** Su ficha prohíbe contar qué hay fuera del sótano. Además, en el sótano Tento es diminuto y en la casa mide 1,40 m. Lo resuelve dirección creativa antes del segundo cuarto; propongo un nivel aparte, sin explicarlo.

**Preguntas para el estudio técnico (T-629.2)**
- ¿Cuánto se parece la casa en directo al vídeo, con el mismo encuadre, y a cuántas imágenes por segundo?
- ¿La cámara al hombro funciona en el recibidor o hacen falta cámaras fijas por cuarto?
- ¿Cómo se ve el tablero entero con el techo a 3 m: cámara de vigilancia en una esquina o techo oculto?
- ¿Las losas de 1 m funcionan solo con datos propios de la casa, sin tocar los del sótano?
- ¿Qué cuesta tener muebles dentro del tablero, y números a través de la puerta (enfoque B)?

## 5. Primera versión jugable

**Solo el recibidor.** Tento empieza en la puerta ya abierta, sobre una zona ya despejada. 21 losas, 4 minas y 5 repartos preparados a mano. Al limpiar el cuarto se abre el estudio y corte a negro. Sin piso alto, sin muebles en el tablero y sin textos nuevos.

Se acepta si:
1. Se juega de principio a fin **10 veces seguidas**, mezclando victorias y derrotas, sin errores y con reinicio en menos de 1 s.
2. Los **5 repartos** se resuelven sin adivinar nunca.
3. Desde las **21 losas**, mirando a los cuatro lados, se ven Tento y la losa que va a golpear, y la cámara no atraviesa paredes.
4. Tento no atraviesa paredes ni se queda atascado.
5. Va a la fluidez mínima que fije T-629.2. **[DECISIÓN PENDIENTE]**
6. El CEO compara el mismo encuadre en el juego y en el vídeo y reconoce **la misma casa**.
7. El CEO juega 3 partidas. Si ganar le lleva **menos de 45 s de media**, el cuarto es demasiado pequeño y pasamos al enfoque B.

**Qué se le pide al CEO:** aprobar el enfoque A y empezar por el recibidor.
