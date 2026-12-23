# T-625 — Lista de piezas · mobiliario_steampunk

Director creativo (Johannes) · 2026-12-22 · T-625.1
Guía: `art/style-guide/mobiliario_steampunk/style-guide.md` (clases §6.1, materiales §7, checklist §9).
Medidas reales en metros, **ancho (X) × fondo (Y) × alto (Z)**, tolerancia ±0,01 m. «H» = héroe (+30 % de
triángulos). «R» = repetida (−30 %). Fuente: `art/source/3d/furniture_steampunk/<estancia>/<nombre>.blend` →
`game/assets/models/furniture_steampunk/<nombre>.glb`.

Prioridad: **A** imprescindible para amueblar una casa creíble · **B** completa la estancia · **C** riqueza.

## Salón y estudio (`study`)

| # | Nombre | Pieza | Medidas (m) | Clase | Madera | Motivo steampunk (función en una frase) | Prio |
|---|---|---|---|---|---|---|---|
| 01 | `desk_pedestal_oak` | **Escritorio de pedestales (piloto)** | 1,40 × 0,75 × 0,76 (+ corona 0,32) | L·H | roble | Cerradura de rueda dentada que bloquea los cajones; tubo neumático de cobre que baja al suelo | A |
| 02 | `chair_office_swivel_oak` | Silla giratoria de despacho | 0,58 × 0,60 × 0,92 (asiento 0,47) | M | roble + cuero negro | Husillo de hierro visible que sube y baja el asiento | A |
| 03 | `armchair_wing_leather` | Sillón orejero | 0,82 × 0,88 × 1,12 (asiento 0,42) | M·H | caoba + cuero oxblood | Tubería calefactora de cobre por dentro del brazo, con manómetro en el frente del brazo | A |
| 04 | `bookcase_glazed_mahogany` | Librería con puertas de vidrio | 1,10 × 0,40 × 2,05 | L | caoba | Cierre de palanca común a las dos puertas, con varillas de latón | B |
| 05 | `cabinet_curiosities_mahogany` | Vitrina-gabinete de curiosidades | 0,95 × 0,45 × 1,85 | L·H | caoba | Bandejas giratorias de vidrio movidas por manivela lateral (un tren de engranajes tras el vidrio) | C |
| 06 | `side_table_round_walnut` | Velador | Ø 0,55 × 0,66 | S | nogal | Ninguno (descanso visual); un cerco de vaso y una quemadura | B |
| 07 | `lamp_desk_brass` | Lámpara de escritorio | 0,22 × 0,30 × 0,48 | S | latón | Brazo articulado con contrapeso; bombilla de filamento desnuda | A |
| 08 | `floor_lamp_gas` | Lámpara de pie de gas | 0,40 × 0,40 × 1,65 | M | hierro + latón | Llave de paso y tubo de gas que baja al suelo; hollín en la pantalla | B |

## Comedor y cocina (`dining`, `kitchen`)

| # | Nombre | Pieza | Medidas (m) | Clase | Madera | Motivo steampunk | Prio |
|---|---|---|---|---|---|---|---|
| 09 | `table_dining_walnut` | Mesa de comedor | 1,80 × 0,90 × 0,77 | L | nogal | Extensible por cremallera y manivela bajo el tablero | A |
| 10 | `chair_dining_walnut` | Silla de comedor (×6) | 0,46 × 0,50 × 0,95 (asiento 0,46) | M·R | nogal + cuero negro | Ninguno o un fleje de hierro remachado en una pata rota | A |
| 11 | `sideboard_oak` | Aparador con calientaplatos | 1,60 × 0,50 × 0,92 | L | roble | Serpentín de cobre en el estante alto que calienta platos, con válvula de volante | B |
| 12 | `stove_kitchen_iron` | Cocina de hierro con caldera | 1,10 × 0,65 × 0,88 (+ tubo 1,20) | L·H | hierro + roble (encimera) | Fogón de carbón con calderín y manómetro; tubo de humo a la pared | A |
| 13 | `worktable_kitchen_oak` | Mesa de trabajo de cocina | 1,30 × 0,70 × 0,88 | L | roble quemado | Rodillo de amasar mecánico atornillado al canto, con manivela | B |
| 14 | `shelf_wall_plates` | Estante de pared | 1,00 × 0,24 × 0,60 | M | roble | Escuadras de hierro remachadas | C |

## Dormitorio (`bedroom`)

