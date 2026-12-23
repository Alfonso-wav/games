# T-003 — Spec del núcleo de «Sondeo»: reglas, controles y datos (MVP)

**Versión 2.13 (2026-12-18).** Registro de versiones recientes (detalle en §T.8.6; sin cambios de valores de diseño en esta línea):
- v2.13 (T-567, de T-565 Johannes y T-563 Paco): T.4 cierra los huecos de la derrota. Verdad de frames: **30 fps**, `defeat` 15 f (f0–f14) y `defeat_loop` 60 f (f0–f59); el glb a 24 fps (12 f / 48 f) se reexporta. Contacto pecho-suelo = f10, *squash* máximo f11, coincide con el fogonazo (ya no ~~«media caída»~~). Banderitas en el negro y al volver la imagen, sin mezcla `defeat` → `defeat_loop` (At End, 0 s). Nueva T.4.1 (diferencias del clip real, entrada de artista-3d) y T.4.2 (claves que lee el código). Fila `defeat` 24 f de §14 marcada [historial]. `board.json` no cambia.
- v2.12 (T-560, de T-558 Johannes): quitado «casco torcido» de T.4 (pasos 1 y 4), tabla de clips y V.11; pose de derrota = arnés torcido, bigotes caídos, vara floja (Tento sin casco, GDD v4 §4.2). T.6 Luz: contraluz ámbar D1 en vez de borde cian. Protagonista y color_normal sin «casco/linterna». `board.json` no cambia.
- v2.8 (T-455): enganche del clip `flag_throw` en §T.8.6.
- v2.9 (T-463): D-064 A3+B1, `flag_quiver_hide_on="release"` por defecto, E-13, M9 aceptado.
- v2.10 (T-467): tabla evento → fichero de sonido (`flag_draw*`, `flag_whoosh*`, `flag_throw_impact*`).
- v2.11 (T-468): offsets de respaldo de la mano = valores de T-459.

Anterior: **Versión 2.7.3 (T-417, 2026-12-17): corrige contradicciones de T-416: (1) `flag_throw` = f0–f15 (antes f0–f16; recuperación f8–f15); (2) `release` f7 exacto ±0 (validador C3); (3) documentado el marcador `grab` f3; (4) rig con 4 huesos `flag_1..4` (la spec decía 1..3); (5) reposición del carcaj a pulsación + 0,60 s (manda el código). Sin cambios de otros valores.** Anterior: **Versión 2.7.2 (T-412, 2026-12-17): T.8 gana la subsección «Palancas de peso (si el CEO pide más impacto)», tabla de reserva con fuente de T-408. Sin cambios de valores vigentes.** Anterior: **Versión 2.7.1 (T-406, 2026-12-17): barrido de coherencia de T.8 (L-325): mano derecha y hombro derecho en T.8 (idea, línea de tiempo, assets); estado del código de T.8.1 actualizado. Sin cambios de valores.** Anterior: **Versión 2.7 (T-402b, 2026-12-17): tiempos de T.8 unificados, opción A (clip `flag_throw` de 16 f, suelta f7 = 0,23 s, impacto 0,68–0,83 s, vuelo con fórmula); T-400 con f16/36 f queda descartado por ritmo. Criterio 2 reescrito; criterios 9 y 10 reordenados.** Anterior: **Versión 2.6 (T-402, 2026-12-17): T.8 con los valores que respaldó T-400: parón de impacto (hitstop) 0,05 s, amortiguamiento del mástil ζ 0,20, frecuencia del mástil ligada a la longitud libre del asta (< 15 Hz), suelta leída del marcador `release` del clip. Claves nuevas provisionales `mole.flag_throw_hitstop_s`, `flag_throw_wobble_hz`, `flag_throw_wobble_zeta`; la definitiva la fija Fernando en T-392.1 (si el código ya la tiene, manda el código). `board.json` no se toca aquí.** Anterior: **Versión 2.5 (T-397, 2026-12-17): coherencia tras T.8: criterios 21 y 56 reescritos para el lanzamiento (solo al poner); claves de T.8.1 pasan a `mole.flag_throw_*` en `board.json` (solo `flag_throw_enabled` firme, el resto provisional: no hay implementación aún); SFX reales `flag_draw`, `flag_whoosh`, `flag_throw_impact` en lugar de `flag_throw.ogg`.** Anterior: **Versión 2.4 (T-393, 2026-12-17, orden del CEO T-392): nueva sección T.8 «Marcar lanzando la bandera»: Tento saca una bandera del carcaj, la lanza en arco y se planta en la losa; la casilla pasa a `FLAGGED` al impacto. Quitar bandera no cambia. `board.json` no cambia en esta versión (claves propuestas en T.8.1).** Anterior: **Versión 2.3 (T-381, D-052 a – D-055 a): vuelve Tento. Nueva **Parte T** al principio, que manda sobre la Parte O, la Parte V y §1–§18: derrota en la que cae y queda tumbado (con el orden de D-036), sondeo con la vara y primera victoria sin nada en el cuerpo. Orox queda **[aparcado]** (Parte O, solo con `use_orox = true`). La marca [reservado] de T-260 se retira, salvo para la férula. `board.json` y `orox.json` no cambian; `cine_shots.json` sí.** Anterior: **2.2 (T-260, GDD v3.2): el protagonista es Orox; nueva Parte O al principio, que manda sobre la Parte V y sobre §1–§18; sondeo con la palma; derrota sin caída: crepitar eléctrico de ojos, fogonazo y corte a negro (corregido en T-272 por orden del CEO; la versión «Orox tumbado» de T-260 es [historial]); entrega y montaje del primer chip (O.5, datos en `design/data/minesweeper3d/orox.json`); velocidad pendiente de medir con el rig real (suelo 1,8 m/s). `board.json` no cambia.** Anterior: 2.1 (T-137b: V.5.1 documenta el plano de la losa de 1,5 s antes de la cine D1, D-014; sin cambios en `board.json`). Anterior: 2.0.4 (T-037.A6d: nota en V.3 con datos v3b preparados, no activos). Anterior: 2.0.3 (T-037.18: V.3 con medidas reales de clips y `max_speed_mps` 1,25; ver bloque [v2.0.3] en V.3). Anterior: 2.0.2 (T-037.5, GDD v2.0 DarkYneo; 2.0.1 = recuenta de la cojera con cadera de 0,40 m de la guía v2.1, bloque al principio de V.3; 2.0.2 = limpieza de `board.json` tras la revisión de código T-037, T-037.16).** Todo lo nuevo está en la **Parte V** (justo antes de §1) y cada sección antigua que cambia lleva la marca **[v2]** con un enlace a la parte V que la sustituye. Donde la parte V y el texto antiguo choquen, **manda la parte V**. Lo que no se marca sigue vigente.

**Cambios en la 2.0.2 (T-037.16, revisión de código T-037: A2, A4, M4, M5):** limpieza de `board.json`, que **sigue en la versión 3** pero **borra claves que el código lee hoy**: ingeniería quita esas lecturas en el mismo lote (T-037.15, L-011, L-081). (1) `highlight` desaparece: lo que servía pasa a `target_spot` (V.4). (2) `timing.blocked_flash_s` se borra; la única fuente es `target_spot.blocked_flash_s`. (3) `glyph_3d.emission_energy` y `emission_lighten` se borran (la energía es del shader de look-dev); nuevas `glyph_3d.dim_numbers` y `dim_energy` (V.7). (4) `spin_direction`, `appear_flicker_s` y `near_fade_s` se quedan y se implementan (V.7). (5) Nueva `house.odds_max_b` = 9; se cierra su decisión pendiente (V.12).

Historial anterior: versión 1.5.3 (T-031: `lid_drop_m` 0,05 m aceptado en la nota del suelo de colisión; `board.json` solo gana una nota, sin cambio de valores; antes 1.5.2, T-021.D9: velocidad de autor de `walk` y `run` medida con AnimMetrics; antes 1.5.1, T-021.D8: paso de `run` comprobado con IK, decisión cerrada; antes 1.5, T-021.D7: paso de `walk` 0,36 m en ciclo de 18 f; antes 1.4, T-021.D6: TimeScale de §6.5 recalculado con el ciclo ponderado del motor) · Game designer · Hito M2
Fuentes: `design/gdd/minesweeper3d/gdd.md` v1.2 · `design/narrative/minesweeper3d/ui_text.json` (T-004) · `art/style-guide/minesweeper3d/style-guide.md` v1.2 (T-005, T-021) · `art/briefs/minesweeper3d/brief_tento_v2.md` · `production/reports/T-019-pipeline-animacion.md` · `audio/source/minesweeper3d_audio.md` (T-010)

**Cambios en la 1.1 (T-003b):** colores definitivos de los números y del resaltado, tomados de la guía de estilo (§4 y §7). Sonidos con los nombres del audio entregado (§13 y §18): 3 pasos en lugar de 4, la cascada suena con un único clip largo en vez de un clip corto por anillo con subida de tono, se usa `ui_click` al pausar y reanudar, `target_tick` queda listo pero apagado y la música también baja en la victoria. El esquema de `board.json` sigue en la versión 2: solo cambian valores y la sección `audio`, que el código aún no lee.

**Cambios en la 1.2 (T-003c):** tras la prueba de daltonismo del director de arte, el 2 pasa a `#00695C` y el 6 a `#9C2F8F` (§4). La derrota (§14) ya no menciona gafas: solo el casco se tuerce, como en el brief de animación v1.1. `board.json` sigue en la versión 2 (solo cambian dos valores).
**Cambios en la 1.3 (T-021.D1 y T-021.D2, absorbe T-003d):** Orox v2, dirección A «Capataz» (GDD v1.2). (1) **Velocidad máxima de 4,0 a 3,0 m/s** con la cuenta de locomoción de Orox (pierna 0,31 m), aceleración y deceleración recalculadas, y locomoción separada en `walk` (1,2 m/s) y `run` (3,0 m/s) mezcladas por velocidad (§6.4, §6.5, §17). (2) §14 reescrita con los nombres de clip del pipeline T-019 (`victory`→`victory_loop`, `defeat`→`defeat_loop`), sin `turn_in_place`, con duraciones en frames, marcas y los gestos de A. (3) Discrepancia de `flag` resuelta: **el clavado es a 0,12 s** (manda la spec en tiempos de juego; T-019 decía `plant` = 0,20 s). (4) Humo de la explosión con los tokens de la guía v1.2 (§4, §18). `board.json` pasa a la **versión 3** porque cambian claves (lista en el apéndice de §6.4).

**Cambios en la 1.5.2 (T-021.D9, medición T-021.E14b):** AnimMetrics midió en Godot los clips finales: `walk` dibuja **1,091 m/s** (−9,1 % frente al punto 1,2) y `run` **2,826 m/s** (−5,8 % frente a 3,0); objetivo ≤ 5 % (T-019 Q2). `board.json` añade las claves opcionales `character.walk_clip_author_speed_mps` = 1,091 y `run_clip_author_speed_mps` = 2,826 (`GameConfig` ya las lee y valen 1,2 y 3,0 si faltan: no es cambio de esquema, **sigue en la versión 3**, L-011). Solo cambia el `TimeScale` de §6.5; la velocidad de juego, los puntos del `BlendSpace1D` y los clips no cambian. Efecto en la cadencia: ver nota de §6.5.

**Cambios en la 1.5 (T-021.D7, L-033):** con el rig real la pierna mide 0,235 m y la cadera está a 0,300 m; un paso de 0,40 m obligaba a bajar la cadera 7,2 cm en cada contacto. **`walk` pasa a paso de 0,36 m, 3,33 pasos/s y ciclo de 18 f (0,600 s), con `footstep` en f0 y f9**, y **conserva 1,2 m/s**. Elegida la opción A del artista-3d frente a la B (20 f, 1,08 m/s) porque no toca ninguna velocidad de juego: la rampa del mando (1,2 → 3,0 m/s), los puntos del `BlendSpace1D` (1,2 y 3,0) y el umbral de pasos (2,1 m/s) quedan igual, y el salto de cadencia `walk` → `run` baja de ×2,0 a ×1,8. Recalculados: tabla de §6.4, tabla de control de §6.5 (`L_walk` = 0,600 s), ritmo de pasos de §13, fila `walk` de §14 y nota del mando de §17. En `board.json` cambian **solo valores** (`walk_stride_m`, `walk_cycle_frames`, `walk_footstep_frames`); ninguna clave cambia de nombre, así que **sigue en la versión 3** (L-011).

**Cambios en la 1.5.1 (T-021.D8):** cerrada la [DECISIÓN PENDIENTE] del paso de `run` (§6.4). Medido con IK (T-021.A4 fase 2): cabe con 3 f de apoyo + 2 f de vuelo, la cadera baja 2,8 cm y la pierna queda al 96,5 %. Solo cambia texto (§6.4 y fila `run` de §14); §6.5, §13, §14 y `board.json` ya coincidían (10 f, 0,50 m, 3,0 m/s, footsteps f0 y f5), así que `board.json` **no se toca** y sigue en la versión 3.

**Qué documento manda (L-006):** esta spec manda en **tiempos de juego** (impacto, clavado, bloqueos, duraciones que afectan a lo que el jugador puede hacer, velocidades). El pipeline T-019 manda en **nombres de clip** y estructura del `AnimationTree`. La guía de estilo manda en medidas del personaje y colores. El brief de animación de arte se escribe **a partir de** §14, no al revés.

Datos: `design/data/minesweeper3d/board.json` v3 (copia idéntica en `game/data/minesweeper3d/board.json`). **Todos los números de esta spec salen de ese fichero.** Si hay discrepancia, manda el JSON y se avisa a diseño.

**Pilares que sirve:** 1 Lectura clara (objetivo, HUD, glifos), 2 Cuerpo en el tablero (movimiento, palma, objetivo por orientación), 3 Lógica justa (colocación en el primer sondeo, cascada determinista), 4 Reintento al instante (reinicio < 1 s).

**Protagonista [v2.3, T-381]:** **Tento**, el topo humanoide sin casco (arnés de cuero, GDD §4.2), hocico, manos de pala, carcaj y **vara de sondeo**, cojo de la pierna mala (modelo `tento_v31.glb`; guía de estilo y brief `brief_tento_v2.md`). Debe a *Empeños El Regreso* y paga despejando el sótano. En código sigue siendo `mole` (L-011).

~~**Protagonista [v3.2]:**~~ **[aparcado: Orox, T-381]** **Orox**, un pequeñajo de proporciones chibi (cabeza grande, cuerpo corto), vestido entero de negro, con la cabeza cubierta como un ninja. Solo se le ven los **ojos: azules, enteros, sin blanco, emisivos**. Es el lote 0417 de *Empeños El Regreso* y paga su deuda despejando el sótano con la **palma plana** (D-016 A, D-018 A). Lleva **anclajes para chips** (modelo T-145.4). Ficha visual: brief T-145.1; ficha de personaje: T-145.3. En código, escenas y assets se sigue llamando `mole` (L-011). ~~Topo humanoide de 1,4 m con casco, hocico, manos de pala, carcaj y vara de sondeo~~ **[historial, v1–v2]**.

Las reglas de la sección 6 del GDD no cambian. Esta spec las concreta y añade lo que faltaba para implementarlas.

---

## Parte T — Tento [v2.3] (T-381; manda sobre la Parte O, la Parte V y §1–§18)

Fuente: decisiones del CEO **D-052 a** (Tento cae y queda tumbado; se mantiene D-036), **D-053 a** (sondea con la vara), **D-054 a** (primera victoria sin nada en el cuerpo) y **D-055 a** (la tos solo en el texto; los sonidos de Orox aparcados). Inventario: `design/plans/T-371-orox-a-tento.md`. Modelo: `tento_v31.glb` (bloques `animation_v31` / `character_v31` de `board.json`). Interruptor de código: `use_orox = false` (`mole.gd`).

**Cómo se lee el resto del documento.** El protagonista vuelve a ser **Tento**. La **Parte O** queda **[aparcado: Orox]**: no se borra, no se implementa y solo vale si `use_orox` vuelve a `true`. La marca **[reservado]** de T-260 desaparece: todo lo que la llevaba (vara, cojera, olfateo, carcaj, golpes de vara, arrastre del pie) **vuelve a estar vigente**, salvo lo que esta Parte T corrige. Excepciones que siguen fuera: la **tos** y la **respiración audible** (T-277, T-279, D-055 a), y la **férula** (sin modelo; sigue **[reservado]**). Donde esta parte choque con la Parte V o con §1–§18, **manda la Parte T**.

### T.1 Nombres y claves (L-011)

| Texto | Código y datos (no cambian de nombre) |
|---|---|
| Tento | `mole`, `mole_*`, `MoleController`, `mole_animator_tree.gd` |
| Vara (sondeo y baliza) | `probe_*`, `flag_*`, `probe_stick_deg`, `flag_stick_deg`, `probe_clip_reach_m`, `flag_clip_stick_deg`, `probe_impact_frame`, `flag_plant_frame` |
| Atenuación de glifos al pasar Tento | `glyph_3d.tento_fade_*` |
| Andar cojeando lento / rápido | ranuras `walk_limp_slow` / `walk_limp` |
| Derrota | clips `defeat` (`defeat_frames` 15) y `defeat_loop` (`defeat_loop_frames` 60), a `animation.fps` 30 (T-567) |
| Victoria | clips `victory` (`victory_frames` 36, `victory_hit_frames` [9, 18]) y `victory_loop` (`victory_loop_frames` 60) |
| Vigentes (T-376) | `animation.walk_drag_start_frame`, `run_drag_start_frame`, marca `stick_plant`, `idle_sniff_add` |
| Borradas, no vuelven | `animation.defeat_loop_cough_frames`, marcador `defeat_cough` (T-277). **Nada debe leerlas ni buscarlas** |
| Línea de tiempo de la derrota | `orox.json` › `defeat_eyes`, **solo las claves de tiempo** (ver T.4). El nombre del fichero se queda (L-011) |

**Ninguna clave que lea el código de Tento está reservada.** `board.json` no cambia en T-381.

### T.2 Velocidad

Vale la tabla medida de V.3 [v2.0.3] (T-037.18): `character.max_speed_mps` **1,25 m/s**, `two_gears` 0,65 / 1,25, `walk_run_threshold_mps` 0,91, clips medidos con AnimMetrics. El suelo de 1,8 m/s de O.2 era de Orox y queda **[aparcado: Orox]**; los criterios V-1, V-2, V-3, V-5 y V-8 **salen del suspenso** con las cifras de V.3. Cruzar el tablero de sur a norte (20 m) de parado lleva ~16 s: es la cojera, no un fallo (pilar 2).

### T.3 Sondeo y baliza con la vara (D-053 a)

- **`probe` (12 f, 0,40 s):** Tento alza la vara y golpea la losa objetivo con la punta; después acerca el hocico para escuchar. El impacto es la marca `impact` en f3 (`probe_impact_frame` 3 = 0,10 s = `timing.probe_impact_delay_s`). Ahí se resuelve la losa y suena `probe_hit` (`probe_tap.ogg`). La vara va a `probe_stick_deg` **43° desde la vertical** (47° desde el suelo; referencia medida en `tento_v31_A14_gestures.py`, T-507). Bloqueo de 0,15 s (`probe_action_lock_s`); la losa se captura al pulsar.
- **Alcance:** la **punta de la vara** llega a `probe_reach_m` **0,95 m**. El clip llega a 0,80 m (`probe_clip_reach_m`); el resto lo cubre el **empuje de raíz dinámico** de V.9 (T-037.A14h): mínimo 0,15 m al sondear y 0,10 m al balizar, máximo 0,45 m en 0,25 s como mucho.
- **`flag` (12 f):** Tento clava la baliza en la junta de la losa con la vara. La marca `plant` está en f4 (≈ 0,12 s = `timing.flag_impact_delay_s`). Valores, todos **desde la vertical** (T-507): `flag_clip_stick_deg` 5° en el clip (85° desde el suelo) y `flag_stick_deg` 26° como valor de diseño (64° desde el suelo). Bloqueo de 0,2 s. **[v2.4, T-393] Poner la bandera ya no es esto: se lanza (T.8). Esta línea vale para quitar y con `mole.flag_throw_enabled = false`.**
- **Bloqueado:** golpe seco y corto de la vara contra el bordillo. No hay sonido de palma.
- **Aceptación T-1:** en `impact` (f3) la punta de la vara queda a ≤ 0,05 m de 0,95 m de la raíz y dentro de la losa objetivo (1,05–3,05 m del centro de la casilla de Tento). Vale con Tento descentrado hasta 0,45 m en cualquier dirección, contando el empuje. En `plant` (f4) la baliza aparece en la junta de la losa objetivo.

### T.4 Derrota: cae y queda tumbado (D-052 a, D-036 a)

Se mantiene el orden aprobado en D-036: **fogonazo → negro → minas dentro del negro → vuelve la imagen → mensaje**. Cambia el cuerpo: Tento **cae**. t = 0 es el frame del sondeo sobre la mina.

1. **t = 0: empieza la caída.** Se dispara `defeat` (15 f, 0,5 s): Tento se derrumba hacia delante y queda boca abajo, con el arnés torcido sobre la espalda y la vara que se le escapa de la mano. El cronómetro se para y el control se bloquea salvo R. **Suena una vez el crepitar de ojos `orox_eye_crackle` (D-039, T-294; clip `orox/orox_eye_crackle_01.ogg`), al entrar el plano, antes del fogonazo.** No se ven ojos ni se escribe ningún uniform de ojos.
2. **t = 0,35 s (`flash_at_s`): fogonazo** blanco de `board.json` › `defeat.flash_s` (0,1 s) en la losa, con la explosión y el golpe sordo de V.8. Pilla a Tento **en el golpe contra el suelo**: el pecho toca el suelo en f10 (0,333 s) y el *squash* máximo del torso cae en f11 (0,367 s); el fogonazo (0,35 s = f10,5) queda entre los dos (T-567, decisión (a)). Lo que **no se termina de ver** es el rebote y el asentado (f11–f14), que caen en el negro (montaje, no animación).
3. **t = 0,45 s (`black_at_s`): corte seco a negro**, opacidad 1 en un frame (`black_fade_in_s` 0), con el pitido de oído (`audio.defeat`). El negro dura 0,40 s = `board.json` › `defeat.black_cut_s`. Las cargas y las balizas erróneas se revelan **dentro del negro** en t = 0,65 s (`mines_reveal_at_s`). En el negro `defeat` termina (t = 0,5 s) y entra `defeat_loop` **sin mezcla** (transición At End, fundido 0 s; el f14 de `defeat` es idéntico al f0 de `defeat_loop`, ver T.4.1 decisión (c)).
4. **t = 0,85 s (`image_return_s`): vuelve la imagen.** Fundido de 0,25 s (`image_fade_in_s`), curva `ease_out_quad` (`a = (1 − x)²`). Plano fijo de derrota (T-132, `camera.defeat_cam_*`, pivote `blast` a 0,8 m). **Qué se ve:** humo y polvo, cargas en rojo apagado, balizas erróneas con cruz y Tento **tumbado** en `defeat_loop` (arnés torcido sobre la espalda, bigotes caídos, vara floja a un palmo de la mano), tiznado e inmóvil. Sin tos, sin respiración audible y sin gesto.
5. **t = 1,10 s: imagen plena.** **t = 1,35 s (`message_at_s`): mensaje** `defeat_01..03` al azar sin repetir la última, en seco (`message_fade_in_s` 0). Se queda hasta R.
6. **R reinicia en cualquier momento:** se cancela la secuencia, el negro pasa a opacidad 0 en ese frame y Tento aparece de pie en `idle` en la ronda nueva.

| t (s) | Evento | Clave |
|---|---|---|
| 0,00 | sondeo sobre la mina; empieza `defeat`; cronómetro parado | `animation.defeat_frames` |
| 0,35 | fogonazo (0,1 s) ~~a media caída~~ (T-577: ver T-003 v2.13 T.4.1 — boca abajo, contacto f10) en el contacto con el suelo | `flash_at_s`, `board.defeat.flash_s` |
| 0,45 | corte seco a negro | `black_at_s`, `black_fade_in_s` |
| 0,50 | (en negro) `defeat` → `defeat_loop` | `animation.defeat_loop_frames` |
| 0,65 | minas reveladas (dentro del negro) | `mines_reveal_at_s` |
| 0,85 | empieza el fundido de vuelta | `image_return_s`, `after_black` = `"image"` |
| 1,10 | imagen plena; Tento tumbado | `image_return_s + image_fade_in_s` |
| 1,35 | mensaje de derrota | `message_at_s`, `message_fade_in_s` |

**Datos (decisión de diseño T-381).** La línea de tiempo usa **los mismos valores** que ya están en `orox.json` › `defeat_eyes`: `flash_at_s` 0,35, `black_at_s` 0,45, `black_fade_in_s` 0, `mines_reveal_at_s` 0,65, `image_return_s` 0,85, `image_fade_in_s` 0,25, `image_fade_curve` `"ease_out_quad"`, `message_at_s` 1,35, `message_fade_in_s` 0, `after_black` `"image"`. No hay bloque nuevo ni cambio de datos. Con `use_orox = false` el código lee **solo esas claves** e **ignora** `crackle_s`, `crackle_off_windows_u`, `crackle_peak_power`, `eyes_after`, `eyes_hum_after_db` y `hum_return_s`. No se toca ningún uniform de ojos. **Excepción de sonido (D-039, T-294; actualizado T-609):** `end_director.gd` llama a `Audio.play_orox_eye_crackle()` una vez al entrar el plano de derrota (solo derrota, no victoria, y solo si `flash_at_s` > 0), aunque `use_orox` sea false. Es el único `orox/*` que suena en M2. Es la fuga del punto 6 de T-371 (`board.gd`, `hud.gd` y `end_director.gd` leen `defeat_eyes` sin mirar `use_orox`): la cierra ingeniería. Invariante: `image_return_s − black_at_s` = `defeat.black_cut_s` (0,40).

- **Sonido (actualizado T-609 según D-039):** crepitar de ojos `orox_eye_crackle` (1 vez, en t = 0), explosión (`mine_explosion`), golpe sordo, pitido de oído (`sting_lose`) y nada más. **Ni tos ni respiración ni jadeo** (T-277, T-279, D-055 a). La tos vive solo en el texto (`crt_ticker_17`, «CUOTAS SUJETAS A TOS»).
- **Aceptación T-2:** el fogonazo empieza en t = 0,35 s ± 1 frame y el negro en 0,45 s ± 1 frame (opacidad 1 en ese frame). Entre 0,45 y 0,85 s la pantalla es negra. La opacidad vale 0,25 ± 0,05 a t = 0,975 s y 0 a 1,10 s ± 1 frame. En ese momento las minas ya están reveladas y Tento está tumbado: la cadera está a ≤ 0,25 m del suelo y el clip activo es `defeat_loop`. El mensaje aparece completo en 1,35 s ± 1 frame. En los 10 s siguientes no suena tos ni respiración, el único `orox/*` es `orox_eye_crackle` (exactamente 1 reproducción, D-039; actualizado T-609), y no se escribe ningún uniform de ojos.
- **Aceptación T-3 (reentrada):** R en t = 0,2 / 0,4 / 0,6 / 1,0 / 2,0 s reinicia en < 1 s, sin restos de negro, fogonazo ni panel, y con Tento de pie en `idle`. Diez derrotas seguidas con R dan siempre la misma secuencia.

#### T.4.1 Clip de derrota: fps, impacto, banderitas, mezcla y diferencias con el glb (T-567)

**Fps de referencia: 30.** Manda `animation.fps` = 30 de `board.json`, igual que todos los clips de Tento (`probe`, `flag`, `flag_throw`, `victory`, locomoción) y la regla `round(segundos × 30)` de las marcas. `defeat` = **15 f (f0–f14), 0,5 s**; `defeat_loop` = **60 f (f0–f59), 2,0 s**. Convención: N frames = N/30 s y rango f0–f(N−1), como `flag_throw` (16 f, f0–f15). El glb actual (`tento_v31.glb`, 24 fps, `defeat` f0–f12 y `defeat_loop` f0–f48) dura lo mismo en segundos y por eso pasa los tests de duración, pero su numeración no casa con la spec ni con los briefs: **se reexporta a 30 fps** (escena de Blender a 30 fps, claves reubicadas, no estiradas a ciegas). Se descarta «12 f a 24 fps»: obligaría a recontar todas las marcas del estudio para un solo clip.

| Frame (30 fps) | t (s) | `defeat` |
|---|---|---|
| f0 | 0,000 | Empieza a desplomarse hacia delante. Sin sobresalto previo |
| f2–f9 | 0,067–0,300 | Caída. La vara se suelta de la mano; las banderitas salen del carcaj (ver (b)) |
| **f10** | **0,333** | **Contacto: el pecho toca el suelo** (decisión (a)) |
| **f11** | **0,367** | **Squash máximo del torso.** Fogonazo a 0,35 s entre f10 y f11 |
| f12–f13 | 0,400–0,433 | Rebote corto (cadera sube ≤ 3 cm). Corte a negro a 0,45 s (f13,5) |
| f14 | 0,467 | Asentado. **Pose idéntica a f0 de `defeat_loop`** |

Tolerancia: contacto en f10 ± 1 f (vale f9–f11).

**Decisión (a): sí, el impacto es el contacto con el suelo.** El fogonazo pilla el golpe, no ~~la media caída~~: corte seco sobre el choque (Tarantino: el golpe se ve, la consecuencia se monta). Quedan en el negro el rebote y el asentado.

**Decisión (b): banderitas `flag_1..3`.** Son huesos del rig: las mueve solo la animación, sin física ni código.
1. En `defeat` salen del carcaj en f2–f9, en tres arcos distintos, y **tocan el suelo antes de f13** (antes del negro). En f14 están quietas en el suelo, a 0,2–0,6 m del cuerpo, separadas ≥ 0,15 m entre sí, sin tapar la cabeza ni el hocico desde la cámara de derrota (`camera.defeat_cam_*`).
2. **Durante el negro (0,45–0,85 s) no se mueven**: f14 de `defeat` y f0 de `defeat_loop` las tienen en la misma posición.
3. **Al volver la imagen (t = 0,85 s) y en todo el bucle** siguen en esa misma posición en los 60 frames (tolerancia 5 mm, 1°). Nada aparece, desaparece ni salta al hacer bucle.
4. `flag_4` (la bandera de mano de `flag_throw`) va oculta en los dos clips.
5. **Mínimo obligatorio, si el arco no sale bien:** las tres se quedan en el carcaj en los dos clips. Lo que no vale es un estado intermedio (unas fuera y otras flotando).
6. El carcaj del código (`flag_quiver_hide_on`, reposición de T.8) no actúa durante la derrota: si en ese momento `flag_1` está oculta por un lanzamiento, sigue oculta (riesgo aceptado, raro). **R** las devuelve al carcaj con Tento en `idle` (criterio 58).
7. Las balizas del tablero (las que ya se lanzaron) son otra cosa: no se mueven; solo las erróneas ganan la cruz en t = 0,65 s.

**Decisión (c): sin mezcla de `defeat` a `defeat_loop`.** Transición At End con fundido 0 s (así lo hace hoy `mole_animator_tree.gd`). El salto se evita en la animación: f14 de `defeat` = f0 de `defeat_loop` (±1°, ±5 mm por hueso), y f59 de `defeat_loop` enlaza con f0 (bucle). La única mezcla de la derrota es la de **entrada**, Locomotion → `defeat`, con `animation.end_state_xfade_s` 0,15 s.

**Diferencias del glb actual frente a esta spec** (auditoría T-563, hoja `production/capturas/T-563_tento_audit.png`). Es la entrada del encargo a artista-3d:

| # | Tema | glb actual (T-563) | Spec (T.4, v2.13) | Qué hacer |
|---|---|---|---|---|
| D1 | Fps y duración | 24 fps: `defeat` f0–f12 (0,5 s), `defeat_loop` f0–f48 (2,0 s) | 30 fps: 15 f (f0–f14) y 60 f (f0–f59); mismos segundos | Reexportar a 30 fps |
| D2 | Frame de impacto | Sin fijar a 30 fps | Contacto pecho-suelo f10, *squash* f11 | Reubicar las claves de la caída |
| D3 | Postura del bucle | Tumbado **de lado** | Tumbado **boca abajo**: pecho y vientre en el suelo, cadera ≤ 0,25 m (T-2) | Rehacer la pose final (f14 de `defeat` = f0 de `defeat_loop`) |
| D4 | Cabeza | Girada **112°**; el hocico queda escondido | Apoyada en la mejilla, giro del cuello **≤ 80°** hacia el lado de la cámara de derrota; hocico visible | Corregir la rotación del cuello |
| D5 | Arnés | Correas en su sitio, sin torcer | **Torcido sobre la espalda** (una correa caída del hombro, la hebilla desplazada) | Torcerlo en la caída (f2–f10) y mantenerlo en el bucle |
| D6 | Bigotes | No se leen en la hoja | **Caídos** hacia el suelo, sin vibrar | Bajar los huesos de los bigotes en f10–f14 y mantenerlos |
| D7 | Vara | No se ve en la hoja (¿oculta bajo el cuerpo?) | **Floja en el suelo a un palmo (0,15–0,25 m) de la mano**, visible desde la cámara de derrota, sin salir volando | Soltarla en f2–f9; queda quieta en el bucle |
| D8 | Banderitas | Siguen en el carcaj | Arcos y suelo según (b); vale el mínimo de (b)5 | Elegir arco o mínimo; nunca un estado intermedio |
| D9 | Carcaj | En la espalda, horizontal (bien) | Sigue en la espalda; no puede atravesar el suelo | Comprobar el cruce con el suelo en la pose boca abajo |
| D10 | Bucle | Parece congelado (f0 = f17 = f36) | Inmóvil; como mucho, respiración mínima del torso (≤ 5 mm), sin sonido | Vale congelado; si respira, el bucle cierra limpio |

Datos: `board.json` **no cambia** (`defeat_frames` 15, `defeat_loop_frames` 60 y `fps` 30 ya son la verdad).

#### T.4.2 Qué lee el código de la derrota (L-383)

| Clave (`board.json`) | Valor | Quién la lee |
|---|---|---|
| `animation.fps` | 30 | `mole_animator_tree.gd`, `mole.gd`, tests |
| `animation.defeat_frames` | 15 | tests (`test_mole_animator_tree.gd`, `test_mole_v31_gesture_timing.gd`): duración = frames / fps = 0,5 s |
| `animation.defeat_loop_frames` | 60 | los mismos tests: 2,0 s |
| `animation.end_state_xfade_s` | 0,15 | `mole_animator_tree.gd`: mezcla de entrada Locomotion → `defeat` |
| `animation.reset_xfade_s` | no está en el JSON; el código usa 0 | `mole_animator_tree.gd`: R vuelve a `idle` sin fundido |
| `defeat.flash_s` | 0,1 | fogonazo |
| `defeat.black_cut_s` | 0,4 | duración del negro |
| `audio.defeat.*` (`cut_s` 0,03, `silence_s` 0,1, `tinnitus_*`) | — | mezcla de audio de la derrota |

La línea de tiempo (`flash_at_s`, `black_at_s`, `image_return_s`…) sigue en `orox.json` › `defeat_eyes` (T.4, Datos). **No hay ninguna clave de duración de la derrota en segundos en `board.json`:** la duración de los clips sale siempre de `*_frames / fps`. Como el motor reproduce en segundos, los fps con que se exportó el glb no cambian el juego; sí cambian la numeración que usan arte y QA, y por eso se fija 30.

### T.5 Victoria y primera victoria sin nada en el cuerpo (D-054 a)

- **Toda victoria:** mismos tiempos de V.8 (autobalizas a 0,45 s, panel a 0,8 s). Tento hace `victory` (36 f, 1,2 s): dos golpes de vara contra el suelo en f9 (0,30 s) y f18 (0,60 s), `victory_hit_frames`, cada uno con sonido y polvo. Después pasa a `victory_loop`. No celebra: se apoya en la vara.
- **Primera victoria: la casa cobra.** Solo la primera vez que se entra en `WON` (registro interno `chips_owned` ∋ `chip_01` en el frame de `WON`; nombre de código heredado, L-011; **no se monta nada**). t se cuenta desde `WON`, y los valores de bajada y subida salen de `orox.json` › `chip`:
  1. **t = 1,2 s (`chip.deliver_start_s`):** desde la oscuridad del techo baja el **gancho oxidado** con la **lata 0417 abierta y vacía**. Tarda 1,4 s (`chip.descend_s`) con *ease-out* y se para a 0,35 m delante de Tento (`chip.hook_offset_m`), a 0,75 m de alto (`chip.hook_hand_height_m`), con un balanceo de 4° (`chip.hook_sway_deg`; nodo del gancho, `rotation.z`, péndulo simétrico ±4° en torno a la vertical, sin signo propio; `rotation.y` = 0).
  2. **t = 2,6 s: cobro.** Golpe metálico de la lata al pararse. En ese mismo frame M3 apunta la cuota en el libro (`crt_pay`; misma pantalla que v03_crt). Tento levanta el hocico hacia la lata y **no la toca**.
  3. **t = 3,1 s:** la lata **sube vacía** en 1,0 s (`chip.ascend_s`) y desaparece en la oscuridad a t = 4,1 s. Tento vuelve a mirar al frente en `victory_loop`.
  4. En la cine de victoria cae el sello de `v05_stamp` como siempre.
