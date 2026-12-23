# T-442 — Eventos de la lata 0417 en la primera victoria de Tento

**Autor:** Kenji (game-designer), 2026-12-18. **Implementa:** gameplay-programmer, un solo encargo, cuando acaben T-391 (modelo) y T-440 (foley).
**Identidad:** `studio/IDENTIDAD.md`. La lata es la deuda hecha objeto: pocos sonidos, secos, con peso; nada de cartoon. Estilo del modelo fijado por `art/briefs/T-391-can_0417.md`.
**Manda:** `T-003-core.md` §T.5 (la lata llega abierta y vacía, se para a 0,35 m de Tento y 0,75 m de alto, golpe metálico en t = 2,6 s, sube en t = 3,1 s, Tento no la toca). Esta spec **no cambia ningún tiempo** de §T.5; solo añade lo que la lata hace y suena entre medias.
**Código que cambia:** `game/scripts/mole/tento_can_scene.gd` (nodo `TentoCanScene`, creado en `mole.gd:177`) y `game/scripts/autoload/audio.gd` (junto a `play_tento_can_drop`, línea ~1112). No hay clip de animación: la lata se mueve por código (la bajada y la subida ya son lerp en `step()`).

## 1. Estado actual (leído en el código, no supuesto)

- `step(delta)` acumula `_t` y recorre `WAIT → DESCEND → HOLD → ASCEND → DONE`.
- `_deliver_start_s = 1.2` (spawn del gancho), `_descend_s = 1.4`, `_pay_at_s = 2.6`, `_ascend_at_s = 3.1`, `_ascend_s = 1.0` (datos en `orox.json › chip`).
- Señales existentes: `can_paid` (t = 2,6, ya emite y suena `Audio.play_tento_can_drop()`: claves `tento_can_drop_01/02`, `-6 dB`) y `sequence_done` (t = 4,1).
- No existe señal en el spawn ni en el inicio de la subida. El balanceo de bajada ya existe (`rotation.z = sway · (1−u) · sin(2·TAU·u)`, 4°) y se aplica al nodo entero.
- La lata es `Can0417`, hijo de `PawnHook`, con `can_real_slot_local` y `can_real_scale = 1.0`. Con T-391 el glb trae la malla y el Empty `can_0417_grip`.
- `_play(player)` reproduce un `AudioStreamRandomizer` creado con `_build_randomizer(nombre, clips, db)` (`PLAYBACK_RANDOM_NO_REPEATS`): **la variación aleatoria ya viene resuelta** al registrar 2–3 clips por clave.

## 2. Línea de tiempo (t desde `start()`, primera victoria)

