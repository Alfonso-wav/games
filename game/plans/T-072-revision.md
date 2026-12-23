# T-072 Revisión T-049y (Junior, lead-programmer)

Veredicto: **Aprobado con cambios menores** (ningún bloqueante). Tests headless: 147/147, 0 fallos (suite cine_end incluida).
Los ERROR de studio_core en el log son esperados (tests de JSON inválido).

## Comprobado y correcto
- `is_cine` vuelve a false en todas las salidas: `abort()`, `_finish()` y `_exit_tree` pasan por `_release()` (end_director.gd:349-368).
- Orden de R: `_input` del director (hijo) corre antes que `Main._process`; aborta sin consumir y Main reinicia en el mismo frame (main.gd:60-62).
- Acúfeno: una sola vez; `_play` lo salta si `Audio.plays_defeat_tinnitus()` (end_director.gd:277) y la tarjeta se lanza con `with_sfx=false` (:149).
  Sello/lápiz solo por la tabla. Sin doble sonido.
- Nodos/Tween al abortar: loops se sueltan con tween `then_free` (0.1 s); pool se detiene; overlay oculto. No hay fugas persistentes.
  `_exit_tree` libera con el nodo.
- Claves leídas: todas existen en `cine_shots.json` de defeat/victory; las no consumidas son solo informativas (ver ARCHITECTURE §14.2).
  `Events.game_lost(Vector2i)`, `game_won(float)`, `board_reset`, `Audio.BUS_SFX`, `MoleAnimator.REQUIRED_CLIPS` existen. Sin L-081/L-082.

## Hallazgos
| # | Grav. | Dónde | Detalle | Arreglo |
|---|---|---|---|---|
| 1 | Media | cine_end_block.gd:133 | `sort_custom` no es estable. Eventos con el mismo `t` (loop + loop_stop con `loop_fade_out_s`, :122-123; stop y loop a igual t) pueden invertirse: `loop_stop` antes de `loop` deja un bucle sonando para siempre. | Ordenar por `(t, índice de inserción)` o añadir clave `seq` al evento. |
| 2 | Baja | end_director.gd:108 | `play()` sin guarda `is_playing`: un segundo `play` guardaría `EndCamera` como `_prev_camera` y al soltar no volvería la cámara de juego. | `if is_playing: return` al inicio. |
| 3 | Baja | end_director.gd:285-294 | Con el pool lleno se pisa `_pool[0]`; si ahí había un sonido con cola, `_by_name` lo apunta y su `stop` cortaría el sonido nuevo. | Limpiar `_by_name` de ese reproductor al reutilizarlo; o pool mayor. |
| 4 | Baja | end_director.gd:111-113 | Si falta un bloque, `deferred=false` queda para siempre (afecta al otro final). | Poner `deferred` según `_blocks.has(...)` en cada `play`. |
| 5 | Baja | end_director.gd:98-100 | Lambdas conectadas a `Events` sin desconectar en `_exit_tree`. Godot las limpia al liberar el nodo; sin impacto real. | Usar métodos con nombre por limpieza. |
| 6 | Info | tests/core/test_cine_end.gd | 7 tests, solo del bloque puro; sin test de `abort()`/`is_cine`. El director no existe en headless. | Test que instancie `CineEndDirector` a mano, llame `play`/`abort` y compruebe `is_cine == false`. |
| 7 | Info | cine_shots.json defeat 2,5 / victory 5 | `lights:false` y `text_pick` no se consumen (planos negros; el mensaje lo pone el HUD). Sin efecto visible. | Documentado en §14.2. |

Deuda para el cierre de hito, no bloquea modo desarrollo.