- **Aparcado:** chip, `chip_take`, `chip_mount`, anclaje, piloto y destello de ojos (todo O.5) quedan **[aparcado: Orox]**. Tento no recibe nada: solo debe menos.
- **Deuda (T-384, resuelve D-054 a).** La regla vive en un solo sitio: `board.json` › `house._debt_rule`. Resumen: el pago **baja** la deuda en M3 (PAGA +40 → DEBE 3.072) y a los `house.ledger_win_interest_at_s` (1,4 s) los intereses la rehacen (INTERESES +52 → DEBE 3.124). Ninguna ronda cierra con menos deuda que al empezar. Vale igual en v03_crt y en el cobro de la primera victoria (paso 2: la lata se para con el pago a la vista; sube vacía con la cifra ya rehecha).
- **Para ingeniería:** `crt_screens.gd` › `ledger_win` hoy pinta PAGA / INTERESES / DEBE 3.124 de una vez. Debe pintar en dos golpes: primero `crt_debt_pay` + `crt_debt` con `debt_start − payout_win`; a `ledger_win_interest_at_s`, `crt_debt_interest` + `crt_debt` con `ledger_debt("ledger_win")`. Cambio de cifra en seco, sin contar números. Si R llega antes de 1,4 s, no queda timer vivo.
- **Aceptación T-6:** en v03_crt, M3 muestra DEBE 3.072 entre 0,0 y 1,4 s ± 1 frame y DEBE 3.124 desde 1,4 s hasta el corte. Los tests de `test_cine_data` y `test_cine_end` siguen en verde (`interest_win > payout_win`; `ledger_debt("ledger_win") >= debt_start`). Diez victorias seguidas con R dan siempre 3.072 → 3.124.
- **Control y reentrada:** igual que O.5. En `WON` solo funcionan R, Esc y «Mirar». Si se pulsa R durante la bajada, el gancho y la lata desaparecen en el mismo frame. Ganar otra vez no baja otro gancho. Morir o reiniciar a mitad no deja gancho ni lata en la sala.
- **Aceptación T-4:** en la primera victoria la lata se para frente a Tento a t = 2,6 s ± 1 frame, sube a t = 3,1 s y a t ≤ 4,2 s no queda gancho en cuadro. Ningún nodo nuevo cuelga del esqueleto de Tento. En la segunda victoria no baja gancho. R en t = 0,5 / 2,0 / 3,3 s reinicia en < 1 s sin gancho, cable ni lata en la sala. 0 errores en el ciclo ganar → R → perder → R → ganar.
- **Aceptación T-5:** en `victory` suenan exactamente 2 golpes de vara, en f9 y f18 ± 1 frame.

### T.6 Reposo, pasos y sonido

- **Reposo:** `idle` con `idle_sniff_add` (30 f, cada 4–8 s). Sin respiración audible.
- **Pasos:** vale la regla de V.6: un paso malo, uno bueno y un arrastre por ciclo. El arrastre empieza en `walk_drag_start_frame` 10 / `run_drag_start_frame` 5. Al parar se clava la vara con `stick_plant` (f19 rápido, f28 lento).
- **Sonidos de Orox (D-055 a):** zumbido de ojos, pasos, palma, ropa y parpadeo quedan **[aparcado: Orox]**. Se guardan sin borrar y no suenan con `use_orox = false`. **Excepción D-039 (T-609):** el crepitar de ojos `orox_eye_crackle` sigue sonando una vez en la derrota (T.4).
- **Cámara:** CameraRig con el pivote a 1,05 m (`plano-sala.md`). El pivote de 1,2 m «nuca de Orox» queda **[aparcado: Orox]**.
- **Luz:** Tento lleva el contraluz ámbar de D1 (GDD); el cian solo es el derrame del gobo sobre la losa. La capa «eyes» no se usa con Tento.

### T.7 Assets

Ninguno nuevo: `tento_v31.glb` ya trae `probe`, `flag`, `defeat`, `defeat_loop`, `victory`, `victory_loop` e `idle_sniff_add` (comprobado en T-376). El gancho y la lata 0417 son los de O.5 (sin el chip). Audio: los clips de vara, explosión y pitido ya existen. **Hace falta** un golpe metálico de lata al pararse; si no existe, se usa `stamp_house_01` bajado de nivel (sound-designer).

### T.8 Marcar lanzando la bandera [v2.4] (T-393; orden del CEO 2026-12-17, T-392; implementa T-392.1)

> **Manda sobre** T.3 (`flag`), §8.2, §13 (filas 10–12 en lo que toca a tiempos), §14 (fila `flag`) y criterio 56, **solo en poner**. **Quitar bandera no cambia** (clip `flag`, 0,12 s, 0,40 s, `flag_remove`). Sustituye al gesto v5 (caminar y clavar el mástil). Con `mole.flag_throw_enabled = false` vuelve el gesto anterior sin tocar nada más.

**Idea (identidad):** Tento mete la mano derecha en el carcaj de la espalda, saca una bandera, la lanza en arco por encima del hombro derecho (T-395 §8) y se clava en la losa con un golpe seco. Un gesto de oficio, sucio y sin cortesía: la bandera vibra y se queda plantada, torcida un punto (imperfección).

**Alcance.** La losa objetivo de siempre: la del sector actual (§7, rango 1,05–3,05 m del centro de la casilla de Tento). La losa se captura **al pulsar** `flag`, como `probe`. Solo cambia el modo de llegar la bandera, no el objetivo ni los estados de §4.

**Línea de tiempo al poner (t = 0 al pulsar; valores de diseño, claves en T.8.1):**

| t (s) | Qué pasa |
|---|---|
| 0,00 | Se captura la losa y se orienta a Tento. Se emite `flag_started(cell, true)`. Anticipación: la mano derecha va al carcaj. Una de las banderas del carcaj se oculta (la tiene en la mano) |
| 0,23 (f7 a 30 fps) | **Suelta** (marca `release` del clip `flag_throw`; **[v2.6] el momento se lee del marcador, no va fijo en el código**: f7 exacto (±0) del clip de Paco; marcador `grab` en f3 (0,10 s, la mano toca la bandera del carcaj; lo leen `mole_animator.gd` y `mole_animator_tree.gd`, sin efecto de estado); `flag_throw_release_s` 0,23 solo es el valor de respaldo si el clip no tiene marcador). Nace el proyectil, suena `flag_whoosh` (`flag_draw` ya sonó en t = 0). Se emite `flag_thrown(cell)` |
| 0,23 → 0,23 + vuelo | Arco parabólico de la mano al centro de la losa, punta por delante, giro en el eje largo de media vuelta. Vuelo = `flag_throw_flight_s` (fórmula en la tabla de abajo): 0,45 s si la losa está a ≤ 1,5 m, 0,60 s si está a ≥ 3,0 m, lineal entre medias. Altura del vértice: 0,9 m sobre la mano |
| **impacto** = suelta + vuelo (0,68–0,83) | **La casilla pasa a `FLAGGED` aquí y no antes.** `flags_count += 1`, `flag_placed(cell, false)`, `mine_counter_changed`, suena `flag_throw_impact`, polvo corto en la junta. Con la clave de §4 «bandera clavada»: la bandera del proyectil pasa a ser la bandera de la losa (mismo nodo o relevo sin salto visible) |
| impacto (mismo frame) | **[v2.6] Parón de impacto (hitstop):** 0,05 s (rango 0,03–0,07). Congela solo el proyectil/bandera y la cámara; no congela a Tento, el sonido ni el estado (la casilla ya es `FLAGGED`). Se mide en segundos reales (no en fotogramas) e **ignora `time_scale`** (se cuenta con reloj sin escala). Un solo hitstop por impacto; reinicio o pausa lo cortan |
| impacto + hitstop → +0,40 | **Vibración:** la bandera oscila sobre su base, amortiguada: **[v2.6]** ζ 0,20 (rango 0,15–0,30) y frecuencia `wobble_hz` (8 Hz de partida), ±12° que decaen a 0 (≈ 5 % a 0,3 s; se corta a 0,4–0,5 s); reposa a 2° torcida. Es solo visual: el estado ya es `FLAGGED`. ζ 0,10 solo sería decisión de estilo (temblor largo e inquietante), no física |
| **pulsación + 0,60** (`flag_quiver_refill_s`; **[v2.7.3]** manda el código, no «suelta + 0,60») | Una bandera nueva reaparece en el carcaj con fundido de 0,2 s (el carcaj muestra siempre 3 en reposo). Se cuenta en segundos desde la pulsación: 0,60 s fijos, caiga el impacto antes o después |

**[v2.7, T-402b] Tabla de tiempos única (VIGENTE: opción A, recomendada).** t = 0 al pulsar; 30 fps; f*n* = *n*/30 s. «Típico» = losa a 2,0 m de la mano (mediana del rango 1,05–3,05 m).

**Fórmula del vuelo:** `vuelo = lerp(0,45; 0,60; clamp((d − 1,5) / (3,0 − 1,5); 0; 1))` (`FlagThrowMath.flight_time`, ya implementada). Con d = 2,0 m: 0,45 + 0,15 × 0,333 = **0,50 s**. **Impacto = suelta + vuelo.**

| Fase | Mín (d ≤ 1,5 m) | Típico (d = 2,0 m) | Máx (d ≥ 3,0 m) | Origen |
|---|---|---|---|---|
| Anticipación (0 → suelta) | 0,00–0,23 | 0,00–0,23 | 0,00–0,23 | f0–f7 del clip |
| Suelta | 0,233 | 0,233 | 0,233 | marcador `release`, f7 |
| Vuelo | 0,45 | 0,50 | 0,60 | fórmula |
| **Impacto con `FLAGGED`** | **0,683** | **0,733** | **0,833** | suelta + vuelo |
| Hitstop | +0,05 | +0,05 | +0,05 | `flag_throw_hitstop_s` |
| Vibración (tras el hitstop) | +0,40 | +0,40 | +0,40 | `flag_throw_wobble_s` |
| Fin visual del gesto | 1,133 | 1,183 | 1,283 | impacto + 0,05 + 0,40 |
| Duración total del clip `flag_throw` | 0,533 (16 f) | 0,533 | 0,533 | f0–f15 (16 f); vuelve a `idle` antes del impacto |

**Entrada bloqueada** (anticipación + vuelo): 0,68–0,83 s por bandera; la vibración no bloquea.

**Comparativa de opciones (T-402b):**

| | A. Clip corto, suelta f7 (RECOMENDADA, vigente) | B. Clip de 36 f, suelta f16 (T-400) |
|---|---|---|
| Clip | 16 f = 0,53 s | 36 f = 1,20 s |
| Suelta | 0,23 s | 0,53 s |
| Impacto | 0,68–0,83 s (típico 0,73) | 0,98–1,13 s (típico 1,03) |
| Entrada bloqueada por bandera | ≈ 0,73 s | ≈ 1,03 s (+0,30 s) |
| 15 banderas seguidas | ≈ 11 s | ≈ 15,5 s (+4,5 s) |
| Lectura | Anticipación de 0,23 s: se lee sin frenar | Mejor sensación de peso, pero cada marca es una pausa |

Razón: el jugador marca muchas banderas por partida, cada una bloquea la entrada de `probe` y `flag` hasta el impacto, y un buscaminas pide ritmo. Los +0,30 s por bandera de B se acumulan. El peso lúgubre de Tento se consigue con la anticipación (carga atrás, pierna mala que arrastra) y el hitstop, no alargando la espera. B queda como alternativa solo si el CEO pide más peso: valdría suelta f16, impacto 0,98–1,13 s, criterio 2 con esos números. No se aplica.

**Entrada durante el gesto (cabe en una frase: el estado manda, no el reloj).**
- Entre 0,00 y la suelta (0,23 s, anticipación): Tento **no se mueve** y no acepta acciones, como hoy en el bloqueo de 0,2 s.
- Entre la suelta y el impacto: Tento **ya puede caminar** y mirar con la cámara; **no acepta `probe` ni `flag`** (suena `blocked_tap` solo si lo pulsa; el resaltado destella como en §8.3). La losa del vuelo queda reservada: `probe` o `flag` sobre ella siguen bloqueados hasta el impacto.
- Tras el impacto, la vibración no bloquea nada: se puede sondear la losa la misma frame.
- El `flag_action_lock_s` (0,2 s) **deja de gobernar al poner**: lo sustituye la regla de arriba. Sigue en vigor para quitar.
- Quitar bandera sobre una losa con bandera **en el aire**: bloqueado (aún está `COVERED`).

**Si llega algo con la bandera en el aire (no se planta, no hay estado a medias):**

| Evento | Resultado |
|---|---|
| Derrota o victoria | No puede ocurrir por sondeo (bloqueado durante el vuelo). Por seguridad: el proyectil se borra al instante, la losa no cambia, `flags_count` no cambia, sin `flag_placed` |
| Reinicio (`restart`) | Proyectil borrado en el mismo frame, vibración cortada, reserva de losa liberada, carcaj en 3, bloqueos a cero. Reinicio durante la vibración: la bandera desaparece con el resto (§8.4) |
| Cascada que alcance la losa en vuelo | No puede ocurrir (no hay sondeo en vuelo). Si ocurre por otra vía: la losa se abre, el proyectil se borra, no se planta |
| Cascada que quita una bandera en plena vibración | La vibración se corta y vale el salto normal de §5.4 |
| Pausa | El vuelo, el reloj de anticipación y la vibración se congelan y siguen al reanudar |
| Cambio de sector o losa objetivo mientras vuela | No afecta: la losa se capturó al pulsar |

**Carcaj.** Visible a la espalda con **3 banderas** en reposo (2 mínimo visibles mientras se ha sacado una). Es decorativo: no hay munición ni recuento en HUD. Al sacar la bandera (t = 0, pulsación) se oculta una (`flag_1`); vuelve sola a los 0,60 s **desde la pulsación** (fundido de 0,2 s), aunque el proyectil siga en vuelo. Nunca se queda vacío ni muestra menos de 2. Con reinicio vuelve a 3 al instante.

**Interruptor.** `mole.flag_throw_enabled` (bool, por defecto `true`). `false` = gesto anterior (v5), con T.3 y §8.2 al pie de la letra y `flag_action_lock_s`. Se lee al iniciar la acción, no a mitad: cambiarlo en vuelo no corta el lanzamiento en curso.

#### T.8.1 Claves de datos [v2.5, T-397: ubicación decidida]
**Ubicación: bloque `mole` de `board.json` (línea 545), claves `mole.flag_throw_*`** (decisión nocturna del Productor; sustituye a la propuesta en `character`). **[v2.7.1, T-406]** Estado del código a 2026-12-17: `mole.gd` y `board.json` **ya tienen las claves `flag_throw_*`** con estos valores (release 0,23, vuelo 0,45–0,60, hitstop 0,05); manda el código si difiere en nombre. (Texto previo, historial: «aún no tienen ninguna clave».) Lista provisional: `flag_throw_enabled` true, `flag_throw_release_s` 0,23 (**[v2.7]** respaldo; manda el marcador `release`), `flag_throw_flight_min_s` 0,45, `flag_throw_flight_max_s` 0,60, `flag_throw_near_m` 1,5, `flag_throw_far_m` 3,0, `flag_throw_apex_m` 0,9, `flag_throw_wobble_s` 0,40, `flag_throw_wobble_deg` 12 (vara clavada: vibración amortiguada, nodo de la vara, `rotation.z` en el plano de lanzamiento, simétrica ±12° desde la vertical (78° desde el suelo) que decae a 0 en `flag_throw_wobble_s`), `flag_throw_rest_tilt_deg` 2 (inclinación final de reposo de la vara, mismo nodo y eje, signo hacia el lado del que vino el lanzamiento; módulo 2° desde la vertical (88° desde el suelo)), `flag_quiver_refill_s` 0,60, `flag_quiver_fade_s` 0,2. `board.json` no lo toco yo.

**[v2.6, T-402] Claves nuevas (provisionales; la definitiva la fija Fernando en T-392.1, y si el código ya tiene otra, manda el código).** Respaldo: `research/T-394-lanzar-clavar.md` § T-400.
| Clave propuesta | Valor | Rango | Notas |
|---|---|---|---|
| `mole.flag_throw_hitstop_s` | 0,05 | 0,03–0,07 | Segundos de reloj sin escala; ignora `time_scale`. Solo proyectil y cámara. Poner 0 lo desactiva |
| `mole.flag_throw_wobble_hz` | 8,0 | 5–14 (**siempre < 15**) | Primer modo de voladizo: f = 0,56·√(EI/μ)/L². Para madera de 10 mm, 8 Hz ≈ 0,85 m de asta libre (0,5 m ≈ 23 Hz, se vería como borrón). Si el asta del juego es corta o gruesa, calcular con su longitud libre y diámetro, o fijar el valor visible y no el físico. A 30–60 fps, más de 15 Hz no se lee como oscilación |
| `mole.flag_throw_wobble_zeta` | 0,20 | 0,15–0,30 | Razón de amortiguamiento. Sustituye al ζ 0,10 de la propuesta previa |
| `mole.flag_throw_wobble_s` | 0,40 | 0,4–0,5 | Ya listada arriba; corte de la oscilación |
La suelta **no es una clave de datos**: se lee del marcador `release` del clip. **[v2.7, T-402b] Incoherencia resuelta, opción A:** clip de 16 f a 30 fps (0,53 s) con `release` en f7 (0,233 s, ±0) y `grab` en f3; `flag_throw_release_s` 0,23 solo es respaldo. La propuesta de 36 f / f16 de T-394 queda descartada por ritmo (+0,30 s de entrada bloqueada por bandera; tabla en T.8). Si Paco entrega otro marcador, vale `impacto = suelta + vuelo` y se recalcula la tabla.

**[Nota 2026-12-18, T-425 (cierra T-421)] Clave de fundido y parámetros pendientes del clip real.** `mole.flag_quiver_fade_s` = 0,2 ya está en `design/data/minesweeper3d/board.json` y `game/data/minesweeper3d/board.json` (misma clave que lee `mole.gd`, línea 889, con respaldo 0,2). Sin cambiar ningún valor aprobado, contra `design/plans/T-392.3-flag_throw-requisitos.md` quedan **pendientes de ajustar con el clip real de Paco**:
1. `flag_throw_marks` (`grab` 3, `release` 7, en `board.json`): confirmar que los marcadores del clip coinciden; si no, vale el marcador y se recalcula la tabla de T.8.
2. `flag_throw_release_s` 0,23 (respaldo) = f7/30 = 0,2333; comprobar el redondeo frente al marcador.
3. Tolerancia de `release`: T.8.4-2 y criterio 56 hablan de ± 1–2 f sobre el impacto, el validador C3 exige f7 exacto (±0). Vale el validador para el marcador; ± 1–2 f solo para el impacto medido.
4. Texto de T-402/T-394 con `release` f16 ± 2 y clip de 36 f: descartado (opción B, no vigente). Si queda en briefs o datos, es resto antiguo.
5. Banderas del carcaj: T.8.3 dice `flag_1..4` (3 visibles en reposo); el §1512 de la spec dice `flag_1..3`; `mole.gd` usa además `flag_quiver_rest_bone` = `flag_4` (sin clave en `board.json`, respaldo en código). Fijar con el rig real cuántas hay y cuál es la de reposo.
6. Ocultar `flag_1`: el código la oculta en t = 0 (al sacar), no «al soltar»; reaparece a pulsación + 0,60 s. La diferencia con la suelta (≈ 0,23 s) la decide el CEO viendo el clip: la mano debe tener ya la bandera en f3 (`grab`).
7. Los frames del clip son f0–f15 (16 f); T.8 y T.8.3 ya dicen f0–f15. Comprobar que no quede «f0–f16» en otros documentos.
8. Anticipación (mano al carcaj ≤ 0,30 m en f0–f4, validador C5) y retorno a `idle` antes del impacto (≥ 0,68 s): solo se verifican a ojo con el clip.
`flag_quiver_fade_s` no está en el rango de ningún criterio; se ajusta a ojo (0,15–0,3 s).

#### Palancas de peso (si el CEO pide más impacto) [v2.7.2, T-412]
**Reserva, no vigente.** Ningún valor de esta tabla se aplica hasta que el CEO revise el clavado in-game y pida más peso; los valores vigentes de T.8 y T.8.1 no cambian. Fuente: `research/T-408-referencias-clavado.md`. Orden = orden de aplicación recomendado (T-408): primero audio, después hitstop, polvo y oscilación; se aplican de una en una y se comparan a ojo. Refs. 1–4 de T-408 son fuentes leídas; la frecuencia y duración de la oscilación no tienen fuente.

| Palanca | Clave de `board.json` | Valor vigente | Valor propuesto | Fuente | Quién la aplica |
|---|---|---|---|---|---|
| 1. Capa grave del SFX, sincronizada con el contacto | nueva: `mole.flag_throw_impact_low_layer` (bool; la capa va como variante del SFX `flag_throw_impact`, alineada a la marca `flag_stick`) | no existe: `flag_throw_impact` sin capa grave medida | capa grave añadida, alineada al fotograma del contacto (±1 frame) | T-408 ref. 4 (peso = grave + sincronía exacta; bajar el ambiente justo antes realza el impacto) | `sound-designer` (audio); `gameplay-programmer` (cableado de la marca, con `model: sonnet`) |
| 2. Hitstop | `mole.flag_throw_hitstop_s` | 0,05 s | 0,07–0,08 s; **tope 0,10 s** (la spec admitía hasta 0,07: ampliar el rango a 0,10 si se aplica) | T-408 ref. 2 (ejemplo 0,08 s); refs. 1 y 4 (corto y con tope). El tope de 0,10 s es de T-408 | `gameplay-programmer` (dato, `model: sonnet`) |
| 3. Polvo arrancando al final del hitstop | nueva: `mole.flag_throw_dust_after_hitstop` (bool; propuesto `true`) | el polvo sale en el frame del impacto, sin ligarlo al hitstop | arranca en el fin del hitstop, con reloj sin escala, para que `time_scale` no lo congele | T-408 ref. 2 (lo que avanza con `delta` se frena con `time_scale`; verificarlo en el proyecto) | `tech-artist` (VFX); `gameplay-programmer` (orden de arranque) |
| 4. Oscilación más lenta y larga | `mole.flag_throw_wobble_hz`; `mole.flag_throw_wobble_s`; `mole.flag_throw_wobble_zeta` (se queda) | 8 Hz; 0,40 s; ζ 0,20 | **6 Hz; 0,50 s; ζ 0,20 sin cambio** | Frecuencia y duración: **propuesta propia** (T-408, sin fuente; probar a ojo). ζ 0,20: T-408 ref. 3 | `gameplay-programmer` (datos, `model: sonnet`) |

Notas de aplicación (no cambian nada hoy):
- Con hitstop 0,07–0,08 s el fin visual del gesto sube 0,02–0,03 s; el impacto con `FLAGGED` y la entrada bloqueada no cambian (el hitstop no bloquea a Tento).
- Con 6 Hz y 0,50 s, `wobble_s` está en su rango (0,4–0,5) y `wobble_hz` en el suyo (5–14, < 15). El criterio 10 (< 5 % de amplitud a 0,3 s) ya no se cumple con 6 Hz y ζ 0,20 (la envolvente exp(−ζ·2π·f·t) da ≈ 10 % a 0,3 s y ≈ 5 % a 0,4 s): si se aplica, reescribir el criterio a «< 5 % a 0,4 s, cortada a ≤ 0,5 s».
- T-408 añade cifras de motas de polvo (tamaño, velocidad), que son propuesta propia suya y no entran en esta reserva por no estar pedidas.

#### T.8.2 Feedback
Visual: anticipación de hombro, arco con estela corta (sin cola cartoon), polvo de 0,15 s al impacto y la oscilación. Sonoro (T-396; cableado en `audio.gd`, marca del lanzador → sonido): `flag_draw` (marca `flag_draw`, al sacar la bandera del carcaj, t = 0); `flag_whoosh` (marca `flag_release`, silbido corto seco en la suelta); `flag_throw_impact` (marca `flag_stick`, en el impacto, no antes). Cada uno rota variantes `_02`/`_03` en round-robin sin repetir. Sin fichero de impacto cae a `mast_plant`.

#### T.8.3 Assets que hacen falta
- **artista-3d:** clip `flag_throw` en `tento_v31` (**[v2.7] 16 f a 30 fps = 0,53 s**, `release` en f7 = 0,233 s exacto (±0, como el validador C3), `grab` en f3 (0,10 s); golpe adelante f5–f7, follow-through y recuperación f8–f15, sin retención larga; el rig tiene 4 huesos `flag_1..4` en `quiver` (3 visibles en reposo, ver T.8.2), bandera de mano, mano derecha al carcaj, lanzamiento por encima del hombro derecho y retorno a `idle`). El clip `flag` actual se conserva para quitar.
- **tech-artist / programador:** proyectil de bandera (la malla de bandera existente), polvo de impacto, oscilación (puede ser procedural).
- **sound-designer (T-392.2/T-396, ya entregados):** `flag_draw`, `flag_whoosh` y `flag_throw_impact`, cada uno con variantes `_02`/`_03` (round-robin). Sustituyen al `flag_throw.ogg` previsto; `flag_plant` queda solo para quitar y para `flag_throw_enabled = false`.

#### T.8.4 Criterios de aceptación (T-8.x)
1. Al pulsar `flag` sobre una losa tapada, la casilla **sigue `COVERED` y el contador no cambia** hasta el impacto; en el impacto pasa a `FLAGGED` y el contador baja 1 (±1 frame).
2. **[v2.7, opción A]** La suelta ocurre en el marcador `release` (f7 = 0,233 s exacto); el vuelo vale `lerp(0,45; 0,60; clamp((d − 1,5)/1,5; 0; 1))` s (0,50 s a 2,0 m); el impacto = suelta + vuelo cae entre 0,68 y 0,83 s (± 2 f) según la distancia; el clip `flag_throw` dura 16 f (0,53 s) y vuelve a `idle` antes del impacto.
3. Durante el vuelo `probe` y `flag` (sobre cualquier losa) suenan `blocked_tap` y no cambian nada; Tento sí camina. Durante la anticipación no camina.
4. `restart` en cualquier frame entre la pulsación y el fin de la vibración deja 0 banderas lanzadas en escena, contador 15, carcaj en 3, sin bloqueos y la losa tapada.
5. Pausa en vuelo: el proyectil queda quieto y aterriza al reanudar con el mismo tiempo restante.
6. El carcaj muestra 3 banderas en reposo y nunca menos de 2; la bandera de la mano coincide con la que falta.
7. `flag_throw_enabled = false` ejecuta el gesto anterior sin errores y sin proyectil.
8. Quitar una bandera se comporta exactamente como antes (0,12 s, encogerse 0,15 s, `flag_remove`).
9. **Reentrada (D-024b):** repetir 5 veces «lanzar, reiniciar a mitad de vuelo, lanzar» deja el mismo estado final que a la primera (0 proyectiles huérfanos, bloqueos a cero, contador 15, carcaj en 3). Pulsar `flag` 10 veces seguidas sobre la misma losa produce **una** bandera y 9 `blocked_tap`.
10. **[v2.6]** Hitstop de 0,05 s ± 1 f en el impacto, idéntico con `time_scale` 0,5 y 1,0 (se mide en segundos reales). La vibración con ζ 0,20 y 8 Hz queda bajo el 5 % de amplitud a 0,3 s y cortada a ≤ 0,5 s; `wobble_hz` nunca ≥ 15. La suelta ocurre en el frame del marcador `release` (f7, ±0; el validador C3 lo exige exacto); cambiar el marcador en el clip la mueve sin tocar código.

#### T.8.5 Casos límite
1. Pulsar `flag` en `READY` vale (no arranca el cronómetro, §8.2).
2. Losa a < 1,05 m o fuera de rango: sin objetivo, no hay gesto (como hoy).
3. Bandera lanzada sobre la losa en la que está Tento: se planta igual; el solape con el modelo se acepta (§15.9).
4. Muchas banderas puestas seguidas: cada una espera su impacto (~0,8 s), no se apilan proyectiles.

#### T.8.6 Enganche del clip (T-455) [v2.8, 2026-12-18; v2.9 T-463, 2026-12-18: D-064 A3+B1, `flag_quiver_hide_on="release"` por defecto, E-13, M9 aceptado; v2.10 T-467, 2026-12-18: tabla evento → fichero de sonido; v2.11 T-468, 2026-12-18: offsets de respaldo de la mano = valores de T-459]
**Para:** Fernando (gameplay-programmer, `model: sonnet`), cuando Paco entregue T-392.3 y Miriam lo importe con `tools/lib/pipeline/import_tento_assets.py flag_throw`. **Manda sobre** la línea 0,00 y 0,23 de la tabla de T.8 solo en **cuándo** se disparan los eventos; los tiempos de diseño no cambian (release f7 = 0,233 s, vuelo, impacto 0,68–0,83 s). Quitar bandera y `flag_throw_enabled = false` no cambian.

**Estado de partida (código de T-392.1, leído el 2026-12-18).** `mole.gd` `_try_flag_throw` programa la suelta con `GameState.call_later(_anticip_s, _throw_release.bind(cell))` y la reposición del carcaj con otro `call_later` (los dos son `SceneTreeTimer`). `flag_draw` y `flag_strap` salen en t = 0. Con clip, `_anticip_t = -1` (sin inclinación), pero `_throw_release` arranca igual el retroceso procedural (`_recoil_t = 0`). `MoleAnimatorTree` ya sondea el cabezal de `flag_throw` (`parameters/Locomotion/flag_throw/current_position`) y emite `marker_reached(&"grab")` y `marker_reached(&"release")` con los frames de `board.json` → `mole.flag_throw_marks` (respaldo `V5_MARK_FRAMES`: `grab` 3, `release` 7). **El glTF no lleva los pose markers** (lo dice `import_tento_assets.py`): Miriam comprueba en Blender que valen `grab` 3 y `release` 7, y en el juego salen de `board.json`.

##### 0. Evento de la spec → fichero que suena (v2.10 T-467)
El nombre del evento **no** es el nombre del fichero. Verificado por T-464 en `game/scripts/autoload/audio.gd` (diccionario de líneas 162–168) y existencia comprobada en `game/assets/audio/sfx/` el 2026-12-18. Solo documenta; no cambia E-1 a E-13.

| Evento (spec) | Momento | Fichero real (variantes, `.ogg`) |
|---|---|---|
| `flag_draw` (marca `grab`, f3) | sacar la bandera | `flag_draw`, `flag_draw_02`, `flag_draw_03` |
| `flag_release` (marca `release`, f7) | suelta | `flag_whoosh`, `flag_whoosh_02`, `flag_whoosh_03` |
| `flag_stick` | impacto, 0,68–0,83 s | `flag_throw_impact`, `flag_throw_impact_02`, `flag_throw_impact_03` |

Ruta: `game/assets/audio/sfx/<fichero>.ogg`. Cadena de respaldo del impacto: `flag_throw_impact` → `mast_plant`. Detalle en `audio/plans/T-464-flag_throw-audio.md`.

##### 1. Qué dispara la suelta: el marcador leído del cabezal (no pista de método)
- **Decisión:** la suelta la dispara `marker_reached(&"release")` del animador, que ya cruza el tiempo `release / fps` sobre el cabezal real del clip. **No se añade pista de método** al clip: el glb no trae los marcadores, una pista de método habría que inyectarla en la importación (otra fuente de verdad), y el sondeo del cabezal ya respeta pausa, `time_scale`, mezcla y reinicio del clip.
- Una sola fuente de verdad del momento: `mole.flag_throw_marks.release` (frame a 30 fps). Moverla en `board.json` mueve la suelta sin tocar código (criterio 10 de T.8.4).
- `mole.gd` conecta ya `animator.marker_reached`; en `_on_animator_marker_reached` añade: `marker == &"release"` **y** `_current_anim == ANIM_FLAG_THROW` **y** el latch armado → `_throw_release(_throw_cell)`.
- El nombre crudo `release` que el animador reenvía por `Events.mole_marker` (porque `flag_throw` está en `EVENT_CLIPS`) **no** suena: Audio solo mapea `flag_release`. El whoosh sale una vez, de `_throw_release`, como hoy.

##### 2. Latch, sin Timer (reentrada, D-024b)
Estado nuevo en `mole.gd` (nombres orientativos; manda el código si ya hay otro):

| Variable | Tipo | Se arma | Se consume / se limpia |
|---|---|---|---|
| `_release_armed` | bool | en `_try_flag_throw` | en `_throw_release` (pasa a `false` antes de nada más) y en `_cancel_throw` |
| `_draw_armed` | bool | en `_try_flag_throw`, solo con clip | al emitir `flag_draw` y en `_cancel_throw` |
| `_throw_elapsed_s` | float | 0 en `_try_flag_throw` | suma `delta` de física mientras `is_throwing()`; a 0 en `_cancel_throw` |
| `_refill_left_s` | float | `flag_quiver_refill_s` en `_try_flag_throw` | resta `delta`; al llegar a 0 repone el carcaj una vez y queda en −1; −1 en `_cancel_throw` (que ya repone al instante) |

Reglas:
1. **Ningún paso del lanzamiento usa `call_later`, `create_timer` ni `Timer`.** Se quitan los dos `call_later` de `_try_flag_throw`. Todo cuenta con el `delta` de `_physics_process` del topo (se congela en pausa como hoy) o con el cabezal del clip. Así reloj y animación no pueden desfasarse, y un reinicio no deja llamadas colgadas. `_quiver_gen` puede quedarse como guarda extra, pero ya no hace falta.
2. `_throw_release` empieza con `if not _release_armed: return` y pone `_release_armed = false`. Una segunda llamada en el mismo frame (marcador + respaldo) no hace nada.
3. Un `release` que llegue sin latch armado (resto de un clip viejo tras un reinicio, mezcla de salida, clip relanzado) se ignora sin aviso.
4. Pulsar `flag` con un lanzamiento en curso sigue bloqueado (`blocked_tap`, T.8 «Entrada durante el gesto»): no re-arma nada ni relanza el clip.
5. `_cancel_throw` (reinicio, derrota, victoria) limpia todo el estado de la tabla en el mismo frame. Es idempotente: dos llamadas seguidas no fallan ni cambian nada.
6. **Bloqueo de la anticipación por estado:** Tento no camina **hasta que `_release_armed` pasa a `false`** (suelta o cancelación), no hasta que se agote `_lock_left_s`. Si se deja `_lock_left_s`, su valor es el tope del respaldo (punto 3), nunca menor que la suelta real.

##### 3. Respaldo (sin clip, o con clip que no da la marca)
- **Sin clip** (`not animator.has_clip(ANIM_FLAG_THROW)`; `flag_throw` no está en `REQUIRED_CLIPS`, así que no hay suplente): se queda el brazo procedural actual. Inclinación atrás con `_anticip_t` y suelta cuando `_anticip_t >= throw_release_s()` (= `flag_throw_release_s`, 0,23), comprobada en `_step_lean` / `_step_throw`, con el mismo latch. Retroceso procedural tras la suelta, como hoy. `flag_draw` en t = 0.
- **Con clip pero sin marcador** (el árbol rechaza la acción porque no está en `Locomotion`, una mezcla corta el clip o `flag_throw_marks.release` cae fuera del clip): perro guardián. Si `_release_armed` sigue en `true` cuando `_throw_elapsed_s >= minf(throw_release_s(), largo_del_clip) + flag_throw_release_grace_s`, se suelta igual (`_throw_release`), se emite **un** `push_warning("flag_throw: release por respaldo")` y se suma `throws_release_fallback += 1` (contador público para tests). La bandera nunca se pierde ni deja la entrada bloqueada.
- Clave nueva: `mole.flag_throw_release_grace_s` = **0,10** s (3 f a 30 fps; rango 0,05–0,20). Con el clip correcto no se usa nunca.
- **Con clip no hay inclinación ni retroceso procedural:** `_visual.rotation.x` (nodo `_visual`, eje X local; sin clip: + = torso atrás y hocico arriba, − = torso delante y hocico abajo) vale 0 durante todo el gesto (el clip ya hace el cuerpo). `_recoil_t` solo arranca en el camino sin clip.

##### 4. Sincronía de `flag_draw` con «mano a la espalda»
- «Mano a la espalda» = marcador `grab` (f3 = 0,100 s): la mano toca la bandera del carcaj (brief T-392.4, M1). El sonido de sacar la bandera nace ahí, no en la pulsación.
- **Con clip:** `flag_draw` se emite en `marker_reached(&"grab")` con `_current_anim == ANIM_FLAG_THROW` y `_draw_armed`; se consume el latch. Si `release` llega y `_draw_armed` sigue en `true` (marcador `grab` perdido), `flag_draw` se emite justo antes de `flag_release`, en el mismo frame, para que el orden draw → whoosh se conserve siempre.
- **Sin clip:** `flag_draw` sigue en t = 0, como hoy (no hay mano que mirar).
- `flag_strap` (T-434) sigue en t = 0 en los dos caminos: la correa roza cuando el hombro arranca (f1), antes de la mano.
- `flag_effort` sigue pegado a `flag_release`. `flag_stick` y `flag_throw_impact` no cambian.

##### 5. Origen del proyectil y bandera del carcaj
- **Origen:** con clip, el proyectil nace en la posición mundo del hueso `mole.flag_throw_hand_bone` (clave nueva, por defecto `"RightHand"`) en el frame de la suelta. Si el esqueleto no tiene ese hueso, o no hay clip, se usan los desplazamientos de datos de hoy (`flag_throw_hand_up_m` 1,29, `_side_m` 0,3, `_forward_m` 0,2). Ya están cuadrados (T-459) con la mano de Paco en f7, para que el camino de respaldo coincida con la mano real (rig Z-up: mira −Y, la derecha es −X).
- **Bandera del carcaj:** clave nueva `mole.flag_quiver_hide_on`, valores `"release"` (**por defecto**, D-064 A3: se oculta `flag_1` en la suelta, en el mismo frame en que nace el proyectil, y se ve en la mano de f3 a f7 tal como la anima Paco) o `"press"` (comportamiento antiguo, se oculta al pulsar; queda como interruptor de emergencia). Sin clip vale siempre `"press"`. La reposición sigue a pulsación + `flag_quiver_refill_s` (0,60); con `"release"` se repone en `max(0,60; suelta + flag_quiver_fade_s)` desde la pulsación, para que nunca reaparezca antes de ocultarse. **Cerrado** por D-064 (CEO, 2026-12-18, opción A3); sin preguntas abiertas.
- **Nota M9 (D-064 B1):** el codo no pasa por encima de la cabeza. Se acepta como límite del rig de Tento; no hay tarea de rig ni criterio asociado.

##### 6. Interruptores de `board.json` (sección `mole`)
| Clave | Valor | Efecto en el enganche |
|---|---|---|
| `flag_throw_enabled` | `true` (ya está) | `false` → gesto v5/v4 de antes: no se reproduce `flag_throw`, no se arma ningún latch, no hay proyectil. Se lee **al pulsar**: cambiarlo a mitad no corta el lanzamiento en curso (T.8 «Interruptor») |
| `flag_throw_use_clip` (nueva) | `true` | `false` → camino procedural aunque el glb traiga el clip. Sirve para comparar los dos delante del CEO y como interruptor de emergencia si el clip sale mal. Se lee al pulsar |
| `flag_throw_marks` | `{grab: 3, release: 7}` (ya está) | Frames del marcador. Única fuente del momento de `grab` y `release` con clip |
| `flag_throw_release_s` | 0,23 (ya está) | Solo camino sin clip y tope del respaldo |
| `flag_throw_release_grace_s` (nueva) | 0,10 | Margen del perro guardián (punto 3) |
| `flag_throw_hand_bone` (nueva) | `"RightHand"` | Hueso de origen del proyectil (punto 5) |
| `flag_quiver_hide_on` (nueva) | `"release"` (D-064) | Cuándo se oculta `flag_1` (punto 5) |

