# T-150 — Textos de Tento a Orox (para gameplay-programmer)

Autora: Julia Jiménez (narrativa). Fecha: 2026-12-15. Modo desarrollo.
Fuente: `design/narrative/minesweeper3d/ui_text.json` v2.3 (ya cambiado). Orox no habla.
D-016 (premisa) sigue pendiente: lo marcado «sí» **no se toca** todavía.

## 1. Lo que hay que aplicar ahora (una pasada)

Las claves no cambian; solo cambian los valores.

| Fichero | Línea | Texto actual | Texto nuevo | Depende de D-016 |
|---|---|---|---|---|
| `game/data/minesweeper3d/ui_text.json` | 19 | `"es": "Tento"` | `"es": "Orox"` | no |
| `game/data/minesweeper3d/ui_text.json` | 20 | `"en": "Tento"` | `"en": "Orox"` | no |
| `game/data/minesweeper3d/ui_text.json` | 22 | context de `character_name` | Copiar el context de la fuente de design | no |
| `game/data/minesweeper3d/ui_text.json` | 234 | `crt_hesitate`: «EL TOPO DUDA» / «THE MOLE HESITATES» | «EL BICHO DUDA» / «THE BUG HESITATES» (ES 13, EN 17; máx. 18) | no |
| `game/data/minesweeper3d/ui_text.json` | 260 | `crt_ticker_11`: «EL TOPO NO ES SOCIO» / «THE MOLE IS NOT A PARTNER» | «EL BICHO NO ES SOCIO» / «THE BUG IS NOT A PARTNER» (ES 20, EN 24; máx. 25) | no |
| `game/scripts/vfx/crt_screens.gd` | 214 | `_tx("crt_hesitate", "EL TOPO DUDA")` | `_tx("crt_hesitate", "EL BICHO DUDA")` | no |

Lo más sencillo es copiar entero `design/narrative/minesweeper3d/ui_text.json` sobre `game/data/minesweeper3d/ui_text.json`: es la copia de siempre, y solo cambian esas tres claves, sus context y `meta` (task y version 2.3).

## 2. Lo que se queda como está hasta D-016 (el jugador lo ve)

| Fichero | Línea | Texto actual | Texto nuevo | Depende de D-016 |
|---|---|---|---|---|
| `game/data/minesweeper3d/ui_text.json` | 169 | `round_title_sub_first`: «EL LOTE 0417» | Pendiente | sí |
| `game/data/minesweeper3d/ui_text.json` | 240 | `crt_debt_lot`: «LOTE 0417» | Pendiente | sí |
| `game/data/minesweeper3d/ui_text.json` | 255, 263, 274 | `crt_ticker_06`, `crt_ticker_14`, `crt_cam_shot7_sub` (0417) | Pendiente | sí |
| `game/data/minesweeper3d/ui_text.json` | 266 | `crt_ticker_17`: «CUOTAS SUJETAS A TOS» (la tos era de Tento) | Pendiente: depende de si Orox tose | sí |
| `game/scripts/vfx/crt_screens.gd` | 328, 499 | `_tx("crt_debt_lot", "LOTE 0417")` | Pendiente | sí |
| `game/scenes/ui/chapter_card.tscn` | 51 | `text = "EL LOTE 0417"` (texto de editor; en juego lo pisa el JSON) | Pendiente | sí |

`chapter_card.tscn` no contiene «Tento» ni «topo». La línea 45 («CAPÍTULO 3») no depende del personaje.

## 3. Coincidencias que no ve el jugador (no tocar en T-150)

La búsqueda de «Tento», «TOPO» y «topo» en `.gd`, `.tscn` y `.json` de `game/` sin `addons/` da 172 líneas. Fuera de las de §1 y §2, todas son:
- **Comentarios y `_note`/`context`** en `board.json`, `cine_shots.json`, `cine_stage.tscn`, `ui_text.json` (l.172, 228, 232, 235, 286) y en scripts de `autoload/`, `board/`, `camera/`, `cine/`, `core/`, `mole/`, `vfx/` y `tests/`. No se ven en pantalla. Si se quiere, se cambian en bloque más adelante, sin prisa.
- **Identificadores técnicos**: `LookdevTento` (`lookdev_tento.gd`), `"Tento_mast"` y `"Tento_game"` (nombres de nodo y malla del glb), `mole_marker_suffix = "_Tento"` y los marcadores `End_*_Tento` de `cine_stage.tscn`, los players `TentoPant`/`TentoCough` (`audio.gd`) y `test_tento_voice_audio.gd`. **No renombrar**: dependen de los glb, de las escenas y de los tests. Esto lo deciden ingeniería y arte cuando entre el modelo de Orox.
- En `addons/godot_ai/` solo aparecen «topology»: son falsos positivos.

## 4. Por qué «bicho»

La sala de apuestas no llama al protagonista por su nombre: lo cosifica. «Bicho» lo hace igual de pequeño y despreciable que «topo», sirve con cualquier premisa de D-016 y no da pistas de si es orgánico. En inglés, *bug* también significa «fallo», lo que encaja con el píxel quemado del ojo (ficha `characters/orox.md`, «Imperfección obligatoria»). La longitud es la del original, así que cabe en la CRT sin tocar el tamaño de fuente.
