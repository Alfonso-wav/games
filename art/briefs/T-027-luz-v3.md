# Brief T-027 fase 6 — Luz v3 «foto de maqueta», prioridad al realismo

Para: Miriam (tech-artist) · De: Carla Banks (directora de arte) · Guía: `art/style-guide/minesweeper3d/style-guide.md` **v1.8, §6.3**
Decisión del CEO: D-001 «A: prioridad al realismo».

## Qué es y qué cambia
La luz ya puede variar los colores, como en una foto real. Se acabaron las tolerancias de paleta y
el contraste mínimo por valor entre losas: eso te obligó en la v2 a ir a Linear y bajar el sol, y
la vista de juego se quedó en «casi como antes». Ahora solo bloquean **F1** (números legibles) y
**F2** (abierta y tapada distinguibles), más R7 (quemados/negros), R10 (resaltado) y R11 (GPU).

## Recupera de la v1
- **Tonemap Filmic**, `tonemap_white` 6,0, exposición 1,0 (se puede mover entre 0,8 y 1,3).
  Si quieres probar AgX, se permite: elige el que en `02` se vea más foto cumpliendo F1 y F2.
- **Clave fuerte: `light_energy` 1,9** de partida, `#FFEFD9`, rumbo 240°, elevación 40°,
  `angular_distance` 3°.
- `halo_gain` / `display_gain` recalibrados para Filmic contra **F1**, no contra el HEX.

## Mantén de la v2
- Capa «hero»: relleno y contra solo sobre Tento, banderas y minas (`light_cull_mask = 2`).
- Materiales v1.7: losa tapada 0,60 / 0,35, mesa 0,55 / 0,4, Rim spec 0,3.
- `diorama_top` sin proyectar sombra (los anillos).
- Bandera legible en `02`.

## Cambia respecto a la v2
- **Fuera Linear.** Contraste de `Environment.adjustment` permitido como gradación de foto
  (1,0–1,15; saturación 0,9–1,1), no como muleta de un tonemap.
- **Ambiente mezclado:** Sky + `ambient_light_color` `#E6EBF2` con `sky_contribution` 0,3–0,6.
  Sombra sobre losa abierta al **25–40 %** de la iluminada (más profunda que antes).
- **DOF en la vista de juego:** foco lejano justo detrás del bordillo del fondo; el tablero
  entero nítido (§6.3.6).
- `ssao_light_affect` hasta 0,30 si hace falta para R1.
- **Mesa: corrige el albedo a `#C49A6C`** (`pal_table` desde la v1.4). En la v2 pusiste
  `#A8784E`, que es el valor antiguo. El albedo sigue mandando aunque la luz lo varíe.

## Capturas y cómo se juzga
Carpeta `game/tests/captures/T-027/v3/`, 1280 × 720, misma cámara y semilla:
`01_start`, **`02_board_full`**, **`02b_board_yaw90`** (nueva: vista de juego con `Yaw` +90°),
`03_tento_close`, `04b_tento_front`, `05_defeat`, `07_tento_34`, `08_stick_shadow`.
Añade una lámina `v3/compare_02.png` con `02` de before, v1 (`after_02`), v2 y v3 lado a lado.

**Se juzga sobre todo en `02`.** Orden de la revisión: F1 y F2 en `02` → J con la lámina
`compare_02` → R2, R3, R4 (con `02b`) y R8 en `02` → el resto en los primeros planos.
Para aprobar, `02` v3 tiene que verse **más foto que la v1** y no menos legible que la v2.
Primeros planos bonitos con `02` plana = rechazo.

Mide con `tools/lib/pipeline/measure_lighting.py` (añade F1, F2, R3 y R5 si no los tiene) y entrega
la tabla F1–F2, R1–R11 con valores en `game/plans/T-027-luz.md`, sección «Tercera vuelta».

## Criterios de aceptación
1. F1, F2, R7, R10 y R11 pasan con valores medidos.
2. R1–R6, R8 y R9 medidos y anotados (los firma la directora de arte).
3. J: la lámina `compare_02` muestra una mejora clara de realismo sobre la v1.
4. Ningún HEX de paleta cambiado para compensar la luz.