Las claves nuevas van con respaldo en `THROW_DEFAULTS` (o equivalente) y en `design/data/minesweeper3d/board.json` + `game/data/minesweeper3d/board.json` con el mismo valor. El camino elegido (clip o procedural) se decide **una vez al pulsar**: `usa_clip = flag_throw_use_clip and animator.has_clip(ANIM_FLAG_THROW)`, y se guarda para todo el lanzamiento.

##### 7. Criterios de aceptación (E-1 a E-13)
Tolerancia de tiempo: ± 1 tick de física salvo que se diga otra cosa. «Con clip» en los tests = clip `flag_throw` de prueba (16 f, 30 fps, `LOOP_NONE`, una pista cualquiera) inyectado en la biblioteca del `AnimationPlayer` del modelo; si el árbol no puede reconstruirse en el test, Fernando añade el gancho de prueba mínimo que haga falta.
1. **E-1 Suelta por marcador.** Con clip, `flag_release` se emite una vez, a 0,233 s de la pulsación. Con `flag_throw_marks.release = 8`, a 0,267 s, sin cambiar código.
2. **E-2 Sin Timer.** Ningún `call_later`, `create_timer` ni nodo `Timer` en el camino del lanzamiento: `grep` en `mole.gd` entre `_try_flag_throw` y `_refill_quiver` no da ninguno, y el número de `SceneTreeTimer` vivos no sube al pulsar `flag` (lo mide el test).
3. **E-3 Respaldo sin clip.** Sin clip, la suelta llega a `flag_throw_release_s` (0,23 s), la inclinación procedural se ve (`_visual.rotation.x > 0` durante la anticipación; nodo `_visual`, eje X local, signo +, sentido visual: con la malla mirando a −Z, X positivo = el torso se inclina hacia atrás y el hocico sube; X negativo = torso hacia delante y hocico abajo, medido en T-499; D-070 A: el código se corrige para que la anticipación sea X+ y el latigazo X−) y el impacto cae en 0,68–0,83 s (± 2 f), como en T.8.4-2.
4. **E-4 Sin procedural con clip.** Con clip, `_visual.rotation.x == 0` en todos los ticks desde la pulsación hasta el fin del retroceso.
5. **E-5 Perro guardián.** Con clip y `flag_throw_marks.release = 99`, la suelta ocurre a `largo_del_clip + flag_throw_release_grace_s` (0,533 + 0,10 s), `throws_release_fallback == 1`, hay un solo aviso y la casilla acaba `FLAGGED`.
6. **E-6 `flag_draw` en la mano.** Con clip, `flag_draw` sale a 0,100 s (marcador `grab`) y siempre antes de `flag_release`. Sin clip, en t = 0. `flag_strap` sale en t = 0 en los dos casos. Cada uno, una vez por lanzamiento.
7. **E-7 Dos marcas seguidas.** Pulsar `flag` 2 veces en el mismo tick y 10 veces seguidas durante la anticipación da 1 proyectil, 1 `flag_draw`, 1 `flag_release`, 1 `flag_stick` y 9 `blocked_tap` (cuadra con T.8.4-9).
8. **E-8 Reinicio a media animación.** Para cada frame de reinicio f0, f3, f5, f7, f8 y f15 del clip: tras el reinicio, 0 `flag_release` y 0 proyectiles hasta la siguiente pulsación; `_release_armed == false`, `_draw_armed == false`, `_refill_left_s < 0`, carcaj en 3, sin bloqueos, losa tapada y contador 15. La siguiente pulsación da exactamente 1 suelta, a 0,233 s de **esa** pulsación.
9. **E-9 Reentrada larga.** 5 ciclos de «lanzar, reiniciar en un frame al azar del clip, lanzar» terminan en el mismo estado que un solo lanzamiento limpio (mismas variables de E-8, `throws_landed` y `throws_started` cuadran).
10. **E-10 Pausa.** Pausar en f5 y reanudar a los 2 s: la suelta llega a 0,233 s de tiempo de juego (pausa excluida), en los dos caminos.
11. **E-11 Interruptores.** `flag_throw_enabled = false`: 0 reproducciones de `flag_throw`, 0 proyectiles, gesto anterior. `flag_throw_use_clip = false` con clip cargado: camino procedural (E-3). Cambiar cualquiera de los dos a mitad de un lanzamiento no altera ese lanzamiento.
12. **E-12 Origen y carcaj.** Con clip y hueso `RightHand`, el proyectil nace a ≤ 0,10 m del origen mundo del hueso en el tick de la suelta. Con `flag_quiver_hide_on = "release"`, el carcaj muestra 3 hasta la suelta y 2 desde ese tick. Con `"press"`, 2 desde la pulsación. En los dos casos vuelve a 3 sin que la bandera reaparezca antes de ocultarse.
13. **E-13 Una sola bandera en f7 (D-064).** Con clip y `flag_quiver_hide_on = "release"` (valor por defecto): `flag_1` es visible en todos los ticks de f3 (0,100 s) a f7 (0,233 s) y en el tick de la suelta `flag_1.visible` pasa a `false` y el proyectil existe (`is_inside_tree()`), ambos en el **mismo tick** (diferencia 0 ticks, no ± 1). En ningún tick de la pulsación al impacto el test cuenta `flag_1 visible + proyectiles vivos` ≠ 1 entre f3 y la suelta, ni ≠ 1 justo después (nunca 2, nunca 0). Antes de f3, `flag_1` visible y 0 proyectiles; el carcaj muestra 3 hasta la suelta.

##### 8. Tests headless
En `game/tests/core/test_flag_throw_integration.gd` (o un `test_flag_throw_clip.gd` hermano), con el runner headless de siempre: un test por criterio E-1 a E-13, con el contador de eventos de `Events.mole_marker` y los tiempos medidos en ticks de física. Los tests existentes de `test_flag_throw.gd` y `test_flag_throw_integration.gd` siguen en verde sin cambios de valores. Prueba manual final (no headless): una partida con el clip real, 0 avisos de «release por respaldo» en el log en 15 banderas seguidas.

##### 9. Assets
Ninguno nuevo. Usa el clip de T-392.3 (Paco), el glb de Miriam y los SFX ya entregados de T-392.2 (`flag_draw`, `flag_whoosh` y `flag_throw_impact`, con sus variantes `_02`/`_03`).

---

## Parte O — Orox [v3.2] [aparcado: Orox, T-381] (T-260; solo vale con `use_orox = true`; con Tento manda la Parte T)

Fuente: `design/gdd/minesweeper3d/gdd.md` **v3.2** (T-255) y `design/gdd/orox/gdd.md` §6 (chips). Donde esta parte choque con la Parte V o con el texto antiguo, **manda la Parte O**.

**Cómo se lee el resto del documento.** Todo el texto de la Parte V y de §1–§18 que describe al personaje anterior (pelo, hocico, olfateo, carcaj, muleta, pierna mala, arrastre del pie, tos) es **material reservado**: no se implementa para Orox y queda solo como historial y como reserva por si un puzzle futuro lo recupera (T-145.2). Esas menciones llevan la marca **[reservado]** en la misma línea. Las reglas, los tiempos de juego, la cámara, los glifos, las balizas, la sala y la casa **siguen vigentes** con Orox en lugar del personaje anterior.

### O.1 Nombres y claves (L-011)

| Texto | Código y datos (no cambian) |
|---|---|
| Orox | `mole`, `mole_*`, `MoleController`, `mole_animator_tree.gd` |
| Palma (sondeo) | `probe`, `probe_*`, `probe_stick_deg` y `flag_stick_deg` (la clave conserva el nombre; ver O.3) |
| Atenuación de glifos al pasar Orox | `glyph_3d.tento_fade_radius_m`, `tento_fade_exit_m`, `tento_fade_opacity`, `tento_fade_s` (**no se renombran**) |
| Andar lento / rápido | ranuras `walk_limp_slow` / `walk_limp` del `AnimationTree` (los nombres se quedan; los clips de Orox se cargan en esas ranuras) |
| Claves de Tento (T-376: vigentes con `use_orox = false`) | `animation.victory_hit_frames`, `animation.walk_drag_start_frame`, `animation.run_drag_start_frame`, marca `stick_plant`, `idle_sniff_add`: **vuelven a disparar sonido y efecto**. Los bloques `animation_v31` / `character_v31` son el modelo v31 que carga el juego. Con Orox aparcado, esas claves no se leían. Lo que depende de D-052 (derrota) y D-053 (sondeo) sigue como estaba |
| Claves borradas (T-277, T-280) | `animation.defeat_loop_cough_frames` y el marcador `defeat_cough`: la tos de Tento ya no existe. Ya no están en `board.json` y **nada debe leerlas ni buscarlas** |

### O.2 Velocidad de Orox — pendiente: medir con el rig real (L-074, L-083)

- **No se fija aquí.** La velocidad de Orox la calcula diseño con el rig real de T-145.4: longitud de pierna y altura de cadera medidas en el rig, paso que cabe con IK sin hundir la cadera, cadencia y **prueba de Froude** (Fr = v² / (g · L) < 0,5 al andar; si se pasa, el clip tiene que ser de trote o carrera). No se copia ninguna cifra del personaje anterior.
- **Suelo innegociable: 1,8 m/s** de velocidad máxima de juego (pilar 4, «Ronda corta, corte seco»). Si el rig no llega andando, se cubre con un clip de trote o carrera en la ranura rápida, nunca bajando el suelo.
- **Mientras tanto** `board.json` conserva los valores actuales (`character.max_speed_mps` 1,25, `two_gears` 0,65 / 1,25, `walk_run_threshold_mps` 0,91) para no romper el juego. Están **por debajo del suelo** y son provisionales.
- Todas las cifras de velocidad de V.3, §6.4, §6.5, §17 y de los criterios V-1, V-2, V-3, V-5 y V-8 quedan **en suspenso** hasta la medición. Criterio que sustituye a V-1: «con la velocidad medida, Orox llega a ≥ 1,8 m/s con WASD y cruza el tablero de sur a norte (20 m) de parado en ≤ 11,5 s».
- **[DECISIÓN PENDIENTE — game-designer, tarea aparte]** Medición con el rig T-145.4 y nueva tabla de locomoción. Depende de que exista el rig con IK.

### O.3 Sondeo y baliza con la palma (D-018 A)

- **`probe`:** Orox se agacha y **apoya la palma plana** de la mano derecha sobre la losa objetivo. El contacto es el impacto (`impact` f3 = 0,10 s, sin cambio). La lógica, el bloqueo de 0,15 s y la losa capturada al pulsar no cambian. Ningún objeto en la mano.
- **Alcance:** `probe_reach_m` 0,95 m sigue siendo el objetivo de juego y el **empuje de raíz dinámico** (V.9, T-037.A14h) sigue igual. Lo que antes se medía en la punta del objeto se mide ahora en el **centro de la palma**. Las claves `probe_stick_deg` / `flag_stick_deg` conservan el nombre y pasan a leerse como ángulo del antebrazo **desde la vertical** (T-507; igual que en el script de animación); el valor lo fija animación con el rig.
- **`flag`:** Orox clava la baliza **con la mano** (empuja la varilla de la baliza en la junta de la losa). `plant` f4 ≈ 0,12 s, sin cambio.
- **Bloqueado:** el aviso es un roce seco de la palma sobre el cemento (GDD §6).
- **Aceptación O-1:** en `impact` (f3) el centro de la palma cae dentro del contorno de la losa objetivo (1,05–3,05 m del centro de la casilla de Orox) y a ≥ 0,03 m del borde, con Orox descentrado hasta 0,45 m en cualquier dirección (empuje incluido).

### O.4 Derrota y victoria de Orox (GDD §6.4, foley T-148)

- **Derrota [T-272, orden del CEO; manda sobre V.8, V.9, V.21, §5.6 y §14]. Orox NO cae:** no hay clip `defeat` de caída ni postura tumbada. El orden es **crepitar de ojos → fogonazo → corte a negro**. Todos los tiempos están en `orox.json` › `defeat_eyes`; t = 0 es el frame del sondeo sobre la mina.
  1. **t = 0 a 0,35 s (`crackle_s`): crepitar eléctrico.** Orox se queda congelado en la pose de `impact` del sondeo, de pie, con la palma sobre la losa. El uniform `power` de los ojos vale 0 en `u ∈ [0,15; 0,30)`, `[0,45; 0,55)` y `[0,70; 0,78)` (`crackle_off_windows_u`) y 2,0 (`crackle_peak_power`, sobrebrillo) en el resto, con `u = t / crackle_s`. Suena el crepitar eléctrico, seco y cercano. Control bloqueado salvo R; el cronómetro se para en t = 0.
  2. **t = 0,35 s (`flash_at_s`): fogonazo** blanco de `board.json` › `defeat.flash_s` (0,1 s) en la losa, con la explosión y el golpe sordo de V.8. Los ojos pasan a `power` = 0 en ese mismo frame.
  3. **t = 0,45 s (`black_at_s`): corte seco a negro**, opacidad 1 en un solo frame (`black_fade_in_s` = 0: sin fundido de entrada), con el pitido de oído. El negro dura **0,40 s** (de 0,45 a 0,85 s); ese valor es `image_return_s − black_at_s` y tiene que coincidir con `board.json` › `defeat.black_cut_s` (0,4). Las cargas y las balizas erróneas se revelan **dentro del negro**, en t = 0,65 s (`mines_reveal_at_s`; sustituye al t = 0,5 de `loss_reveal_delay_s` solo en esta secuencia), para que al volver la imagen ya estén puestas.
  4. **t = 0,85 s (`image_return_s`): vuelve la imagen [T-342, D-036 a, CEO 2026-12-17]** (`after_black` = `"image"`). Fundido de vuelta de **0,25 s** (`image_fade_in_s`), de 0,85 a 1,10 s: la opacidad del negro vale `a(x) = (1 − x)²` con `x = (t − 0,85) / 0,25` (`image_fade_curve` = `"ease_out_quad"`), así que a 1 frame del inicio ya se intuye la sala (a ≈ 0,75 a 30 fps) y el final asienta sin arrastre. Es una vuelta de ojo que se recupera del fogonazo, no un fundido de película: la entrada al negro es seca y la salida corta. La señal `defeat_blackout_changed(false)` se emite en t = 0,85 (inicio del fundido); el fundido es solo la opacidad del `DefeatBlackout` del HUD.
     - **Qué se ve** (plano fijo de derrota, T-132): humo y polvo, cargas en rojo apagado, balizas erróneas con cruz. Orox **de pie donde estaba**, en la pose de `impact` congelada (`defeat_loop`), inmóvil, con los ojos **apagados** (`power` = 0, `eyes_after` = `"off"`) y el zumbido de los ojos en silencio (`eyes_hum_after_db` = −80 dB; no vuelve con `hum_return_s` mientras dure la derrota). Sin bucle de respiración, sin gesto, sin crepitar al volver.
     - **t = 1,10 s: imagen plena** (opacidad 0). Quedan 0,25 s de imagen limpia para leer el tablero antes del texto.
  5. **t = 1,35 s (`message_at_s`): mensaje de derrota**, una variante `defeat_01..03` de `ui_text.json` al azar sin repetir la última (§11), en el panel de resultado. Entra **en seco**, en un frame (`message_fade_in_s` = 0). Se queda, con la imagen, hasta R.
  6. **R reinicia en cualquier momento** (crepitar, fogonazo, negro, fundido, imagen o mensaje): la secuencia se cancela, el negro pasa a opacidad 0 en ese mismo frame (se corta el fundido si estaba en marcha), se quita el panel y los ojos vuelven a `power` = 1 y al zumbido normal en el primer frame de la ronda nueva.

  | t (s) | Evento | Clave |
  |---|---|---|
  | 0,00 | sondeo sobre la mina; crepitar; cronómetro parado | — |
  | 0,35 | fogonazo (0,1 s); ojos a 0 | `flash_at_s`, `board.defeat.flash_s` |
  | 0,45 | corte seco a negro | `black_at_s`, `black_fade_in_s` |
  | 0,65 | minas reveladas (dentro del negro) | `mines_reveal_at_s` |
  | 0,85 | empieza el fundido de vuelta | `image_return_s`, `after_black` |
  | 1,10 | imagen plena | `image_return_s + image_fade_in_s` |
  | 1,35 | mensaje de derrota | `message_at_s`, `message_fade_in_s` |
  | — | R reinicia | — |
  - **Ningún sonido de garganta ni de respiración**, ni tos ni jadeo (foley T-148). La clave `victory_hit_frames` no dispara nada. `defeat_loop_cough_frames` y el marcador `defeat_cough` se borraron en T-277: la tos de Tento ya no existe. `defeat_03` de `ui_text.json` hay que reescribirlo: hoy habla de Orox tumbado (aviso para el director-creativo).
- **Victoria:** mismos tiempos de V.8 (autobalizas a 0,45 s, panel a 0,8 s). Orox se endereza y mira hacia la cámara de vigilancia; sin golpes de ningún objeto (solo Orox; con Tento valen los dos golpes de vara de `victory_hit_frames`, T-376). Después llega el primer chip (O.5).
- **Aceptación O-2:** en la derrota, entre t = 0 y 0,35 s hay 3 apagones de ojos visibles y Orox no cambia de altura (la cadera varía ≤ 0,02 m en todo el proceso, hasta R: no cae). El fogonazo empieza en t = 0,35 s ± 1 frame y el negro en t = 0,45 s ± 1 frame, con opacidad 1 en ese mismo frame. Entre 0,45 y 0,85 s la pantalla es negra (opacidad 1). La imagen empieza a volver en t = 0,85 s ± 1 frame, la opacidad del negro vale 0,25 ± 0,05 a t = 0,975 s y 0 a t = 1,10 s ± 1 frame; en ese momento las minas ya están reveladas, Orox está de pie y los ojos a `power` = 0, sin zumbido. El mensaje `defeat_0N` aparece completo en t = 1,35 s ± 1 frame. En 10 s tras la derrota no suena ningún sonido de garganta ni de respiración.
- **Aceptación O-3:** R durante el crepitar, el fogonazo, el negro, el fundido de vuelta, la imagen final o el mensaje reinicia en < 1 s, sin restos de negro (opacidad 0 en el primer frame de la ronda nueva), de fogonazo ni del panel. Los ojos vuelven a `power` = 1 en el primer frame de la ronda nueva. Diez derrotas seguidas con R dan siempre la misma secuencia (reentrada).

#### O.4.1 Claves de `cine_shots.json` para «Orox no cae» (T-283/T-284, D-039) [aparcado: Orox]

> **[v2.3, T-381]** `cine_shots.json` ya no lleva `freeze_frame` ni `clip_fallback`. `s02_floor.mole` y `d03_trunk.mole` usan `{"clip": "defeat_loop"}` (Tento tumbado). `d01_flash` sigue con `defeat` y `flash_at_s` 0,35, pero quita `orox_eye_blink_01` de `sfx` y de `sfx_at_s`. Detalle en `_changes_t381` del propio JSON. Si se vuelve a Orox, hay que restaurar estas claves desde esta sección.

Claves por plano (dentro de cada objeto de `shots`). El resto del formato (`camera`, `sfx_at_s`, `clip_fallback`…) no cambia. Lector: `game/scripts/cine/end_director.gd` y `cine_director.gd`.

| Clave | Tipo | Por defecto | Efecto | Ejemplo |
|---|---|---|---|---|
| `mole.freeze_frame` | string (nombre de marca) | ausente = `""` (sin congelar) | Si el clip resuelto es `probe`, Orox se congela en esa marca (p. ej. `impact`) y **no** se dispara el sonido de la marca. Si el clip resuelto es el de respaldo (`clip_fallback`, p. ej. `defeat_loop`) no se congela: ya es una pose de pie. Cualquier otro clip lo ignora. | `"mole": { "marker": "Shot02_Floor", "clip": "probe", "freeze_frame": "impact", "clip_fallback": "defeat_loop" }` (s02_floor, d03_trunk) |
| `flash_at_s` | float, segundos ≥ 0 | ausente = 0,0 (el fogonazo sale al entrar en el plano) | Segundos desde el inicio del plano en que sale el fogonazo (reloj del plano, como `sfx_at_s`). Solo actúa si `flash_frames` > 0. Dura `flash_frames` frames. Reentrada: se rearma en cada entrada al plano. | `"flash_frames": 2, "flash_at_s": 0.35` (d01_flash) |

Aceptación O-4: en d01_flash el fogonazo empieza a 0,35 s ± 1 frame y dura 2 frames; en s02_floor y d03_trunk Orox está de pie, inmóvil, sin sonido de la marca `impact`; una segunda pasada cine → R → cine repite lo mismo. Datos de origen: `design/data/minesweeper3d/cine_shots.json` (idéntico a `game/data/...` a 2026-12-16).

#### O.4.2 Claves de `orox.json` › `defeat_eyes` tras D-036 a (T-342; implementa T-343)

Lector actual: `game/scripts/main/orox_defeat_sequence.gd` (línea de tiempo), `board.gd` (`mines_reveal_at_s`), `hud.gd` (`message_at_s`, `DefeatBlackout`), `orox_eye_controller.gd` (zumbido). Antes hay que copiar `design/data/minesweeper3d/orox.json` a `game/data/minesweeper3d/orox.json` (L-011).

| Clave | Tipo | Valor | Estado | Uso |
|---|---|---|---|---|
| `after_black` | string `"image"` \| `"black_until_r"` | `"image"` | ya se lee; ahora explícita | D-036 a: vuelve la imagen. `"black_until_r"` queda como reserva |
| `black_at_s` | float s | 0,45 | ya se lee | corte a negro |
| `black_fade_in_s` | float s ≥ 0 | 0,0 | **nueva** | fundido de entrada al negro; 0 = corte seco en un frame |
| `mines_reveal_at_s` | float s | 0,65 | ya se lee | revelado dentro del negro |
| `image_return_s` | float s | 0,85 | ya se lee | inicio del fundido de vuelta; emite `defeat_blackout_changed(false)` |
| `image_fade_in_s` | float s ≥ 0 | 0,25 | **nueva** | duración del fundido de vuelta; 0 = vuelta seca (comportamiento actual) |
| `image_fade_curve` | string `"ease_out_quad"` \| `"linear"` | `"ease_out_quad"` | **nueva** | opacidad del negro `a = (1 − x)²` (`linear`: `a = 1 − x`); valor desconocido = `linear` |
| `message_at_s` | float s | 1,35 | ya se lee | entrada del panel de derrota |
| `message_fade_in_s` | float s ≥ 0 | 0,0 | **nueva** | 0 = el panel entra en un frame |
| `eyes_after` | string `"off"` | `"off"` | ya existe | ojos a `power` = 0 hasta R |
| `eyes_hum_after_db` | float dB | −80,0 | **nueva** | nivel del zumbido de ojos desde `image_return_s` hasta R; evita que `hum_return_s` lo suba al quitar el negro |

Valores por defecto si falta una clave nueva: los que dejan el juego como hoy (`black_fade_in_s` 0, `image_fade_in_s` 0, `image_fade_curve` `linear`, `message_fade_in_s` 0, `eyes_hum_after_db` 0). Invariante comprobable: `image_return_s − black_at_s` = `board.json` › `defeat.black_cut_s` (0,40) y `image_return_s + image_fade_in_s` ≤ `message_at_s`.

### O.5 Entrega y montaje del primer chip (GDD paraguas §6; MVP)

**Qué es.** El chip `chip_01` es el pago del primer puzzle: un módulo 3D pequeño (placa oscura, conector y un piloto azul del mismo tono que los ojos) que se monta en un anclaje del cuerpo de Orox. Aún no está decidido si un chip cambia cómo se juega (pregunta abierta 3 del GDD paraguas): **en el MVP el chip no cambia ninguna regla ni ningún valor de juego**. Solo queda registrado y se ve en Orox. Datos: `design/data/minesweeper3d/orox.json` > `chip`.

**Cuándo llega.** Solo en la **primera victoria** (la primera vez que el estado pasa a `WON` sin que `chips_owned` contenga `chip_01`). En victorias siguientes no baja nada.

**Paso a paso** (t desde la entrada en `WON`):
1. **t = 0 — Registro.** En el mismo frame en que se entra en `WON`, la lógica añade `chip_01` a `chips_owned` y emite `chip_granted(chip_id)`. **El registro no depende de la animación**: si el jugador reinicia antes de que termine, el chip ya es suyo.
2. **t = 1,2 s (`chip.deliver_start_s`) — Bajada.** Desde la oscuridad del techo baja un **gancho oxidado colgado de un cable**, con el chip en una cajita de lata y una etiqueta de empeño con «0417». Baja en vertical hasta quedar 0,35 m (`chip.hook_offset_m`) delante de Orox, según su orientación, a la altura de su **mano izquierda** (`chip.hook_hand_height_m` = **0,75 m**, medido por Paco en T-273.1 fase 2; rango válido 0,67–0,83 m con el gancho a 0,35 m delante; 0,6 no llega; origen del gancho a ~0,965 m). Dura `chip.descend_s` = 1,4 s, con *ease-out* y un leve balanceo final (`chip.hook_sway_deg` 4°; nodo del gancho, `rotation.z`, péndulo simétrico ±4°, sin signo propio). La casa paga como en una casa de empeños: desde arriba, sin dar la cara.
3. **t = 2,6 s — Recogida.** Orox toma la cajita con la palma de la **mano izquierda** (la derecha no alcanza `socket_belt_L`; `socket_shin_L` descartado) (`chip_take`, 15 f, 0,5 s; marca `take` f8). El gancho vuelve a subir y desaparece en la oscuridad en `chip.ascend_s` = 1,0 s.
4. **t = 3,1 s — Montaje.** Orox, con la **mano izquierda**, se lleva el chip al anclaje en la cadera izquierda (`socket_belt_L`) y lo aprieta (`chip_mount`, 18 f, 0,6 s; marca `mount` f12 = 0,4 s). En `mount` el chip pasa a ser hijo del anclaje `chip.anchor` (provisional `anchor_chip_01`; **[DECISIÓN PENDIENTE — artista-3d]** nombre y sitio del anclaje según el modelo T-145.4).
5. **t = 3,5 s — Encendido.** El piloto del chip arranca con el mismo chisporroteo de los ojos de O.4 (`chip.power_on_flicker_s` 0,45 s) y queda latiendo despacio (`chip.idle_pulse_period_s` 2,5 s, mínimo `chip.idle_pulse_min_ratio` 0,4). Los ojos de Orox dan un único destello de 0,1 s a la vez: es la única reacción, sin celebración.
6. **t = 3,7 s — Fin.** Orox vuelve a `victory_loop`. Desde aquí el chip va montado siempre: en `READY`, `PLAYING`, `WON`, `LOST`, tras R y en las cinemáticas.

**Control durante la entrega.** Igual que el resto de `WON`: no hay movimiento ni acciones de tablero; funcionan R, Esc y «Mirar». La cámara no corta ni se mueve: la entrega se ve desde la cámara de juego (y desde la de vigilancia si se mantiene «Mirar»). **R en cualquier momento** reinicia como siempre (< 1 s): el gancho desaparece en el mismo frame y la ronda nueva empieza con el chip **ya montado y encendido**.

**Persistencia.** `chips_owned` se guarda en la configuración de usuario, como `cine_seen` (`chip.persist` = true). La deuda y las cuotas de V.12 siguen sin guardarse. **[DECISIÓN PENDIENTE — Productor/CEO]** si el MVP necesita una opción para borrar el progreso; hasta entonces basta con borrar la clave a mano.

**Reentrada (D-024).** La entrega se puede repetir sin estado roto: ganar otra vez no añade otro `chip_01` ni duplica el modelo; morir o reiniciar a mitad de la entrega no deja gancho, cajita ni chip suelto en la sala.

**Luz.** El piloto del chip es capa «eyes» (GDD, regla D1): emite pero **no ilumina** la sala ni a Orox.

**Feedback y sonido.** Chirrido de polea y cable al bajar; golpe metálico de la cajita al quedarse quieta; roce de la palma al recogerla; clic seco de conector al montar; chisporroteo eléctrico del encendido (el mismo timbre que el de los ojos en la derrota). Los CRT no cambian. Texto opcional en el panel de victoria: clave `chip_received_01` de `ui_text.json` (la escribe narrativa; si no existe, no se muestra nada).

**Assets que hacen falta.** 3D: `chip_01` (módulo, placeholder caja de 0,06 × 0,04 × 0,015 m hasta el modelo final), gancho con cable y cajita de lata con etiqueta «0417». Animación: `chip_take` y `chip_mount` de Orox. Audio: polea y cable, golpe de lata, clic de conector, chisporroteo (compartido con los ojos). Texto: `chip_received_01`. Rig: anclaje `chip.anchor`.

**Criterios de aceptación del chip:**
- **O-4.** En la primera victoria, en el mismo frame de `WON`, `chips_owned == ["chip_01"]` y se emite `chip_granted` una vez.
- **O-5.** El chip está hijo del anclaje y con el piloto encendido a **t ≤ 4,0 s** desde `WON`; la captura a cámara de juego lo muestra en Orox.
- **O-6.** Tras R, tras una derrota y tras otra victoria, el chip sigue montado; `chips_owned` sigue teniendo **1** elemento y no baja otro gancho.
- **O-7.** Pulsar R en t = 0,5 s, 2,0 s y 3,3 s de la entrega reinicia en < 1 s, la ronda nueva arranca con el chip montado y en la sala no queda gancho, cable ni cajita.
- **O-8.** Cerrar y abrir el juego conserva el chip montado (`chip.persist` = true).
- **O-9.** Prueba de luz: con L1–L6 apagadas, el piloto del chip no deja ningún píxel iluminado en Orox, suelo, losas ni niebla.
- **O-10.** 0 errores en el log en todo el ciclo ganar → entrega → R → perder → R → ganar.

### O.6 Otros cambios de Orox

- **Reposo:** idle vivo con respiración, mirada, parpadeo y su tic propio (lo propone animación con la ficha T-145.3). El gesto de olfatear (`idle_sniff_add`) vuelve con Tento (T-376); la férula queda **[reservado]**.
- **Casa (V.12):** el texto de duda del CRT sale de `ui_text.json` (`crt_*`); el rótulo antiguo con el nombre del animal queda **[historial]**.
- **Audio de pasos:** los pasos de Orox los fija sound-designer con los clips nuevos; la regla de V.6 «un paso malo, uno bueno y un arrastre por ciclo» queda **[reservado]** (solo con Orox; con Tento vuelve a valer, T.6).

---

## Parte V — Cambios de la versión 2.0 [v2] (T-037.5)

Fuente: `design/gdd/minesweeper3d/gdd.md` **v2.0** (§0, §4.2, §6, §7, §8 y §10). Pilares v2: 1 **Se lee en la oscuridad**, 2 **Un cuerpo que pesa**, 3 Lógica justa, 4 **Ronda corta, corte seco**, 5 **Cada plano aguanta una captura**. Datos: `design/data/minesweeper3d/board.json`, **sigue en la versión 3**: no se renombra ni se borra ninguna clave que el código lea; solo cambian valores y se añaden claves y secciones nuevas (L-011). Las claves que dejan de usarse se quedan con una nota `_obsoleta`. **Excepción 2.0.2 (T-037.16):** se borran `highlight`, `timing.blocked_flash_s` y `glyph_3d.emission_energy` / `emission_lighten`, con la migración del código en el mismo lote (T-037.15).

**Qué documento manda (amplía L-006):** el GDD v2 manda en reglas, tiempos de juego y en lo que fija con cifras (cámara, glifos, cojera, techo de velocidad). Esta spec manda en cómo se implementa y en los valores de ajuste. La guía de estilo v2.0 (`art/style-guide/minesweeper3d/style-guide.md`, T-037.2) manda en colores y medidas del personaje **salvo donde contradice al GDD v2**; esos choques están en V.10 y los resuelve la directora de arte con dirección creativa.

### V.1 Nombres nuevos (solo texto; el código no cambia de nombre)

| Concepto (texto, HUD, narrativa) | Antes | Identificador en código y datos (sin cambios) |
|---|---|---|
| **Baliza**: varilla con trapo rojo y piloto rojo que late | Bandera, banderita | `flag`, `FLAGGED`, `flag_*`, `flags_count` |
| **Carga** (de percusión): lata oxidada con fulminante | Mina, petardo | `mine`, `has_mine`, `MINE_REVEALED`, `mines_*` |
| **Canaleta** de desagüe con rejilla, 1 m de ancho | Bordillo | `curb_*` (obsoletas) y nuevas `gutter_*` |
| **Compuerta** de rejilla de la pared sur | Plataforma de salida | `platform_cell`, `start_cell` (misma celda, −1, 4) |
| **Sala** («El Cuarto de Abajo») | Diorama, mesa | sección nueva `room` |

En el resto del documento, donde ponga «bandera», «mina», «bordillo» o «plataforma», léase baliza, carga, canaleta y compuerta. El personaje sigue siendo `mole` en código.

### V.2 Geometría de la sala [v2] (sustituye los límites de §1)

| Clave (`board.json`) | Valor | Rango | Qué es |
|---|---|---|---|
| `room.gutter_width_m` | 1,0 | 0,8–1,2 | Canaleta entre el tablero y las paredes, por los cuatro lados |
| `room.gutter_step_height_m` | 0,3 | 0,2–0,4 | Escalón hacia arriba en el borde del tablero. Solo visual: el tope real es el muro invisible |
| `room.ceiling_height_m` | 16,0 | 14–18 | Techo (≈ 2,4 m de ficción) |
| `room.fiction_scale` | 6,67 | fijo | Escala del mundo frente a la ficción (GDD §3.2). Solo informativo |
| `room.bulb_sway_deg` | 0,5 | 0–1,0 | Oscilación de la bombilla L1 en juego (nodo de la bombilla, `rotation.z`, péndulo simétrico ±valor, sin signo propio) |
| `room.bulb_sway_period_s` | 4,0 | 3–6 | Periodo de esa oscilación |
| `room.bulb_sway_defeat_deg` | 6,0 | 3–10 | Balanceo fuerte (mismo nodo y eje `rotation.z`, ±6° simétrico) tras la derrota (GDD §6.4 paso 3), decae a `bulb_sway_deg` en `room.bulb_sway_defeat_decay_s` = 4,0 (2–6) |

- **Zona caminable:** igual que en §1 (tablero ∪ celda de la compuerta). Los **muros invisibles** (`invisible_wall_*`) siguen por fuera del tablero; la canaleta queda **fuera** de la zona caminable.
- **Compuerta:** la celda (−1, 4) (x ∈ [8, 10], z ∈ [0, 2]) es un **paso de rejilla sobre la canaleta** (z ∈ [0, 1]) más un **nicho** en la pared sur (z ∈ [1, 2]); la hoja de la compuerta está en z = 2. Suelo a y = 0,05, igual que el de colisión. Posición inicial sin cambios: (9,0; 0,05; 1,0), sector 0.
- Paredes: sur en z = +1 (salvo el nicho), norte en z = −21, oeste en x = −1, este en x = 21. Las fija el game-designer con estas cotas.
- `curb_height_m`, `curb_width_m` y `curb_opening_x_m` quedan **obsoletas** (la sala provisional de T-037.4 puede seguir leyéndolas hasta que el game-designer monte la canaleta).
- **Al reiniciar** Orox aparece ya en la compuerta y la hoja se cierra detrás: animación de la hoja de 0,5 s (`room.gate_close_s`, 0,3–0,8) que **no bloquea nada** (el control está activo desde el frame 0).

### V.3 Movimiento y cuenta de locomoción de la cojera [v2] (sustituye §6.4, §6.5 y el ritmo de §17)

> **[v2.0.4] T-037.A6d — DATOS v3b PREPARADOS, NO ACTIVOS (provisional hasta la prueba con el rig real, L-083).** La cojera v3b de Yumiko (`art/plans/T-037.A6v3-cojera.md` §2, §3, §4 y §9) cambia los clips. Las cifras viven en `design/data/minesweeper3d/board.json`, bloques `animation_v31` y `character_v31` (`active: false`). Mientras no llegue el rig v31, **siguen mandando el bloque [v2.0.3] de abajo y las claves `animation` / `character`**. Al validar con el rig real, los bloques `_v31` sustituyen a esas claves.
> - `walk_limp` (ranura run): 20 f; `step_bad` f0, `step_good` f7, `drag_start` f8, `stick_plant` f19. Autor 1,23 m/s (pasos 0,52 / 0,30).
> - `walk_limp_slow` (ranura walk): 30 f; f0 / f10 / f12, `stick_plant` f28. Autor 0,62 m/s (pasos 0,40 / 0,22).
> - `idle_limp`: 108 f (3,6 s) (v2: 96).
> - Umbral de mezcla `walk_run_threshold_mps` 0,925 (antes 0,85) = (0,62 + 1,23) / 2. `max_speed_mps` 1,25 y el mínimo del mando 0,60 m/s no cambian; `TimeScale` 1,016 (rápido) y 0,968 (lento), dentro de 0,9-1,15.
> - **[T-376: vigente con Tento, dispara su sonido]** **`stick_plant` es marca nueva** (golpe de la vara en el suelo, 1 f antes de `step_bad` en el rápido, 2 f en el lento). Ningún código la lee: gameplay añade `<clip>_stick_plant_frame`. Sin ella, el sonido usa `step_bad` menos 1 f / 2 f.
> - Fallback si la IK real pide más de 0,12 m de caída de cadera: pasos 0,48 / 0,28 (autor 1,14 m/s) y 0,36 / 0,21 (autor 0,57 m/s); las velocidades y el umbral se recalculan con `limp_report`.

> **[v2.0.5] T-037.A6f — v3c (rig v31b), provisional hasta `v3c_pick` con el rig real; `v3c_pick` puede elegir un paso menor.** Datos en `animation_v31` / `character_v31` (siguen `active: false`). `walk_limp`: pasos 0,56 / 0,32, autor 1,33 m/s, 20 f, TimeScale 0,94 a 1,25 m/s. `walk_limp_slow`: 0,42 / 0,23, autor 0,65 m/s, 30 f, TimeScale 0,923 a 0,60 m/s. Umbral de mezcla 0,93 m/s (media geométrica; antes 0,925). `max_speed_mps` 1,25 y mínimo del mando 0,60 no cambian (mínimo teórico 0,585). Marca `stick_plant` (f19 rápido, f28 lento) **confirmada como dato oficial**. **Aviso:** la ventana de TimeScale 0,9–1,15 **no cabe entera**: lento cubre 0,585–0,7475 m/s y rápido 1,197–1,25 m/s; el hueco 0,7475–1,197 m/s lleva TimeScale hasta 1,43 / 0,70. **[DECISIÓN PENDIENTE]** (dirección creativa/arte): aceptar el hueco, añadir un clip medio (~0,95 m/s) o cuantizar el mando en dos marchas.