| # | t (s) | Momento | Qué lo dispara | Sonido | Se ve |
|---|---|---|---|---|---|
| E1 | 1,2 | La lata entra en cuadro colgada del gancho | **Nueva** señal `can_hook_spawned`, emitida en `_spawn_hook()` | `can_0417_rattle`, **−14 dB rel.**, una sola vez, apagado (solo se oye la lata *arriba*, aún en la oscuridad). **T-450:** se corta con fade de 60 ms en `_t = 2,55` (ver §3b), para que el golpe de E3 llegue sobre silencio | El gancho baja con el balanceo ya existente (nodo `Can0417` entero, `rotation.z`, péndulo simétrico ±4° que decae a 0, 2 oscilaciones; sin signo propio; `rotation.y` = 0) |
| E2 | 1,2 → 2,6 | Bajada | `stage == DESCEND` (ya existe) | Ninguno. Silencio deliberado, solo cable y polea del resto del cine | La lata sigue el balanceo del nodo. Sin movimiento propio |
| E3 | **2,6** | Se para: golpe de lata y cobro | `can_paid` (**existe**) | `tento_can_drop` **no cambia** (0 dB rel., referencia). **Añadir en el mismo frame** `can_0417_set_down`, **−6 dB rel.**: el asa tocando la garganta del gancho al detenerse | Frame 0: parada seca. Empieza el balanceo de reposo (E4) |
| E4 | 2,6 → 3,2 | Balanceo de reposo sobre el gancho | Nuevo estado interno en `step()` (no un estado nuevo del enum): `_settle_t` desde `paid = true` | Ninguno propio | La lata oscila alrededor de `can_0417_grip`: cabeceo en `Can0417.rotation.x` (eje X local), simétrico **±3°** (sin signo propio, sube y baja la boca alternando), 2,0 Hz, amortiguación ζ = 0,25, dura 0,6 s. Reutilizar `FlagThrowMath.wobble_deg(t, deg, hz, zeta, dur)` (ya usada en `mole.gd:1039`) |
| E5 | 2,6 + 0,14 | La tapa cede con el vaivén | Marca de tiempo en `step()`: `_t >= _pay_at_s + 0,14` | `can_0417_lid_creak`, **−10 dB rel.**, una vez | Si la tapa es nodo propio (ver §5): el nodo `can_0417_lid` (pivote en la bisagra, detrás de la lata, −Z Godot; ya abierto 96,9° en el glb) anima `rotation.x` desde su valor de reposo hasta **−6° respecto al reposo** (signo negativo = abre más: la tapa sube y se aleja de la boca, sentido visual «sigue abriéndose») y vuelve al reposo, en 0,35 s. **Relación pose base / gesto:** la pose base (reposo) es la tapa ya abierta **96,9°** en el glb (absoluto, ~97°); el gesto es un **delta de −6°** sobre ese reposo, así que el pico es ≈ **102,9°** de apertura y vuelve a 96,9°. «Cerrar la tapa» = **+97°** sobre X desde el reposo (prohibido en el gesto). **Nunca `rotation.x` positivo:** cierra la tapa (+97° la deja sobre la boca). Si no hay nodo de tapa, solo el balanceo de E4 |
| E6 | **3,1** | El gancho tira hacia arriba | **Nueva** señal `can_lift_started`, emitida al pasar a `Stage.ASCEND` | `can_0417_rattle`, **−8 dB rel.**: la lata vacía sacudida por el tirón | Subida existente (ease-in `u²`). Un tirón: la lata cabecea **−4°** en `Can0417.rotation.x` (eje X local; en Godot, con la lata mirando a −Z, X negativo baja el lado −Z y sube el lado +Z; código: `deg -= can_lift_tilt_deg·sin(u·π)`, `can_lift_tilt_deg` = 4,0) durante 0,2 s y vuelve a 0. Intención visual «hacia atrás de Tento»: **[A verificar en juego]** que el lado −Z de la lata sea el que cae hacia el hueco del gancho y no hacia Tento; si no, cambiar el signo en el `@export`, no la spec |
| E7 | 3,1 → 4,1 | Sale de cuadro | `stage == ASCEND` | Ninguno | Desaparece en la oscuridad. A t = 4,1 `sequence_done` y se libera el gancho |

Cuatro eventos de sonido en total (E1, E3, E5, E6). Más sería ruido: cada golpe de metal tiene que importar (Little Nightmares: cada objeto suena poco y suena mucho). Todos los dB «rel.» son relativos al **`tento_can_drop_db` actual (−6 dB)**; es decir, el valor absoluto de cada reproductor es `tento_can_drop_db + rel`.

Valores de arranque; los ajusta el CEO en la revisión in-game. Los dB y tiempos de E5/E6 van como `@export` en `TentoCanScene` o claves en `orox.json › chip` (`can_creak_delay_s`, `can_lift_tilt_deg`, `can_settle_deg`, `can_settle_hz`, `can_settle_zeta`, `can_settle_s`), no escritos a fuego en el código.

## 3. Claves de sonido (T-440, ya en curso)

| Clave | Variaciones | Reproductor en `audio.gd` | `volume_db` (rel. a can_drop) | Usado en |
|---|---|---|---|---|
| `can_0417_rattle` | 3 clips (T-440) | `_tento_can_rattle` | E1: −14, E6: −8 (**dos funciones**, mismo clip, volumen distinto, ver abajo) | E1, E6 |
| `can_0417_set_down` | 3 clips (T-440) | `_tento_can_set_down` | −6 (+ offset por variación, §3a) | E3 |
| `can_0417_lid_creak` | 3 clips (T-440) | `_tento_can_lid_creak` | −10 (+ offset por variación, §3a) | E5 |

