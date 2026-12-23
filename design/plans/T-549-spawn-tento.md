# T-549 — Punto de aparición de Tento (solo lectura, sin ediciones de juego)

Autor: Kenji (game-designer). Origen: hallazgo de Miriam en T-542 (`tools/lib/pipeline/shots/t542_mast_lean_review.gd:64-65`, `T542_FWD`, +3 m por el rumbo).

## 1. Dónde se define el spawn

| Dato | Valor | Fichero:línea |
|---|---|---|
| Posición | x 9,0 / y 0,05 / z 1,0 | `game/data/minesweeper3d/board.json:26-30` (`board.start_position_m`) |
| Celda de inicio | row -1, col 4 (celda de plataforma al sur del tablero) | `board.json:22-25` (`board.start_cell`) |
| Rumbo inicial | sector 0 (norte, hacia el tablero) | `board.json:31` (`board.start_facing_sector`) |
| Lectura | `start_position`, `start_facing_sector` | `game/scripts/core/game_config.gd:104-106` |
| Aplicación | `global_position = config.start_position`, sector, `_visual_deg` | `game/scripts/mole/mole.gd:762-771` (`_on_board_reset`) |
| Muros | `PLACEHOLDER_WallSouth` (centro x 3,4, z 1,1, ancho 9,2) y `PLACEHOLDER_WallSouthEast` (centro x 15,6, z 1,1, ancho 11,2), grosor 0,2; hueco de puerta x 8,0 a 10,0 | `game/scenes/environment/dark_room.tscn:268-276` (mallas), `:142-149` (formas) |
| Dintel y hoja de puerta | dintel x 9, z 1,1, y 9,55; hoja en z 4,4 | `dark_room.tscn:278-285`, `:395-401` |

No hay otro spawn: un solo punto para todas las rondas (el nivel actual es una sola sala 10x10). Los blockouts de `game/scenes/levels/blockout/` no entran en este flujo.

## 2. Diagnóstico geométrico

- Tento nace en x 9, z 1,0. La pared sur ocupa z 1,0 a 1,2 con un hueco de 2 m (x 8 a 10). Tento está **en el plano de la pared**, con losas a 1,0 m a cada lado (su cuerpo mide ~0,6 m de ancho: holgura lateral ~0,7 m por lado).
- Detrás (sur, z>1,2) hay un nicho de 2 m de ancho con la hoja de puerta en z 4,4, a 3,4 m del spawn.
- Cámara por defecto: yaw 0, detrás de Tento (sur), distancia 3,2 m (`board.json:100-102`), brazo con muelle contra capa 256 y margen 0,25 m (`board.json:126-128`, `camera_rig.gd:261-275`). A 3,2 m la cámara cae en z ~4,2 pegada a la hoja: el brazo la acerca al topo.

## 3. ¿Problema real a cámara de juego?

**Sí, moderado.** No es un fallo bloqueante.

- Cámara de espaldas (yaw 0, la de arranque): silueta de espalda legible; el hueco de 2 m es un marco que enmarca a Tento. Problema real: el brazo con muelle se acorta por la hoja de puerta (cámara a ~2,4 m, el mínimo), así que el primer plano va más cerrado de lo normal. Aceptable.
- Cámara girada o de perfil (yaw ±90, que es lo que pidió la captura de Miriam): la losa a 1,0 m del eje hace que el brazo choque y la cámara quede entre 0,75 y 1,0 m de Tento, con el muro llenando medio encuadre. Esto es lo que ella vio.
- Primer movimiento: Tento avanza al norte y sale del plano de la pared en ~0,2 m (a 3 m/s, 0,07 s). El muro deja de molestar enseguida, pero la **primera lectura** (idle de inicio, rumbo, mástil) ocurre justo con la pared al lado.
- Rumbo: sector 0 (norte) es correcto y coherente con el tablero; no hay que cambiarlo. El problema es la posición, no la orientación.

## 4. Ajuste propuesto (implementa gameplay-programmer; yo no edito JSON)

Mantener la celda de inicio (row -1, col 4, z entre 0 y 2). Adelantar a Tento dentro de esa misma celda, sacándolo de la pared hacia el tablero.

| Clave (`board.json`) | Hoy | Propuesto | Efecto |
|---|---|---|---|
| `board.start_position_m.z` | 1,0 | **0,5** | 0,5 m al norte del plano de la pared (cuerpo entero fuera de ella). La celda row 0 empieza en z 0: queda 0,5 m del borde de las losas cubiertas. |
| `board.start_position_m.x` | 9,0 | 9,0 (sin cambio) | Centrado en el hueco. |
| `board.start_facing_sector` | 0 | 0 (sin cambio) | Norte. |
| `board.start_wall_clearance_m` (nueva, informativa) | no existe | **0,5** | Distancia mínima de Tento al muro más cercano en cualquier dirección horizontal al reaparecer. Sirve de umbral para el test. |

Notas de implementación:
- Con z 0,5 la cámara de perfil sigue pudiendo chocar con las losas (lateral 1,0 m, no cambia), pero el muro ya no queda por delante ni tapa la mitad trasera del cuerpo: queda a un lado, fuera de la silueta. Si el CEO quiere perfil limpio también, el siguiente paso es ensanchar el hueco (x 7,5 a 10,5), que es cambio de escena (tech-artist), no de config. **[DECISIÓN PENDIENTE]** solo si el CEO lo pide en la revisión in-game.
- La clave nueva `start_wall_clearance_m` es opcional: si el `gameplay-programmer` no quiere clave nueva, basta el test (abajo) con 0,5 fijo.
- Tras el cambio, `T542_FWD` de `t542_mast_lean_review.gd` pasa a 0 (o se borra el adelanto); es herramienta de Miriam, no se toca aquí.

## 5. Criterios de aceptación

1. `board.start_position_m.z` = 0,5; el juego arranca, 0 errores en el log; reset con R devuelve a Tento al mismo punto con rumbo norte.
2. Test automático: tras `_on_board_reset`, raycast horizontal en 8 direcciones desde Tento (capa 256) con distancia mínima >= 0,5 m **hacia delante y hacia atrás** (rumbo), y no hay muro a menos de 0,5 m hacia delante.
3. La celda `world_to_cell(start_position)` sigue siendo (col 4, row -1) y no solapa ninguna losa cubierta.
4. Captura a cámara de juego (yaw 0, distancia por defecto) y otra de perfil (yaw 90): en la de perfil la silueta completa de Tento (cuerpo y mástil) no queda tapada por el muro. Revisión in-game del CEO.
5. Reentrada: reiniciar 3 veces seguidas no acumula desplazamiento (el reset ya hace `reset_physics_interpolation`, `mole.gd:774`).

## 6. Assets
Ninguno nuevo.

## Riesgos
- No he medido en el editor (prohibido por T-540): la distancia de la cámara al muro y la forma de `Shape_niche_back` (hoja, z 4,4) son por lectura. Confirmar con una captura.
- Dentro del nicho z>1,2 la hoja puede seguir comprimiendo la cámara; no depende del spawn.