> **[v2.0.6] T-037.A6h — DOS MARCHAS y velocidades medidas con el rig b (mandan sobre v2.0.5).** Fernando implementó `gait_mode: "two_gears"` (T-037.A6g). Miriam midió: rápido **1,32 m/s**, lento **0,681 m/s** de autor. Claves (`character_v31`): `slow_speed_mps` **0,65**, `fast_speed_mps` **1,25**, `gear_blend_s` 0,25, `gear_stick_fast_enter` 0,9, `gear_stick_fast_exit` 0,75, `fast_gear_action` `move_fast`, `fast_gear_key` Shift.
> - **`TimeScale`:** rápido 1,25 / 1,32 = **0,947**; lento 0,65 / 0,681 = **0,954**. Ambos dentro de la ventana ≥ 0,9, así que **`slow_speed_mps` NO sube** (0,66–0,68 daría 0,969–0,999: mejora mínima y Orox más lento al andar sin motivo).
> - El 0,88 salía del **mínimo del mando** (0,60 / 0,681). `min_walk_speed_mps` sube **0,60 → 0,62** (0,62 / 0,681 = 0,910; mínimo teórico 0,613). Con marchas el mando solo usa 0,65 y 1,25; el mínimo solo aplica a la zona de giro y a v2.
> - **Sin botón de mando para apurarse** (`fast_gear_joy_button` no existe). El stick cuantizado ya da las dos marchas: magnitud ≥ 0,9 = rápido, < 0,75 = lento; un botón extra duplicaría control y pisaría el stick. Reabrir solo si QA con mando reporta que el rápido cuesta mantenerlo.
> - Cambio de datos: solo `character_v31.min_walk_speed_mps` 0,62 y la nota `_speed_note`; `design/data` y `game/data` idénticos.

> **[v2.0.7] T-037.A6j — PERSONAJE v31 ACTIVO [historial: rig del protagonista anterior] (ratificación; manda sobre v2.0.5 y v2.0.6 en toda cifra de velocidad).** Fernando (T-049y-z) copió `character_v31` y `animation_v31` a las secciones vivas `character` y `animation` de `board.json`. Valores v2 en `animation._v31_active_note`.
> - **Cambio 1, velocidades de autor MEDIDAS en el glb:** rápido **1,275 m/s** (antes 1,33 / 1,32), lento **0,65 m/s** (antes 0,681 del rig b). Sustituyen a las de v2.0.6. `slow_speed_mps` 0,65 y `fast_speed_mps` 1,25 no cambian.
> - **`TimeScale`:** rápido 1,25 / 1,275 = **0,980**; lento 0,65 / 0,65 = **1,000**; mínimo del mando 0,62 / 0,65 = 0,954. Todos ≥ 0,9. `min_walk_speed_mps` se queda en 0,62 (el mínimo teórico baja a 0,585).
> - **Cambio 2, umbral `walk_run_threshold_mps` 0,91** (media geométrica sqrt(0,65 × 1,275) = 0,910; antes 0,93). Con `two_gears` solo se cruza al cambiar de marcha.
> - **Sin cambio:** `gait_mode` `two_gears`, claves de marcha, zancadas y pasos v3c, ciclos de 20 f (rápido) y 30 f (lento), `stick_plant` (f19 / f28). Los pasos 0,56 / 0,32 y 0,42 / 0,23 siguen en datos; con autor 1,275 la cadencia real queda 2 % más lenta que la de v3c, dentro de tolerancia.
> - **Cine:** `cine_shots.json` `d01_flash.mole = {"marker": "End_D1_Room", "clip": "defeat"}`; el director añade el sufijo `_Orox`. No se toca aquí.
> - **Una sola verdad:** `character_v31` queda igual a `character` (1,275 / 0,65 / 0,91); sus notas con 1,33, 1,32 o 0,681 son históricas (aviso en `character_v31._v31_activo_note`).

> **[v2.0.8] T-589 — ARRANQUE Y FRENAZO DE TENTO POR MARCHA (manda sobre la línea «Aceleración 20 m/s² y deceleración 30 m/s²… 0 → 1,9 m/s» de abajo, que contaba con 1,9 m/s).** Los 20 / 30 m/s² **no son solo de Orox**: son las claves vivas de `character` que lee Tento (Orox usa `game/data/orox/locomotion.json` 6 / 8 m/s² y está aparcado). Cifras calculadas del código actual, sin inventar valores, a **60 Hz de física** (`project.godot` no fija `physics_ticks_per_second`: valor por defecto de Godot) y con `move_toward` por tick.
> - **Fuentes:** `game/data/minesweeper3d/board.json:53` `acceleration_mps2` 20 · `board.json:54` `deceleration_mps2` 30 · `board.json:82-84` `slow_speed_mps` 0,65, `fast_speed_mps` 1,25, `gear_blend_s` 0,25 · `game/scripts/core/mole_motion.gd:42-44` (`approach_velocity`: `move_toward` a la aceleración, o a la deceleración si la objetivo es 0) · `game/scripts/mole/mole.gd:449-452` y `mole.gd:464-469` (`_shift_gears`: por encima de la lenta el módulo sube a `shift_rate`) · `game/scripts/core/mole_gears.gd:69-81` (`shift_rate` = (1,25 − 0,65) / 0,25 = **2,4 m/s²**; `in_gear_zone` = v ≥ 0,65).
> - **Por qué la rápida tarda más:** de parado sube a 20 m/s² hasta pasar 0,65 (2 ticks: 0,333 → 0,667 m/s) y desde ahí cruza el hueco de marchas a 2,4 m/s² (+0,04 m/s por tick). Es el `gear_blend_s` haciendo su trabajo: la mezcla walk/run dura lo que pide el dato. El frenazo no pasa por `_shift_gears` (objetivo 0) y va siempre a 30 m/s².
> - **Cómo mide `analyze_frames.py`:** aceleración = desde la última fila parada (v ≤ `--eps` 0,05) hasta la primera con v ≥ 90 % del crucero; frenazo = desde la última fila con v ≥ 90 % del crucero hasta la primera con v ≤ 0,05; distancia del frenazo sumada entre filas. Los valores de la tabla son los que da ese método con una fila por tick de física.
>
> | Marcha | Medida | Esperado (código, 60 Hz) | Máximo QA (+20 %) | Ticks | Distancia esperada | Referencia continua (sin cuantizar) |
> |---|---|---|---|---|---|---|
> | slow 0,65 m/s | Arranque 0 → 0,585 m/s (90 %) | **0,033 s** | **0,040 s** | 2 | 0,016 m | 0,029 s, 0,009 m |
> | slow 0,65 m/s | Frenazo 0,65 → ≤ 0,05 m/s | **0,033 s** | **0,040 s** | 2 (0,65 → 0,15 → 0) | **0,0025 m** (máx. 0,003) | 0,020 s; parada total 0,007 m |
> | fast 1,25 m/s | Arranque 0 → 1,125 m/s (90 %) | **0,233 s** | **0,280 s** | 14 (crucero pleno en 17 = 0,283 s) | 0,202 m | 0,230 s, 0,186 m |
> | fast 1,25 m/s | Frenazo 1,25 → ≤ 0,05 m/s | **0,050 s** | **0,060 s** | 3 (1,25 → 0,75 → 0,25 → 0) | **0,017 m** (máx. 0,020) | 0,040 s; parada total 0,026 m |
>
> - **Tolerancia y cuantización:** el +20 % de los tiempos de 0,033 s es 0,007 s, menos de un tick (0,0167 s): un tick de más ya falla, a propósito. Con física fija a 60 Hz el resultado es determinista; si QA ve 0,050 s en la lenta, hay un tick perdido entre la entrada y el CSV (o el CSV no va a ritmo de física) y se abre bug, no se afloja el umbral. Las distancias de arranque son informativas (la herramienta no las mide).
> - **No hay mínimo:** más rápido que lo esperado tampoco es correcto. Si una medida baja de lo esperado en más de un tick (p. ej. rápida en ≤ 0,20 s), el cruce de marchas se ha saltado `gear_blend_s`: se anota como hallazgo.
> - **Comando de QA (T-546.3c).** `--max-accel90` y `--max-brake` son **un solo umbral para todos los tramos**, sin separar marchas; por eso se pasa el techo de la rápida y la lenta se comprueba en la línea de su tramo:
>   `python tools/pipeline/analyze_frames.py <csv> --slow 0.65 --fast 1.25 --eps 0.05 --settle 0.25 --max-accel90 0.28 --max-brake 0.06`
>   Criterio: VEREDICTO PASA **y**, en «Aceleración y frenazo por tramo», cada tramo `slow` con `90% en` ≤ 0,040 s y `frenazo` ≤ 0,040 s y ≤ 0,003 m; cada tramo `fast` con ≤ 0,280 s, ≤ 0,060 s y ≤ 0,020 m. El CSV necesita al menos un tramo parado → slow → parado y otro parado → fast → parado (fast arrancando de parado con Shift ya pulsado). Un tramo slow → fast sin parar no cuenta como arranque de la rápida.
> - **[DECISIÓN T-592 — director creativo (Johannes), 2026-12-18]: APROBADO CON CAMBIOS.** Se mantiene `deceleration_mps2` = 30 y no se tocan los números de Kenji. Razones: (1) pilar de lectura del tablero: la baldosa en la que Tento para es la que el jugador pisa; un resbalón de 10–15 cm cambia de casilla sin aviso y mata la lectura justa de un tablero de minas; (2) identidad (`studio/IDENTIDAD.md`, lúgubre y hiperrealista, imperfección y mimo): el peso se cuenta con cuerpo, luz y sonido, no con deslizamiento de dibujo animado; la cojera de Tento ya da la imperfección. **Cambios:** (a) el peso lo ponen tres capas y las tres son obligatorias para dar esto por cerrado: inclinación T-505 (ya hecha), SFX de frenazo (T-530, tras la D-076 del CEO) y un **asentamiento visual** de la animación al parar (ver brief `art/briefs/minesweeper3d/T-592-frenazo-asentamiento.md`); (b) el asentamiento es **solo visual**: el cuerpo lógico y la casilla no se mueven un milímetro tras el frenazo y no bloquea la entrada (la siguiente orden se atiende en el mismo frame); (c) si tras ver el juego el CEO sigue notando la parada en seco, se reabre con la animación primero, nunca con la deceleración. **Puestos:** `artista-3d` (clip/pose de asentamiento), `tech-artist` o `gameplay-programmer` (disparo y mezcla del clip al pasar a v = 0, solo visual), `sound-designer` (SFX de frenazo, ya previsto en T-529/T-530), `gameplay-programmer` (T-530 cuando salga la D-076). Sin cambios de código en este encargo.
> - **Propuesta de Kenji (antecedente, resuelta arriba):** el frenazo de 2–3 ticks (≤ 0,05 s, ≤ 2 cm) es una parada en seco. Encaja con el GDD §8 («el peso no está en el control») y el peso del frenazo ya lo ponen el SFX de frenazo (umbral 18 m/s², `board.json:643`, que 30 m/s² supera) y la inclinación por aceleración (T-505). Kenji propone **mantener 30 m/s²**: alargar el frenazo hasta que se lea como inercia (≥ 0,15 s, 8–10 m/s²) haría que Tento resbale sobre las baldosas de un tablero de minas, y eso castiga sin avisar (pilar de lectura justa). Si se quiere más peso, que venga de la animación (un medio paso de asentamiento al parar), no de la física.

> **[v2.0.3] T-037.18 — MEDIDAS REALES (mandan sobre todas las cifras de V.3 de abajo; «cifras de clips provisionales v2; se rehacen sobre v3»).** Miriam midió los clips con la IK real (T-037.A6): la cuenta de 2.0.1 no cabe en el rig (L-083). El Productor decide que Orox sea más lento. Las marcas no cambian.
>
> | Clip | Ciclo | Paso bueno | Paso malo | Distancia por ciclo | Velocidad de autor | Marcas (`step_bad` / `step_good` / `drag_start`) |
> |---|---|---|---|---|---|---|
> | `walk_limp` | 14 f = 0,467 s | 0,33 m | 0,19 m | 0,52 m | **1,115 m/s** | f0 / f4 / f5 |
> | `walk_limp_slow` | 24 f = 0,800 s | 0,30 m | 0,173 m | 0,473 m | **0,59 m/s** | f0 / f8 / f10 |
>
> - **`max_speed_mps` = 1,25** (antes 1,9). `TimeScale` = 1,25 / 1,115 = **1,121** (dentro de 0,9–1,15), ciclo real 0,416 s, 4,8 pasos/s. Sale del rango GDD 1,8–2,2: **se avisa a dirección creativa** (decisión del Productor).
> - **Mando:** `gamepad_min_walk_speed_ratio` 0,42 → **0,48** = 0,60 m/s (`walk_limp_slow`, `TimeScale` 1,017). Con 0,42 saldría 0,525 m/s y `TimeScale` 0,89, fuera de ventana.
> - **Mezcla** (`w = (v − 0,59) / (1,115 − 0,59)`, ciclo `lerp(0,800, 0,467, w)`): `walk_run_threshold_mps` = (0,59 + 1,115) / 2 = **0,85**.
> - **Ritmo:** cruzar el tablero = 0,095 + 19,91 / 1,25 = **16,0 s** (antes 10,6 s). Los criterios V-1, V-2 y V-5 se leen con: mínimo del mando 0,60 ± 0,05 m/s; velocidades de prueba 0,60, 0,85 y 1,25 m/s.
> - **Claves cambiadas en `board.json` (`character`):** `max_speed_mps` 1,25 · `gamepad_min_walk_speed_ratio` 0,48 · `walk_anim_speed_mps` y `walk_clip_author_speed_mps` 0,59 · `run_anim_speed_mps` y `run_clip_author_speed_mps` 1,115 · `walk_stride_m` 0,237 · `run_stride_m` 0,26 · `walk_run_threshold_mps` 0,85 · `footstep_fallback_distance_m` 0,26 · `limp_step_good_m` / `bad` 0,33 / 0,19 · `limp_slow_step_good_m` / `bad` 0,30 / 0,173. Marcas de `animation` sin cambio (`walk` [0, 8] drag 10; `run` [0, 4] drag 5).

> **[v2.0.1] RECUENTA CON LA GUÍA v2.1 (manda sobre el resto de V.3).** Carla sube la cadera a **0,40 m** y los hombros a **0,66 m** (guía v2.1 §B3.6). Ventana visual de arte: resbalón ≤ 0,02 m, **`TimeScale` 0,9–1,15**, relación de pasos der./izq. 1,4–2,0. Clips: solo `walk_limp` y `walk_limp_slow`. Las cifras de la cuenta de cadera 0,32 m que siguen debajo de este bloque quedan **sustituidas** por estas; las reglas (fases, marcas, vara contralateral, fórmula de mezcla, sonido) siguen igual.
>
> **Física.** Un andar sin vuelo es natural hasta Froude ≈ 0,5 → v ≤ √(0,5 · 9,8 · 0,40) = **1,40 m/s** (coincide con Carla). A 1,9 m/s el Froude es 1,9² / (9,8 · 0,40) = **0,92**: **hace falta que la muleta impulse**. Por eso `walk_limp` es una marcha de **bóveda sobre puntal**: en la fase B la pierna mala recta y la vara forman un puntal y el brazo derecho **empuja la vara hacia atrás** (codo de ~30° a extendido) mientras la pierna buena pasa por delante; así el paso bueno se alarga sin fase de vuelo (la vara nunca deja el suelo durante el paso bueno). Con el puntal desde la mano (≈ 0,55 m), el Froude efectivo baja a 0,67, en la franja de la marcha con muletas de las personas. A escala de ficción (×6,67) es 0,14. `walk_limp_slow` no necesita impulso (Froude 0,20).
>
> | Clip | Ciclo a 30 fps | Paso bueno (der.) | Paso malo (izq.) | Relación | Distancia por ciclo | Marcas (`step_bad` / `step_good` / `drag_start`) | **Velocidad de autor** |
> |---|---|---|---|---|---|---|---|
> | `walk_limp` | **14 f = 0,467 s** | **0,52 m** (1,30 × cadera, con impulso) | **0,30 m** (0,75 ×) | 1,73 | **0,82 m** | f0 / **f4** (apoyo malo 29 %) / f5 | **1,757 m/s** |
> | `walk_limp_slow` | **24 f = 0,800 s** | 0,44 m (1,10 ×) | 0,26 m (0,65 ×) | 1,69 | 0,70 m | f0 / f8 (33 %) / f10 | **0,875 m/s** |
>
> - **`max_speed_mps` = 1,9** → `TimeScale` = 1,9 / 1,757 = **1,081** (dentro de 0,9–1,15), ciclo real 0,432 s, **4,63 pasos/s** (más calmado que con cadera 0,32). **No sale por debajo de 1,8.** Techo dentro de la ventana de arte: 1,757 × 1,15 = **2,02 m/s**. **2,2 m/s no cabe** con estos clips (`TimeScale` 1,25); haría falta un paso bueno de 0,60 m (1,5 × cadera, el máximo de L-004) y uno malo de 0,34 m → 0,94 m por ciclo, 2,01 m/s de autor. Lo decide Johannes si el playtest pide más velocidad.
> - **IK obligatoria (L-033).** Si con 0,52 m la cadera baja más de 6 cm (15 % de 0,40) incluso con el empuje de la vara, el plan B es paso bueno 0,48 m y malo 0,28 m (0,76 m por ciclo, 1,629 m/s de autor) y `max_speed_mps` = **1,85** (`TimeScale` 1,136). Sigue por encima de 1,8.
> - **Mando:** `gamepad_min_walk_speed_ratio` = **0,42** → 0,798 m/s (`walk_limp_slow` con `TimeScale` 0,912).
> - **Mezcla** (`w = (v − 0,875) / (1,757 − 0,875)`, ciclo `lerp(0,800, 0,467, w)`, distancia `lerp(0,70, 0,82, w)`): `TimeScale` = 0,912 a 0,798 m/s · 1,077 a 1,10 · **1,097** a 1,32 (`w` = 0,5) · 1,070 a 1,54 · 1,000 a 1,757 · 1,081 a 1,9. Siempre dentro de 0,9–1,15. Cadencia real de 2,3 a 4,6 pasos/s.
> - **`walk_run_threshold_mps`** (pregunta del Productor): con un techo de 2,2, el 2,1 antiguo apenas dejaba entrar el clip rápido. Ya no hay clip de correr: la clave solo decide **qué clip emite los pasos** y se coloca donde los dos pesan lo mismo, `(0,875 + 1,757) / 2` = **1,32 m/s**. Por encima suena solo `walk_limp`, que con teclado es siempre. No se renombra, para no cambiar el esquema (L-011).
> - **Claves:** `hip_height_m` 0,40 · `walk_anim_speed_mps` y `walk_clip_author_speed_mps` 0,875 · `run_anim_speed_mps` y `run_clip_author_speed_mps` 1,757 · `walk_stride_m` 0,35 · `run_stride_m` 0,41 · `walk_run_threshold_mps` 1,32 · `footstep_fallback_distance_m` 0,41 · `limp_step_good_m` / `bad` 0,52 / 0,30 · `limp_slow_step_good_m` / `bad` 0,44 / 0,26 · `animation.run_cycle_frames` 14, `run_footstep_frames` [0, 4], `run_drag_start_frame` 5 (los de `walk_limp_slow` no cambian).
> - **Ritmo:** cruzar el tablero = 0,095 + 19,91 / 1,9 = **10,6 s**; con 1,85 = 10,9 s. Las cifras de ritmo y los criterios V-1 y V-2 siguen valiendo, salvo el mínimo del mando (V-2: **0,80 ± 0,05 m/s**). En V-5, las velocidades de prueba pasan a 0,80, 1,32 y 1,9 m/s.

**Medidas de partida** (guía v2.0 §B3.2 y §B3.5; las confirma Yumiko con la IK del rig real, L-033): altura 1,40 m (1,30 m encorvado), **cadera a 0,32 m**, pies de 0,20 × 0,12 m. **Pierna izquierda mala:** rodilla casi rígida (flexión ≤ 15° al andar), pie girado 10° hacia dentro, la punta arrastra (despeje ≤ 0,02 m). **Vara de muleta en la mano derecha** (GDD §4.2: manda el GDD, la guía decía «no es un bastón»; ver V.10).

**Patrón de marcha (marcha de dos tiempos con bastón contralateral).** La vara y la pierna mala avanzan y apoyan **juntas**; la pierna buena da el paso largo apoyándose en ese puntal.

| Fase (ciclo de `walk_limp`, 12 f a 30 fps) | Frames | Qué pasa |
|---|---|---|
| A. Contacto malo + vara | f0 | El pie izquierdo cae de punta (no de talón) y la vara clava a su lado, ~0,10 m por fuera del pie derecho. **Marca `step_bad`**: golpe metálico de la vara + roce corto |
| B. Apoyo malo (puntal) | f0–f4 (4 f = **33 %** del ciclo, ≤ 35 % de la guía T4) | Pierna izquierda recta como un puntal, cadera que **sube 0,03–0,05 m** en el lado malo, tronco inclinado 6–10° **desde la vertical** (roll lateral) hacia la pierna buena, el lado derecho de Tento (`tento_v31_B1_geo.py:6`: «trunk leaning right 8deg»), peso repartido con la vara. La pierna buena pasa por delante |
| C. Contacto bueno | f4 | El pie derecho cae **0,42 m** por delante del izquierdo. **Marca `step_good`**: paso blando |
| D. Doble apoyo | f4–f5 | Peso a la pierna buena |
| E. Arrastre | f5–f12 (7 f) | El pie izquierdo despega y **arrastra la punta** hacia delante, sin levantarse; la vara se levanta a la vez y viaja con él. **Marca `drag_start` en f5**: roce continuo hasta el contacto. El pie izquierdo termina **0,24 m** por delante del derecho |

**Cuenta** (velocidad = distancia por ciclo / duración del ciclo):

| Clip | Ciclo a 30 fps | Paso bueno (der.) | Paso malo (izq.) | Relación der./izq. | Distancia por ciclo | Cadencia de autor | **Velocidad de autor** |
|---|---|---|---|---|---|---|---|
| `walk_limp` | **12 f = 0,400 s** | **0,42 m** (1,31 × cadera) | **0,24 m** (0,75 ×) | 1,75 (guía T4: 1,6–2,0 ✓) | **0,66 m** | 5,0 pasos/s (2,5 ciclos/s) | **1,65 m/s** |
| `walk_limp_slow` | **24 f = 0,800 s** | 0,33 m (1,03 ×) | 0,19 m (0,59 ×) | 1,74 ✓ | 0,52 m | 2,5 pasos/s | **0,65 m/s** |

Marcas de `walk_limp_slow`: `step_bad` f0, `step_good` f8, `drag_start` f10 (apoyo malo 8/24 = 33 %).

- **Paso bueno de 0,42 m:** 1,31 × la cadera, dentro de 1,2–1,5 × (L-004). Con la rodilla mala recta como puntal, el doble apoyo cabe con una bajada de cadera de ≈ 6–7 cm según la extrapolación del rig v2 (0,36 m daban 4,7 cm con cadera de 0,30 m). **Comprobación obligatoria con la IK del rig real antes de animar** (L-033). Si la bajada pasa de 6 cm, el paso bueno baja a **0,40 m** y el malo a **0,22 m** (los de la guía: 0,62 m por ciclo, 1,55 m/s de autor) y el techo de juego pasa a **1,85 m/s** (abajo).
- **Velocidad de juego: `max_speed_mps` = 1,9 m/s** (rango 1,8–2,2; GDD §8). Se consigue con `TimeScale` = 1,9 / 1,65 = **1,152** sobre `walk_limp` (la guía admite hasta ×1,4): ciclo real 0,347 s y **5,76 pasos/s reales**. Por qué 1,9 y no 2,2: a 2,0 m/s la cadencia real pasaría de 6 pasos/s (6,06), el límite del estudio (§6.4); a 2,2, 6,67. Con la variante 0,40/0,22 m, 1,85 m/s da 5,97 pasos/s.
- **Por qué no es un trote** (pilar 2): a escala de juego, Froude = v² / (g · cadera) = 1,9² / (9,8 · 0,32) = 1,15, que para un cuerpo de 1,4 m sería correr. Pero el mundo está construido a ×6,67 (GDD §3.2): para la ficción, Orox es un animal de ≈ 21 cm con la cadera a 4,8 cm, y su Froude es 1,15 / 6,67 = **0,17**, un paso tranquilo. Por eso la cadencia alta (≈ 2,9 golpes de vara por segundo) se lee como **un animal pequeño que cojea deprisa**, no como un humano que corre. El peso lo dan la asimetría (puntal rígido, arrastre largo, cadera que sube) y el golpe de la vara, no la lentitud.
- **[DECISIÓN PENDIENTE — dirección creativa (Johannes), tras ver el primer `walk_limp` en Godot]:** si la cojera a 5,8 pasos/s parece atropellada, la salida es bajar `max_speed_mps` a 1,8 (5,45 pasos/s, el suelo del GDD). Por debajo de 1,8 hay que revisar el ritmo de la ronda (GDD §8). La guía v2.0 proponía 0,52 y 0,9 m/s: cruzar el tablero costaría 22–38 s, incompatible con el pilar 4.

**Velocidad objetivo** (sustituye la tabla de §6.4):

| Situación | Velocidad objetivo |
|---|---|
| Teclado con tecla pulsada | 1,9 m/s (`max_speed_mps`) |
| Mando, 0,2 < m ≤ 0,45 | 0 (solo gira) |
| Mando, m > 0,45 | `1,9 × lerp(0,34, 1,0, (m − 0,45) / 0,55)`: de **0,646 m/s** (≈ `walk_limp_slow` de autor) a 1,9 m/s. `gamepad_min_walk_speed_ratio` = 0,34 (0,30–0,45) |
| Sin entrada, bloqueo de acción, `WON`, `LOST`, **vista «Mirar» (V.6)** | 0 |

- Aceleración 20 m/s² y deceleración 30 m/s² (sin cambios, rangos 15–30 y 20–40): 0 → 1,9 m/s en **0,095 s** (0,090 m); 1,9 → 0 en **0,063 s** (0,060 m). La entrada responde en el mismo frame (GDD §8: el peso no está en el control). El toque para girar (0,08 s) y el giro visual a 1080 °/s no cambian: **la cojera no frena el giro** y no hay clip de giro (GDD §10; la guía pedía `turn_in_place`, ver V.10).
- **Mezcla por velocidad** (sustituye la tabla de §6.5; misma fórmula y mismo `gait_time_scale()`, con otros clips y longitudes). Las claves de siempre cambian de clip: la ranura `walk` es ahora **`walk_limp_slow`** y la ranura `run` es **`walk_limp`**:

  | Clave | Valor v2 | Rango | Antes |
  |---|---|---|---|
  | `character.max_speed_mps` | **1,9** | 1,8–2,2 | 3,0 |
  | `character.walk_anim_speed_mps` (punto de `walk_limp_slow`) | **0,65** | 0,55–0,8 | 1,2 |
  | `character.run_anim_speed_mps` (punto de `walk_limp`) | **1,65** | 1,55–1,9 | 3,0 |
  | `character.walk_clip_author_speed_mps` | **0,65** (diseño; se sustituye por la medida de AnimMetrics) | — | 1,091 |
  | `character.run_clip_author_speed_mps` | **1,65** (ídem) | — | 2,826 |
  | `character.walk_stride_m` (paso medio de `walk_limp_slow`) | **0,26** | — | 0,36 |
  | `character.run_stride_m` (paso medio de `walk_limp`) | **0,33** | — | 0,50 |
  | `character.walk_run_threshold_mps` | **1,15** (`w` = 0,5) | — | 2,1 |
  | `character.footstep_fallback_distance_m` | **0,33** (medio ciclo; alterna `step_bad` y `step_good`) | 0,25–0,5 | 0,5 |
  | `character.limp_step_good_m` / `limp_step_bad_m` (nuevas) | 0,42 / 0,24 | 0,38–0,44 / 0,20–0,26 | — |
  | `character.limp_slow_step_good_m` / `limp_slow_step_bad_m` (nuevas) | 0,33 / 0,19 | ±0,03 | — |
  | `character.hip_height_m` (nueva) | 0,32 | la mide la IK | — |
  | `animation.walk_cycle_frames` / `walk_footstep_frames` | **24** / **[0, 8]** | — | 18 / [0, 9] |
  | `animation.run_cycle_frames` / `run_footstep_frames` | **12** / **[0, 4]** | — | 10 / [0, 5] |
  | `animation.walk_drag_start_frame` / `run_drag_start_frame` (nuevas) | 10 / 5 | ±1 | — |
  | `animation.footstep_kinds` (nueva) | `["step_bad", "step_good"]` | — | — |

  `w = clamp((v − 0,65) / (1,65 − 0,65), 0, 1)`; `ciclo = lerp(0,800, 0,400, w)`; `distancia = lerp(0,52, 0,66, w)`; `TimeScale = v · ciclo / distancia`; por debajo de 0,65 m/s, `TimeScale = v / 0,65`; por encima de 1,65 m/s, `TimeScale = v / 1,65`. Cadencia real = `2 · TimeScale / ciclo`. Valores de control:

  | `v` (m/s) | `w` | Ciclo | Distancia | `TimeScale` | Cadencia real |
  |---|---|---|---|---|---|
  | 0,646 (mando mínimo) | 0 | 0,800 s | 0,52 m | 0,994 | 2,48 pasos/s |
  | 0,90 | 0,25 | 0,700 s | 0,555 m | 1,135 | 3,24 pasos/s |
  | 1,15 | 0,50 | 0,600 s | 0,590 m | 1,169 | 3,90 pasos/s |
  | 1,40 | 0,75 | 0,500 s | 0,625 m | 1,120 | 4,48 pasos/s |
  | 1,65 | 1 | 0,400 s | 0,660 m | 1,000 | 5,00 pasos/s |
  | **1,90** (teclado) | 1 | 0,400 s | 0,660 m | **1,152** | **5,76 pasos/s** |

  El `TimeScale` máximo es 1,169 (≤ 1,4 de la guía). Nunca se superan 6 pasos/s. Los dos clips tienen la misma estructura de fases (apoyo malo al 33 %), así que la sincronía por fase (contacto malo con contacto malo) funciona.
- **Sonido de pasos** (sustituye la nota 3 de §13): la señal pasa a `footstep(kind: StringName)` con `kind` ∈ {`&"step_bad"`, `&"step_good"`, `&"drag"`}. `step_bad` = golpe metálico de la vara + roce corto del pie malo; `step_good` = paso blando; `drag` = roce arrastrado que empieza en la marca `drag_start` y dura hasta el siguiente `step_bad` (se corta con un fundido de 0,03 s si Orox se para). Solo los emite el clip dominante (umbral 1,15 m/s). Los clips de audio son nuevos (V.9); hasta que existan, `step_bad` y `step_good` usan `footstep_dirt_*` y `drag` no suena.
- **Ritmo** (sustituye la tabla de ritmo de §17): cruzar el tablero (20 m, de parado) = 0,095 s + 19,91 / 1,9 = **10,6 s** (GDD: «unos 9 s» con el techo de 2,2). Celda de al lado = 0,158 s de rampas + 1,85 / 1,9 → **1,13 s**. Tiempo por sondeo ≈ 3,5–5,8 s; ronda de 30–45 sondeos → **2–5,5 min** con balizas, dudas y «Mirar». Pilar 4 se cumple.

### V.4 Losa objetivo: recorte del foco [v2] (sustituye «Resaltado» de §7)

La lógica de §7 no cambia (8 sectores, nunca la propia, sin objetivo fuera del tablero). Cambia cómo se ve:

| Clave (`target_spot.*`) | Valor | Rango | Qué es |
|---|---|---|---|
| `slide_s` | **0,08** | 0,05–0,12 | Deslizamiento de una losa a otra, *ease-out*. Si llega otro cambio a mitad, sale desde la posición actual |
| `color_normal` | ~~`#D6E6FF`~~ **`#BFD8E6`** (T-079t) | cerrado (T-079h, Johannes) | Gobo frío blanco azulado sucio, luz del foco de la sala (Tento no lleva linterna ni casco, GDD §4.2). ~~Pendiente de arte; la guía v2.0 ponía `ms_target` `#C8FF2E` (lima)~~ |
| `color_flagged` | ~~`#FFB040`~~ **`#FFC25A`** (T-079t) | cerrado (T-079h) | Ámbar = «no se puede sondear / marcado». ~~Pendiente: choca con el 5 `#FF9F1C`~~ |
| `energy` | **9,0** (2.0.2; antes 4,0) | 6–12 | `light_energy` del `SpotLight3D` `GoboLight`. 9,0 es el valor de look-dev que ya está en `board.tscn`; `GoboLight._ready()` lo lee del JSON y la escena deja de fijarlo |
| `outline_width_m` | **0,08** (2.0.2; antes 0,03) | 0,06–0,10 | Margen del quad del contorno: lado = `board.tile_visual_size_m` + `outline_width_m`, `outline_ratio` = margen / lado. La junta **visible** es `outline_width_m` × `thin` del shader `ms_gobo_outline` (0,3) ≈ **0,024 m**, que es el «contorno fino» de la 2.0. Con 0,03 la junta saldría de 9 mm y parpadearía a distancia. Mismo color que el recorte (`gobo_color`, lo pone `GoboLight`) |
| `outline_fill_covered` (nueva, antes `highlight.glow_alpha_covered`) | ~~0,35~~ **0,05** (= `board.json`) | 0,02–0,1 | `fill_alpha` del shader con la losa objetivo `COVERED` o `FLAGGED`. Valor **fijo**: el foco no late |
| `outline_fill_open` (nueva, antes `highlight.glow_alpha_open`) | ~~0,0~~ **0,02** (= `board.json`) | 0–0,1 | `fill_alpha` con la losa objetivo `OPEN` (contorno un 15 % más apagado, para no competir con el glifo) |
| `blocked_flash_s` | 0,15 | 0,1–0,2 | Destello de «bloqueado»: recorte y contorno al 100 % en `color_flagged` y `fill_alpha` = 1 (sin cambios de §8.3). **Única fuente** desde la 2.0.2: `timing.blocked_flash_s` se borra |
| ~~`size_m`, `edge_softness_m`, `outline_emission_ratio`~~ | ~~1,9 / 0,03 / 0,6~~ | — | **RETIRADAS (T-083b).** Borradas de `target_spot` en `board.json` (design y game): no tenían lector ni efecto. Tamaño y borde salen de la textura del gobo (lado = `tile_visual_size_m`) y la energía del contorno es `outline_energy` del shader. Test que impide que vuelvan: `game/tests/core/test_target_spot_keys.gd` |

**[T-079t] Selector v3 (T-079h Johannes + T-079q Carla; sustituye el «recorte de bordes nítidos + contorno fino cerrado» y el «el foco no late»).**
- ~~Rectángulo blanco / recorte de bordes nítidos con contorno cerrado de 0,08 m, color pleno, plano.~~ Se leía como UI pegada al suelo.
- **Es luz proyectada, no línea.** Gobo frío `#BFD8E6`, energía baja, borde blando (penumbra amplia), forma cuadrada algo irregular con ruido de polvo. **Respira ±8 % de intensidad a 0,5 Hz** (valor fijo, sin cambio de estado de juego).
- **Contorno:** ~~marco cerrado~~ **4 esquinas en L** (brazo = 22 % del lado), cian apagado `#6FB7C9`, emisivo bajo (~60 % del neón de la baliza), grosor **menor** que el de T-079h (0,03 m; Carla pide bajarlo más). Sin lado completo.
- **Derrame (T-079q, obligatorio):** halo cian suave sobre la losa y la niebla, borde difuso, y un toque de rim cian en Orox cuando está encima. Criterio: a 1x las L parecen luz con bordes blandos, no líneas vectoriales.
- **Sondear:** ~~flash blanco plano~~ **parpadeo de neón defectuoso, 2 ticks**, con el SFX `selector_flicker` (sound-designer; lo dispara el sondeo sobre losa tapada, no el bloqueo).
- **Con baliza:** gobo ámbar `#FFC25A` y esquinas ámbar apagado. El destello de bloqueo (`blocked_flash_s`) sigue igual.
- **Regla de color: «frío = mirar, cálido = marcado».** Cian/frío = dónde miro; ámbar/naranja/rojo = lo que he marcado. No se mezclan.
- Claves nuevas del shader/luz (respiración ±0,08, 0,5 Hz, brazo 0,22, `#6FB7C9`, ticks del parpadeo) viven en `ms_gobo_outline.gdshader`/`GoboLight`; **[DECISIÓN PENDIENTE — lookdev/lead]:** copiarlas a `board.json`. `outline_width_m` (0,08, quad) no cambia: el grosor de brazo lo fija el shader.
- Aceptación: sin línea blanca cerrada en captura; a 3 m de cámara no parece UI; no se confunde con la baliza; derrame visible en baldosa y niebla.

- Sobre una losa **abierta** el recorte se proyecta igual (el glifo flota por encima y no lo tapa). Sin objetivo, el foco se queda sobre Orox con el recorte apagado (fundido 0,08 s).
- **`highlight.*` borrada (2.0.2).** Qué pasa con cada clave: `color_normal`, `color_flagged` y `color_blocked_flash` → se borran (el color sale de `target_spot.color_*` vía `GoboLight`; el uniform `color` del shader está muerto, revisión B6). `outline_width_m` → `target_spot.outline_width_m`. `glow_alpha_covered` / `glow_alpha_open` → `target_spot.outline_fill_covered` / `outline_fill_open`. `pulse_period_s` y `pulse_min_alpha_ratio` → se borran: el pulso movía el contorno menos de un 4 % (invisible) y V.4 dice que el foco no late.
- **Estado → `fill_alpha`:** `COVERED` o `FLAGGED` → `outline_fill_covered`; `OPEN` → `outline_fill_open`; destello de bloqueo activo → 1,0. El color lo decide `GoboLight.set_spot_state(flagged)` (baliza o destello → `color_flagged`).

