# T-021 — Desglose de diseño: Tento v2, dirección A «Capataz»

Director creativo · 13-12-2026 · Para: Productor

IDs con prefijo de departamento `D` (L-006), iguales que en el backlog. Las subtareas de arte (`A*`) e
ingeniería (`E*`) las desglosan sus departamentos.

Entradas: `art/concepts/tento_v2/propuesta.md` §A, `design/gdd/minesweeper3d/gdd.md` v1.2 (§4, §8, §10, §11),
`production/reports/T-019-pipeline-animacion.md` §3–4, `production/lecciones.md` L-001…L-005.

## Validación de A

**Aprobado.** A conserva los tres rasgos del GDD (casco, hocico, vara) y cumple las restricciones de
originalidad. Refuerza el pilar 1 (cara visible, hocico en cono que marca la dirección de sondeo) y el
pilar 2 (el carcaj de banderas y las manos de pala atan el cuerpo a la mecánica). Su único coste de
diseño es la velocidad, que se baja (abajo). GDD actualizado a v1.2.

Decisiones que fijo para todo el equipo:
- **El carcaj no se vacía** en el MVP (las banderas son ilimitadas y el contador admite negativos).
- **La spec manda sobre los tiempos de juego** (marcas `impact`, `plant`, duraciones que bloquean acciones);
  los nombres de clip siguen el pipeline T-019. El brief de animación de arte se escribe **a partir de**
  la spec §14 revisada, no al revés.
- **Plan B:** si la prueba de andar con malla en bloque falla en deformación, se pasa a C «De cuerda»
  sin reabrir la decisión (eso reabriría solo T-021.D3 y el GDD §4).

## Cuenta de locomoción de referencia (para T-021.D1)

Cadera a 0,32 m → pierna ≈ 0,30 m. Paso ≈ 1,2–1,5 × pierna = 0,36–0,45 m (hasta ~0,5 m con fase aérea
corta en trote). Límite de cadencia: 6 pasos/s (R3).
- `run` (velocidad máxima de teclado): ~0,5 m × 6 pasos/s ≈ **3,0 m/s** (techo). Rango aceptable 2,7–3,0.
- `walk` (mando con poca inclinación): ~0,38 m × 3 pasos/s ≈ **1,1–1,2 m/s**, que coincide con el mínimo
  actual del mando (0,4 × 3,0 = 1,2 m/s).
- Cruzar el tablero (20 m): ~7 s. Sigue cumpliendo el pilar 4.

## Subtareas

| ID | Subtarea | Responsable | Entregable (ruta) | Depende de | App | Criterio de aceptación |
|---|---|---|---|---|---|---|
| T-021.D1 | Bajar la velocidad a ~3 m/s con la cuenta de locomoción y separar `walk`/`run` | game-designer | `design/specs/minesweeper3d/T-003-core.md` (§6.4, §6.5 selección de animación, tabla de tiempos ~l.598, ajustes ~l.607, aceptación ~l.652) y `game/data/minesweeper3d/board.json` (`max_speed_mps`, sustituir `walk_anim_reference_speed_mps` por velocidades de referencia de `walk` y `run`, umbral walk→run) | GDD v1.2 (hecho) | ninguna | La spec incluye la cuenta (pierna, paso, cadencia, velocidad) por clip y ninguna velocidad supera 6 pasos/s con paso ≤ 0,5 m. `max_speed_mps` entre 2,7 y 3,0. Aceleración/deceleración recalculadas y coherentes con el texto. Aceptación «cruzar el tablero» actualizada (~7 s). `board.json` es JSON válido y todos los valores de la spec coinciden con él. Claves renombradas listadas en el informe para ingeniería |
| T-021.D2 | Absorber T-003d: reescribir §14 (animaciones) con nombres de clip de T-019 y la locomoción nueva; actualizar `vfx.explosion_smoke_colors` | game-designer | `design/specs/minesweeper3d/T-003-core.md` §14 (y §6.5 si cambian nombres), `game/data/minesweeper3d/board.json` (`vfx`) | T-021.D1 | ninguna | §14 usa los nombres `idle`, `walk`, `run`, `probe`, `flag`, `victory`→`victory_loop`, `defeat`→`defeat_loop` (y `turn_in_place` solo si la spec lo mantiene, justificándolo). Cada clip tiene duración, bucle, marcas (`impact`, `plant`, `footstep`) y velocidad de autor para `walk`/`run`. Se resuelve la discrepancia `flag`: clavado 0,12 s (spec) frente a `plant` 0,20 s (T-019), con un único valor también en `board.json`. Gestos de A incluidos: sondeo «escucha» con hocico sin retrasar el impacto, victoria con dos golpes de vara, derrota de culo con banderitas volando (deseable, nunca bloquea R). Colores de humo dentro de la paleta de la guía. Ninguna referencia a casco grande, nariz en bola ni ojos de punto. T-003d se puede cerrar |
| T-021.D3 | Ajustar la ficha de Tento y revisar textos al diseño A | narrativa | `design/narrative/minesweeper3d/narrative.md` (ficha del personaje, ~l.30–52); `design/narrative/minesweeper3d/ui_text.json` solo si algún texto cambia | GDD v1.2 (hecho) | ninguna | La ficha describe casco pequeño echado atrás, chaleco azul (ya no «del color del casco»), hocico en cono, ojos claros, manos de pala y carcaj con banderitas decorativo. Se mantiene «trabaja con el tacto» sin chistes sobre la vista. Si algún mensaje de victoria/derrota menciona las banderitas, sigue siendo corto y cabe en su panel. Sin contradicciones con GDD §4 |
| T-021.D4 | Revisión de diseño de T-021.D1–D3 | director-creativo | `design/reviews/minesweeper3d/T-021-review.md` | T-021.D1, T-021.D2, T-021.D3 | ninguna | Veredicto Aprobado / Aprobado con cambios / Rechazado por subtarea, con razones ligadas a los pilares |
| T-021.D5 | Revisión de atractivo de Tento A andando (R4: ¿cara visible?, ¿dirección legible?, ¿se mueve con peso?), y decisión A o plan B C | director-creativo | `design/reviews/minesweeper3d/T-021-tento-walk-review.md` | → arte (blockout de A + ciclo `walk`/`run`), → ingeniería (Tento andando en Godot a cámara de juego) | ninguna | Revisión hecha sobre capturas o vídeo en color a cámara de juego dentro de Godot, a la velocidad de T-021.D1. Las tres preguntas contestadas con captura. Si falla la deformación de hombros o cadera, se declara plan B (C) por escrito |
| — | Brief de animación v2, turnaround en color, blockout de A y ciclo de andar de prueba | → arte | (lo desglosa director-arte) | T-021.D1, T-021.D2 para tiempos y velocidades | Blender | — |
| — | Leer las claves nuevas de `board.json`, `AnimationTree` con BlendSpace1D `walk`/`run` y `TimeScale`, Tento en bloque andando en escena | → ingeniería | (lo desglosa lead-programmer) | T-021.D1 (claves), → arte | Godot | — |

Orden: T-021.D1 y T-021.D3 en paralelo ya; T-021.D2 tras T-021.D1; T-021.D4 al cerrar las tres. Arte puede
empezar turnaround y blockout en paralelo, pero el ciclo de andar espera a T-021.D1. T-021.D5 es la
puerta antes de modelar el detalle (L-002).