- **Nombres reales (T-440, verificados en disco con su `.import`):** `res://assets/audio/sfx/can_0417_rattle_01.ogg`, `_02`, `_03`; `can_0417_set_down_01.ogg`, `_02`, `_03`; `can_0417_lid_creak_01.ogg`, `_02`, `_03`. Nueve OGG, 3 por clave. Ya no hay «2–3 clips»: son 3.
- Elección de variación **en código** (cambia respecto a la versión anterior, que usaba `AudioStreamRandomizer`): el randomizer no admite volumen por clip, y hay offsets por variación (§3a). Cada función de `audio.gd` guarda un `Array[AudioStream]` y elige `idx` con un `RandomNumberGenerator`, **sin repetir el anterior** (`idx != last_idx`), y deja `last_*_clip` (índice) para el test A3. Sin pitch ni volumen aleatorio. Un fichero ausente se salta (tolerante, como pide T-444).
- Funciones nuevas en `audio.gd`: `play_can_rattle(db_rel: float)` (fija `volume_db = tento_can_drop_db + db_rel` y reproduce), `play_can_set_down()`, `play_can_lid_creak()`. Cada una suma un contador `*_plays` como hace `tento_can_drop_plays`.
- ~~Un solo reproductor para `rattle`~~ **(T-450)** dos reproductores, uno por evento (§3b): `play_can_rattle(db_rel)` elige el reproductor según `db_rel`/parámetro `lift: bool`; `fade_can_rattle_hook(s)` solo toca el de E1.
- **Niveles:** referencia T-436: `whoosh` −19,9 LUFS. `rattle` y `lid_creak` por debajo de `tento_can_drop` (pico OGG ≤ −1 dBFS, como el resto). No pasa de `tento_can_drop` ningún clip nuevo.

### 3a. Offsets de nivel por variación (T-450, propuesta de Alfonso en T-440)

T-440 no usó limitador (para no aplastar el transitorio), así que algunos clips quedan 2–5 LU por debajo del whoosh. Se compensa en el reproductor. Valor efectivo: `volume_db = tento_can_drop_db + rel_del_evento + offset_variación`.

| Clip | LUFS (T-440) | Offset | Efectivo rel. a `tento_can_drop` |
|---|---|---|---|
| `lid_creak_01/02/03` | −23,1 / −25,0 / −24,4 | **+3 dB** los tres | −10 + 3 = **−7** |
| `set_down_01` | −22,7 | **+2 dB** | −6 + 2 = **−4** |
| `set_down_02` | −20,2 | 0 (ya llega) | −6 |
| `set_down_03` | −22,0 | **+2 dB** | −4 |
| `rattle_01/02/03` | −23,4 / −19,9 / −21,1 | 0 (sin propuesta) | E1 −14, E6 −8 |

- Van como `@export var can_clip_offset_db: Dictionary` en `audio.gd` (o un `Array[float]` por clave: `can_lid_creak_offset_db = [3.0, 3.0, 3.0]`, `can_set_down_offset_db = [2.0, 0.0, 2.0]`, `can_rattle_offset_db = [0.0, 0.0, 0.0]`), editables por el CEO en la revisión in-game. Longitud = nº de clips; si falta un valor, 0.
- Los offsets **no rompen A4**: el absoluto máximo es `−6 + (−4) = −10 dB` de bus; el pico OGG (−1,4 dBTP) queda 8 dB por debajo de 0 dBFS. `set_down` sigue ≤ `tento_can_drop`. `lid_creak` queda 7 dB por debajo (≥ 4, cumple) y el `rattle` de E6 (−8) queda 1 dB por debajo del crujido: se acepta, el tirón del gancho debe oírse como el golpe de E6, no la tapa. **[DECISIÓN PENDIENTE, CEO de oído]** si el crujido tapa el traqueteo, bajar el offset de `lid_creak` a +1.
- `rattle` tiene 3,5 LU de diferencia entre `_02` (−19,9, el más denso) y `_01` (−23,4). Sin offset de partida; queda exportado por si el CEO lo nota.

