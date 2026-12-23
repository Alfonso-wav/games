# T-051r — Revisión de carteles de Miri (guía v2.3)

Revisora: Carla (director-arte). Una ronda, modo desarrollo. Identidad: `studio/IDENTIDAD.md` (lúgubre, hiperrealista, imperfección, nada infantil).
Revisados: `game/assets/textures/poster_odds_board_albedo.png`, `poster_house_rules_albedo.png`, `poster_neon_ad_albedo.png`.

## Veredicto

| Cartel | Veredicto |
|---|---|
| `poster_odds_board` | **Aprobado con cambios** (puede ir a escena) |
| `poster_house_rules` | **Aprobado con cambios** (puede ir a escena, lejos de cámara) |
| `poster_neon_ad` | **Rechazado tal cual** (no va a escena hasta T-051b) |

## 1. Encaje con la guía v2.3

- **Paleta: sí, con una reserva.** Papeles en tonos `dy_bone` / `dy_concrete` / `dy_grime` y tinta `dy_soot`; el sello rojo está en la gama de `dy_rust`; sin colores ajenos al sistema. Reserva: el papel del odds_board vira a amarillo-oliva saturado, por encima de la saturación de `dy_bone` `#C9BFAE`; bajarla un 20 % para que no parezca filtro sepia.
- **Neón: color correcto, construcción incorrecta.** Magenta y cian salen de `dy_neon_magenta` y `dy_neon_cyan`, pero el albedo los pinta planos y con halo en caja rectangular. El brillo no es del albedo: va por emisión (`dy_emissive_glyph`).
- **Desgaste: no pasa en la humedad.** Cumple en roturas de borde, dobleces en cruz, tinta gastada, sellos, anotaciones a lápiz y cinta. Falla en las manchas: nubes blandas, de un solo tamaño y opacidad parecida, pasadas por encima de la tinta (en `APUESTAS ABIERTAS` y `NORMAS DEL SÓTANO` parecen filtro de nubes de Photoshop). La humedad real tiene borde duro, cerco y gota. El Productor tiene razón.
- **Tipografía suplente: aceptable como suplente, pendiente de sustituir.** La guía (§B10.1) fija Big Shoulders Stencil, VT323 y Reenie Beanie, con suplentes Stardos Stencil y Share Tech Mono. Miri usó fuentes del sistema (Impact, Bahnschrift Condensed, Courier New Bold, Ink Free): Bahnschrift y Ink Free sirven; Impact no es stencil y Courier New es máquina de oficina, no fósforo. Vale para el decorado en penumbra; no para primer plano. Se sustituye al instalar las fuentes OFL de la guía, sin rehacer maquetación.
- **Texto y tono: muy buenos** (de acuerdo con el Productor). Todo inventado, sin marcas reales.

## 2. Segunda pasada T-051b: qué cambia o añade al plan de Miri

Se mantiene el plan (cercos, goterones, amarilleo, emisión del neón, normales). Cambios y adiciones:

1. **Manchas bajo la tinta, no encima.** Las manchas van en la capa de papel, y la tinta se desgasta aparte por máscara. Hoy las nubes tapan las letras del titular: ilegible donde debe leerse.
2. **Escala y valor variados.** Tres tamaños: velo grande y sutil, manchas medias, motas pequeñas. Un solo tamaño es lo que delata el «nube de Photoshop».
3. **Cercos con borde duro.** Anillo oscuro fino y fractal en el contorno, más claro dentro; el borde se acumula al secar. Sin degradado radial.
4. **Goterones verticales** que nacen del borde superior o de un cerco, con la cabeza más oscura. Que cruzan la tinta y la corren un poco.
5. **Amarilleo desde los bordes y los dobleces** (más viejo donde tocó la pared), no uniforme. Bajar la saturación general (ver §1).
6. **Neón: emisión desde la máscara de los glifos, no desde una caja.** Núcleo claro, borde tenue (`dy_emissive_glyph`), halo difuso circular fuera del cartel. El papel del neón no es negro plano: usar `dy_soot` `#1C1D21` con variación y que el cartel de neón siga siendo papel/plástico sucio.
7. **Roturas que no se comen texto clave.** Reencuadrar: en house_rules la rotura se lleva el «1» y el pie `LEÍDO Y ACEPTADO…`; en neon_ad corta la «R» de ÁMBAR. Mover la rotura o el texto 40–60 px.
8. **Normales:** relieve de pliegue en cruz, borde de rotura con grosor de papel, tinta en micro-relieve mínimo, cinta con escalón. Rugosidad con variación ≥ ±0,15 (húmedo = más brillo, seco = mate), según la guía §A4.
9. **Retoque pequeño en odds_board:** la línea `CASA DEL SOTANO – LOTE 0417` choca con la base del titular; separar 20 px.
10. **Método (por la caída de GIMP en la 051b):** troceado en llamadas pequeñas y probar cada API antes en una capa de prueba, como dice su libreta. No bloquea el criterio.

Criterio de aceptación de la ronda siguiente: a 1 m en juego no se reconoce un patrón repetido en las manchas; el texto de titular y reglas se lee con ΔL\* ≥ 20 sobre cualquier mancha; el halo del neón no deja bordes rectos; la rotura no corta ninguna letra importante.

## 3. Qué no va a escena tal cual

- **`poster_neon_ad`: no.** Halos rectangulares visibles, «R» cortada, albedo plano que a la luz del respiradero se verá como pegatina. Mientras tanto, en la escena se usa otro cartel o se deja el hueco sin cartel hasta T-051b.
- **`poster_odds_board`: sí**, lejos de cámara (≥ 2 m), manchas flojas sobre el titular pero se lee.
- **`poster_house_rules`: sí**, lejos de cámara (≥ 2 m); pierde un numeral y el pie, no bloquea.
