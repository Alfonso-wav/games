# T-021.D4 — Revisión de diseño de T-021.D1, D2 y D3

Director creativo · 13-12-2026 · Para: Productor → director-arte (T-021.A0)

Revisado: spec `design/specs/minesweeper3d/T-003-core.md` v1.3, `design/data/minesweeper3d/board.json` v3
(copia de `game/` también en v3), `design/narrative/minesweeper3d/narrative.md` v1.2, contra GDD v1.2 y L-001…L-007.

| Subtarea | Veredicto |
|---|---|
| T-021.D1 Velocidad y locomoción | **Aprobado** |
| T-021.D2 §14 animaciones y humo | **Aprobado** |
| T-021.D3 Ficha de Tento | **Aprobado con cambios** (2 líneas) |

GDD actualizado a **v1.3** (§8 y §10) para recoger las desviaciones aprobadas.

## T-021.D1 — Aprobado

- Cuenta de locomoción completa y comprobada: 0,40 × 3 = 1,2 m/s y 0,50 × 6 = 3,0 m/s; la tabla de mezcla
  nunca pasa de 6 pasos/s ni de 0,5 m de paso. Cumple L-004 y L-006. Rampas (0,15 s / 0,225 m y 0,10 s / 0,15 m)
  recalculadas bien.
- **Cruzar en 6,7 s: aprobado.** Pilar 4: la partida sigue en 2–5 min y el GDD §11 ya preveía ~7 s.
  Pilar 2: es la velocidad que el cuerpo de Tento puede dar sin patinar; un personaje que patina rompe el
  «cuerpo en el tablero» más que medio segundo extra.
- Bien que `max_speed_mps` quede marcado como techo y que «moverse aburre» escale a dirección creativa
  (carrerita con clip y cuenta nuevos) en vez de tocar el JSON.
- Cada valor derivado dice de dónde sale (L-007). Spec y `board.json` coinciden en los valores revisados.

## T-021.D2 — Aprobado

- **`probe` 0,3 → 0,40 s: aprobado.** Lo que el jugador siente no cambia: impacto a 0,10 s y control a
  0,15 s (pilar 4). Los 0,25 s añadidos son la «escucha» **después** del toc, interrumpible: es el gesto
  de topo que da sentido al temblor-número (pilar 2) sin retrasar la respuesta. GDD §10 ajustado.
- **Sin `turn_in_place`: aprobado.** 180° en 0,17 s no deja leer un pasito, y la cabeza que adelanta el
  giro hacia la losa objetivo ya dice a dónde va a sondear (pilar 1). Se vigila en T-021.D5: si parece
  patinazo, primero `visual_turn_speed_dps` a 720, como propone la spec. GDD §10 ajustado.
- **Bandera clavada con la vara + palmadita al carcaj: aprobado.** La losa está a 1–4 m, así que sacar
  la bandera con la mano sería mentir (pilar 2). La palmadita une el carcaj con la mecánica sin sugerir
  que se gasta (pilares 1 y 3). Silueta distinta de `probe` (vara vertical frente a inclinada): bien para
  pilar 1. **Riesgo a mirar en T-021.D5:** el golpe es cerca del cuerpo y la bandera sale a 2 m; si no se
  leen como causa y efecto, se inclina el golpe hacia la losa, sin tocar el tiempo.
- `plant` a 0,12 s con la marca en f4 (0,133 s): ±1 frame, imperceptible; un único valor en el JSON. Correcto.
- Victoria con dos golpes, derrota de culo con banderitas «deseables» que nunca bloquean R, reinicio
  instantáneo a `idle`: todo dentro de pilares 2 y 4. Humo con tokens de la guía y restos sin amarillo
  para no confundirse con el resaltado: bien por pilar 1.
- Sin restos del diseño v1 (casco grande, nariz en bola, ojos de punto, gafas).

## T-021.D3 — Aprobado con cambios

La ficha cumple todo el criterio (casco pequeño echado atrás, chaleco azul, hocico en cono, ojos claros,
manos de pala, carcaj decorativo que no se vacía, tacto sin chistes sobre la vista, originalidad).

Cambios (narrativa, sin nueva revisión; basta con que el Productor compruebe el texto):
1. §3, lenguaje corporal: «Antes de sondear, planta los pies y acerca el hocico a la vara como si
   escuchara» contradice GDD §10 y spec §14. Debe decir que acerca el hocico a la vara **después** del
   «toc», para escuchar el temblor. Motivo: pilar 4, nada se interpone entre el clic y el golpe, y el
   animador lee esta ficha.
2. §4, nota para audio: «olfateos cortos antes del sondeo» → olfateos cortos **en reposo**. Mismo motivo.

Opcional: la cabecera aún dice «nombre provisional "Sondeo"»; se puede alinear con la propuesta «Toca Madera».

## Para el director de arte (T-021.A0)

El brief de animación v2 se escribe desde spec §14 tal cual: 10 clips con los nombres de T-019, sin
`turn_in_place`, tiempos en frames a 30 fps, `impact` f3 y `plant` f4. La clave `flag_move_lock_s` del
brief v2 no existe: es `flag_impact_delay_s` (0,12 s).