### 3b. Duraciones medidas (T-440) y choques con los tiempos de §2 (T-450)

Medidas: `rattle_01/02/03` = 1,7 / 1,8 / 1,4 s; `set_down_*` = 0,35 s (contenido audible hasta 0,15–0,19 s; `_02` tiene un tic a 0,25 s); `lid_creak_01/02/03` = 0,6 / 0,9 / 1,1 s (`_01` con el chirrido a ~0,15 s del clip). Ningún clip se corta antes de su duración: no hay cola larga que recortar, así que el «recorte con `play(from)`» de la versión anterior **ya no hace falta**.

| Evento | Empieza | Peor caso termina | Choca con | Veredicto y ajuste |
|---|---|---|---|---|
| E1 rattle | 1,2 | **3,0** (`_02`, 1,8 s); 2,9 (`_01`); 2,6 (`_03`) | Pisa E3 (2,6) y E5 (2,74) en `_01` y `_02`. Con `_02`, el más sonoro, el traqueteo seguiría *debajo* del golpe | **Choca.** Ajuste: `Audio.fade_can_rattle_hook(0.06)` marcado en `_t >= 2,55` (nuevo latch `EV_HOOK_CUT`, bit propio en `_fired`, por umbral y una sola vez; `reset()` ya corta todo). El golpe de E3 llega sobre 50 ms de silencio, que además le da peso. E1 suena así 1,35 s en vez de 1,8. Solo 0,1 s separan el final máximo (3,0) de E6 (3,1): con el corte a 2,55 ni eso importa |
| E3 set_down | 2,6 | 2,95 | Con E5 (2,74): 0,21 s de solape | **No choca.** El contenido audible de `_01`/`_03` acaba a 0,15–0,19 s (2,75–2,79) y el crujido arranca ~0,15 s tras su inicio en `_01`. En `_02` el tic de 0,25 s (2,85) queda bajo el crujido. **E5 se queda en `+0,14`; no pasa a `+0,22`.** Todo suena como un solo gesto: golpe, la tapa cede |
| E5 lid_creak | 2,74 | 3,34 (`_01`), 3,64 (`_02`), **3,84** (`_03`) | Pisa E6 (3,1) hasta 0,74 s | **Solape aceptado**, es físico: el tirón cabecea la lata (`Can0417.rotation.x` −4°) mientras la tapa aún cede. Reproductores distintos, sin corte. El mismo reproductor de rattle no interviene. Si el CEO lo oye turbio, ajuste ya previsto: `can_creak_delay_s` a 0,10 o bajar el offset (§3a) |
| E6 rattle | 3,1 | **4,5 a 4,9** | `sequence_done` en 4,1 y liberación del gancho (`hook.queue_free()`, sin `stop` de audio) | **Cola de 0,4–0,8 s con la lata ya fuera de cuadro.** Se acepta: es la cola de un traqueteo que se apaga en la oscuridad (los `ticks` ya decaen en los clips). **No** cortar en `sequence_done`; solo `reset()` corta. Comprobar que ningún sonido de la secuencia siguiente (cine, UI) se pise con esos 0,8 s; si pasa, se avisa |
| E1 y E6 mismo reproductor | 1,2 / 3,1 | — | Con el corte de 2,55 no solapan (0,55 s de margen); sin corte, 0,1 s | **Dos reproductores** (`_tento_can_rattle_hook` y `_tento_can_rattle_lift`) en vez de uno, para que el fade/corte de E1 nunca toque E6 y el contador de A1 sea por reproductor |

## 4. Reentrada y repetición (D-024b)

Reglas, y los tests que las comprueban:

