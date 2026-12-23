# T-460 — Hoja de revisión in-game: Tento lanza la bandera (`flag_throw`)

**Para:** el CEO. **Autor:** Johannes (director creativo), 2026-12-18. **Origen:** entrega de Paco (T-392.3), cableado de Fernando (T-459). Estilo: `studio/IDENTIDAD.md` y brief `T-392.4-flag_throw.md`.
**Cómo mirar:** a cámara de juego, a velocidad real y luego a cámara lenta. Dura 0,53 s (16 f): la mano coge la bandera en f3 y la suelta en f7. Hoja de contacto: `art/source/3d/_previews/T-392.3_flag_throw_contact.png`.

## 1. Qué mirar (bien si…)

1. **Cuatro tiempos legibles:** sacar, cargar, soltar, recobrarse. Bien si se distinguen sin pausar y el golpe corta seco, sin elástico.
2. **Parón antes del golpe (f4–f5):** bien si hay una retención corta con un temblor leve, de cuerpo cansado, no una pausa limpia.
3. **Peso y cojera:** bien si Tento se apoya en la pierna derecha y la izquierda no carga ni se mueve. Los pies no deslizan.
4. **Mano al carcaj (f3):** bien si la mano llega a la bandera del carcaj, sin atravesar el arnés, y pasa por fuera del hombro.
5. **Suelta (f7):** bien si el brazo queda extendido hacia delante y la bandera sale desde la mano, sin salto de posición del proyectil.
6. **Vuelta a idle:** bien si a los 0,5 s Tento está en reposo, antes de que la bandera caiga (impacto desde 0,68 s).
7. **Imperfección:** bien si se nota el esfuerzo (párpados medio cerrados, cabeza que llega tarde, rebote del pecho) y no parece un lanzamiento heroico.
8. **Silueta (ver M9, abajo):** bien si en la carga se lee «brazo atrás y arriba» y luego «brazo adelante».

## 2. Pregunta A: ¿cuándo desaparece `flag_1` de la espalda?

Hoy el código la oculta al pulsar. El clip la lleva en la mano de f3 a f7. Con la regla de hoy, la mano va vacía.

| Opción | Qué ves | Pros | Contras |
|---|---|---|---|
| **A1. Al pulsar** (hoy) | Carcaj sin esa bandera desde el primer frame; mano vacía f3–f7 | Cero trabajo | La mano «lanza» aire: se pierde el gesto de coger |
| **A2. En `grab` (f3)** | La bandera sigue en el carcaj hasta que la mano la toca, luego desaparece | Lee como «coger» | La mano sigue vacía de f3 a f7: casi igual que A1 |
| **A3. En `release` (f7)** — **recomendada** | La bandera sale del carcaj con la mano, viaja con ella y desaparece al soltar, cuando aparece el proyectil | Lectura completa: coger, cargar, lanzar. Es lo que Paco animó | Fernando cambia una línea de código (ocultar en la marca `release`). Si falla un frame, se ven dos banderas o ninguna: hay que mirarlo |

**Decide:** A1, A2 o A3. Si eliges A3, Fernando lo cambia en `mole.gd` y el CEO lo revisa de nuevo en el juego.

## 3. Pregunta B: el codo en la carga (M9, no cumple)

El brief pedía el codo por encima de la cabeza en f5. No llega: es un límite del rig (la espalda y el hombro no dan el rango), no un fallo de animación. Se ve brazo atrás y arriba, pero el codo no sobresale de la silueta de la cabeza.

| Opción | Qué implica | Coste aproximado (estimación, sin medir) |
|---|---|---|
| **B1. Aceptarlo** — **recomendada** | Se queda como está. Cuesta algo de silueta en la carga | 0 |
| **B2. Cambio de rig como tarea aparte** | Paco amplía el rango del hombro y la clavícula. Hay que revalidar las 12 acciones, que Miriam reconstruya el glb y que se revise todo in-game | Unas 40–60 llamadas repartidas en 2–3 encargos (Paco, Miriam, Fernando) y riesgo de romper clips que ya funcionan |

**Mi criterio:** acepta B1 si en el juego la carga se lee bien (punto 8). Pide B2 solo si el brazo se confunde con el cuerpo a cámara de juego. En ese caso, se abre como tarea nueva y no retrasa el resto.

## Para rellenar la D-NNN

- Pregunta A: opciones A1 / A2 / A3 (recomendada A3).
- Pregunta B: opciones B1 / B2 (recomendada B1).
- Aprobación general: Aprobado, o notas directas a Paco (animación) o a Fernando (cableado).