### V.5 Cámara sobre el hombro [v2] (sustituye §9.1, §9.2 en sus valores y §9.5)

| Clave (`camera.*`) | Valor | Rango | Antes (prototipo T-037.4) |
|---|---|---|---|
| `pivot_height_m` | **1,2** (nuca de Orox) | 1,0–1,3 | 1,1 |
| `shoulder_offset_m` | **0,45** a la derecha | 0,3–0,6 | 0,55 |
| `distance_min_m` / `distance_max_m` | **2,4 / 4,5** | fijos por GDD | 1,6 / 2,5 |
| `distance_default_m` | **3,2** | 2,4–4,5 | 2,3 |
| `pitch_min_deg` / `pitch_max_deg` | **10 / 50** (cámara de juego; pitch = elevación sobre el suelo: más grados = la cámara sube y mira más hacia abajo; 0° = rasante) | fijos por GDD | 5 / 50 |
| `pitch_default_deg` | **25** | 10–50 | 15 |
| `fov_deg` (vertical) | **50** | 45–55 | 50 |
| `zoom_step_m` | 0,4 por paso de rueda (≈ 5 pasos de punta a punta) | 0,2–0,5 | 0,4 |
| `gamepad_zoom_speed_mps` | 3,0 | 1–3 | 3,0 |
| `collision_mask` | 256 (capa 9: paredes, techo, estantería) | — | 256 |
| `collision_margin_m` | 0,25 | 0,1–0,3 | 0,25 |
| `collision_probe_radius_m` (nueva) | 0,2 | 0,1–0,3 | — |
| `collision_return_lerp_speed` (nueva) | 6,0 /s | 3–10 | — |
| `follow_lerp_speed` (horizontal) | 9,0 /s | 6–15 | 9,0 |
| `follow_vertical_lerp_speed` (nueva) | **3,0 /s** | 2–5 | — |
| `handheld_shake_deg` (nueva) | **0,3** | 0–0,5 | — |
| `handheld_shake_freq_hz` (nueva) | 0,35 | 0,2–0,6 | — |
| `handheld_shake_default_on` (nueva) | true | — | — |
| `shake_on_explosion_amplitude_m` / `_duration_s` | 0,06 / 0,10 (solo durante el fogonazo, antes del negro) | 0,03–0,1 / fijo | 0,06 / 0,25 |

- **Pivote:** en horizontal, la posición del cuerpo (`CharacterBody3D`), que no se balancea; en vertical, la altura de la **pelvis** del rig + (1,2 − altura de pelvis en reposo), filtrada con `follow_vertical_lerp_speed`. Con la cadera subiendo 3–5 cm a 2,9 Hz (ω ≈ 18 rad/s), un filtro de primer orden de 3 /s deja pasar el 16 %: **≤ 0,8 cm** de bote. La cámara nunca sigue la cabeza.
- **Desplazamiento al hombro:** el pivote se desplaza `shoulder_offset_m` hacia la derecha **de la cámara** (no del personaje), para que no salte al girar a Orox.
- **Colisión:** `SpringArm3D` (o equivalente) desde el pivote hacia la cámara con una esfera de `collision_probe_radius_m` contra paredes, techo, estantería de pantallas y cualquier prop con colisión de la capa «cámara». Se acorta en el mismo frame; vuelve a la distancia del jugador con `collision_return_lerp_speed`. Distancia mínima efectiva 0,6 m (no atraviesa a Orox: si hace falta más, Orox se vuelve transparente al 50 % con un fundido de 0,1 s).
- **Temblor de cámara al hombro:** ruido suave (dos senos o ruido de Perlin) en yaw y pitch de ±`handheld_shake_deg` a `handheld_shake_freq_hz`. Interruptor en la pausa: línea «Temblor de cámara: sí/no» que se alterna con **T** (acción `toggle_camera_shake`). Se recuerda durante la sesión; no se guarda.
- **Interpretación de GDD §7.2** («la rueda aleja y sube la inclinación»): la rueda **solo** cambia la distancia; la inclinación es del ratón. Son dos recursos, no uno acoplado.
- La cámara sigue funcionando en `READY`, `PLAYING`, `WON` y `LOST`. En pausa no.

#### V.5.1 Plano de derrota [T-132] (nueva)

| Clave (`camera.*`) | Valor | Qué es |
|---|---|---|
| `defeat_cam_distance_m` | 5,0 | Distancia fija de la cámara al pivote |
| `defeat_cam_pitch_deg` | 38 | Elevación fija de la cámara sobre el suelo (misma convención que `pitch_*`: más grados = más cenital) |
| `defeat_cam_yaw_offset_deg` | 25 | Giro ±25° sobre el yaw actual, hacia el lado donde Orox no tapa la losa |
| `defeat_cam_pivot` | `"blast"` | Pivote en el centro de la losa detonada (`"mole"` = bajo Orox) |
| `defeat_cam_pivot_height_m` | 0,8 | Altura del pivote sobre la losa |
| `defeat_cam_shoulder_offset_m` | 0 | Sin desplazamiento al hombro en este plano |

- **Cuándo:** al volver la imagen tras el negro (`defeat.flash_s` + `defeat.black_cut_s`), corte en seco a este plano fijo. El jugador no gira la cámara hasta pulsar R; al reiniciar vuelve en seco al encuadre anterior.
- **Decisión D-014 (CEO, «Plano de la losa y luego la cinemática»; T-137, T-137b):** durante los primeros **1,5 s** de la derrota manda este plano (`CameraRig.begin_defeat_shot_now`). Después arranca la cine D1 sin cambios. Resultado: la derrota completa dura **13,5 s** (1,5 s de plano + 12 s de D1) y **R la aborta en el acto**.
  - La duración del plano es el `@export defeat_lead_in_s` de `game/scripts/cine/end_director.gd`, acotado a **1,5–1,8 s** (valor por defecto 1,5). No hay clave en `board.json`.
  - Criterios para QA: al perder se ve la losa detonada durante ~1,5 s; después entra D1; pulsar R en cualquier momento (plano o D1) reinicia sin esperar.

### V.6 Vista «Mirar» (cámara de vigilancia) [v2] (nueva)

| Clave (`camera.*`, nombres del prototipo T-037.4) | Valor | Rango | Qué es |
|---|---|---|---|
| `look_position_m` | (10,0; 14,5; −20,8) | y 12–15,5 | Arriba de la pared norte, centrada (prototipo: (10; 14; −27), fuera de la sala v2) |
| `look_target_m` | (10,0; 0,0; −12,43) | z −11 a −14 | Da yaw 180 (mira al sur) y **60°** de picado: atan(14,5 / 8,37) (prototipo: 38°) |
| `look_fov_deg` | 60 | 55–70 | Vertical |
| `look_trigger_threshold` | 0,5 | 0,3–0,7 | Gatillo izquierdo del mando |

Corte seco (0 s) al entrar y al salir. Filtro CRT (barrido, grano, aberración y «REC») lo monta el tech-artist.

- **Comprobación del encuadre:** desde (10; 14,5; −20,8) con 60° y FOV 60°, el borde norte del tablero (z = −20) se ve a 86,8° y el sur (z = 0) a 34,9° bajo la horizontal: los dos dentro de 30°–90°, con 3–5° de margen. A 16:9 el FOV horizontal es 91,5° y el tablero con la canaleta ocupa como mucho ±34,6°. **Decisión:** la carcasa de la cámara puede ir en la esquina (decorado), pero el plano sale del centro de la pared norte: desde una esquina, con techo a 16 m, 60° de picado no enseñan el tablero entero y la rejilla se ve en diagonal (peor lectura, pilar 1).
- **Acción `look_view`** (InputMap nuevo, mantener): Tab, `MOUSE_BUTTON_MIDDLE`, `JOY_AXIS_TRIGGER_LEFT` > 0,5. Se lee con `is_action_pressed` cada frame.
- **Mientras se mantiene:** imagen de la cámara de vigilancia. Orox **no se mueve ni actúa**: velocidad objetivo 0 (decelera en 0,063 s), `probe` y `flag` se ignoran en silencio y **no se encolan**, la orientación no cambia. **El cronómetro sigue.** El ratón, la rueda y el stick derecho no hacen nada. Los glifos dejan de girar y **miran a la cámara de vigilancia** en el mismo frame (giro instantáneo hacia ella; dos caras, así que vale cualquiera de las dos). Se ven Orox, el recorte del foco y las balizas.
- **Al soltar:** corte seco a la cámara de juego con el mismo yaw, pitch y distancia que tenía. Los glifos retoman el giro desde la orientación que tenían (de cara a la vigilancia) con la ley de V.7. Si la entrada de movimiento sigue pulsada, Orox echa a andar en ese frame.
- **Casos:** se puede entrar durante un bloqueo de acción (el impacto pendiente se resuelve igual). Se puede usar en `READY`, `PLAYING`, `WON` y `LOST`, **no** durante el negro de la derrota (V.8: se acepta en cuanto vuelve la imagen). R funciona igual dentro de «Mirar» (mantener en ronda, pulsar al terminar) y, tras el reinicio, la vista sigue activa si se mantiene. Esc pausa y sale de la vista; al reanudar, si la tecla sigue pulsada, vuelve. Perder el foco: pausa, igual.
- Señales nuevas: `look_view_changed(active: bool)` (lógica) para audio (zumbido de CRT al entrar) y HUD (el HUD se mantiene; encima, «REC» en rojo arriba a la derecha bajo el cronómetro).

### V.7 Glifos 3D de neón [v2] (sustituye la nota de glifos de §4 y §9.4 entera)

| Clave (`glyph_3d.*`) | Valor | Rango | Antes (prototipo) |
|---|---|---|---|
| `height_m` | **0,9** | 0,8–1,0 | 0,75 |
| `depth_m` | **0,06 por cara** (dos caras = 0,12 m, GDD). **Solo con `voxel = false`** (histórico desde T-114: con cubos manda `voxel_depth_ratio`) | 0,04–0,075 | 0,06 |
| `base_y_m` | **0,5** (base del glifo sobre el suelo; centro a 0,95 m) | 0,4–0,6 | 0,5 |
| `bob_amplitude_m` | **0,04** | 0,02–0,05 | 0,05 |
| `bob_period_s` | **3,0** | 2,5–4 | 2,6 |
| `bob_phase` | `hash(row, col)` → [0, 1) fijo por celda | — | — |
| `spin_min_dps` | **45** | 15–60 | 45 |
| `spin_extra_dps` | **255** | 200–300 | 255 |
| `spin_direction` (nueva) | +1 (siempre el mismo sentido) | ±1 | — |
| `appear_s` | **0,15** (subida desde la losa) | 0,1–0,25 | 0,15 |
| `appear_flicker_s` (nueva) | 0,12 (parpadeo de tubo que se enciende, dentro de los 0,15 s) | 0,08–0,15 | — |
| `near_fade_distance_m` | **1,5** | 1,0–2,0 | 1,5 |
| `near_fade_transparency` | **0,7** (= opacidad 0,3) | 0,5–0,8 | 0,7 |
| `near_fade_s` (nueva) | 0,15 | 0,1–0,25 | — |
| `tento_fade_radius_m` (nueva, 2.0.3, **D2 de Johannes**, GDD «Decisiones T-037.8») | **0,9** | 0,7–1,2 | — |
| `tento_fade_exit_m` (nueva, 2.0.3, D2) | **1,1** | > radio | — |
| `tento_fade_opacity` (nueva, 2.0.3, D2) | **0,15** | 0,1–0,3 | — |
| `tento_fade_s` (nueva, 2.0.3, D2) | 0,25 | 0,15–0,4 | — |
| `dim_numbers` (nueva, 2.0.2) | `[8]` | lista de 1–8 | Números cuyo glifo va atenuado. Se decide por **número**, nunca comparando colores (revisión M5) |
| `dim_energy` (nueva, 2.0.2) | 1,2 | 0,8–1,7 | Valor absoluto del uniform `emission_energy` de `dy_emissive_glyph` para los números de `dim_numbers` (el resto usa el del shader, 1,7: el 8 queda al 70 %). La guía B5.4 pedía 60 % (1,02); manda el valor de look-dev |
| ~~`emission_energy` / `emission_lighten`~~ | **borradas (2.0.2)** | — | Eran del `StandardMaterial` del prototipo. La energía base es del shader y la fija look-dev |
| `avoid_radius_m` / `avoid_scale` / `avoid_lerp_speed` | 0,9 / 0,25 / 10 (se mantienen: el glifo encoge si Orox lo pisa) | — | iguales |

**Atenuación por Orox (D2, 2.0.3).** Si Orox (su posición en XZ) está a menos de `tento_fade_radius_m` del glifo, la opacidad objetivo del glifo baja a `tento_fade_opacity`; vuelve a 1 cuando Orox supera `tento_fade_exit_m` (histéresis 0,2 m, sin parpadeo). La transición dura `tento_fade_s`, con `move_toward`, sin saltos. **Coincidencia con `near_fade_*`:** manda el **mínimo** de las dos opacidades, nunca el producto (mínimo con near_fade: min(0,15; 0,3) = 0,15). **En «Mirar»** (modo de vista del glifo) la opacidad objetivo vuelve a **1** y se ignoran ambas atenuaciones. Criterio QA: Orox a 0,8 m del glifo → opacidad 0,15 en 0,25 s; a 1,2 m → 1; a 1,0 m (zona de histéresis) conserva el estado anterior.

- **Forma:** dos glifos espalda con espalda, **cada uno del derecho** (nunca uno en espejo). Modelados con la parte de arriba hacia +Y (de pie) y la cara mirando a +Z local. ~~«Tubo de neón dentro de un marco fino de metal», con la tipografía Fredoka (TextMesh) y trazo SDF~~ **[HISTÓRICO desde T-114]:** esa forma queda como respaldo con `voxel = false`; la forma por defecto es la de cubos (ver «Glifos de cubos» abajo).
- **Giro frenado** (por glifo, cada frame que no esté en «Mirar»): `φ` = ángulo entre la normal de la cara y la dirección **horizontal** del glifo a la cámara activa. Velocidad angular `ω(φ) = spin_min_dps + spin_extra_dps · |sen φ|` y `yaw += ω · Δt · spin_direction`. Como hay dos caras, φ = 0° y φ = 180° son «de cara». Fase inicial = `hash(row, col)` × 360°.
- **Comprobación** (integral exacta de `dt = dφ / ω(φ)`): una vuelta tarda **2,21 s** y el glifo pasa **70,1 %** del tiempo a menos de 45° de la cámara (por una cara o por la otra). Cumple el GDD (≥ 65 %, sin pausa completa: el mínimo es 45 °/s). **Juego alternativo** si arte exige su F1e (≥ 75 %): `spin_min_dps` = 20 y `spin_extra_dps` = 280 → vuelta de 2,73 s y **75,6 %** de cara; solo cambian dos valores del JSON. Lo decide dirección creativa (V.10).
- **Aparición:** al empezar a abrirse la losa (§5.4), el glifo sube de 0 a `base_y_m` en `appear_s` con *ease-out* y el tubo parpadea al encenderse (2 apagones cortos dentro de `appear_flicker_s`). En cascada cada glifo arranca con el retardo de su anillo, así que se encienden en cadena siguiendo la onda. Losas con 0: sin glifo.
- **Cómo se implementan las tres claves que faltaban (2.0.2, revisión M4):**
  - `spin_direction`: `yaw += ω · Δt · spin_direction`. Solo +1 o −1; cualquier otro valor se trata con `signf()` y 0 cuenta como +1.
  - `appear_flicker_s`: con `u = t_desde_aparición / appear_flicker_s`, el uniform `power` de `dy_emissive_glyph` vale **0** en `u ∈ [0,25; 0,40)` y en `u ∈ [0,60; 0,75)`, y **1** en el resto (también desde `u ≥ 1`). Con 0,12 s son dos apagones de 18 ms: se ven como tubo que arranca, no como fallo. Al reiniciar el tablero `power` vuelve a 1.
  - `near_fade_s`: la transparencia del glifo va hacia su objetivo (`near_fade_transparency` si la cámara está a menos de `near_fade_distance_m`, si no 0) con `move_toward` a velocidad `near_fade_transparency / near_fade_s` por segundo. Sin saltos, a la ida y a la vuelta.
- **Cerca de la cámara:** si la distancia del glifo a la cámara es < 1,5 m, su opacidad baja a 0,3 en 0,15 s, y vuelve igual.
- **Colores:** `number_colors` pasa a los **emisivos de la guía v2.0 §B5.4** (1 `#2FA8FF`, 2 `#1FD6A4`, 3 `#FF4632`, 4 `#6B2DFF`, 5 `#FF9F1C`, 6 `#FF4FC8`, 7 `#EDE6D8`, 8 `#8C95A3`). **T-028 (paleta v2.2):** 1 y 4 cambian (antes `#3D8BFF` y `#9A6BFF`); el 8 atenuado es obligatorio por accesibilidad (deuteranopía 6–8). Los colores v1.3 de la tabla de §4 quedan obsoletos (el 7 casi negro no se ve en la sala). El halo crema `#FFF6DF` desaparece. Luz: emisivo con bloom + decal aditivo en la losa; la luz real la decide el tech-artist (GDD §10).
- **Glifos de cubos (T-114, orden del CEO 2026-12-15; sustituye la forma por defecto de arriba).** Clase `VoxelGlyph` (`game/scripts/board/voxel_glyph.gd`). Claves nuevas en `glyph_3d` (valores ya en `board.json`, no se tocan):

  | Clave | Valor | Significado |
  |---|---|---|
  | `voxel` | `true` | Cubos por defecto. `false` = vuelta al TextMesh (respaldo) |
  | `voxel_gap` | 0,1 | Hueco entre cubos, fracción del lado: 10 %. Deja ver la chapa oscura |
  | `voxel_depth_ratio` | 1,0 | Fondo del cubo respecto al lado (1 = cubo) |
  | `voxel_jitter_m` | 0,012 | Cada tapa sobresale entre 0 y 12 mm al azar |

  - **Fuente:** rejilla propia de **5×7 píxeles**, trazo de 1 píxel y esquinas mordidas (rótulo de chapa, no de juguete). Un cubo por celda llena. Lado del cubo = `height_m / 7` = 0,9/7 ≈ 0,129 m; ancho del glifo = 5 lados ≈ 0,64 m. Dígitos 1–8 definidos en `VoxelGlyph.DIGITS` (esa tabla es la fuente de verdad de la forma).
  - **Material:** tapa delantera (+Z) **emisiva con el color del número** (`number_colors`, `dy_emissive_glyph`); cuatro laterales de **chapa oscura**. La tapa trasera no se genera (el glifo sigue siendo doble, espalda con espalda, y quedaría pegada).
  - **Imperfección:** el saliente de cada tapa es pseudoaleatorio con **patrón fijo por número** (determinista: el mismo número se ve igual en todas las losas y en todas las partidas).
  - **Con `voxel = true`** los cubos sustituyen a `depth_m` (el grosor lo da `voxel_depth_ratio` × lado) y se **apaga el SDF de trazo (L-174)**.
  - **Se mantiene igual:** flotación vertical (`base_y_m`, bob), giro frenado de arriba, aparición y parpadeo, color por número, `dim_numbers`/`dim_energy` (el 8 atenuado, obligatorio por accesibilidad T-028), atenuación por cámara y por Orox, y encogerse a `avoid_scale` cuando Orox pasa a menos de `avoid_radius_m`.
  - **Criterios QA (modo hito):** Q-V1 a cámara de juego cada número 1–8 se distingue sin ambigüedad (en especial 3/5/6/8 y 1/7); Q-V2 el hueco entre cubos se ve y los laterales son oscuros; Q-V3 el mismo número tiene el mismo patrón de salientes en dos losas; Q-V4 `voxel = false` vuelve al TextMesh sin errores en el log.
  - **[DECISIÓN PENDIENTE]** Con 5×7 y trazo de 1 px, ¿se lee el 8 atenuado (70 %) frente al 6 en deuteranopía? Comprobar con captura en el hito.
- `glyph_quadrant_hysteresis_deg` y todo §9.4 quedan obsoletos (los glifos ya no se orientan por cuadrantes). La cruz de baliza errónea sigue siendo un billboard.

### V.8 Balizas, cargas, derrota y victoria [v2] (sustituye las partes visuales de §4, §5.5 y §5.6; la lógica no cambia)

| Clave | Valor | Rango | Qué es |
|---|---|---|---|
| `beacon.pulse_period_s` | **2,0** | 1,5–3 | Latido del piloto rojo de la baliza |
| `beacon.pulse_min_ratio` | 0,25 | 0,1–0,4 | Energía mínima del latido |
| `beacon.height_m` | 0,9 | 0,8–1,1 | Varilla; el piloto en la punta, que asome por encima de Orox a cámara de juego |
| `beacon.phase_per_cell` | true | — | Fase por celda para que no laten todas a la vez |

**[T-079t] Baliza v3 en la losa (T-079h):** ~~piloto de color pleno~~ → la baliza es un **estarcido de pintura gastada sobre la losa** (decal que recibe la luz, no emisivo) con un **hilo de neón roto que late** (el latido de `pulse_period_s` / `pulse_min_ratio` pasa al hilo). Lo cálido (ámbar/rojo) significa «marcado»; lo frío es solo el selector (regla «frío = mirar, cálido = marcado»). Claves de `beacon.*` sin cambio.
| `defeat.flash_s` | **0,1** | fijo | Fogonazo blanco en la losa objetivo |
| `defeat.black_cut_s` | **0,4** | fijo | Corte seco a negro tras el fogonazo (de 0,1 a 0,5 s) |
| `timing.loss_reveal_delay_s` | 0,5 | fijo | Cargas y cruces aparecen dentro del negro y se ven al volver la imagen |
| `timing.loss_panel_delay_s` | 1,0 | 0,8–1,5 | Mensaje de derrota |
| `defeat.mine_glow_color` | `#5A0E0A` **[DECISIÓN PENDIENTE — arte]** | — | Brillo rojo apagado de cada carga revelada |
| `round_title.show_s` | 1,2 (deseable) | 1,0–1,5 | Rótulo «Ronda N»; nunca bloquea control ni reinicio |

- **Derrota** (sustituye los pasos 2–4 de §5.6; **[T-272] los tiempos y el orden los manda O.4**: crepitar de ojos 0–0,35 s, fogonazo en 0,35 s, negro en 0,45 s, imagen en 0,85 s): fogonazo + golpe sordo + sacudida de 0,1 s; → **negro total** con pitido de oído (la imagen se tapa con un `ColorRect` negro por encima de todo salvo el HUD de reinicio); → vuelve la imagen en seco: humo y polvo en suspensión, Orox **de pie e inmóvil donde estaba, con los ojos apagados** (O.4; no cae), bombilla balanceándose (`room.bulb_sway_defeat_deg`), cargas reveladas y cruces ya puestas; 0,5 s después de volver la imagen → mensaje. **R reinicia en cualquier momento, también durante el negro** (el negro se quita en el mismo frame). `vfx.explosion_*` (humo de colores) queda obsoleto: los nuevos valores de humo y polvo los fija arte.
- **Carga revelada:** la tapa se levanta y se ve la lata con el fulminante y el brillo `defeat.mine_glow_color`. Sin restos ni nada anatómico.
- **Victoria** (amplía §5.5): mismos tiempos (autobalizas a 0,45 s, panel a 0,8 s). Además: timbre arriba, las pantallas muestran el pago y la compuerta norte se entreabre con una franja de luz blanca (decorado; no se puede cruzar). Orox en `victory` → `victory_loop` (se endereza y mira a la cámara de vigilancia) y, en la primera victoria, entrega del primer chip (O.5).
- **Pausa:** añade la línea del temblor de cámara (V.5).

### V.9 Animaciones y assets nuevos [v2] (sustituye la tabla de clips de §14 y §18 en lo que cambia)

**Clips** (a 30 fps; los tiempos de juego de §8 no cambian: `probe` impacto f3 = 0,10 s, bloqueo 0,15 s; `flag` (= baliza) clavado f4 ≈ 0,12 s, bloqueo 0,2 s):

| Clip | Duración | Bucle | Marcas | Nota |
|---|---|---|---|---|
| `idle` | 3,6 s (108 f) | Sí | — | Guía §B3.6: ≥ 70 % del peso en la derecha, la izquierda apoyada de punta, respiración en flancos |
| `idle_var_1` / `idle_var_2` | 2–4 s | No | — | Se rasca la férula / mira al foco. Cada 6–12 s al azar (`animation.idle_var_interval_s` = [6, 12]) |
| `walk_limp_slow` | 0,800 s (24 f) | Sí | `step_bad` f0, `step_good` f8, `drag_start` f10 | V.3 |
| `walk_limp` | 0,400 s (12 f) | Sí | `step_bad` f0, `step_good` f4, `drag_start` f5 | V.3 |
| `probe` | 0,40 s (12 f) | No | `impact` f3 | Levanta la vara de muleta y la clava al frente **apoyado solo en la pierna buena**. Después del toc, y solo después, acerca el hocico a la vara. **[T-037.A14g]** Vara a **46°**, punta a **0,95 m** (~~60°, 1,4 m~~). **Rodilla sana relajada:** Orox se agacha, así que la rodilla buena se dobla (ya no «apoyado en pierna recta»); el criterio es que la pierna sana cargue el peso con flexión, no que esté tiesa |
| `flag` | 0,40 s (12 f) | No | `plant` f4 | Clava la baliza con la vara. Sin palmadita al carcaj (ahora es un tubo de lata a la espalda que no se vacía). **[T-037.A14g]** Vara a **30°** (16° menos que `probe`), misma distancia de 0,95 m. Rodilla sana relajada (se agacha) |

> **[T-037.A14g] Alcance de `probe` y `flag` (sustituye 1,4 m y 60° de §6.4 y de este V.9).**
> - **`probe_reach_m` = 0,95 m** (~~1,4 m~~). Motivo: vara v31 de 0,721 m + brazo de 0,34 m → techo geométrico ≈ 1,0 m. Además la casilla es de 2,0 m con hueco de 0,1 m: el borde cercano de la losa vecina está a **1,05 m** del centro de la casilla de Orox; 1,4 m caía en mitad de la losa. Con 0,95 m la punta toca la losa objetivo con la deriva normal del jugador dentro de su casilla.
> - ~~**`probe_stick_deg` = 46°, `flag_stick_deg` = 30°.** Diferencia **16°**.~~ **[A14p] Ahora 43° / 26° (17°).** `flag` usa la misma losa y la misma distancia, así que el contraste lo dan el ángulo, la mano sobre el hombro y la velocidad, no «más cerca».
> - **Criterios de rodilla (QA/artista-3d):** en `probe` y `flag` la rodilla sana tiene flexión visible (no recta) en el impacto/plant; la mala sigue ≤ 15° de flexión (V.3). ~~Rodilla sana recta en el gesto~~ **OBSOLETO.**
> - **Aceptación:** la punta de la vara, en `impact` (f3) y `plant` (f4), cae a ≤ 0,05 m de la distancia de 0,95 m y dentro del contorno de la losa objetivo (1,05–3,05 m desde el centro de la casilla de Orox).
> - **[T-037.A14p] Valores reales de Orox v31 (aprobados en T-037.A14m y A14o; mandan sobre lo anterior):**
>   - `probe`: 12 f, `impact` f3, vara a **43° desde la vertical** (47° desde el suelo; ~~46°~~), alcance de clip **0,80 m** (`probe_clip_reach_m`).
>   - `flag`: 12 f, `plant` f4, vara a ~~26°~~ **5° desde la vertical** (85° desde el suelo; `flag_clip_stick_deg`; antes ~~30°~~), alcance de clip ~~0,83 m~~ **0,35 m** (`flag_clip_reach_m`). T-037.A14w: flag v3 erguido, exportado y validado por Miriam. `flag_stick_deg` 26 (desde la vertical; 64° desde el suelo) se conserva como valor de diseño del gesto. Diferencia entre ángulos: 17°.
>   - `victory`: 36 f, dos golpes de vara en f9 y f18 (`victory_hit_frames`, vigentes con Tento, T-376). `victory_loop`: 60 f, bucle.
>   - `defeat`: 15 f. `defeat_loop`: 60 f, bucle, ~~boca abajo~~ (**[historial]; T-272: de pie, O.4**), ~~con las marcas f8 y f38 del personaje anterior~~ (**borradas en T-277**: la tos de Tento ya no existe).
>   - `probe_reach_m` 0,95 m es el objetivo de juego; el clip llega a 0,80 / 0,83 m y el empuje de raíz dinámico (abajo) cubre la diferencia. ~~Aceptación «punta a ≤ 0,05 m de 0,95 m sin empuje»~~ **OBSOLETO**: se mide punta + empuje.
> - Datos: `board.json` → `animation.probe_reach_m`, `probe_stick_deg`, `flag_stick_deg`, `probe_clip_reach_m`, `flag_clip_reach_m`, `probe_impact_frame`, `flag_plant_frame`, `victory_hit_frames`, ~~`defeat_loop_cough_frames`~~ (**borrada en T-277**; ver O.1); tiempos en `character.probe_impact_delay_s` 0,10 y `flag_impact_delay_s` 0,12 (f4 = 0,133 s, dentro de ±1 f).
> - **[T-037.A14h] Empuje de raíz dinámico (opción b; plan `design/plans/T-037.A14h-alcance-sondeo.md`).** Al pulsar sondeo o baliza, Orox avanza hacia la losa objetivo lo justo para que la punta quede ≥ 1,10 m del centro de su casilla. ~~Empuje fijo de 0,15 m~~ **OBSOLETO.**
>   - Empuje = máx(mínimo, 1,10 − distancia de la punta a la casilla actual), tope `root_push_max_m`. Mínimo **0,15 m `probe`**, **0,10 m `flag`**. Máximo **0,45 m**.
>   - Se recorta por `cell_room` y por muros/bordillo. Si queda 0 m, no hay empuje (alcance 0,95 m, como hoy).
>   - Dura hasta **0,25 s**, animado como raíz del clip. Si el empuje no cabe antes de f3 (0,10 s), el impacto espera al fin del empuje; el bloqueo de acción se alarga lo mismo.
>   - La losa objetivo se fija al pulsar (`cell` capturada); el empuje no la cambia aunque cruce el límite de casilla.
>   - Datos nuevos: `animation.probe_root_push_min_m` 0,15, `flag_root_push_min_m` 0,10, `root_push_max_m` 0,45, `root_push_max_s` 0,25. **[DECISIÓN PENDIENTE]** `board.json` aún no los tiene: los añade quien lo implemente.
>   - Aceptación: con Orox descentrado hasta 0,45 m en cualquier dirección, la punta en `impact` cae dentro del losa objetivo (1,05–3,05 m) y a ≥ 0,03 m del borde.
| `victory` → `victory_loop` | 1,2 s (36 f) → 2,0 s (60 f) | No → Sí | `victory_hit_frames` f9 y f18 (vigentes con Tento, T-376) | **[v2.3, T-381]** Dos golpes de vara y se apoya en ella; nada de saltos. Primera victoria: baja el gancho con la lata 0417, cobra y sube vacío; Tento no recibe nada (T.5). ~~`chip_take` y `chip_mount` (O.5)~~ [aparcado: Orox] |
| `defeat` → `defeat_loop` | 0,5 s (15 f) → 2,0 s (60 f) | No → Sí | — (las marcas de tos f8 y f38 se borraron en T-277 y no vuelven) | **[v2.3, T-381] Tento cae** hacia delante y queda **tumbado** boca abajo, con el arnés torcido y la vara suelta; `defeat_loop` está inmóvil, sin tos ni respiración audible. Tiempos y montaje: T.4. ~~**[T-272]** Orox **no cae**: `defeat` y `defeat_loop` mantienen la pose de `impact` de pie, congelada, sin respiración (si el rig de Orox no trae clip, el artista-3d congela el último frame del sondeo). La postura tumbada de `cine_lying` es **[historial]** para el juego. Ojos: O.4~~ [aparcado: Orox] |
| `blink` | 5 f | aditivo | — | Opcional (ojos diminutos) |

Desaparecen: `walk`, `run` (se sustituyen por `walk_limp_slow` y `walk_limp`), `walk_limp_fast` de la guía (no hace falta: el techo sale de `walk_limp` con `TimeScale`), `turn_in_place` (GDD §10). En `animation`: `defeat_frames` = 15, `idle_frames` = 96 (**[v2.0.3] T-037.20:** el clip `idle_limp` de T-037.A6 mide 96 f, no 108; `board.json` ya está a 96). Claves opcionales de arrastre que lee `mole_animator_tree.gd` como `<clip>_drag_start_frame`: `animation.walk_drag_start_frame` = 10 y `animation.run_drag_start_frame` = 5 (ya en `board.json`).

**Assets nuevos:** 3D: baliza (varilla, trapo, piloto), carga (lata + fulminante), canaleta con rejilla, compuerta con hoja animada, cámara de vigilancia, glifos 3D de dos caras (1–8) con marco. Audio: `step_good` (paso blando), `step_bad` (golpe metálico de vara + roce), `step_drag` (roce en bucle corto), zumbido de CRT al entrar en «Mirar», pitido de oído (0,4 s), chisporroteo de ojos (O.4; sustituye al clip de respiración del personaje anterior **[historial]**), timbre de victoria, roce de «bloqueado», encendido de tubo de neón; los nombres de fichero los fija el sound-designer. VFX: fogonazo, humo y polvo en suspensión, marca de polvo del arrastre, recorte del foco (gobo), filtro CRT. Texto (narrativa): «Temblor de cámara», «REC», rótulos de ronda.

### V.10 Choques con la guía de estilo v2.0 (para Carla y Johannes)

| # | Guía v2.0 | GDD v2 / esta spec | Propuesta |
|---|---|---|---|
| 1 | Vara: «no es un bastón» | Muleta en la mano derecha (GDD §4.2) | Manda el GDD. La guía lo marcaba como propuesta pendiente |
| 2 | Casco, chaleco, carcaj con 3 banderas | Sin casco ni chaleco; arnés, tubo de lata, etiqueta (GDD §4.2) | Manda el GDD |
| 3 | `walk_limp` 0,52 m/s (36 f) y `walk_limp_fast` 0,9 m/s | Techo 1,8–2,2 m/s (GDD §8) → `walk_limp` 1,65 m/s de autor, 12 f | V.3. **[DECISIÓN PENDIENTE — Johannes]** si la cadencia parece atropellada en Godot |
| 4 | `turn_in_place` 0,8 s por 90° | Sin clip de giro, giro rápido (GDD §6.2 y §10) | Manda el GDD |
| 5 | Glifo: vuelta de 6 s, ≥ 75 % de cara; flotación ±0,03; salida en 0,35 s; 15 % de opacidad al pisarlo | ω = 45 + 255·\|sen φ\| (vuelta 2,2 s, 70 %); ±0,04; 0,15 s | Manda el GDD en tiempos. Si arte necesita su F1e, juego alternativo 20/280 (75,6 %). **[DECISIÓN PENDIENTE — Johannes y Carla]** |
| 6 | Objetivo lima `#C8FF2E`, con baliza rojo `#FF3B2F` | Luz fría y ámbar (GDD §6.2) | **[DECISIÓN PENDIENTE — Carla]**: color frío y ámbar definitivos. El ámbar no puede confundirse con el 5 (`#FF9F1C`): pedir ΔE ≥ 10 o usar un ámbar más pálido |

### V.11 Criterios de aceptación nuevos y cambiados [v2] (sustituyen 7, 8, 15, 18 (solo el tiempo), 28, 39, 40, 41, 50–60 de §20)

**Movimiento y cojera**
- V-1. **[reservado; en suspenso hasta medir con el rig real, ver O.2]** Con WASD Orox va a **1,9 m/s ± 0,1**. Cruzar el tablero de sur a norte de parado tarda **10,6 ± 0,5 s**. Ninguna entrada pasa de 1,9 m/s.
- V-2. Con mando, la velocidad va de 0,65 ± 0,05 m/s (empuje justo por encima de 0,45) a 1,9 m/s.
- V-3. La entrada responde en el mismo frame: 0 → 1,9 m/s en ≤ 0,1 s; un giro de 180° parado dura ≈ 0,17 s, sin clip de giro.
- V-4. En `walk_limp` (capturas `C06`): apoyo del pie izquierdo ≤ 35 % del ciclo, despeje de la punta izquierda ≤ 0,02 m en todo el arrastre, relación paso derecho/izquierdo 1,6–2,0, cadera que sube 0,03–0,05 m en el lado malo, la vara apoya en el mismo frame (±1) que el pie izquierdo.
- V-5. A 0,65, 1,15 y 1,9 m/s en línea recta el pie de apoyo no resbala más de 2 cm y nunca hay más de 6 pasos por segundo.
- V-6. Cada ciclo suena exactamente un `step_bad`, un `step_good` y un roce de arrastre (con los clips de audio nuevos).

**Cámara**
- V-7. Valores iniciales: distancia 3,2 m, inclinación 25°, FOV 50°, Orox a la izquierda del centro de la imagen (hombro derecho). Límites: distancia 2,4–4,5 m con la rueda, inclinación 10°–50°.
- V-8. Andando a 1,9 m/s en línea recta, la altura de la cámara no varía más de 1 cm por la cojera.
- V-9. Pegado a una pared o bajo la estantería, la cámara nunca la atraviesa ni enseña el exterior de la sala.
- V-10. El temblor de cámara se apaga y se enciende con T en la pausa.
- V-11. Desde la cámara por defecto, a oscuras, se leen sin error todos los números de las 4 filas delanteras y de 2 columnas a cada lado (prueba de GDD §11).

**«Mirar»**
- V-12. Mantener Tab (o rueda pulsada, o gatillo izquierdo) corta en seco al plano de vigilancia con el tablero entero visible; soltar vuelve en seco a la misma cámara de antes.
- V-13. En «Mirar» Orox no se mueve ni sondea ni pone balizas (sin sonido y sin cola), el cronómetro sigue corriendo y todos los glifos miran a la cámara sin girar.
- V-14. R reinicia dentro de «Mirar»; Esc la cierra y pausa.

**Glifos**
- V-15. Glifo de 0,9 m, base a 0,5 m, se lee del derecho por las dos caras (nunca en espejo).
- V-16. En 10 s de vídeo con la cámara quieta, cada glifo a ≤ 6 m pasa ≥ 65 % del tiempo a ±45° de la cámara, nunca se para del todo y da una vuelta en 2,2 ± 0,2 s.
- V-17. Los glifos no giran al unísono (fase por celda) y en cascada se encienden en cadena con la onda.
- V-18. Un glifo a menos de 1,5 m de la cámara se ve al 30 % de opacidad.