1. **Primera victoria únicamente.** `start()` ya devuelve `false` si `KEY_CHIP_SHOWN` está activa: en la segunda victoria no baja el gancho y **no suena ningún clip de esta spec** (0 de E1–E6).
2. **Cada evento dispara una sola vez por `start()`.** Máscara `_fired: int` (un bit por evento E1, E3, E5, E6) que se comprueba antes de disparar. Un `delta` grande (salto de frame) no puede dispararlos dos veces ni saltárselos: las condiciones son `_t >= umbral and not fired`, nunca `==`. Si un frame cruza varios umbrales, los eventos se disparan en orden E1 → E3 → E5 → E6.
3. **`reset()` limpia todo:** `_fired = 0`, `_settle_t = 0`, rotación de la lata y de la tapa a la pose de reposo, y **corta el sonido en curso** (`Audio.stop_tento_can_sfx()`, nuevo: `stop()` en los tres reproductores nuevos y en `_tento_can_drop`). Ya lo llaman `Events.board_reset` y `mine_exploded`: R durante la bajada, el cobro o la subida deja la sala en silencio y sin gancho.
4. **Sin `Timer` ni `create_timer` para E5 y el tirón de E6.** Van con el `_t` de `step()`, igual que el resto: un `Timer` sobreviviría a `reset()` y sonaría un crujido de tapa con la sala ya vacía.
5. **Ganar → R → perder → R → ganar:** como el progreso `KEY_CHIP_SHOWN` ya está consumido, la segunda victoria no repite nada. Si el test limpia esa marca (como hace `test_flag_throw`/tests de `TentoCanScene`), el segundo `start()` repite los 4 sonidos exactamente una vez cada uno: contadores `+1` por reproductor, no `+2`.
6. **Morir a mitad (`mine_exploded`) tras E1:** `reset()` corta el sonido de E1 y no se oyen E3/E5/E6.

## 5. Dependencias de las medidas de Paco (T-391): **a confirmar**

| Dato | Valor del brief | Qué cambia en esta spec |
|---|---|---|
| Z de `can_0417_grip` | 0,170–0,178 (**a confirmar** en el informe de Paco) | Eje del balanceo de E4/E6 = posición del Empty `can_0417_grip` dentro del nodo `Can0417` (el pivote de giro). Si Miriam lo dejó en `can_real_slot_local.y = −0,462`, el eje del giro está 0,174 sobre la base de la lata, es decir en `y = −0,288` en local del gancho |
| ¿Tapa como nodo separado? | El brief permite «malla única o hijos `can_0417_*`» y `max_materials = 1` | **A confirmar.** Si Paco entrega `can_0417_lid` con su origen en la bisagra (+Y de Blender, `−Z` en Godot): E5 anima `rotation.x` −6° (abre más; ver E5, §2). Si es malla única: E5 queda **solo sonido** y el criterio visual de E5 no aplica |
| Tapa abierta 95–100° | Fijo por `prop_check` | Medido en T-391/T-485: abierta 96,9°. `rotation.x` negativo abre más (máximo −6°); **`rotation.x` positivo cierra la tapa, prohibido** |
| Cara de «0417» | −Y de Blender = +Z en Godot, hacia Tento | Los giros de E4/E6 son sobre el eje X local (cabeceo), nunca sobre Y: la etiqueta no deja de mirar al jugador |
| Triángulos 600–900 | — | Sin efecto |
| Posición del Empty respecto al glb | — | Si `can_0417_grip` no existe en el glb, caer a `Can0417.position` y avisarlo en el informe |

Si Paco entrega la lata con un nodo de tapa distinto, el programador usa `find_child("can_0417_lid", true, false)` y, si no lo encuentra, no hace nada y deja la marca E5 solo como sonido. No falla.

## 6. Lo que se ve, resumido