| # | Nombre | Pieza | Medidas (m) | Clase | Madera | Motivo steampunk | Prio |
|---|---|---|---|---|---|---|---|
| 15 | `bed_double_mahogany` | Cama de matrimonio | 1,55 × 2,10 × 1,40 (colchón a 0,58) | L·H | caoba + tela | Calentador de cama de tubo de cobre bajo el somier, con grifo al pie | A |
| 16 | `wardrobe_double_oak` | Ropero de dos puertas | 1,20 × 0,60 × 2,10 | L | roble | Cerradura de rueda (pariente de la del piloto) y espejo picado en una puerta | A |
| 17 | `nightstand_oak` | Mesilla | 0,45 × 0,40 × 0,62 | S | roble | Despertador mecánico empotrado en el frente del cajón | A |
| 18 | `chest_drawers_walnut` | Cómoda | 1,00 × 0,50 × 0,95 | M | nogal | Tiradores enrasados de campaña; ninguno técnico | B |
| 19 | `washstand_marble` | Lavabo de pie | 0,90 × 0,48 × 0,80 (+ copete 0,30) | M | roble + mármol `dy_bone` sucio | Depósito de cobre con grifo por gravedad; cal bajo el grifo | C |

## Complementos (`misc`)

| # | Nombre | Pieza | Medidas (m) | Clase | Material | Motivo steampunk | Prio |
|---|---|---|---|---|---|---|---|
| 20 | `radiator_steam_iron` | Radiador de vapor | 0,80 × 0,20 × 0,65 | M·R | hierro pavonado | Válvula de purga que gotea (mancha en el suelo) | A |
| 21 | `trunk_campaign_leather` | Baúl de campaña | 0,90 × 0,50 × 0,50 | M | roble + cuero + latón | Cantoneras y flejes remachados; candado de combinación | B |
| 22 | `gauge_wall_cluster` | Grupo de manómetros de pared | 0,45 × 0,12 × 0,35 | S | latón + cobre | Tres manómetros (Ø 63, 63, 100 mm) unidos por tubería que entra en la pared | B |
| 23 | `coat_stand_iron` | Perchero de pie | 0,50 × 0,50 × 1,85 | M | hierro + roble | Paragüero con bandeja de goteo de cobre | C |

## Orden de producción por lotes

Cada lote se entrega con **una hoja de contacto** (vistas de §9 de la guía) y pasa por la revisión in-game del CEO
antes del siguiente. Ninguna pieza de un lote empieza hasta que el lote anterior está aprobado, **salvo** que el CEO
apruebe el piloto sin notas de material (entonces los lotes 1 y 2 pueden ir en paralelo con Blender sin interfaz).

| Lote | Piezas | Por qué en este orden |
|---|---|---|
| **0 · Piloto** | 01 escritorio + `_library/sp_materials.blend` + `_library/sp_lightrig.blend` | Fija la biblioteca de materiales, el estudio de luz y la cerradura de rueda que reutilizan 16 y 21. Todo lo demás depende de él |
| **1 · Estudio** | 02, 07, 03, 20 | Completa una estancia jugable entera alrededor del piloto; el sillón estrena el cuero y el radiador, el hierro repetido |
| **2 · Comedor y cocina** | 09, 10, 12, 11 | La mesa y la silla repetida prueban el presupuesto «R»; la cocina es el héroe de la estancia |
| **3 · Dormitorio** | 15, 16, 17, 18 | Reutiliza la cerradura (16) y los tiradores (18) ya hechos |
| **4 · Riqueza** | 04, 06, 08, 13, 21, 22 | Piezas B que llenan rincones |
| **5 · Opcional** | 05, 14, 19, 23 | Piezas C; la vitrina (05) solo si hay tiempo para el tren de engranajes bien hecho |

**Reutilización obligatoria entre piezas** (se modelan una vez en `_library/sp_hardware.blend` durante el lote 0 y se
enlazan): tirador de latón, tirador de porcelana, bocallave, remache Ø 6/9/12 mm, tornillo ranurado, manómetro
Ø 63 y Ø 100 mm, codo y racor de cobre de 22 mm, bisagra de libro. Ahorra triángulos de trabajo y asegura que la
casa entera tenga los mismos herrajes.

**Presupuesto de una estancia tipo** (estudio del lote 1, en LOD0): 01 (≤ 15.600) + 02 (≤ 7.000) + 03 (≤ 9.100) +
07 (≤ 3.000) + 20 (≤ 4.900) ≈ 39.600, muy por debajo de los 120.000 de §6.1: queda sitio para el atrezo.