**Losa objetivo, balizas y derrota**
- V-19. El recorte cuadrado de luz fría cae sobre la losa objetivo y se desliza a la siguiente en 0,08 s; con baliza es ámbar; fuera del tablero no hay recorte.
- V-20. El piloto de la baliza late con un ciclo de 2 s.
- V-21. Derrota [T-272]: crepitar de ojos de 0,35 s, fogonazo de 0,1 s, negro de 0,4 s; al volver la imagen se ven todas las cargas con brillo rojo apagado y las balizas erróneas con cruz, y Orox sigue de pie, sin caer, con los ojos apagados (O-2). Pulsar R durante el negro reinicia en < 1 s y sin restos de negro.
- V-22. Orox nunca atraviesa la canaleta y empieza en la compuerta mirando al norte, con la losa (0, 4) bajo el recorte.

### V.12 La Casa: cuotas y deuda (solo decorado) [v2] (T-037.10)

Fuente de textos y tono: `design/narrative/minesweeper3d/narrative.md` (§ CRT M1 y M3) y `ui_text.json` (`crt_*`). Claves en `board.json` > `house`. **No se implementa lógica de juego**: son números que leen los CRT. Nada se guarda (`house.persist` = false); todo se reinicia al cerrar el juego. Si ingeniería no quiere contador, M1 y M3 pueden ser texturas fijas con los valores iniciales.

| Clave | Valor | Qué es |
|---|---|---|
| `house.odds_start` | [1, 4] | Cuota inicial `SALE 1 A 4`; `NO SALE` es la inversa (`3 A 1` según narrativa, texto fijo) |
| `house.odds_hesitate_s` | 8,0 | Segundos sin sondear en `PLAYING` para que Tento «dude» |
| `house.odds_step_on_hesitate` | 1 | Pasos que la cuota se mueve hacia `NO SALE` cada vez que Tento duda |
| `house.odds_max_b` (nueva, 2.0.2) | 9 | Tope del segundo número: `SALE 1 A 9` (10 % implícito). De 1 A 4 a 1 A 9 hacen falta 5 dudas = 40 s sin sondear. Una sola cifra: cabe en el CRT sin cambiar la maqueta |
| `house.payout_win` | 40 | Pago de la victoria (`PAGA 40 FICHAS`) |
| `house.interest_win` | 52 | Intereses cobrados en victoria (`INTERESES +52`) |
| `house.reload_fee_loss` | 60 | Reposición de carga en derrota (`+60`) |
| `house.debt_start` | 3112 | `DEBE 3.112` (punto de millares en pantalla) |
| `house.ledger_win_interest_at_s` (nueva, T-384) | 1,4 | Segundos entre la línea del pago y la de intereses en M3 |
| `house.debt_never_decreases` | true | Saldo de cierre de ronda: nunca por debajo del de inicio. La cifra de pantalla sí baja con el pago. Regla completa: `house._debt_rule` |

- **Cuotas:** empiezan en `SALE 1 A 4`. Si pasan más de 8 s sin sondear, la cuota da un paso hacia `NO SALE` (de 1 A 4 a 1 A 5, 1 A 6…; sube el segundo número), parpadea el texto de duda de `ui_text.json` (`crt_*`) / `LA CUOTA BAJA` (el rótulo antiguo con el nombre del animal es **[historial]**, O.6) y el contador de 8 s se reinicia. Cualquier sondeo lo reinicia. Tope del segundo número: `house.odds_max_b` = 9 (decisión cerrada en la 2.0.2: la casa nunca da por muerto a Tento del todo; un 1 A 9 sigue siendo apuesta y el 10 de dos cifras rompería la columna del CRT). `crt_screens.gd` ya lo lee; los CRT de deuda y pago leen `house.debt_start` y `house.payout_win` (revisión A3), nunca cifras escritas a mano. Al reiniciar la ronda vuelven a 1 A 4.
- **Deuda:** la regla está en `board.json` › `house._debt_rule` (T-384); aquí solo las cuentas. Neto por ronda = victoria: −40 + 52 = **+12** (pasando por −40 a la vista durante 1,4 s); derrota: **+60**. El `max(deuda, deuda anterior)` se aplica solo al saldo de cierre, nunca a la cifra intermedia del pago.
- **Ejemplo:** inicio 3.112 → gana: 3.072 → 3.124 → pierde: 3.184 → gana: 3.144 → 3.196.
- **Rótulo de ronda (`round_title.enabled`):** pasa a **true** (T-049c). Johannes aprobó las tarjetas T1–T5 (T-049a); antes estaba en false por ser «deseable» (GDD §6.5, §9). Sigue sin bloquear control ni reinicio (`round_title.show_s` 1,2). Textos en `ui_text.json` (`round_title_*`, «CAPÍTULO {n}»). Si ingeniería no llega, vuelve a false sin más cambios.
- **Numeración de capítulo (T-049c):** `{n}` visible = ronda + `house.chapter_number_offset` (2). La primera ronda de la sesión es «CAPÍTULO 3». Es un dato, no una constante en código.
- **Apertura en frío (`cine`, T-049c):** `cine.opening_total_s` = 39 (plano 3 cortado). Obligatoria el primer arranque; con `cine.opening_skippable_after_first_run` = true, cualquier tecla la salta desde el segundo. El flag `cine_seen` va en la config de usuario, no en partida. T6/T7 (rachas) quedan fuera de la slice.
- **Criterio QA V-23.** Con `PLAYING` y sin sondear 9 s, la cuota de M1 pasa a un paso más bajo; un sondeo la reinicia. **V-24.** Tras ganar y perder en una sesión, DEBE vale 3.196 y nunca ha bajado; al reiniciar el juego vuelve a 3.112.

### V.13 Presión: sonido adaptativo [v2] (T-056)

**Pilar:** tensión por información, no por susto (la casa te mira dudar). Fuente: `research/digests/2026-12-14-proyecto.md`, punto 4. Claves: `board.json` > `audio_pressure`. Identidad: lúgubre, sala vacía, luz de cine; el sonido no celebra nunca. No se toca la música `music_field_loop` ni los SFX de §13: la presión es un **bus de ambiente nuevo** (`AmbientPressure`) que convive con ellos.

**Parámetro.** `pressure` ∈ [0, 1], un `float` que vive en el nodo de audio y se recalcula `update_hz` = 10 veces/s solo en `PLAYING`. En espera del primer sondeo el objetivo es `ready_target` = 0,05. Se usa solo información que el jugador ya ve: nunca las minas reales.

**Entradas** (cada una normalizada a 0..1) **y pesos** (suman 1,0):

| Entrada | Peso | Cálculo |
|---|---|---|
| `risk` | 0,35 | Riesgo de la losa objetivo si está tapada. Para cada losa abierta vecina k: `p_k = (n_k − balizas_k) / tapadas_sin_baliza_k`; `p` = el máximo de los `p_k` (clamp 0..1). Sin vecinas abiertas: `p = (15 − balizas) / tapadas_sin_baliza` en todo el tablero (0,15 al empezar). `risk = clamp(p / 0,5, 0, 1)`. Sin objetivo, objetivo abierto **o objetivo con baliza: 0** (una losa marcada ya está «resuelta» para el jugador; decisión T-056c) |
| `number_here` | 0,15 | Número de la losa **bajo Orox** si está abierta: `min(n, 4) / 4`. Sobre la losa 0, la compuerta o tapada: 0 |
| `hesitate` | 0,20 | Segundos sin sondear en `PLAYING` / 24 (clamp). **Contador propio de `PressureMeter`** (decisión T-056c), no el de las CRT: mismos reinicios que `odds_hesitate_s` (a 0 en cada `tile_opened` por sondeo, en `R` y al entrar en `PLAYING`; congelado en pausa), pero **no vuelve a 0 a los 8 s**: sigue contando hasta saturar en 24 s. No toca `house.odds_hesitate_s` |
| `progress` | 0,15 | `(losas seguras abiertas / 85)²`: crece despacio y aprieta al final |
| `streak` | 0,15 | Sondeos seguros seguidos con número ≥ 1, `min(racha, 8) / 8`. La cascada y la baliza no suman ni cortan. **Se decide en el primer `tile_opened` de la celda sondeada** (decisión T-056c): segura con número ≥ 1 suma 1; segura con 0 (inicia cascada) ni suma ni corta; las celdas abiertas por la cascada no cuentan. A 0 al reiniciar |

`objetivo = max( Σ peso × entrada , 0,8 × risk )`. El suelo evita que una losa de riesgo alto pase desapercibida.

**Suavizado.** Filtro exponencial con constante `attack_s` = 1,5 s al subir y `release_s` = 4,0 s al bajar, más límite de pendiente `max_rise_per_s` 0,35 y `max_fall_per_s` 0,15. Se aplican los dos y manda el más lento: de 0 a 1 tarda ≥ 2,9 s; de 1 a 0, ≥ 6,7 s. Son suelos de tiempo (los tests comprueban subir ≥ 2,9 s y bajar ≥ 6,7 s). Por encima de ~0,46 la pendiente del filtro exponencial (dp/dt = (objetivo − p) / 1,5) cae por debajo de 0,35/s y manda la exponencial, así que subir de 0 a 0,99 tarda **más** de 2,9 s. Nunca hay saltos aunque la losa objetivo cambie cada 0,67 s al andar.

**Capas y tramos.** Ganancia lineal en dB entre `mute_db` (−60, y se ponen a «mudo» real por debajo) y `level_db`:

| Capa | Entra | Llena | Nivel | Papel |
|---|---|---|---|---|
| L0 `room` | siempre | — | −8 dB | Sala vacía: zumbido de la bombilla, gotera lejana. Base, nunca se apaga salvo en derrota |
| L1 `drone` | 0,15 | 0,45 | −13 dB | Bordón grave, bajo continuo: «algo pesa» |
| L2 `pulse` | 0,35 | 0,65 | −12 dB | Latido seco a 60 bpm: un golpe grave por beat |
| L3 `strain` | 0,60 | 0,90 | −11 dB | Tensión metálica/cuerdas agudas, micro-tono disonante: casi no se puede aguantar |

*T-073 (mapa de sonoridad de Alfonso, `audio/briefs/T-073-mapa-sonoridad.md`, ajustes 10-12):* L1 −10 → −13, L2 −9 → −12, L3 −8 → −11 para que, a pressure 1,0, las capas no tapen los pasos good/bad. L0 sin cambio (−8). Solo datos (`board.json > audio_pressure.layers`). Murmullo del cine: −18 → −10 y −24 → −16 (`cine_shots.json > audio_t056c`, ajuste 9).

**Paso bajo (bus de ambiente).** `hz = 600 × (12000/600)^pressure`, Q 0,7: con presión 0 el ambiente suena amortiguado «detrás de una pared»; con 1 se abre de golpe. El filtro lleva el mismo suavizado.

**Situaciones (tabla de comprobación):**

| Situación | Entradas | Presión |
|---|---|---|
| Inicio en `READY` (antes del primer sondeo) | no se calcula la suma | objetivo = `ready_target` 0,05 (solo L0; L1 no entra, empieza en 0,15) |
| Primer instante de `PLAYING`, nadie sondeado | risk 0,3 (p 0,15 / 0,5) | suma ponderada ≈ 0,11 (0,35 × 0,3 = 0,105), pero **manda el suelo**: 0,8 × 0,3 = **0,24** (L1 al ~30 % de su tramo). La presión sube desde 0,05 hacia 0,24 con el suavizado (≤ 0,35/s, `attack_s` 1,5 s): ≈ 0,5 s en llegar. El 0,11 es solo la suma, nunca el objetivo real |
| Medio tablero, objetivo junto a un 2 con 1 baliza y 3 tapadas | risk 0,67; aquí 1; duda 4 s; 40 abiertas; racha 5 | ≈ 0,53 por suelo (L2 a mitad) |
| Últimas losas, riesgo 50 %, racha 8, 10 s de duda | risk 1; aquí 3; 80 abiertas | ≈ 0,83 (L3 casi llena) |

**Eventos.**
- **Mirar (`look_view_changed(true)`).** El objetivo se multiplica por `look.target_scale` 0,6 y la frecuencia de corte se multiplica por `look.lowpass_mult` 0,5, con transición de 0,4 s: sonido de sala de monitores, la casa observa. La presión no se reinicia. Al salir vuelve en 0,4 s.
- **Pausa.** `pressure` congelado; bus de ambiente con corte a 400 Hz además del duck de §13.
- **Derrota (`mine_exploded`, en el fogonazo).** Las 4 capas se cortan en seco en 0,03 s (sin cola, sin reverberación) y `pressure` queda fijo. El SFX `mine_explosion` suena en su bus como hoy. A los 0,1 s entra el clip `tinnitus_loss` a −24 dB y se apaga en 2,5 s. Silencio de ambiente durante el negro (0,4 s) y al volver la imagen; solo acúfeno que se extingue. `lose_sting` y su duck se mantienen. Las capas no vuelven hasta `R`.
- **Reinicio (`R`).** `pressure` = 0, racha 0, contador de duda 0; las capas reentran en 1,0 s desde silencio con el filtro en 600 Hz. Si se pulsa `R` durante el acúfeno, este se corta con fade de 0,1 s.
- **Victoria.** Sin celebración en el ambiente: objetivo 0, corte quedando en 3000 Hz. **La caída es solo exponencial con `win.release_s` 2,5 s y el límite `max_fall_per_s` NO se aplica** (decisión T-056c; con él, 1→0 tardaría 6,7 s y `release_s` sería papel mojado). De 1 a < 0,05 tarda ≈ 7,5 s (3 constantes de tiempo); L3 (cae bajo 0,60) calla en ≈ 1,0 s y L1/L2 en ≈ 3–5 s. Solo sobrevive L0 (la sala). `win_jingle` suena como hoy; el duck de §13 aplica.

**Capas que debe generar el sound designer** (todas **16,000 s** exactos = 768000 muestras a 48 kHz, **60 bpm** en 4/4, 4 compases; bucle sin clic; mono compatible, estéreo ancho; mismo tono base **Re (D1/D2)** para que sumen sin chocar; todas empiezan en la misma muestra 0):
1. `amb_pressure_l0_room`: sala de apuestas vacía y húmeda, zumbido eléctrico de bombilla a 50 Hz, goteo lejano y respiración de ventilación; sin pulso musical. Rango útil 80 Hz–6 kHz.
2. `amb_pressure_l1_drone`: bordón de sintetizador grave y sucio en Re, con lento movimiento de 16 s (un ciclo por bucle); sin ataques.
3. `amb_pressure_l2_pulse`: latido grave, un golpe seco por beat (60 bpm), con un segundo golpe suave a contratiempo en los compases pares; sin cola larga. Es la capa que marca el pulso.
4. `amb_pressure_l3_strain`: cuerdas metálicas tensas y chirridos finos, tritono sobre Re y glissando lento que repite cada 16 s; agudo, incómodo.
5. `tinnitus_loss` (SFX, no capa): sinusoidal 4 kHz con armónico débil a 8 kHz, 3,0 s: ataque 0,05 s, sostenido 0,5 s, decaimiento 2,45 s a silencio.

Rutas: ver `audio_pressure.files`. **Implementación sugerida:** `AudioStreamSynchronized` con las 4 capas (Godot 4.3+), todas reproduciéndose siempre y solo cambia el volumen de cada una; filtro `AudioEffectLowPassFilter` en el bus `AmbientPressure`. Mezclar a −3 dB de margen para no pasar de 0 dBFS con las 4 capas llenas.

**Casos límite.** Dos losas objetivo seguidas con riesgos muy distintos: no hay salto, manda el suavizado. Tablero con 0 tapadas sin baliza: `p = 0`. `audio_pressure.enabled = false`: solo L0 a nivel fijo. Los cálculos nunca leen las minas reales (pasa en depuración con la superposición activada: tampoco).

**Criterios QA (V-25 a V-31).**
- V-25. Al empezar, solo se oye L0; con 40 s sin sondear se añade L1 y sube el corte (no hay saltos de volumen: ningún cambio > 6 dB en 0,5 s).
- V-26. Con el objetivo junto a un número con riesgo ≥ 50 %, `pressure` ≥ 0,4 en ≤ 3 s.
- V-27. Pasar de calma a presión 1 tarda ≥ 2,9 s; bajar tarda ≥ 6,7 s.
- V-28. Las 4 capas no se desfasan tras 10 min jugando (bucle sincronizado).
- V-29. En Mirar el ambiente se amortigua y tarda 0,4 s; al salir vuelve.
- V-30. Derrota: silencio total de ambiente a ≤ 0,05 s del fogonazo; se oye el acúfeno y se apaga en ≤ 2,6 s. `R` reinicia con las capas entrando en 1 s.
- V-31. Victoria: solo queda L0 en ≤ 3 s con corte a 3000 Hz.

**[DECISIÓN PENDIENTE]** Si el playtest muestra que el latido (L2) cansa, bajar `level_db` a −12 o subir `fade_in_from` a 0,45 (solo datos).

---

## 1. Coordenadas y geometría

| Concepto | Valor |
|---|---|
| Origen del mundo | Esquina **suroeste** del tablero, en y = 0 |
| Ejes | +X = este · −Z = norte · +Y = arriba |
| Celda | `(row, col)`. `row` 0 = fila sur, 9 = fila norte. `col` 0 = columna oeste, 9 = columna este |
| Tamaño de celda | 2,0 m × 2,0 m. Losa visible de 1,9 m centrada en la celda (junta de 0,1 m) |
| Centro de la celda | `x = col*2 + 1`, `z = -(row*2 + 1)` |
| Celda de un punto (x, z) | `row = floor(-z / 2)`, `col = floor(x / 2)` |
| Tablero | x ∈ [0, 20], z ∈ [−20, 0] |
| Plataforma de salida | celda (−1, 4): x ∈ [8, 10], z ∈ [0, 2]. Centro (9, 0,05, 1) |
| Posición inicial de Orox | (9,0, 0,05, 1,0), sector 0 (mirando al norte) |

**Alturas**
- Tapa de una losa tapada: parte de arriba en y = 0,05. Losa abierta: la tapa baja 0,05 m y queda en y = 0,0.
- **Suelo de colisión:** un único cuerpo estático plano con la parte de arriba en y = 0,05, que cubre todo el tablero y la plataforma. Las losas no tienen colisión propia. Al abrirse una losa Orox no se mueve. Sobre losas abiertas los pies quedan 5 cm por encima de la tapa. **Decidido en 1.5.3 (T-031): `lid_drop_m` = 0,05 m, se acepta; ya no hay tope de 0,03 m.** Motivos: (1) el suelo es plano y sin colisión por losa, así que Orox nunca sube ni baja un escalón al pisar: el desnivel es solo visual; (2) a la cámara de juego (6–14 m) 5 cm sobre 2 m de losa no se lee como flotar, y los 3 cm dan menos sombra y menos diferencia tapada/abierta (arte, T-027 v4); (3) la tapa baja *durante* el impacto de la vara (0,10 s) y la apertura dura 0,12 s, así que el pie ya está quieto cuando se hunde. **Invariante:** `lid_drop_m` = `covered_top_y_m` − `open_top_y_m` (0,05 − 0,0). Si se toca uno, se tocan los otros dos y `collision_floor_y_m` sigue en 0,05. **Techo: 0,08 m**; por encima los pies flotan a la vista (12 cm se rechaza).
- La plataforma tiene la parte de arriba en y = 0,05, igual que el suelo de colisión.

**Límites (para el game-designer)**
- **Zona caminable** = rectángulo del tablero ∪ rectángulo de la plataforma.
- **Muros invisibles** de 1,5 m de alto y 0,5 m de grosor por fuera de todo el contorno de la zona caminable. No colisionan con la cámara.
- **Bordillo visible** de 0,15 m de alto y 0,3 m de ancho por fuera del contorno, con una **abertura** en el borde sur para x ∈ [8, 10], donde el tablero se une a la plataforma. La plataforma lleva bordillo en sus lados este, oeste y sur.
- Con el radio de cápsula de 0,3 m, el centro de Orox puede llegar a cualquier celda del tablero y a la plataforma, y a ninguna otra.
- El suelo exterior y el decorado (diorama, mesa) quedan por debajo de y = 0 y no son caminables. Los decide el game-designer.

---

## 2. Modelo de datos de la partida

Por losa (100):
- `has_mine: bool` (falso para todas hasta el primer sondeo)
- `adjacent: int` 0–8 (minas en las 8 vecinas, se calcula al colocar las minas)
- `state: TileState` (ver §4)

Globales:
- `game_state: GameState` (ver §3) y `paused: bool`
- `flags_count: int` (losas en estado FLAGGED). `mines_remaining = 15 − flags_count`, puede ser negativo.
- `opened_safe: int` (losas en OPEN). Se gana cuando llega a 85.
- `elapsed_s: float` (cronómetro)
- `hint_seen_probe: bool` **de sesión**: no se reinicia con R.
- `generation: int`, se incrementa en cada `board_reset`. Todo evento programado con retardo guarda la generación con la que se creó y **se descarta si no coincide** al dispararse. Así un reinicio cancela cascadas, revelados y paneles pendientes.

RNG: un `RandomNumberGenerator` propio. Si `debug.seed` ≥ 0, se le asigna esa semilla en cada `board_reset`. Si es −1, se llama a `randomize()` una vez al arrancar el juego.

---

## 3. Máquina de estados de la partida

| Estado | Qué significa | Orox | Cámara | Cronómetro | Resaltado |
|---|---|---|---|---|---|
| `READY` | Tablero tapado, aún sin minas | Se mueve y actúa | Libre | 0:00, parado | Visible |
| `PLAYING` | Minas colocadas | Se mueve y actúa | Libre | Corre | Visible |
| `WON` | Victoria | Bloqueado (celebra) | Libre | Parado | Oculto |
| `LOST` | Derrota | Bloqueado (en el suelo) | Libre | Parado | Oculto |

`paused` es una capa encima de cualquier estado (§12).

**Transiciones**

| Desde | Evento | Hacia | Efectos |
|---|---|---|---|
| (arranque) | escena cargada | `READY` | `board_reset` |
| `READY` | impacto de un sondeo válido (losa COVERED) | `PLAYING` | colocar minas (§5.1), arrancar cronómetro, ocultar pista, resolver el sondeo (§5.3) |
| `PLAYING` | sondeo en losa con mina | `LOST` | secuencia de derrota (§5.6) |
| `PLAYING` | `opened_safe` llega a 85 | `WON` | secuencia de victoria (§5.5) |
| `READY` / `PLAYING` | mantener `restart` 0,6 s | `READY` | `board_reset` |
| `WON` / `LOST` | pulsar `restart` (just_pressed) | `READY` | `board_reset` |

Notas:
- El sondeo que pasa de `READY` a `PLAYING` es siempre un 0, así que nunca pasa directamente a `LOST`. Sí puede pasar a `WON` en el mismo impacto (imposible con 15 minas en la práctica, pero el código comprueba la victoria tras cualquier resolución).
- En `WON` y `LOST` se puede mover la cámara, hacer zoom y pausar. Orox no se mueve ni actúa (decisión de diseño: el GDD bloquea «el control»; la cámara libre deja inspeccionar el tablero).
- La pista de controles y el cronómetro no se ven afectados por la pausa más allá de lo dicho en §12.

**`board_reset` (reinicio en el sitio, sin recargar la escena)**
1. `generation += 1`. Se descartan los eventos programados.
2. Todas las losas: `state = COVERED`, `has_mine = false`, `adjacent = 0`. Visual inmediato, sin animación: tapas arriba, sin glifos, sin banderas, sin minas, sin cruces, sin VFX activos.
3. `flags_count = 0`, `opened_safe = 0`, `elapsed_s = 0`. HUD: contador «15», reloj «00:00». Se ocultan los paneles y la barra de «mantén R».
4. Orox en la posición inicial, sector 0, rotación visual alineada al norte, velocidad 0, animación `idle` sin fundido (banderitas en el carcaj, vara en la mano, muelles reiniciados; §14), sin bloqueos de acción.
5. Cámara: yaw = 0. Se conservan inclinación y distancia (preferencia del jugador).
6. Música: se quita el ducking de derrota o de victoria (fundido de 0,3 s). La música no se reinicia.
7. Si `debug.seed` ≥ 0, se resiembra la RNG.
8. `game_state = READY`.

Requisito: desde la pulsación (o el final del mantenido) hasta tener Orox controlable en el tablero nuevo pasan **menos de 1 s**. Objetivo: un solo frame.

---

## 4. Estados de cada losa

| Estado | Lógica | Visual |
|---|---|---|
| `COVERED` | Tapada, sin bandera | Tapa arriba (y = 0,05) |
| `FLAGGED` | Tapada, con bandera | Tapa arriba + bandera clavada en el centro |
| `OPEN` | Abierta, segura | Tapa abajo (y = 0,0). Glifo del número si `adjacent` ≥ 1, nada si es 0 |
| `EXPLODED` | La mina sondeada (solo en derrota) | Tapa abajo con la cara en `pal_tile_boom` `#F2A38C` (`vfx.exploded_tile_color`), mina rota y, encima, el humo de la explosión (`explosion_pof.gd`, T-115/T-131): columna gris-pardo con corazón de hollín `SOOT` `#3A3632` que sube despacio y se queda flotando sobre la losa ~3,8 s antes de desvanecerse; terrones y metralla oscuros quietos en el suelo que se hunden en los últimos 0,8 s. ~~3 bolas de humo solo en rosa, menta y lila~~ **(RETIRADO en T-127)** |
| `MINE_REVEALED` | Mina sin bandera mostrada en la derrota | Tapa abajo con la mina entera visible |
| `FLAG_WRONG` | Bandera sobre una losa sin mina, en la derrota | Bandera + cruz roja en billboard encima (1,0 m, a 1,2 m de altura) |

**Transiciones**

| Desde | Disparador | Hacia | Condición |
|---|---|---|---|
| `COVERED` | acción `flag` | `FLAGGED` | estado `READY` o `PLAYING` |
| `FLAGGED` | acción `flag` | `COVERED` | estado `READY` o `PLAYING` |
| `COVERED` | acción `probe` | `OPEN` | sin mina |
| `COVERED` | acción `probe` | `EXPLODED` | con mina |
| `COVERED` | cascada | `OPEN` | (la cascada nunca llega a una mina) |
| `FLAGGED` | cascada | `OPEN` | quita la bandera: `flags_count −= 1` |
| `FLAGGED` | acción `probe` | — | bloqueado (§8.3) |
| `OPEN` | `probe` o `flag` | — | bloqueado (§8.3) |
| `COVERED` con mina | derrota, +0,5 s | `MINE_REVEALED` | |
| `FLAGGED` sin mina | derrota, +0,5 s | `FLAG_WRONG` | |
| `FLAGGED` con mina | derrota | (sigue `FLAGGED`) | bandera correcta |
| `COVERED` sin mina | derrota | (sigue `COVERED`) | |
| `COVERED` con mina | victoria | `FLAGGED` (auto) | `flags_count += 1` |
| cualquiera | `board_reset` | `COVERED` | |

Nota: en el momento de la victoria todas las banderas están sobre minas, porque las 85 seguras están abiertas y abrir una losa le quita la bandera. Por eso, tras las autobanderas, `flags_count = 15` y el contador muestra 0.

**Glifos.** Tamaño 1,25 m (62,5 % de la celda), apoyados 5 mm por encima de la tapa abierta, color por número de `number_colors`. Orientación en §9.4.

Colores definitivos (guía de estilo §4.2; el director de arte comprobó el contraste sobre el halo crema `#FFF6DF` del glifo y sobre la losa abierta, y en la 1.2 corrigió el 2 y el 6, que con deuteranopia se confundían):

| Nº | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Color | `#1F5FD0` | `#00695C` | `#C93C20` | `#4B2A8A` | `#6E3A00` | `#9C2F8F` | `#1E1E1E` | `#7D7D7D` |
| Nombre | Azul | Verde azulado oscuro | Bermellón | Violeta oscuro | Marrón tostado | Púrpura | Casi negro | Gris |

Todos los glifos llevan el halo `#FFF6DF` y la forma que define la guía (§4.3). El color es una pista secundaria: la forma del dígito es la información.

---

## 5. Algoritmos

### 5.1 Colocación de minas (en el impacto del primer sondeo válido)

```
entrada: t = celda objetivo del primer sondeo (siempre dentro del tablero y COVERED)
excluidas = { t } ∪ { vecinas de t dentro del tablero }      # 9, 6 o 4 celdas
candidatas = todas las celdas (row 0..9, col 0..9) que no están en excluidas,
             en orden row ascendente y, dentro de cada row, col ascendente
barajar candidatas con Fisher–Yates usando la RNG de la partida:
    para i desde len-1 hasta 1:
        j = rng.randi_range(0, i)
        intercambiar candidatas[i] y candidatas[j]
las 15 primeras candidatas reciben has_mine = true
para cada celda c: adjacent[c] = número de vecinas de c (dentro del tablero) con has_mine
```

- **Vecinas** de una celda: las 8 celdas en `neighbor_order` = (−1,−1), (−1,0), (−1,1), (0,−1), (0,1), (1,−1), (1,0), (1,1) como (Δrow, Δcol), descartando las que caen fuera de 0..9.
- Las banderas puestas en `READY` **no** influyen: una celda con bandera puede recibir mina.
- La celda de Orox nunca recibe mina si está en el tablero, porque es vecina de `t`.
- Con la misma semilla y la misma `t`, el tablero sale idéntico (QA lo usa).

### 5.2 Selección y validez de la acción

Cada acción (`probe` o `flag`) se valida **al pulsar** y se resuelve **en el impacto** (§8). La celda se captura al pulsar.

### 5.3 Resolución del sondeo

```
resolver_sondeo(t):
    si game_state == READY: colocar_minas(t); game_state = PLAYING; arrancar cronómetro
    si has_mine[t]:
        state[t] = EXPLODED; derrota(t); return
    abrir_desde(t)
    si opened_safe == 85: victoria()
```

### 5.4 Cascada (`abrir_desde`)

Búsqueda en anchura. El **anillo** de una losa es su profundidad en la búsqueda (la losa sondeada es el anillo 0).

```
abrir_desde(t):
    cola = [(t, 0)]; encolada = { t }
    anillos = {}                                    # anillo -> lista de celdas
    mientras cola no vacía:
        (c, d) = sacar el primero de cola
        si state[c] == FLAGGED: flags_count -= 1; marcar c como "bandera quitada por cascada"
        state[c] = OPEN; opened_safe += 1
        anillos[d].añadir(c)
        si adjacent[c] == 0:
            para cada vecina n de c en neighbor_order:
                si n no está en encolada y state[n] ∈ { COVERED, FLAGGED }:
                    encolada.añadir(n); cola.añadir((n, d + 1))
    programar la presentación (más abajo)
```

- Solo se expande desde losas con `adjacent == 0`. Sus vecinas nunca tienen mina, así que la cascada no puede abrir una mina.
- Las losas ya `OPEN` no se vuelven a abrir ni a contar.
- **Toda la lógica se aplica en el mismo frame**: estado, contadores y comprobación de victoria. Lo que se retrasa es solo la presentación.
- **Presentación:** la losa del anillo `d` empieza a abrirse a los `min(d × 0,03, 0,45)` s del impacto. La apertura dura 0,12 s (la tapa baja 0,05 m con *ease-out*) y el glifo aparece al final. Por cada anillo se emite `ring_opened` en su momento (§13). Las banderas quitadas por la cascada saltan en el momento de su anillo: suben 0,5 m y se desvanecen en 0,25 s.
- Si la cascada sale de un número 1–8 (sin cascada), es solo el anillo 0.

### 5.5 Victoria

En el mismo frame en que `opened_safe` llega a 85:
1. `game_state = WON`. Se para el cronómetro. Orox queda bloqueado. El resaltado se oculta.
2. Lógica: toda losa `COVERED` con mina pasa a `FLAGGED`. `flags_count = 15`. El contador muestra 0.
3. Presentación: Orox hace `victory` (dos golpes de vara) y queda en `victory_loop` (§14). Suena `win_jingle` y la música baja 6 dB (fundido de 0,3 s) para que la fanfarria no choque con ella. A los 0,45 s (fin de cualquier cascada) aparecen las autobanderas, una cada 0,02 s en orden row/col, sin sonido propio. A los 0,8 s aparece el panel de victoria.

### 5.6 Derrota

En el impacto sobre una mina (t = 0):
1. `game_state = LOST`. Se para el cronómetro. Orox queda bloqueado. El resaltado se oculta. La barra de «mantén R» se cancela.
2. La losa pasa a `EXPLODED`. Explosión cómica en la losa, sacudida de cámara (0,15 m, 0,25 s), Orox hace `defeat` (~~cae de culo hacia atrás~~ ~~cae boca abajo~~ ~~T-272: no cae, crepitar de ojos~~ **[v2.3, T-381]: Tento cae hacia delante; fogonazo ~~a media caída~~ (T-577: ver T-003 v2.13 T.4.1 — boca abajo, contacto f10) y negro, T.4**) y queda tumbado en `defeat_loop` (§14), suena `mine_explosion` y la música baja 6 dB.
3. A los 0,5 s: las minas sin bandera pasan a `MINE_REVEALED` y las banderas sin mina a `FLAG_WRONG`, todas a la vez (pop de 0,15 s). Suena `lose_sting` (se solapa con la cola de tierra que cae de `mine_explosion`, que dura 2,7 s; es intencionado).
4. A los 1,0 s aparece el panel de derrota.
5. El contador de minas no cambia.

Pulsar R en cualquier momento de las secuencias 5.5 y 5.6 reinicia de inmediato.

---

## 6. Personaje: movimiento y orientación

Cuerpo: `CharacterBody3D` con cápsula de radio 0,3 m y alto 1,4 m. Gravedad 9,8 m/s² con *floor snap*. No salta, no tiene botón de correr y no puede caer. (`run` es solo la animación de trote que se ve a la velocidad máxima, §6.5.)

### 6.1 Entrada de movimiento → dirección en el mundo

```
v = Input.get_vector("move_left", "move_right", "move_back", "move_forward")   # x = derecha, y = adelante
ψ = yaw de la cámara (grados, horario desde el norte)
adelante = (sin ψ, 0, −cos ψ)        derecha = (cos ψ, 0, sin ψ)
dir_mundo = adelante · v.y + derecha · v.x
m = |v|
```

### 6.2 Orientación lógica (la que decide el objetivo)

- `facing_deg` = rumbo en grados, horario desde el norte: `θ = atan2(dir.x, −dir.z)` normalizado a [0, 360).
- Se actualiza **solo** cuando `m` > zona muerta (0,2 con mando; con teclado siempre que haya tecla). Al soltar, se conserva.
- **No se actualiza** durante el bloqueo de acción (§8) ni en `WON`/`LOST`.
- **Sector** (0 N, 1 NE, 2 E, 3 SE, 4 S, 5 SO, 6 O, 7 NO), con histéresis de 4°:
  ```
  δ = diferencia angular envuelta a [−180, 180] entre θ y sector_actual × 45
  si |δ| > 22,5 + 4:  sector_actual = floor((θ + 22,5) / 45) mod 8
  ```
- Al pulsar `probe` o `flag` con objetivo válido, `facing_deg` se ajusta al centro del sector (`sector × 45`) para que la vara apunte justo a la losa.

### 6.3 Rotación visual

La malla gira hacia `facing_deg` por el camino más corto a 1080 °/s (180° en 0,17 s). En Godot, con el modelo mirando a −Z en reposo: `rotation.y = −deg_to_rad(ángulo_visual)`.

### 6.4 Velocidad

> **[v2] Sustituida por V.3** (cojera, 1,9 m/s, `walk_limp` y `walk_limp_slow`). Lo que sigue es el histórico de la 1.5.3.
> **[T-037.A14g] Distancia de sondeo:** ~~1,4 m~~ → **0,95 m** (y vara ~~60°~~ → 46° `probe` / 30° `flag`). Ver V.9.

**Cuenta de locomoción de Orox** (guía de estilo §7.2 y §7.5, L-004). La velocidad de juego sale de las piernas del personaje, no al revés.

Reglas: paso ≈ 1,2–1,5 × pierna (hasta 1,6 × solo con fase de vuelo); velocidad = paso × pasos por segundo; **nunca más de 6 pasos/s** en el diseño (excepción aceptada en 1.5.2: con la velocidad de autor medida, `run` a 3,0 m/s llega a 6,37 pasos/s reales, §6.5).

| Clip | Pierna | Paso | Paso / pierna | Cadencia | Ciclo (2 pasos) a 30 fps | Velocidad de autor | Uso |
|---|---|---|---|---|---|---|---|
| `walk` | 0,30 m | 0,36 m | 1,20 × | 3,33 pasos/s | 0,600 s = 18 f | **1,2 m/s** | Mando con poca inclinación y transiciones |
| `run` | 0,30 m | 0,50 m | 1,67 × (vuelo corto) | 6 pasos/s | 0,333 s = 10 f | **3,0 m/s** | Velocidad máxima (todo el teclado) |

«Pierna» = altura de la cadera del rig real sobre el suelo (0,300 m; `thigh` + `shin` = 0,235 m), medida en T-021.A4 (L-033). La 1.4 usaba 0,31 m de la guía. El paso de `walk` (0,36 m) está comprobado con la IK del rig: la cadera baja 4,7 cm en el contacto y la pierna llega al 97,8 % de su largo. Con 0,40 m habría tenido que bajar 7,2 cm.

El paso de `run` (0,50 m sobre 0,30 m de cadera = 1,67 ×) está comprobado con la IK del rig (T-021.A4 fase 2, Yumiko) y **cabe**, así que queda cerrado: 3 f de apoyo (0,30 m de barrido) + 2 f de vuelo (0,20 m), ciclo de 10 f a 30 fps, 3,0 m/s, 6 pasos/s, `footstep` en f0 y f5. La cadera baja 2,8 cm en el contacto y la pierna queda al 96,5 % de su largo. El 1,67 × supera el 1,6 × de la regla, pero la regla admite más con fase de vuelo y la medida lo avala. `run` no cambia y la velocidad máxima de juego sigue en 3,0 m/s.

Comprobación: 0,36 × 3,33 = 1,2 m/s (0,36 m × 2 pasos / 0,600 s) y 0,50 × 6 = 3,0 m/s. La velocidad máxima de juego es la de autor de `run`: **3,0 m/s es el techo** que el trote aguanta sin patinar. Con la 1.2 (4,0 m/s) Orox habría tenido que dar 8 pasos/s.