- Lata abierta, **vacía**, colgada del alambre por `can_0417_grip` de la garganta del gancho. Con la luz de la bombilla L1 (#FFB46B) solo brilla el barniz interior y el filo de la tapa.
- Movimiento de cuerpo: balanceo de bajada (existe), **±3° simétricos** tras la parada (E4), **tirón de −4°** al subir (E6). Todos son cabeceos en `Can0417.rotation.x` (eje X local), el balanceo de bajada es `rotation.z` ±4°; sin rotar la etiqueta.
- La tapa (si es nodo propio) cede −6° en `can_0417_lid.rotation.x` (delta sobre el reposo de 96,9°: abre 6° más, pico ≈ 102,9°, y vuelve) tras la parada (E5).
- Nunca aparece nada dentro de la lata. Tento no se mueve por esto.

## 7. Criterios de aceptación (revisión in-game del CEO)

| # | Criterio | Cómo se mide |
|---|---|---|
| A1 | En la primera victoria suenan **exactamente 4 eventos nuevos** (E1, E3, E5, E6) además del `tento_can_drop` existente, en este orden y con este tiempo desde `start()`: 1,2 ± 1 f, 2,6 ± 1 f, 2,74 ± 2 f, 3,1 ± 1 f (60 fps) | Contadores `tento_can_rattle_plays == 2`, `tento_can_set_down_plays == 1`, `tento_can_lid_creak_plays == 1`; marca de tiempo en el log del test |
| A2 | `can_paid` y `tento_can_drop_plays` siguen en 1 por victoria y t = 2,6 ± 1 f (sin cambio de §T.5) | Contadores y señal |
| A3 | Ningún clip sale dos veces seguidos en una misma clave (3 variaciones, `idx != last_idx`); `volume_db` aplicado = `tento_can_drop_db + rel + offset[idx]` | Reproducir 6 veces la victoria con el progreso reseteado y registrar `last_*_clip` y `volume_db` |
| A4 | Niveles (con offsets de §3a): `set_down` ≤ `tento_can_drop` (efectivo −4 o −6); `lid_creak` efectivo −7 y `rattle` −14/−8, todos ≥ 4 dB por debajo salvo `set_down`; ningún pico > −1 dBFS | Medida de T-440/T-436; lo juzga el CEO de oído |
| A13 | E1 se corta en 2,55 ± 1 f (fade 60 ms): a t = 2,6 el reproductor de E1 no suena; E6 no se ve afectado | `is_playing()` del reproductor de E1 en t = 2,6 y contadores de E6 |
| A5 | El balanceo de reposo dura ≤ 0,6 s y la amplitud no pasa de 3° | `abs(Can0417.rotation.x)` en el log (cabeceo X local; el `rotation.z` del balanceo de bajada ya es 0) |
| A6 | La etiqueta «0417» no gira sobre Y en ningún momento (el eje de giro es X local) | Comprobar `rotation.y == 0` del nodo `Can0417` por frame |
| A7 | Segunda victoria sin limpiar el progreso: **0** eventos de la lista, ningún gancho | Contadores sin cambio |
| A8 | R en t = 0,5 / 2,0 / 2,7 / 3,3 s: el sonido se corta en el mismo frame, no queda gancho, lata ni sonido de lata posterior (ni E5 ni E6 aparecen después del reset) | Contadores estables y ningún hijo `PawnHook` |
| A9 | Ciclo ganar → R → perder → R → ganar (con la marca borrada solo en el test): 0 errores en el log y contadores `+1` por victoria, nunca `+2` | Log de Godot y contadores |
| A10 | Salto de frame de 0,5 s en medio de la secuencia: los eventos pendientes disparan una vez cada uno y en orden | Test con `step(0.5)` repetido |
| A11 | Con la lata real (T-391) no hay dos latas en cuadro (el gancho no trae `can_lid` propio ni lata propia) | Capturas del gancho a t = 2,7 s |
| A12 | Revisión in-game del CEO: el cobro «pesa» (parada + `set_down` leídos como un solo golpe), la subida se lee como «la casa se la lleva vacía» | Hoja de contacto o 1–3 capturas (t = 2,0 / 2,7 / 3,4 s) |

## 8. Assets

Ya en curso: modelo `can_0417.glb` (T-391, Paco), etiqueta (T-433), foley `can_0417_lid_creak`, `can_0417_rattle` y `can_0417_set_down` (T-440). Ningún asset nuevo pedido por esta spec.

## 10. Cambios T-450 (para Fernando, T-444; Kenji, 2026-12-18)

Lee esto antes de dar T-444 por cerrado. Si ya cableaste con `AudioStreamRandomizer` y un solo reproductor de rattle, son estos retoques (todo en `audio.gd` y `tento_can_scene.gd`; no cambia ningún tiempo de §T.5):

1. **Nombres:** los 9 OGG existen con `.import` en `game/assets/audio/sfx/`: `can_0417_rattle_01..03`, `can_0417_set_down_01..03`, `can_0417_lid_creak_01..03`. Tres clips por clave, no 2–3.
2. **Variación en código, no con `AudioStreamRandomizer`:** `Array[AudioStream]` + `idx` sin repetir el anterior + `last_*_clip`. Motivo: offset de volumen por clip (§3a).
3. **Offsets `@export`:** `lid_creak = [3, 3, 3]`, `set_down = [2, 0, 2]`, `rattle = [0, 0, 0]` dB, sumados a `tento_can_drop_db + rel`. El CEO los ajusta en la revisión.
4. **Dos reproductores de rattle** (`hook` para E1, `lift` para E6) y **fade de 60 ms del de E1 en `_t >= 2,55`**: nuevo bit `EV_HOOK_CUT` en `_fired`, mismas reglas (umbral `>=`, una vez, orden E1 → HOOK_CUT → E3 → E5 → E6 si un frame cruza varios). Sin `Timer`. `stop_tento_can_sfx()` debe parar también el reproductor nuevo y cancelar el fade.
5. **Lo que NO cambia:** E5 sigue en `_pay_at_s + 0,14` (el solape con `set_down` no es problema); E6 sigue en 3,1; la cola de E6 (hasta 4,9 s) **no** se corta en `sequence_done`.
6. **Test nuevo A13** (E1 callado en 2,6) y A3 con `volume_db`. Los contadores de A1 siguen: `rattle_plays == 2` (suma de ambos reproductores), `set_down_plays == 1`, `lid_creak_plays == 1`.
7. Si ya cerraste T-444 sin esto, es un retoque de Sonnet de ~10 llamadas, sin spec nueva.

## 9. Decisiones y huecos

- **[DECISIÓN PENDIENTE]** (menor, la toma el CEO en la revisión): `set_down` ¿acompaña al `tento_can_drop` en el frame 0 (propuesta) o se queda como cola 0,14 s después? Se parte de frame 0 + `can_drop` como golpe principal.
- **a confirmar** con T-391 (Paco): Z del grip, tapa como nodo propio y su pivote (§5).
- ~~a confirmar con T-440~~ **cerrado en T-450:** duraciones y solapes en §3b, offsets en §3a.
- **Fuera de alcance:** el plano `Shot02_Can` de la cinemática (`cine_stage.tscn`) y su vapor. La spec solo cubre la lata del gancho en la primera victoria.
- **Cableado (para el gancho de integración):** pasos `1)` señales `can_hook_spawned` / `can_lift_started` y marcas `_t`; `2)` funciones y reproductores en `audio.gd`; `3)` `reset()` + `stop`; `4)` test de `step()` con los contadores de A1–A10 (`model: sonnet` según D-040).

## Nota de cambio — 2026-12-18 (T-485, Kenji)

E5 decía «+6° hacia fuera» y «no hacia atrás» a la vez. Datos de T-391 (Paco): pivote de `can_0417_lid` en la bisagra (−Z Godot), geometría ya abierta 96,9°; en Godot `rotation.x` negativo abre más y positivo cierra (+97° = tapa sobre la boca). Regla fijada: E5 anima `rotation.x` **−6°** respecto al reposo y vuelve; nunca positivo. Corregidas §2 (E5), §5 (dos filas) y §6. En el `@export` `can_lid_open_deg` el valor correcto es **−6**.