**Velocidad objetivo**

| Situación | Velocidad objetivo |
|---|---|
| Teclado con tecla pulsada | 3,0 m/s (`max_speed_mps`) |
| Mando, 0,2 < m ≤ 0,45 | 0 (**solo gira**) |
| Mando, m > 0,45 | `3,0 × lerp(0,4, 1,0, (m − 0,45) / 0,55)`: de 1,2 m/s (= `walk` de autor) a 3,0 m/s (= `run` de autor) |
| Sin entrada, en bloqueo de acción, `WON`, `LOST` | 0 |

- **Toque para girar:** si Orox está parado (velocidad < 0,1 m/s) y empieza una entrada de movimiento, durante los primeros **0,08 s** la orientación cambia pero la velocidad objetivo es 0. Si la entrada sigue pasados 0,08 s, empieza a andar. Un toque corto gira sin desplazar.
- La velocidad horizontal se acerca a la objetivo con **aceleración de 20 m/s²** y **deceleración de 30 m/s²**:

  | Tramo | Tiempo | Distancia |
  |---|---|---|
  | 0 → 3,0 m/s | 3,0 / 20 = **0,15 s** (menos de un paso de `run`, 0,167 s) | 3,0² / (2 × 20) = **0,225 m** |
  | 3,0 → 0 m/s | 3,0 / 30 = **0,10 s** | 3,0² / (2 × 30) = **0,15 m** |

  Arranque y frenada mantienen la sensación de respuesta inmediata de la 1.2 (0,13 s y 0,10 s) y añaden un poco de peso al arrancar, de acuerdo con el carácter de capataz. Tras soltar la tecla Orox avanza 0,15 m más (antes 0,20 m): solo cambia de celda si estaba a menos de 0,15 m del borde.
- El movimiento sigue `dir_mundo` normalizada. Los muros invisibles bloquean con deslizamiento (`move_and_slide`).

**Apéndice para ingeniería: claves de `board.json` que cambian de v2 a v3** (sección `character`)

| Clave v2 | Clave v3 | Valor |
|---|---|---|
| `max_speed_mps` | (igual) | 4,0 → **3,0** |
| `acceleration_mps2` | (igual) | 30 → **20** |
| `deceleration_mps2` | (igual) | 40 → **30** |
| `walk_anim_reference_speed_mps` | **eliminada**; la sustituyen `walk_anim_speed_mps` y `run_anim_speed_mps` | 1,2 y 3,0 |
| — | **nueva** `walk_stride_m`, `run_stride_m` | 0,40 y 0,50 (en la 1.5, `walk_stride_m` = **0,36**, sin cambio de clave) |
| — | **nueva** `walk_run_threshold_mps` | 2,1 |
| `footstep_fallback_interval_s` | **eliminada**; la sustituye `footstep_fallback_distance_m` | 0,5 |
| `turn_anim_threshold_deg` | **eliminada** (ya no hay `turn_in_place`, §14) | — |

Además, v3 añade la sección `animation` (§14) y amplía `vfx` (§18). Ninguna otra clave cambia de nombre.

### 6.5 Animación de locomoción

> **[v2] Mezcla, tabla de control y pasos sustituidos por V.3.** La fórmula de `TimeScale` y `gait_time_scale()` siguen; cambian clips y longitudes.

Árbol de animación según T-019 §3: `StateMachine` con `Locomotion` (BlendTree), `Victory` → `VictoryLoop` y `Defeat` → `DefeatLoop`. Lo que sigue es el **comportamiento que se pide**; la forma exacta de montarlo en el `AnimationTree` la decide el gameplay-programmer.

**Mezcla por velocidad.** `v` = velocidad horizontal real del cuerpo (no la objetivo).

| `v` | Clips | Peso de `run` `w` | Escala de tiempo (`TimeScale`) |
|---|---|---|---|
| ≤ 0,1 m/s | `idle` | — | 1 |
| 0,1 – 1,2 m/s | `idle` → `walk` (mezcla) | 0 | `v / 1,2` |
| 1,2 – 3,0 m/s | `walk` → `run` (mezcla sincronizada por fase) | `(v − 1,2) / (3,0 − 1,2)` | `v / v_mezcla` |
| 3,0 m/s | `run` | 1 | 1 |

- Puntos del `BlendSpace1D`: `idle` en 0, `walk` en `walk_anim_speed_mps` (1,2) y `run` en `run_anim_speed_mps` (3,0). Sincronizados por fase (contact con contact), T-019 §3.
- `v_mezcla` = velocidad que «dibujan» los pies a escala 1 = (distancia por ciclo de la mezcla) / (ciclo de la mezcla). Con `SYNC_MODE_CYCLIC_MUTABLE` el motor (Godot 4.8, medido en T-021.E7b) usa como ciclo la **media de longitudes ponderada por peso**: `ciclo = lerp(L_walk, L_run, w)` y `distancia = lerp(v_walk·L_walk, v_run·L_run, w)`, con `L_walk` = `walk_cycle_frames` / `fps` = 18 / 30 = **0,600 s** (2 pasos de 0,36 m a 3,33 pasos/s; distancia por ciclo 0,72 m) y `L_run` = `run_cycle_frames` / `fps` = 10 / 30 = 0,333 s (2 pasos de 0,50 m a 6 pasos/s; 1,00 m). `TimeScale = v / v_mezcla = v · ciclo / distancia`.
- Valores de control (cadencia real = `v / paso_mezcla`, con `paso_mezcla = lerp(walk_stride_m, run_stride_m, w) = lerp(0,36, 0,50, w)`). Recalculados en la 1.5 con `L_walk` = 0,600 s:

  | `v` (m/s) | `w` | Ciclo de la mezcla | Distancia por ciclo | Paso de la mezcla | `v_mezcla` | `TimeScale` | Cadencia real |
  |---|---|---|---|---|---|---|---|
  | 1,20 | 0,00 | 0,600 s | 0,720 m | 0,360 m | 1,200 | 1,000 | 3,33 pasos/s |
  | 1,65 | 0,25 | 0,533 s | 0,790 m | 0,395 m | 1,481 | 1,114 | 4,18 pasos/s |
  | 2,10 | 0,50 | 0,467 s | 0,860 m | 0,430 m | 1,843 | 1,140 | 4,88 pasos/s |
  | 2,55 | 0,75 | 0,400 s | 0,930 m | 0,465 m | 2,325 | 1,097 | 5,48 pasos/s |
  | 3,00 | 1,00 | 0,333 s | 1,000 m | 0,500 m | 3,000 | 1,000 | 6,00 pasos/s |

  Por debajo de 1,2 m/s (`idle` → `walk`), `TimeScale = v / 1,2` como en la 1.4 y la cadencia real es `v / 0,36`.

  **Velocidad de autor medida (1.5.2, T-021.D9).** La tabla anterior supone que los clips dibujan 1,2 y 3,0 m/s. Los clips finales dibujan **1,091** (`walk`) y **2,826** (`run`), medido con AnimMetrics (T-021.E14b). Se declaran en `board.json` (`walk_clip_author_speed_mps`, `run_clip_author_speed_mps`) y el código las usa así: `TimeScale = v · ciclo / distancia`, con `distancia = lerp(1,091 · 0,600, 2,826 · 0,333, w) = lerp(0,6546, 0,9420, w)` m y `ciclo = lerp(0,600, 0,333, w)` s; por debajo de 1,2 m/s, `TimeScale = v / 1,091`. Cadencia real = `2 · TimeScale / ciclo`. Valores de control (sustituyen a los de la tabla; los pies acompañan al cuerpo, error 0 %):

  | `v` (m/s) | `w` | Ciclo | Distancia por ciclo | `TimeScale` | Cadencia real | Antes (1.5.1) |
  |---|---|---|---|---|---|---|
  | 1,20 | 0,00 | 0,600 s | 0,655 m | **1,100** | **3,67 pasos/s** | 3,33 |
  | 1,65 | 0,25 | 0,533 s | 0,726 m | 1,211 | 4,54 pasos/s | 4,18 |
  | 2,10 | 0,50 | 0,467 s | 0,798 m | 1,228 | 5,26 pasos/s | 4,88 |
  | 2,55 | 0,75 | 0,400 s | 0,870 m | 1,172 | 5,86 pasos/s | 5,48 |
  | 3,00 | 1,00 | 0,333 s | 0,942 m | **1,062** | **6,37 pasos/s** | 6,00 |

  Los pasos reales que dibujan los clips son de 0,327 m (`walk`) y 0,471 m (`run`); las columnas «paso» de §6.4 son el diseño, no la medida. Sin esta corrección (`TimeScale` = 1 en los extremos) los pies irían 9,1 % y 5,8 % por debajo del cuerpo. El resbalón de pie medido (`walk` 2,98 cm; `run` 0,44 cm) se mide a escala 1: debe bajar con el `TimeScale` nuevo; **se reverifica en T-021.A5** (objetivo ≤ 2 cm). **Consecuencias:** (a) la regla de «nunca más de 6 pasos/s» (§6.4) se supera en `run` a 3,0 m/s (6,37, +6 %) y queda **aceptada como excepción**: el paso dibujado es más corto (0,471 m) y el trote del personaje anterior de 1,4 m **[historial]** sigue leyéndose bien; si en el playtest parece frenético, la salida es bajar `max_speed_mps` a 2,85 (no tocar los clips). (b) Cadencia de `walk` en 3,67 pasos/s (+10 %): sigue siendo paso firme porque el ciclo de 0,545 s mantiene el balanceo de pera legible; **[DECISIÓN PENDIENTE]** si el playtest con mando lo ve atropellado, alternativa: dejar `walk_clip_author_speed_mps` en 1,2 (pies 9 % lentos, cadencia 3,33) o volver a dibujar `walk` a 20 f. (c) Pasos de §13: cada marca `footstep` suena cada 0,273 s en `walk` a 1,2 m/s (antes 0,300) y cada 0,157 s en `run` a 3,0 m/s (antes 0,167); la polifonía de 2 voces sigue valiendo.

  **El `TimeScale` lo calcula el motor/código, no se pone a mano:** sale de `MoleAnimatorTree.gait_time_scale()` (`game/scripts/mole/mole_animator_tree.gd`) con la fórmula de arriba y las longitudes reales de los clips; esta tabla solo sirve para comprobarlo (lección L-007). La columna que manda es «cadencia real». En ningún punto se superan 6 pasos/s ni 0,5 m de paso. Sin la corrección (`TimeScale` = 1) los pies dibujarían 1,84 m/s con el cuerpo a 2,1 m/s (error del 12,2 %; el máximo, 12,3 %, cae hacia 2,03 m/s), fuera del 5 % de T-019 Q2. **La corrección es obligatoria.** Un `TimeScale` fijo de 1,037 (valor de la v1.3) dejaría un error del 9 % a 2,1 m/s.
- Con teclado Orox pasa por `walk` solo durante los 0,15 s de arranque y los 0,10 s de frenada: en la práctica, **teclado = `run`**. `walk` se ve con el mando a poca inclinación.
- **Girar parado:** no hay clip de giro. El cuerpo gira en `idle` a 1080 °/s (§6.3). Motivo en §14.
- **Pasos:** `walk` y `run` llevan marcas `footstep` (§14). En la zona de mezcla los dos clips suenan a la vez, así que **solo emite `footstep` el clip dominante**: `walk` si `v < walk_run_threshold_mps` (2,1 m/s, donde `w` = 0,5) y `run` si `v ≥ 2,1`. Nunca suenan dos pasos por un mismo apoyo.
- **Sin modelo o sin marcas** (cápsula provisional): un paso cada `footstep_fallback_distance_m` = 0,5 m recorridos mientras `v > 0,1` m/s (6 pasos/s a 3,0 m/s, 2,4 pasos/s a 1,2 m/s).
- Al entrar en `WON` o `LOST` la velocidad cae a 0 y el árbol pasa a `Victory` o `Defeat` con fundido de 0,15 s (§14).

---

## 7. Losa objetivo

Se calcula cada frame de física en `READY` y `PLAYING`.

```
celda_orox = (floor(−pos.z / 2), floor(pos.x / 2))      # puede ser (−1, 4), la plataforma
(Δr, Δc) = sector_offsets[sector_actual]
            # 0:(+1,0) 1:(+1,+1) 2:(0,+1) 3:(−1,+1) 4:(−1,0) 5:(−1,−1) 6:(0,−1) 7:(+1,−1)
objetivo = celda_orox + (Δr, Δc)
si objetivo no está en row 0..9 y col 0..9: objetivo = ninguno
```

- La losa que pisas nunca es la objetivo (el desplazamiento nunca es (0,0)).
- Desde la plataforma (−1, 4) solo hay objetivo en los sectores 7, 0 y 1: celdas (0,3), (0,4) y (0,5).
- Cuando cambia el objetivo se emite `target_changed`.

**[v2] El resaltado se sustituye por el recorte del foco (V.4).** Histórico:

**Resaltado** (material con contorno y brillo sobre la losa objetivo):

| Estado de la losa objetivo | Contorno | Brillo de relleno |
|---|---|---|
| `COVERED` | `#FFD23F`, 0,08 m | 35 %, pulsa entre 70 % y 100 % cada 1,2 s |
| `FLAGGED` | `#FF5A3C`, 0,08 m | 35 %, mismo pulso |
| `OPEN` | `#FFD23F`, 0,08 m | 0 % (solo contorno, para no tapar el número) |
| Ninguno | nada | nada |

Destello de bloqueo: el contorno y el relleno pasan a `#FF5A3C` al 100 % durante 0,15 s y vuelven al estado anterior.

Colores definitivos, de la guía de estilo (§3.4): `#FFD23F` = token `fx_target` (normal) y `#FF5A3C` = token `fx_target_flag` (con bandera y destello de bloqueo). Son colores reservados: ningún otro elemento del tablero los usa y el resaltado es lo único emisivo del tablero.

---

## 8. Acciones

Las acciones se leen con `is_action_just_pressed` (mantener no repite). Si `probe` y `flag` llegan en el mismo frame, gana `probe` y `flag` se ignora.

Solo se aceptan en `READY` o `PLAYING`, sin pausa y sin un bloqueo de acción activo. Fuera de esas condiciones se ignoran en silencio.

### 8.1 Sondear (`probe`)

| Objetivo al pulsar | Resultado |
|---|---|
| Ninguno | No pasa nada, sin sonido |
| `OPEN` o `FLAGGED` | Bloqueado (§8.3) |
| `COVERED` | Sondeo válido (abajo) |

Sondeo válido:
1. t = 0: se captura la celda. Se ajusta la orientación al sector. Animación `probe` (0,40 s, §14). Bloqueo de acción de 0,15 s: sin movimiento, sin cambio de orientación, sin otras acciones. Se emite `probe_started`.
2. t = 0,10 s (impacto): `tile_probed` (suena el «toc») y `resolver_sondeo` (§5.3).
3. t = 0,15 s: fin del bloqueo. El resto de la animación (la «escucha», §14) se puede interrumpir moviéndose o con otra acción.

### 8.2 Bandera (`flag`)

| Objetivo al pulsar | Resultado |
|---|---|
| Ninguno | No pasa nada, sin sonido |
| `OPEN` | Bloqueado (§8.3). *Decisión: el GDD dice «no hace nada»; damos la misma señal de bloqueo que al sondear para que el jugador sepa que la acción no vale. El estado no cambia.* |
| `COVERED` | Planta bandera |
| `FLAGGED` | Quita bandera |

Bandera válida:
1. t = 0: se captura la celda. Se ajusta la orientación. Animación `flag` (0,40 s, la misma para poner y quitar, §14). Bloqueo de 0,2 s. Se emite `flag_started`.
2. t = 0,12 s (`plant`, `flag_impact_delay_s`): cambia el estado. `flags_count` ± 1 y se emite `flag_placed` o `flag_removed`. La bandera aparece con un pop de 0,15 s (escala de 0 a 1 con rebote) o desaparece encogiéndose en 0,15 s.
3. t = 0,2 s: fin del bloqueo.

Poner banderas en `READY` está permitido. No arranca el cronómetro ni oculta la pista.

### 8.3 Bloqueado

Sin animación de Orox y sin bloqueo de movimiento. Suena `blocked_tap` y el resaltado destella 0,15 s. Se emite `action_blocked`.

### 8.4 Reinicio (`restart`)

| Estado | Comportamiento |
|---|---|
| `READY` / `PLAYING` | Mientras se mantiene, el progreso sube de 0 a 1 en 0,6 s y se muestra la barra circular. Al llegar a 1: `board_reset`. Al soltar antes: progreso a 0 y la barra se oculta. |
| `WON` / `LOST` | `just_pressed` reinicia al instante, aunque no hayan terminado las secuencias. |
| En pausa | Se ignora. Al entrar en pausa, el progreso vuelve a 0. |

- Si el jugador mantiene R cuando la partida pasa a `WON` o `LOST`, el progreso se cancela y hay que soltar y volver a pulsar.
- El mantenido no bloquea moverse ni actuar.

---

## 9. Cámara

> **[v2] Valores, colisión, seguimiento y sacudida sustituidos por V.5; §9.4 sustituida por V.7; vista «Mirar» nueva en V.6.** Siguen vigentes la fórmula de posición de §9.1, los controles de §9.2 (con los pasos y rangos de V.5) y §9.3.

### 9.1 Rig

- Pivote = posición de Orox + (0; 1,0 m; 0). Sigue a Orox sin retardo.
- `yaw` ψ (horario desde el norte, 0 = la cámara mira al norte), `pitch` φ entre 30° y 70° (inicial 45°), distancia d entre 6 y 14 m (inicial 10 m). FOV vertical de 60°.
- Posición: `pivote − adelante(ψ) · d·cos φ + (0, d·sin φ, 0)`, mirando al pivote. Con los valores iniciales, la cámara queda 7,07 m por detrás y 8,07 m por encima del suelo.
- Sin colisión de cámara en el MVP (no hay nada alto que la tape).

### 9.2 Control

| Entrada | Efecto |
|---|---|
| Ratón X (cursor capturado) | ψ += Δx · 0,15 °/px (ratón a la derecha → la cámara gira a la derecha) |
| Ratón Y | φ += Δy · 0,15 °/px (ratón hacia arriba → baja la cámara, vista más horizontal). Con `invert_y`, al revés |
| Rueda arriba / `zoom_in` | distancia objetivo −1 m |
| Rueda abajo / `zoom_out` | distancia objetivo +1 m |
| Stick derecho X / Y | 180 °/s de yaw y 90 °/s de pitch, zona muerta 0,2 |
| LB / RB mantenidos | alejar / acercar a 6 m/s |

- φ y la distancia objetivo se limitan a sus rangos. La distancia real se acerca a la objetivo con `d += (obj − d) · (1 − e^(−10·Δt))`.
- La cámara funciona en `READY`, `PLAYING`, `WON` y `LOST`. En pausa no.

### 9.3 Ratón capturado

- En juego (sin pausa) el cursor está capturado (`MOUSE_MODE_CAPTURED`). En pausa se libera y es visible.
- Si llega un clic de ratón con el cursor sin capturar y sin pausa, ese clic solo recaptura el cursor y no sondea ni planta.
- Si la ventana pierde el foco, el juego entra en pausa (§12).

### 9.4 Números siempre del derecho

- Cuadrante de cámara `q` = `round(ψ / 90) mod 4`, con histéresis de 10°: solo cambia si la diferencia envuelta entre ψ y `q × 90` supera 55°.
- La **parte de arriba de cada glifo** apunta en horizontal hacia donde mira la cámara redondeado a 90°: con el glifo modelado con la parte de arriba hacia −Z, `rotation.y = −q × 90°`.
- Al cambiar `q`, todos los glifos giran a la vez en el mismo frame, sin animación.
- La cruz de `FLAG_WRONG` es un billboard y no depende de `q`.

### 9.5 Sacudida

En la explosión: desplazamiento aleatorio del pivote con amplitud de 0,15 m que decae linealmente a 0 en 0,25 s.

---

## 10. InputMap

Las acciones se crean en `project.godot` con estos nombres exactos. Zona muerta por acción: 0,2.

| Acción | Teclado / ratón | Mando (Godot 4) | Notas |
|---|---|---|---|
| `move_forward` | W | `JOY_AXIS_LEFT_Y` −1 | |
| `move_back` | S | `JOY_AXIS_LEFT_Y` +1 | |
| `move_left` | A | `JOY_AXIS_LEFT_X` −1 | |
| `move_right` | D | `JOY_AXIS_LEFT_X` +1 | |
| `camera_left` | — | `JOY_AXIS_RIGHT_X` −1 | El ratón se lee como `InputEventMouseMotion` y no es una acción |
| `camera_right` | — | `JOY_AXIS_RIGHT_X` +1 | |
| `camera_up` | — | `JOY_AXIS_RIGHT_Y` −1 | Sube la vista = baja φ, como el ratón hacia arriba |
| `camera_down` | — | `JOY_AXIS_RIGHT_Y` +1 | |
| `zoom_in` | `MOUSE_BUTTON_WHEEL_UP` | `JOY_BUTTON_RIGHT_SHOULDER` (RB) | Rueda: un paso por evento. Botón: continuo |
| `zoom_out` | `MOUSE_BUTTON_WHEEL_DOWN` | `JOY_BUTTON_LEFT_SHOULDER` (LB) | |
| `probe` | `MOUSE_BUTTON_LEFT`, Espacio | `JOY_BUTTON_A` (sur) | |
| `flag` | `MOUSE_BUTTON_RIGHT`, F | `JOY_BUTTON_X` (oeste) | |
| `restart` | R | `JOY_BUTTON_Y` (norte) | Mantener en partida |
| `pause` | Esc | `JOY_BUTTON_START` | Alterna |
| `quit` | Q | `JOY_BUTTON_BACK` | Solo en pausa |
| `debug_toggle_mines` | F1 | — | Solo en builds de depuración (§16) |

---

## 11. HUD y paneles

Resolución de referencia de 1920 × 1080, con *stretch* `canvas_items` y aspecto `expand`. Márgenes de 32 px. Textos sacados de `ui_text.json` (T-004) por clave.

| Elemento | Posición | Contenido | Comportamiento |
|---|---|---|---|
| Contador de minas | Arriba a la izquierda | Icono de mina (48 px) + valor (48 px) | `15 − flags_count`. Negativo con «−» (U+2212). Si la fuente no lo tiene, «-». Rango de 15 a −85. Pequeño rebote de escala (0,1 s) cuando cambia |
| Cronómetro | Arriba a la derecha | Icono de reloj (48 px) + `mm:ss` (48 px) | `mm = floor(t/60)`, `ss = floor(t) mod 60`, con dos dígitos cada uno. Se muestra como mucho 99:59 (t ≥ 5999 s → «99:59»). Corre solo en `PLAYING` y sin pausa |
| Pista de controles | Abajo en el centro | Dos filas de 24 px: `hint_move · hint_camera · hint_zoom` y `hint_probe · hint_flag · hint_restart_hold · hint_pause` | Visible desde el arranque. Se desvanece en 0,3 s con el primer sondeo válido de la **sesión** y no vuelve a salir tras reiniciar |
| Barra «mantén R» | Centro de la pantalla, 80 px por debajo | Anillo de 64 px y 8 px de grosor que se llena + `restart_hold` | Solo mientras se mantiene R en `READY`/`PLAYING` |
| Panel de victoria | Centro | `victory_0X` (64 px) · `victory_time` con el tiempo final (32 px) · `restart_press` (32 px) | Aparece a los 0,8 s de la victoria con un fundido de 0,2 s |
| Panel de derrota | Centro | `defeat_0X` (64 px) · `restart_press` (32 px) | Aparece a 1,0 s de la derrota con un fundido de 0,2 s |
| Panel de pausa | Centro, sobre un velo negro al 50 % | `pause_title` · `pause_resume` · `pause_quit` | Ver §12 |

- Las variantes `_01`–`_03` se eligen al azar sin repetir la última que salió (por separado para victoria y derrota).
- El HUD no muestra etiquetas de texto en el MVP (`hud_mines_label` y `hud_timer_label` son opcionales y van apagadas). La pista de mando queda fuera del MVP.

---

## 12. Pausa

- `pause` alterna la pausa en cualquier estado. Entrar: `get_tree().paused = true`, cursor libre, panel de pausa, música −8 dB (fundido de 0,3 s), progreso de R a 0.
- Con el árbol pausado se detienen el cronómetro, las animaciones, la cascada visual, las secuencias de victoria y derrota y los bloqueos de acción. Todo se reanuda donde estaba.
- En pausa: `pause` reanuda y recaptura el cursor. `quit` cierra el juego. Lo demás se ignora.
- Perder el foco de la ventana pausa el juego. Recuperarlo **no** reanuda: el jugador pulsa Esc.

---

## 13. Tabla de eventos

Los **nombres de las señales son vinculantes**: audio, animación y VFX se enganchan a ellos. En qué nodo vive cada una lo decide el gameplay-programmer (T-006); la columna «Emisor» es una sugerencia.

Columna «Momento»: **L** = lógica, se emite en el frame en que ocurre. **P** = presentación, se emite cuando debe verse u oírse (con retardo programado y protegido por `generation`).

Los sonidos son los entregados en T-010 (catálogo en `audio/source/minesweeper3d_audio.md`). Rutas en Godot: `res://assets/audio/sfx/<nombre>.ogg` y `res://assets/audio/music/<nombre>.ogg`. La correspondencia completa está en `board.json` → `audio.clips`; el código lee las rutas de ahí. Las animaciones son las de Orox (§14).

| # | Señal (parámetros) | Emisor | Momento | Cuándo ocurre | Sonido | Animación de Orox | VFX / visual |
|---|---|---|---|---|---|---|---|
| 1 | `board_reset()` | Game | L | Al arrancar y en cada reinicio | — | Pasa a `idle` | Todo tapado al instante. Paneles fuera. Se quita el ducking de derrota o victoria de la música |
| 2 | `target_changed(cell: Vector2i, has_target: bool)` | Mole | L | Cambia la losa objetivo o desaparece | `target_tick` **solo si `audio.target_tick_enabled` es true** (en el MVP es false: sin sonido). Ver nota 4 | — | El resaltado se mueve o se oculta. Color según el estado de la losa (§7) |
| 3 | `footstep()` | Mole (pista de método del clip dominante, `walk` o `run`, §6.5) | P | Cada apoyo de pie | `footstep_dirt_01`, `_02` o `_03` al azar **sin repetir el anterior**, tono ±5 %, máximo 2 voces | — | — |
| 4 | `probe_started(cell)` | Mole | L | Se pulsa sondear con objetivo `COVERED` | — | `probe` (0,40 s, `impact` a 0,10 s) | — |
| 5 | `tile_probed(cell)` | Board | L | Impacto de la vara (0,10 s tras pulsar) | `probe_tap` («toc» de madera) | — | Pequeño destello en la punta de la vara |
| 6 | `mines_placed(first_cell)` | Board | L | Impacto del primer sondeo válido, antes de abrir | — | — | — |
| 7 | `timer_started()` | Game | L | Justo después de `mines_placed` | — | — | La pista de controles se desvanece (si es el primer sondeo de la sesión) |
| 8 | `ring_opened(ring: int, cells: Array[Vector2i])` | BoardView | P | Al empezar a abrirse cada anillo: `min(ring × 0,03, 0,45)` s tras el impacto | Anillo 0: `tile_reveal`. Anillo 1: `cascade_reveal`, una vez por apertura (solo existe si la apertura abre más de una losa). Anillos ≥ 2: nada. Ver nota 2 | — | — |
| 9 | `tile_opened(cell, number: int)` | BoardView | P | Cada losa al empezar a abrirse | (lo cubre `ring_opened`) | — | La tapa baja 0,05 m en 0,12 s. Aparece el glifo. Polvillo `vfx_tile_dust` (como mucho 30 a la vez; los que sobran no se emiten) |
| 10 | `flag_started(cell, placing: bool)` | Mole | L | Se pulsa bandera con objetivo `COVERED` o `FLAGGED` | — | `flag` (0,40 s, `plant` a 0,12 s) | — |
| 11 | `flag_placed(cell, auto: bool)` | Board | L (auto: P) | Jugador: 0,12 s tras pulsar. Auto: en la victoria, a partir de 0,45 s, una cada 0,02 s | Jugador: `flag_plant`. Auto: ninguno | — | La bandera sale con un pop de 0,15 s |
| 12 | `flag_removed(cell, by_cascade: bool)` | Board / BoardView | L (cascada: P) | Jugador: 0,12 s tras pulsar. Cascada: cuando se abre su anillo | Jugador: `flag_remove`. Cascada: `flag_remove` a −6 dB, **una vez por apertura** (la primera bandera que salta) | — | Jugador: la bandera se encoge en 0,15 s. Cascada: salta 0,5 m y se desvanece en 0,25 s |
| 13 | `mine_counter_changed(value: int)` | Game | L | Cambia `flags_count` (jugador, cascada, autobanderas, reinicio) | — | — | Rebote de 0,1 s en el contador |
| 14 | `action_blocked(cell, action: StringName)` | Mole | L | Sondear en `OPEN`/`FLAGGED`, o bandera en `OPEN` | `blocked_tap` | — | El resaltado destella en `#FF5A3C` durante 0,15 s |
| 15 | `mine_exploded(cell)` | Board | L | Impacto del sondeo sobre una mina | `mine_explosion` («¡pof!» con tierra que cae, 2,7 s) | `defeat` → `defeat_loop` | Explosión `explosion_pof` (fogonazo cálido, chispas, restos, columna de humo de hollín y polvo; ~3,8 s, §18) en la losa. Sacudida de cámara |
| 16 | `game_lost(cell)` | Game | L | Justo después de `mine_exploded` | — | — | Se para el cronómetro. El resaltado y la barra de R se ocultan. Música −6 dB (fundido de 0,3 s) |
| 17 | `loss_revealed(mine_cells, wrong_flag_cells)` | BoardView | P | 0,5 s tras la derrota | `lose_sting` | — | Las minas asoman con un pop de 0,15 s. Aparecen las cruces sobre las banderas erróneas |
| 18 | `game_won(time_s: float)` | Game | L | `opened_safe` llega a 85 | `win_jingle` | `victory` → `victory_loop` | Se para el cronómetro. El resaltado se oculta. Música −6 dB (fundido de 0,3 s) |
| 19 | `result_panel_shown(won: bool)` | Hud | P | 0,8 s tras ganar o 1,0 s tras perder | — | — | Panel con fundido de 0,2 s |
| 20 | `restart_hold_progress(ratio: float)` | Game | L | Cada frame mientras se mantiene R en partida | — | — | Se llena el anillo |
| 21 | `restart_hold_cancelled()` | Game | L | Se suelta R antes de 0,6 s, se pausa o termina la partida | — | — | El anillo se oculta |
| 22 | `game_paused()` / `game_resumed()` | Game | L | Esc / Start, o pérdida del foco | `ui_click` en las dos | (se congela) | Panel de pausa. Música −8 dB al pausar; al reanudar vuelve al nivel anterior (0 dB, o −6 dB en `WON`/`LOST`). Fundidos de 0,3 s |

**Música:** `music_field_loop` (68 s, bucle con cruce ya montado) suena desde el arranque, sin cortes entre partidas. No se reinicia con `board_reset`.

**Notas de audio**

1. **Tabla de clips** (todo sale de `board.json` → `audio.clips`):

   | Clave | Fichero | Duración | Eventos |
   |---|---|---|---|
   | `footstep` | `footstep_dirt_01..03.ogg` | 0,85–1,15 s (con cola) | 3 |
   | `probe_hit` | `probe_tap.ogg` | 0,06 s | 5 |
   | `tile_open` | `tile_reveal.ogg` | 1,17 s | 8 (anillo 0) |
   | `cascade` | `cascade_reveal.ogg` | 2,44 s | 8 (anillo 1) |
   | `flag_plant` | `flag_plant.ogg` | 0,78 s | 11 |
   | `flag_remove` | `flag_remove.ogg` | 0,40 s | 12 |
   | `action_blocked` | `blocked_tap.ogg` | 0,18 s | 14 |
   | `mine_explosion` | `mine_explosion.ogg` | 2,73 s | 15 |
   | `sting_lose` | `lose_sting.ogg` | 1,82 s | 17 |
   | `sting_win` | `win_jingle.ogg` | 3,32 s | 18 |
   | `pause_toggle` | `ui_click.ogg` | 0,17 s | 22 |
   | `target_change` | `target_tick.ogg` | 0,06 s | 2 (apagado en el MVP) |
   | `music` | `music_field_loop.ogg` | 68,1 s, bucle | arranque |

2. **Cascada.** El anillo 0 es siempre una sola losa (la sondeada), así que la apertura empieza siempre con `tile_reveal`. Si hay anillo 1 (la losa sondeada era un 0), a los 0,03 s suena además `cascade_reveal` una sola vez, que ya contiene el encadenado de losas. No hay un sonido por anillo ni subida de tono. Como el clip dura 2,4 s y la cascada visual como mucho 0,57 s, la cola suena después; es aceptable. Polifonía de `cascade_reveal`: 2 voces; si llega una tercera, se corta la más antigua.
3. **Pasos.** El clip de paso dura casi 1 s por la cola y se dispara cada 0,167 s en `run` (6 pasos/s) y cada 0,300 s en `walk` (3,33 pasos/s, 9 f a 30 fps): polifonía de 2 voces, cortando la más antigua. Solo los emite el clip dominante (§6.5). **Riesgo:** 6 pasos/s con cola de 1 s puede sonar a redoble; si en el playtest molesta, se pide al sound-designer una versión más corta de los pasos (mismos nombres de fichero) y la spec no cambia.
4. **`target_tick`** (apagado en el MVP; se enciende poniendo `audio.target_tick_enabled = true` en el JSON, sin tocar código): suena en `target_changed` con `has_target = true`, a −10 dB, y nunca dos veces en menos de 0,1 s. Se deja apagado porque al andar el objetivo cambia cada ~0,67 s (2 m a 3,0 m/s) y se sumaría a los pasos; se prueba en el playtest.
5. **Pausa.** El reproductor de música y el de `ui_click` tienen `process_mode = ALWAYS` para seguir sonando con el árbol pausado. Los demás efectos se pausan con el árbol.
6. **Clips muy cortos.** `probe_tap` dura 60 ms. Si en el juego suena demasiado seco, se pide al sound-designer una cola corta, con el mismo nombre de fichero; la spec no cambia.

**Eventos sin sonido en el MVP:** ninguno de los que tenían sonido en la versión 1.0 se queda sin él. `target_changed` sigue sin sonido (como en la 1.0), con `target_tick` preparado y apagado.

---

## 14. Animaciones de Orox (para el artista-3d)

> **[v2] Tabla de clips sustituida por V.9** (`walk_limp`, `walk_limp_slow`, sin `walk`, `run` ni `turn_in_place`; derrota: Tento cae y queda boca abajo; la caída termina dentro del negro, **[v2.3] T.4**; ~~T-272: Orox no cae~~). Siguen vigentes las reglas de tiempos (30 fps, ±1 f, la lógica no espera a la marca) y los tiempos de `probe` y `flag`. Los gestos de «A» (tocarse el casco, carcaj, banderitas, palmadita) quedan obsoletos.

Orox v2, dirección A «Capataz» (GDD v1.2 §4, guía §7). Modelo: `game/assets/models/characters/mole.glb` (fuente `art/source/3d/characters/mole.blend`; la malla en bloque de prueba es `mole_v2_block`). Huesos rígidos según el brief v2: `stick` (vara, hijo de `hand.R`), `quiver` (carcaj) y `flag_1..3` (banderitas del carcaj).

**Reglas de esta sección**
- **Nombres de clip** (vinculantes, del pipeline T-019 §3): `idle`, `walk`, `run`, `probe`, `flag`, `victory`, `victory_loop`, `defeat`, `defeat_loop` y el aditivo `blink`. Los nombres de la 1.2 `victory_cheer`, `defeat_fall` y `turn_in_place` desaparecen.
- **Tiempos** (vinculantes, de esta spec): se animan a **30 fps**. Una marca de juego cae en el frame `round(segundos × 30)`. La lógica del juego **no** espera a la marca de la animación: dispara con el valor de `board.json` (§8). La animación tiene que coincidir con ese valor con ±1 frame (T-019 Q8).
- **Discrepancia de `flag` resuelta:** T-019 (§3 y Q8) fijaba `plant` = 0,20 s; la spec fija **0,12 s** y manda la spec. Un único valor: `character.flag_impact_delay_s` = 0,12 en `board.json`. Q8 de T-019 se lee como «`plant` a 0,12 s ±1 f». El bloqueo de 0,2 s (`flag_action_lock_s`) es otra cosa: el tiempo en que Orox no acepta movimiento ni acciones. El brief v2 de arte cita una clave `flag_move_lock_s` que no existe: se refiere a `flag_impact_delay_s`.
- Las marcas (`footstep`, `impact`, `plant`) se ponen en Godot como pistas de método o marcadores de `Animation` en el script de post-importación, en los frames de esta tabla, porque no está verificado que los marcadores de Blender lleguen por glTF (T-019 §2, paso 5). Las de `impact` y `plant` son solo de referencia para el artista-3d y para QA: el código del juego no las escucha.
- Todos los clips cumplen la regla de anchura de la guía §7.2 salvo `probe`, `flag`, `victory`, `victory_loop`, `defeat` y `defeat_loop`.

| Clip | Duración | Bucle | Marcas (frame a 30 fps) | Velocidad de autor | Contenido |
|---|---|---|---|---|---|
| `idle` | 3,0 s (90 f) | Sí | — | — | Vara de pie en la mano derecha, peso en una pierna, respiración en la barriga. El **olfateo** (hocico arriba, dos sacudidas cortas, bigotes que tiemblan) es un `OneShot` aditivo aparte, cada 4–8 s al azar, solo en `idle` (T-019 §3; GDD §10: el gesto del animal va en el reposo) (vigente con Tento, T-376). Clip `idle_sniff_add`: 30 f (1,0 s), `OneShot` aditivo, fade de entrada y salida ≈0,1 s (aprobado por arte, A13r4) |
| `walk` | 0,600 s (18 f) | Sí | `footstep` f0 (pie izquierdo) y f9 (derecho) | **1,2 m/s** de juego (paso 0,36 m, 3,33 pasos/s de diseño). **Dibujada: 1,091 m/s** medida (T-021.E14b, `walk_clip_author_speed_mps`); a 1,2 m/s el `TimeScale` es 1,100 y la cadencia real 3,67 pasos/s (§6.5) | Paso firme de capataz con balanceo de pera. contact f0, down f1–2, passing f4–5, up f6–7, contact f9 (guía §7.5; fases de la 1.4 escaladas a 18 f, ±1 f). Cadera: bajada en el contacto ≈ 4,7 cm con la IK del rig (T-021.A4). La vara va al hombro o colgando a un lado: **no barre el suelo por delante** (no es un bastón, guía §7.6) |
| `run` | 0,333 s (10 f) | Sí | `footstep` f0 y f5 | **3,0 m/s** de juego (paso 0,50 m, 6 pasos/s de diseño). **Dibujada: 2,826 m/s** medida (T-021.E14b, `run_clip_author_speed_mps`); a 3,0 m/s el `TimeScale` es 1,062 y la cadencia real 6,37 pasos/s (§6.5) | Trote con vuelo corto: contact f0, down f1, passing f2, vuelo f3–4, contact f5. Cadera: bajada en el contacto ≈ 2,8 cm con la IK del rig (T-021.A4 fase 2); rebote de cadera de 0,03–0,05 m, hombros a la contra 8–12°, carcaj y banderitas con 2–3 frames de retraso |
| `probe` | 0,40 s (12 f) | No | `impact` f3 (0,10 s = `probe_impact_delay_s`) | — | Ver «Gestos de A». Interrumpible desde 0,15 s |
| `flag` | 0,40 s (12 f) | No | `plant` f4 (0,133 s ≈ 0,12 s = `flag_impact_delay_s`, +13 ms, dentro de ±1 f) | — | Ver «Gestos de A». Interrumpible desde 0,20 s |
| `victory` | 1,2 s (36 f) | No → `victory_loop` | — | — | Dos golpes de vara al suelo (f9 y f18), saca pecho y menea el hocico. Su último frame es igual al primero de `victory_loop` |
| `victory_loop` | 2,0 s (60 f) | Sí | — | — | Pecho fuera, vara de pie, meneo de hocico suave y balanceo de satisfecho. Dura hasta que el jugador pulsa R |
| `defeat` | ~~0,8 s (24 f)~~ **[historial]; vigente: 0,5 s (15 f a 30 fps), T.4.1** | No → `defeat_loop` | — | — | Ver «Gestos de A». Su último frame es igual al primero de `defeat_loop` |
| `defeat_loop` | 2,0 s (60 f) | Sí | — | — | ~~Sentado de culo, aturdido~~ ~~tumbado boca abajo (postura `cine_lying`)~~ **[historial]; T-272: de pie y congelado, O.4**; cabeza que oscila en círculo pequeño, bigotes caídos, arnés torcido. Dura hasta que el jugador pulsa R |
| `blink` | 0,167 s (5 f) | No, aditivo | — | — | Párpados `lid.L/R`: cierran en 2 f y abren en 3 f. Cada 3–6 s al azar en `idle`, `walk`, `run` y `victory_loop`. Nunca durante `probe` (la «escucha» va con ojos abiertos) |

**Gestos de A** (detalle para el artista-3d; todos respetan los tiempos de arriba)

- **`probe` — toc y «escucha».** f0–2: anticipación mínima (los pies ya plantados, el cuerpo recoge 2–3 cm, la vara sube un poco a una mano: derecha en la empuñadura; la pala izquierda se abre adelantada como contrapeso, ≥ 0,30 m por delante del hombro y con la palma hacia la vara, sin agarrarla; enmienda A11r/C5, brazos de 0,255 m). f3: **toc seco** al frente y hacia abajo, con remate `BACK`; la punta toca el suelo a ~1,4 m del centro de Orox. f4–9: **escucha**: el hocico baja hacia la vara (cabeza y `snout` 15–20° hacia la vara), los bigotes vibran con el temblor. f9–12: vuelve a la pose de locomoción. **La escucha va siempre después del impacto**: antes del toc no hay olfateo ni pausa (GDD §10, pilares 2 y 4). Si el jugador se mueve a partir de 0,15 s, la escucha se corta sin esperar.
- **`flag` — clavar o arrancar con la vara.** La losa objetivo está a 1–4 m, fuera del alcance de la mano, así que la bandera se clava con la vara, como en la 1.2. f0–3: giro corto de muñecas, la vara gira y baja de punta. f4: **`plant`**: golpe vertical corto, más bajo y más rápido que el de `probe` y con otra silueta (vara empinada, 40–50° de la vertical y al menos 15° más que en `probe`, con la mano derecha por encima del hombro y golpe de arriba abajo; la punta cae dentro de la losa de delante; enmienda A11r/C5). En ese instante el juego hace salir o encoger la bandera de la losa (§8.2). f5–12: la pala izquierda da una **palmadita al carcaj** (el gesto que une el carcaj con la mecánica) y vuelve. El mismo clip sirve para poner y quitar. **El carcaj no se vacía** (GDD §4): las tres banderitas siguen en él siempre.
- **`victory` — dos golpes de vara.** f0–6: sube la vara. f9 y f18: dos golpes de vara contra el suelo (el segundo más fuerte, con rebote de cuerpo). f18–30: saca pecho. f24–36: meneo de hocico. Sin sonido propio (lo cubre `win_jingle`).
- **[historial, v1; T-272: Orox no cae, manda O.4]** **`defeat` — de culo con banderitas volando.** f0: el cuerpo sale hacia atrás por la onda. f8: cae sentado (culo al suelo con *squash* en la cadera). f2–20: **deseable:** las tres banderitas (`flag_1..3`) salen del carcaj en arcos distintos y caen alrededor, donde se quedan durante `defeat_loop`. La vara se le escapa y queda tumbada a su lado. El arnés se tuerce hacia un lado (solo el arnés; Tento no lleva casco, GDD §4.2). f18–24: **deseable:** estornudo (el humo, si se hace, es VFX). Cómico, sin daño. **Nada de `defeat` bloquea R**: lo que no esté listo (banderitas, estornudo) se omite y el clip mínimo es «cae de culo y se queda sentado».

**Transiciones** (T-019 §3 y Q3)

| De → a | Fundido |
|---|---|
| Dentro de `Locomotion` (`idle` ↔ `walk` ↔ `run`) | Por mezcla continua de velocidad (§6.5); ninguna transición dura más de 0,15 s |
| `Locomotion` → `probe` / `flag` (`OneShot`) | Entrada 0,05 s, salida 0,10 s |
| `Locomotion` → `victory` o `defeat` | 0,15 s |
| `victory` → `victory_loop`, `defeat` → `defeat_loop` | Al terminar el clip, sin fundido |
| Cualquiera → `idle` por `board_reset` | **Instantáneo** (0 s): el reinicio no espera a ninguna animación (pilar 4). Banderitas de vuelta en el carcaj, vara en la mano y huesos con muelle reiniciados (`reset()`) en el mismo frame |

**Girar en el sitio sin clip (`turn_in_place` se elimina).** Motivos: (1) el cuerpo gira a 1080 °/s y un giro de 180° dura 0,17 s, 5 frames: no cabe un pasito legible; (2) el pipeline T-019 no lo incluye y bloquear los pies al girar queda para la v2 (T-019 §3); (3) la cabeza ya adelanta el giro con el `LookAtModifier3D` hacia la losa objetivo, que es lo que el jugador lee. Si en la revisión de Orox andando (T-021.5) el giro parece un patinazo, la primera solución es bajar `visual_turn_speed_dps` a 720 (0,25 s por 180°), no añadir un clip.

**Capa procedural** (la monta ingeniería, T-019 §3; no es trabajo del artista-3d): mirada de cabeza y hocico hacia la losa objetivo, muelles en los bigotes, inclinación de ±8° hacia la aceleración (nodo del visual, eje X local de la malla, ya que mira a −Z: acelerar hacia delante = torso hacia delante y hocico abajo, X negativo; frenar = torso hacia atrás y hocico arriba, X positivo; máximo 8° de módulo; medido en T-499). **Estado en código (T-505, 2026-12-18):** implementada en `mole.gd` `_step_accel_lean` (la suma con el lean del lanzamiento está en `mole.gd:1091`). Signo medido y respetado (guía de estilo § B9b): acelerar X−, frenar X+. Parámetros en el bloque `mole` de `board.json` (T-513 los mueve desde los `@export` de `mole.gd`): `accel_lean_max_deg` 8, `accel_lean_gain_deg_per_mps2` 0,35, `accel_lean_smooth_s` 0,1 y `lean_total_max_deg` 14 (tope de la suma con el lean del lanzamiento). Solo quedan como `@export` de `mole.gd`: la zona muerta `accel_lean_deadzone_deg` 0,3 y el recorte de la aceleración bruta a ±max(aceleración, deceleración). Manda el código si difiere. Test: `game/tests/core/test_t505_accel_lean.gd`. (Texto previo, historial: «NO está implementada», T-503.) Opcional v2: IK del brazo para que la punta de la vara caiga en la losa real durante `probe`. Sin IK, el VFX del toc sale en la losa objetivo aunque la punta quede a otra distancia.

**Movimiento secundario y respuesta** (T-545, 2026-12-18, Kenji; pone al día la spec con lo implementado en modo desarrollo T-520–T-530; manda el código si difiere; todas las claves van en el bloque `mole` de `game/data/minesweeper3d/board.json` y de `design/data/minesweeper3d/board.json`, idénticas). Pilar: Tento pequeño, con peso y sin rebote de dibujo animado (`studio/IDENTIDAD.md`): todos los muelles son críticamente amortiguados o casi (`Spring1D`, T-517), nada oscila de forma visible salvo el vaivén del mástil recién clavado.

| Clave `mole.*` | Valor actual | Efecto | Tarea |
|---|---|---|---|
| `flag_throw_rest_tilt_deg` | 2,0 | Inclinación final del mástil plantado: 2° desde la vertical (88° desde el suelo), con la punta hacia Tento (signo de `FlagThrowMath.planted_basis` corregido; sentido `basis.y · throw_dir < 0`). Sustituye a `flag_mast.tilt_deg`, retirada de ambas `board.json` | T-514, T-520, T-524, T-526 |
| `accel_lean_max_deg` | 8,0 | Tope del cabeceo del cuerpo por aceleración (nodo visual, eje X; acelerar X−, frenar X+) | T-505, T-513 |
| `accel_lean_gain_deg_per_mps2` | 0,35 | Grados de objetivo por m/s² de aceleración bruta | T-505, T-513 |
| `accel_lean_spring_omega` | 20,0 | Frecuencia angular del muelle `Spring1D` del cuerpo (sustituye al filtro exponencial `accel_lean_smooth_s` 0,1, ya retirado) | T-522 |
| `accel_lean_spring_zeta` | 1,0 | Amortiguación crítica: llega y se asienta sin rebote | T-522 |
| `lean_total_max_deg` | 14,0 | Tope de la suma lean del lanzamiento + `accel_lean_deg` en `_visual.rotation.x` | T-505, T-513 |
| `head_lean_enabled` | true | Activa el `HeadLeanModifier` (nodo `HeadLean`, hueso `Head`) | T-525 |
| `head_lean_max_deg` | 6,0 | Tope absoluto del cabeceo de la cabeza | T-525 |
| `head_lean_spring_omega` | 12,0 | Frecuencia del muelle de la cabeza (más lenta que el cuerpo: llega después y mantiene la mirada) | T-525 |
| `head_lean_spring_zeta` | 0,8 | Amortiguación ligeramente subcrítica: un asiento suave | T-525 |
| `head_lean_counter_ratio` | 0,5 | La cabeza contrarresta el 50 % del lean del cuerpo: objetivo = −`accel_lean_deg` × 0,5 (mantiene la mirada al frenar o arrancar) | T-525 |
| `head_lean_axis_x` | 1,0 | Eje lateral del modelo en espacio de esqueleto sobre el que gira la cabeza (el hueso `Head` tiene roll; no se usan sus ejes locales) | T-525 |
| `whisker_enabled` | true | Activa el `SpringBoneSimulator3D` `WhiskerSpring` (2 cadenas, `whisker_L` y `whisker_R`, `extend_end_bone`, dirección +Y) | T-521, T-525 |
| `whisker_end_length_m` | 0,18 | Longitud de la punta virtual simulada de cada bigote | T-525 |
| `whisker_stiffness` | 3,0 | Rigidez del muelle del bigote | T-525 |
| `whisker_drag` | 0,6 | Arrastre del bigote; el simulador corre en física fija (delta 1/60) para que no dependa del fps | T-527, T-525 |
| `whisker_gravity` | 0,0 | Sin gravedad: el bigote solo responde al movimiento del hocico | T-525 |
| `whisker_radius_m` | 0,006 | Radio de colisión del joint | T-525 |
| `sfx_brake_*` (9 claves) | **aún no están en `board.json`** | Disparo del SFX de frenazo; valores previstos en `design/plans/T-529-sfx-frenazo.md` § Claves nuevas (umbral 18 m/s², vel. mín. 0,45 m/s, cooldown 0,35 s, retardo 0,05 s, −15 a −6 dB, pitch 1,10 a 0,92, jitter 0,03) | T-529, T-530 |

Comportamiento paso a paso:
1. Cada frame `_step_accel_lean` calcula la aceleración bruta (recortada a ±max(aceleración, deceleración), zona muerta 0,3° y primer frame tras reset solo muestrea) y mueve el muelle del cuerpo. Resultado en `accel_lean_deg` (−8…+8).
2. `_visual.rotation.x` = lean del lanzamiento + `accel_lean_deg`, recortado a ±`lean_total_max_deg`.
3. `MoleSecondaryMotion.follow_body_lean(accel_lean_deg)` fija el objetivo de la cabeza (contra-giro 0,5). La cabeza hereda a hocico, bigotes y aletas.
4. Los bigotes los mueve el simulador a partir del movimiento del hueso padre; orden bajo el `Skeleton3D`: simulador primero, cabeza después.
5. Reentrada: cambio de clip, `board_reset`, derrota, victoria y teletransporte llaman a `_reset_accel_lean()` y `MoleSecondaryMotion.reset()` en el mismo frame: cuerpo y cabeza a 0 sin velocidad, simulador `reset()`.

Casos límite y estado:
- Con `head_lean_enabled` o `whisker_enabled` en false el nodo queda inactivo; el cuerpo sigue inclinándose.
- Tests: `test_t505_accel_lean.gd` (signo y topes), test de reentrada del cabeceo (<1° en 3 frames tras reset), `test_spring_1d.gd` (7/7).
- **[PENDIENTE T-540]** Los bigotes no se mueven con la cadena de 1 joint (0,04° fijos, T-525). Prueba en curso: raíz en el hueso padre (`snout`) con `whisker_L/R` como fin, y `tools/godot/spring_fps_test.gd` a 30/60/144 fps (receta T-538). Los valores de `whisker_*` de la tabla son provisionales hasta que ese test pase («el bigote se mueve»). Criterio de aceptación: desplazamiento del bigote > 1° al frenar de vmax a 0 y mismo resultado ±20 % a 30/60/144 fps.
- **[PENDIENTE T-530]** SFX de frenazo: spec cerrada en `design/plans/T-529-sfx-frenazo.md` (disparo por deceleración cruda ≤ −18 m/s², vía `AudioStreamRandomizer` con los 3 clips, T-528; `tento_brake_01` se regenera en T-544 para −16 LUFS). Nada de ello está aún en el código ni en `board.json`.
- **[PENDIENTE]** Revisión in-game del CEO del cabeceo y del mástil plantado (hojas de contacto T-526; la de cabeceo se rehace en T-542). Si el cabeceo de cabeza se ve exagerado, bajar `head_lean_max_deg` o `head_lean_counter_ratio` sin tocar código.
- Nota de código: el comentario de `mole_secondary_motion.gd` habla de claves `secondary_*`; las claves reales son `whisker_*` y `head_lean_*` (cabecera obsoleta, a corregir por ingeniería).

---

## 15. Casos límite

1. **Sondear sin objetivo** (mirando fuera del tablero, por ejemplo desde la plataforma hacia el sur): no pasa nada y no suena nada.
2. **Primer sondeo sobre una losa con bandera:** está bloqueado. No se colocan minas ni arranca el cronómetro.
3. **Banderas en READY dentro de la zona excluida (objetivo + vecinas):** la cascada inicial las abre y las quita. El contador sube.
4. **Banderas en READY fuera de esa zona:** se quedan. Pueden acabar sobre una mina o no.
5. **Primer sondeo en una esquina o un borde:** la zona excluida tiene 4 o 6 celdas. La cascada abre como mínimo 4 o 6 losas.
6. **Orox de pie sobre una losa que abre la cascada:** la tapa baja bajo sus pies. Orox no se mueve.
7. **Orox de pie sobre una mina:** no pasa nada. Puede ser necesario salir para sondear la última segura.
8. **Victoria con Orox sobre una mina:** la autobandera aparece bajo sus pies. Se acepta el solapamiento.
9. **Orox sobre una losa con bandera:** la bandera atraviesa el modelo. Se acepta. La bandera se lee por encima de Orox (ver assets).
10. **R mantenido en el instante de ganar o perder:** el progreso se cancela. Hay que soltar y pulsar.
11. **R durante el retardo de impacto (0,10 o 0,12 s):** la acción pendiente se descarta con el reinicio (por `generation`).
12. **Pausa durante el retardo de impacto, la cascada o una secuencia final:** se congela y se reanuda donde estaba.
13. **`probe` y `flag` en el mismo frame:** solo `probe`.
14. **Mantener `probe`:** no repite.
15. **Acciones durante el bloqueo de 0,15 o 0,2 s:** se ignoran sin sonido y sin cola.
16. **Contador muy negativo:** se admiten hasta −85 («−85»).
17. **Cronómetro por encima de 99:59:** se queda en «99:59». La partida sigue y el tiempo de victoria se muestra como «99:59».
18. **Cascada que gana la partida:** la lógica de victoria va en el mismo frame. Las autobanderas esperan a 0,45 s, cuando la cascada visual ya ha terminado.
19. **Cambiar el cuadrante de cámara durante una cascada:** los glifos que aparecen después usan el cuadrante nuevo.
20. **Diagonal en un borde** (por ejemplo, Orox en (0,0) mirando al SO): no hay objetivo.
21. **Clic con el cursor sin capturar:** solo recaptura.
22. **Alt-Tab:** pausa automática.
23. **Volver a la plataforma durante la partida:** se puede. Desde ahí solo hay objetivo en (0,3), (0,4) y (0,5).

---

## 16. Depuración (solo en builds de depuración)

- `debug.seed` ≥ 0: tablero reproducible. Con la misma semilla y la misma celda del primer sondeo, las minas son las mismas.
- `debug_toggle_mines` (F1): muestra u oculta una marca semitransparente sobre las losas con mina (solo en `PLAYING`, `WON` o `LOST`, cuando ya hay minas). En la build de exportación la acción no hace nada.

---

## 17. Balance

**Densidad.** 15 minas en 100 losas = 15 %. Referencias clásicas: principiante 10/81 = 12,3 % e intermedio 40/256 = 15,6 %. Es un tablero de tamaño principiante con densidad de intermedio. El tamaño pequeño compensa el coste de moverse.

**Primer sondeo** (objetivo interior, 91 candidatas, 15 minas). Probabilidad de que una vecina del objetivo también sea 0 y siga la cascada:

| Vecina | Celdas fuera de la zona excluida | P(0) = C(91−k, 15) / C(91, 15) |
|---|---|---|
| Ortogonal | k = 3 | 76·75·74 / (91·90·89) ≈ **0,58** |
| Diagonal | k = 5 | 76·75·74·73·72 / (91·90·89·88·87) ≈ **0,40** |

Valor esperado de vecinas que siguen la cascada: 4 × 0,58 + 4 × 0,40 ≈ **3,9**. La primera apertura casi siempre supera las 9 losas garantizadas. El mínimo es de 9 losas en el interior, 6 en un borde y 4 en una esquina.

**Ritmo** (estimación analítica, sin simular):

| Concepto | Valor |
|---|---|
| Cruzar el tablero (20 m a 3,0 m/s, saliendo de parado) | 0,15 s acelerando (0,225 m) + 19,775 / 3,0 = 6,59 s → **6,7 s** (~7 s, antes 5 s) |
| Pasar a la celda de al lado (2 m, de parado a parado) | 0,15 s + 0,10 s de rampas (0,375 m) + 1,625 / 3,0 = 0,54 s → **~0,8 s** (antes ~0,57 s) |
| Sondeos después de la primera apertura | ~30–45 |
| Tiempo por sondeo (moverse + leer + 0,15 s de bloqueo) | ~3,2–5,3 s (la bajada de velocidad añade ~0,2 s por desplazamiento) |
| **Partida completa** | 30–45 × 3,2–5,3 s ≈ 1,6–4 min, más banderas y dudas: **~2–5 min**, de acuerdo con el pilar 4 |

**Riesgo conocido:** la colocación uniforme puede dejar situaciones 50/50 que no se deducen. Es lo normal en el género y el GDD fija la colocación uniforme. Un generador sin adivinanzas queda como mejora posterior al MVP y lo decidiría dirección creativa.

**Qué tocar si las pruebas fallan** (solo en el JSON):
- Moverse aburre → primero `acceleration_mps2` de 20 a 30 (arranque en 0,10 s). **`max_speed_mps` no sube de 3,0**: es el techo del trote (6 pasos/s × 0,50 m). Si aun así aburre, se escala a dirección creativa, que valora una carrerita con más fase aérea (GDD §11); eso exige un clip nuevo y una cuenta de locomoción nueva, no solo cambiar el JSON.
- Orox se siente demasiado lento con mando a poca inclinación → no bajar `gamepad_min_walk_speed_ratio` de 0,4 (0,4 × 3,0 = 1,2 m/s = `walk_anim_speed_mps`; por debajo, `walk` se ralentiza a menos de 3,33 pasos/s, su cadencia de autor, y parece a cámara lenta).
- Los giros cortos desplazan demasiado → subir `turn_tap_window_s` a 0,12.
- El objetivo diagonal parpadea → subir `facing_hysteresis_deg` a 8.
- Los sondeos se sienten lentos → `probe_impact_delay_s` a 0,06.

---

## 18. Assets que hacen falta

**3D (artista-3d):** `mole` (Orox v2, dirección A, 1,4 m, con rig, carcaj y tres banderitas; medidas en la guía §7 y en `art/briefs/minesweeper3d/brief_tento_v2.md`), `probe_rod`, losa (base + tapa separada, 1,9 × 1,9 m), mina (que quepa en una losa abierta y se lea desde 10 m), mina rota/hollín para `EXPLODED`, bandera (unos 0,9 m de alto, que asome por encima de Orox visto a 45°), bordillo modular con abertura, plataforma de salida de 2 × 2 m, suelo exterior/diorama.

**Animación (artista-3d):** los 10 clips de §14 (`idle`, `walk`, `run`, `probe`, `flag`, `victory`, `victory_loop`, `defeat`, `defeat_loop`, `blink`) más el olfateo aditivo de `idle`, con las duraciones y marcas indicadas. Primer hito: `walk` y `run` sobre la malla en bloque, andando en Godot (L-002, T-021.5).

**VFX y materiales (tech-artist):** explosión de mina `game/scenes/vfx/explosion_pof.tscn` + `game/scripts/vfx/explosion_pof.gd` (T-115, humo en hollín desde T-131). Estado actual, en cinco capas con su propio tiempo, todo en 3 MultiMesh + 1 luz: (1) **fogonazo** cálido: `OmniLight3D` con tinte ~3000 K (`FLASH_TINT` × `vfx.explosion_flash_color`), energía 30, alcance 12 m, cae exponencial con parpadeo de pólvora y se corta en seco a `explosion_flash_s` (0,1 s, clamp 0,1–0,2); sin bola de color; (2) **chispas**: 30 estrías incandescentes que salen escalonadas y se enfrían a rojo sucio en 0,7–1,6 s; (3) **restos**: 16 terrones (`#2E2A25`, `#3A332B`, `#1F1D1B`, `#433A30`) y 8 lascas de tapa chamuscada (`#2C3534`) con gravedad que rebotan seco, se quedan quietos y se hunden en el suelo en los últimos 0,8 s; (4) **humo en columna**: 16 bocanadas que suben rápido y frenan; las 5 del corazón en hollín `SOOT` `#3A3632` con un calor que dura décimas, el resto en ceniza gris-parda (`#857C72`, `#766E65`, `#8E8478`, `#6B645C`); suben despacio y se quedan flotando hasta desvanecerse; (5) **polvo**: 7 penachos bajos y anchos (`#9A8C7A`, `#8C7F6E`, `#A39582`) que barren la losa. Vida total `LINGER_S` = 3,8 s (cola de sala de `mine_explosion.ogg`), o `explosion_burst_s` + `explosion_residue_fade_s` si es mayor. La sacudida de cámara va aparte (`camera.shake_on_explosion_*`). Cara de la losa explotada en `pal_tile_boom` `#F2A38C` (`vfx.exploded_tile_color`). ~~`vfx_explosion_cartoon` con humo `fx_smoke_pink`, `fx_smoke_mint`, `fx_smoke_lilac`, `fx_smoke_lemon` y restos solo rosa, menta y lila~~ **(RETIRADO en T-127: paleta pastel del petardo fuera; `explosion_residue_puffs` y `residue_colors` se leen por compatibilidad pero no se usan; RETIRADO en T-143: `explosion_residue_puffs` eliminada de board.json, `REQUIRED_V3_KEYS` y `configure`)**. Además: `vfx_tile_dust` (polvillo breve, barato), destello de la punta de la vara, material de resaltado con contorno, relleno, pulso y destello (§7), marca de depuración de minas.

**2D/UI (artista-2d):** glifos 1–8 (con la parte de arriba hacia −Z en la textura, halo `#FFF6DF` y los colores de §4), cruz de bandera errónea (billboard), iconos de mina y reloj (48 px), fuente del HUD con «−» U+2212 y «·», paneles de victoria, derrota y pausa, anillo de «mantén R» (64 px).

**Audio (sound-designer): entregado en T-010.** En `game/assets/audio/sfx/`: `footstep_dirt_01`, `footstep_dirt_02`, `footstep_dirt_03`, `probe_tap`, `tile_reveal`, `cascade_reveal`, `flag_plant`, `flag_remove`, `blocked_tap`, `mine_explosion`, `win_jingle`, `lose_sting`, `ui_click`, `target_tick`. En `game/assets/audio/music/`: `music_field_loop`. Todo en `.ogg`, con fuentes `.wav` en `audio/source/sfx/` y `audio/source/music/`. No hace falta generar nada más. Única revisión posible: alargar `probe_tap` si suena seco (nota 6 de §13).

**Textos (narrativa):** ya entregados en `ui_text.json`. No hace falta nada más para esta spec.

---

## 19. Decisiones pendientes

- ~~Colores de los números y del resaltado~~: cerrado en la 1.1 con la guía de estilo (§4 y §7).
- ~~Nombres de los sonidos~~: cerrado en la 1.1 con el audio entregado en T-010 (§13 y §18).
- ~~Velocidad, locomoción y clips de animación~~: cerrado en la 1.3 (T-021.D1/D2, absorbe T-003d) con la cuenta de locomoción de Orox v2 y los nombres de T-019 (§6.4, §6.5 y §14).
- **[DECISIÓN PENDIENTE]** Nombre del juego y del personaje en pantalla («Losa a Losa» / «Orox», propuestos en T-004): CEO. No afecta a la implementación, porque los textos salen de `ui_text.json`.

Ninguna otra parte de esta spec queda abierta.

---

## 20. Criterios de aceptación (QA)

> **[v2]** Los criterios 7, 8, 15, 28, 39, 40, 41 y 50–60 se sustituyen por V-1 a V-22 (Parte V, V.11). En el 18 el límite de la cascada sigue siendo ≤ 0,6 s. El resto sigue vigente con los nombres nuevos (baliza, carga, compuerta).

**Tablero y colocación**
1. El tablero tiene 10 × 10 losas de 2 m con junta visible. La celda (row 0, col 0) está en la esquina suroeste, con centro en (1, 0,05, −1).
2. Al arrancar y tras cada reinicio, las 100 losas están tapadas, el contador muestra «15» y el cronómetro «00:00».
3. Con F1 en una build de depuración, antes del primer sondeo no hay ninguna mina marcada. Tras el primer sondeo hay exactamente 15.
4. En 20 partidas seguidas, el primer sondeo abre siempre un 0 y ninguna de las 8 vecinas del objetivo (dentro del tablero) tiene mina.
5. Con `debug.seed = 1234` y el primer sondeo en la misma celda, dos partidas dan las mismas minas (comprobado con F1).
6. Cada número visible coincide con el número de minas en sus 8 vecinas (comprobado con F1 en 3 partidas, 10 números por partida).

**Personaje y movimiento**
7. Orox aparece en la plataforma (−1, 4), mirando al norte, y la losa (0, 4) está resaltada.
8. Con WASD se mueve a 3,0 m/s (± 0,1), de forma relativa a la cámara. Cruzar el tablero de sur a norte (20 m, de parado) tarda 6,7 ± 0,5 s.
9. Orox no puede salir de la zona caminable por ningún lado: tablero más plataforma, incluidas las esquinas y los bordes de la abertura.
10. Un toque de tecla de menos de 0,08 s cambia la orientación y el objetivo sin desplazar a Orox (< 0,05 m).
11. Al soltar el movimiento, Orox conserva la orientación y la losa objetivo no cambia.
12. Pisar una losa tapada, con bandera o con mina no cambia su estado.

**Losa objetivo**
13. El objetivo es siempre una de las 8 vecinas de la celda de Orox, nunca la suya. Se comprueban los 8 sectores en una celda interior.
14. Mirando fuera del tablero no hay resaltado y ni `probe` ni `flag` hacen nada (sin sonido).
15. El resaltado es amarillo en una losa tapada, rojo anaranjado en una con bandera y solo contorno en una abierta. El número de una losa abierta resaltada se lee.
16. Con la orientación en el límite entre dos sectores, el objetivo no parpadea al soltar el movimiento.

**Acciones**
17. Sondear una losa tapada sin mina con número 1–8 la abre y muestra el número con su color.
18. Sondear un 0 abre en cascada todas las losas conectadas por ceros y su borde de números, de forma visible en anillos desde el punto de sondeo, y la animación termina en ≤ 0,6 s.
19. Una bandera alcanzada por una cascada se quita y su losa se abre. El contador sube en 1 por cada bandera quitada.
20. Sondear una losa con bandera o abierta no cambia nada, suena el aviso de bloqueo y el resaltado destella.
21. `flag` pone y quita la bandera en una losa tapada. **[v2.5, T-397]** Al poner, la bandera se lanza y el estado cambia en el impacto (T.8); quitar sigue igual (clip `flag`). El contador baja y sube en 1. Sobre una losa abierta suena el aviso de bloqueo y no cambia nada.
22. Con 17 banderas el contador muestra «−2» con signo menos tipográfico.
23. Se pueden poner banderas antes del primer sondeo. No arrancan el cronómetro ni ocultan la pista.
24. Mantener pulsado `probe` o `flag` no repite la acción.
25. Durante 0,15 s después de sondear (0,2 s después de plantar) Orox no se mueve y no acepta otras acciones.

**Victoria**
26. Al abrir la losa segura número 85: el cronómetro se para, todas las minas quedan con bandera, el contador muestra 0, Orox celebra, suena `win_jingle` con la música más baja y a los 0,8 s aparece el panel con un mensaje de victoria y el tiempo, que coincide con el cronómetro.
27. En la victoria Orox no se puede mover y la cámara sí.

**Derrota**
28. Sondear una mina: explosión en la losa objetivo, sacudida de cámara, Tento ~~cae de culo~~ **[v2.3, T-381] cae boca abajo: fogonazo ~~a media caída~~ (T-577: ver T-003 v2.13 T.4.1 — boca abajo, contacto f10), negro, minas en el negro, vuelve la imagen con Tento tumbado y luego el mensaje (T.4; ~~T-272: no cae; crepitar de ojos~~)**. El cronómetro se para y Tento queda bloqueado.
29. A los 0,5 s aparecen todas las minas sin bandera. Cada bandera sobre una losa sin mina muestra una cruz, y las banderas sobre minas siguen igual.
30. A 1,0 s aparece el panel de derrota con un mensaje de derrota y «Pulsa R para reintentar».
31. En la derrota la cámara se puede girar y acercar.

**Reinicio**
32. En `WON` o `LOST`, una pulsación de R reinicia en < 1 s, también a mitad de la secuencia (prueba: pulsar R 0,2 s después de la explosión).
33. En partida, pulsar y soltar R antes de 0,6 s no reinicia. Mantenerlo 0,6 s sí, y la barra circular muestra el progreso.
34. Tras reiniciar: todo tapado, sin banderas ni minas visibles, Orox en la salida mirando al norte, la cámara con yaw 0, el contador en 15 y el cronómetro en 00:00.
35. Reiniciar durante una cascada no deja losas abriéndose en el tablero nuevo.
36. La pista de controles no vuelve a aparecer tras reiniciar si ya hubo un sondeo en la sesión.

**HUD y cronómetro**
37. El cronómetro arranca con el primer sondeo válido (no con banderas ni con movimiento) y muestra mm:ss.
38. La pista de controles se ve al arrancar y desaparece con el primer sondeo válido.

**Cámara**
39. La inclinación no baja de 30° ni sube de 70°. La distancia va de 6 a 14 m con la rueda, y los valores iniciales son 45° y 10 m.
40. Con la cámara girada a 0°, 90°, 180° y 270°, todos los números se leen del derecho.
41. Con la cámara por defecto, los números de las losas a 8 m de Orox se leen sin error (prueba de lectura del GDD).

**Pausa**
42. Esc pausa: el cronómetro se para, el cursor queda libre y aparece «Pausa / Esc: seguir / Q: salir». Esc reanuda y Q cierra el juego.
43. Al perder el foco de la ventana, el juego se pausa.

**Audio**
44. Cada señal de la tabla de §13 con sonido asignado reproduce el clip indicado, y `music_field_loop` suena en bucle sin cortes entre partidas ni al reiniciar.
45. Sondear un número 1–8 hace sonar `probe_tap` y `tile_reveal`, y no `cascade_reveal`. Sondear un 0 hace sonar además `cascade_reveal` una sola vez, sea cual sea el tamaño de la cascada.
46. Al andar se oyen los tres pasos distintos y nunca el mismo dos veces seguidas.
47. Al pausar y al reanudar suena `ui_click`, también con el juego en pausa, y la música sigue sonando más baja durante la pausa.
48. Al mover el objetivo no suena nada (`target_tick` apagado en el MVP).

**Mando** (deseable, no bloquea el MVP)
49. Con el mando: el stick izquierdo mueve (un empuje suave solo gira), el stick derecho mueve la cámara, LB/RB hacen zoom, A sondea, X planta, Y reinicia (mantenido en partida) y Start pausa.

**Locomoción y animación** (1.3). Con la cápsula provisional se comprueban 50, 51 y 57; el resto, cuando Orox esté en Godot (primero con la malla en bloque)
50. Con mando, la velocidad va de 1,2 m/s (empuje justo por encima de 0,45) a 3,0 m/s (stick a fondo) y nunca supera 3,0 m/s con ninguna entrada.
51. Con la cápsula (sin marcas) suena un paso cada 0,5 m: unos 6 por segundo a 3,0 m/s.
52. Con teclado, a velocidad máxima Orox trota (`run`); con mando a 1,2 m/s anda (`walk`); entre 1,2 y 3,0 m/s la mezcla cambia de forma continua, sin saltos de pose.
53. A 1,2, 2,1 y 3,0 m/s en línea recta, el pie de apoyo no se desliza más de 2 cm (T-019 Q1) y nunca se cuentan más de 6 pasos por segundo.
54. En la zona de mezcla no suenan pasos dobles: cada apoyo da un solo `footstep`.
55. Al sondear, la punta de la vara toca el suelo en el frame del «toc» (0,10 s ± 1 frame). La «escucha» con el hocico va después del toc y moverse a 0,2 s la corta sin retraso.
56. **[v2.5, T-397]** Al poner, la bandera se lanza (T.8): la casilla pasa a `FLAGGED` en el impacto (suelta 0,23 s + vuelo, 0,68–0,83 s tras pulsar) y no antes, y suena `flag_throw_impact` en ese frame (± 1). Al quitar, el golpe de vara coincide con el encogimiento de la bandera (0,12 s ± 1 frame, `flag_remove`) y la pala da una palmadita al carcaj. El carcaj nunca se vacía. Con `flag_throw_enabled = false`, poner vuelve al golpe de vara a 0,12 s.
57. Con Orox parado, un toque de dirección gira el cuerpo en `idle` (no hay clip de giro) y el giro de 180° dura unos 0,17 s.
58. Victoria: dos golpes de vara y después un bucle que dura hasta pulsar R. Derrota: ~~cae de culo y se queda sentado en bucle~~ **[v2.3, T-381] queda tumbado boca abajo en bucle, inmóvil, sin tos ni respiración audible (T.4)** (~~T-272: queda de pie, congelado y con los ojos apagados~~ [aparcado: Orox]). Pulsar R en cualquier frame de ambas deja a Tento en `idle` en el mismo frame, con las banderitas en el carcaj y la vara en la mano.
59. El `AnimationPlayer` de `mole` contiene exactamente los clips `idle`, `walk`, `run`, `probe`, `flag`, `victory`, `victory_loop`, `defeat`, `defeat_loop` y `blink`, y ninguno llamado `victory_cheer`, `defeat_fall` o `turn_in_place`.
60. Explosión: el fogonazo es una luz cálida (`vfx.explosion_flash_color` × tinte ~3000 K) que dura `explosion_flash_s` (0,1 s) y se apaga en seco; el humo sube en columna gris-parda con corazón de hollín `#3A3632`, se queda flotando sobre la losa y el efecto entero desaparece a los ~3,8 s (`LINGER_S`, o `explosion_burst_s` + `explosion_residue_fade_s` si es mayor). ~~En la losa quedan `explosion_residue_puffs` (3) restos de humo que desaparecen en `explosion_residue_fade_s` (2 s)~~ **(RETIRADO en T-131: la clave se lee pero no se usa; RETIRADO en T-143: `explosion_residue_puffs` eliminada del código y de board.json)** ~~El humo usa los 4 colores de `vfx.explosion_smoke_colors`; los restos, solo rosa, menta y lila~~ **(RETIRADO en T-127: la paleta pastel del petardo ya no existe en `board.json` ni en `REQUIRED_V3_KEYS`; QA no comprueba colores del humo con esta clave).**
