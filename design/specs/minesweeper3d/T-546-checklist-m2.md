# T-546.1 — Checklist de salida de M2 (bucle jugable) · Minesweeper 3D con Tento

Autor: Kenji (game designer). Fecha: 2026-12-18. Modo desarrollo. Recibe: `qa` (T-546.3).
Identidad: `studio/IDENTIDAD.md` (solo contexto; aquí manda la spec).
Fuentes: `T-546-estado-hitos.md` §2; `T-003-core.md` v2.11 (§20, V.11, Parte T T-1..T-6, T.8); `T-401-revision-lanzamiento.md` (pruebas B); GDD v4 (D-075) §8–§9. Erratas T-546.6 aplicadas (cotejo T-555).

## Reglas de lectura

- **Quién manda:** Parte T > Parte V > §1–§18 / §20. Los datos salen de `design/data/minesweeper3d/board.json` (copia en `game/data/minesweeper3d/board.json`); si el código difiere, manda el JSON y se avisa (spec, cabecera).
- **Cada criterio** se comprueba a mano en < 1 min. «Esperado» es el valor a ver. «Origen» es el ID de spec y la clave de `board.json`.
- **Estado de cada fila (lo rellena QA):** pasa / falla / no verificable + evidencia. Una sola hoja de contacto (R5, D-021).
- **Mando: SE VERIFICA (punto 12), no bloquea.** GDD v4 (`design/gdd/minesweeper3d/gdd.md`, D-075) lo mantiene como «deseable» (tabla de controles, línea 227; casilla de la línea 271: «sin verificar (punto 12 de T-546.3)»). QA lo prueba con un mando si lo tiene y da veredicto; un fallo se abre como BUG no bloqueante (spec §20 criterio 49: «deseable, no bloquea el MVP»).
- **Fuera de M2 (es de M3):** arte final, luz (legibilidad de sala T-388), audio final, férula (sin modelo). No se juzga su aspecto; solo que el juego no rompa.
- **Personaje anterior:** cero criterios activos. Todo lo suyo está en el anexo «Obsoleto» al final, para que QA no lo use. Manda Tento.
- **Montaje previo (1 vez):** build de depuración para F1 (muestra minas, spec §16). Puede usarse `debug.seed = 1234`. Log del juego abierto: el veredicto de cada punto exige 0 errores nuevos.
- **Riesgos conocidos (no son fallo del bucle si se reproducen igual):** BUG-T541 (autoloads con falsos rojos en `test_run` del editor, fallo de la herramienta) y BUG-003 (test rojo a propósito, T-184). T-549 (Tento aparece pegado a una pared) **sí** cuenta: ver criterio 2.2.

---

## Punto 1 — Arranque

| # | Acción | Esperado | Origen |
|---|---|---|---|
| 1.1 | Arrancar el juego (escena principal) y esperar 5 s | Arranca sin pantalla negra fija; log con 0 errores; ronda en `READY` | PIPELINE modo desarrollo; §3 |
| 1.2 | Mirar el tablero | 10 × 10 losas de 2 m con junta, todas tapadas, 0 banderas, 0 minas visibles | §20.1–2 (`board.json` grid) |
| 1.3 | Mirar el HUD | Contador «15» (arriba izq.), cronómetro «00:00» (arriba dcha.), pista de controles abajo centro | §20.2, §11 |
| 1.4 | Mirar a Tento | Tento (`tento_v31.glb`) de pie en `idle`, en la plataforma de salida mirando al norte, delante de la losa (0, 4), que lleva el recorte de luz fría | V-22, §20.7; `board.start_cell` (fila −1, col 4), `board.start_position_m`, `board.start_facing_sector` 0 (no se fija cifra: T-551 puede cambiar z) |
| 1.5 | Pulsar la tecla de movimiento 0 veces durante 10 s | El cronómetro sigue en 00:00 (solo arranca con el primer sondeo válido) | §20.37 |

## Punto 2 — Mover a Tento (1,25 m/s)

| # | Acción | Esperado | Origen |
|---|---|---|---|
| 2.1 | Mantener **W + Shift** (`move_fast`) en línea recta, cronometrar 4 m (2 losas). Repetir con **W solo** | W + Shift (marcha rápida): 3,2 s ± 0,3 s (1,25 m/s); cruzar 20 m ~16 s ± 1 s. W solo (marcha lenta, `slow_speed_mps`): ~6,2 s ± 0,4 s en 4 m (0,65 m/s). Con mando: stick ≥ 0,9 = rápida | T.2, V.3 [v2.0.6], `character.fast_speed_mps` 1,25, `slow_speed_mps` 0,65, `fast_gear_action` `move_fast`; BUG-005 (no es bug) |
| 2.2 | Aparecer y ver a Tento al arrancar y tras 3 reinicios; mirar a Tento y a la cámara | Tento no queda pegado a una pared ni dentro de geometría; cámara no atraviesa nada (T-549, riesgo conocido) | V-22, V-9; T-546.4 |
| 2.3 | Tocar una tecla < 0,08 s | Cambia la orientación; Tento se desplaza < 0,05 m | §20.10 |
| 2.4 | Soltar el movimiento | Tento conserva la orientación; la losa objetivo no cambia | §20.11 |
| 2.5 | Empujar a Tento contra las 4 paredes, las esquinas y el borde de la compuerta/canaleta | No sale de la zona caminable ni atraviesa la canaleta | §20.9, V-22 |
| 2.6 | Pisar una losa tapada, una con bandera y una abierta | Su estado no cambia | §20.12 |
| 2.7 | Mirar andar a Tento | Cojea (pierna mala arrastra, vara apoya); un paso malo, uno bueno y un arrastre por ciclo | T.6, V-4, V-6 |

## Punto 3 — Sondear con la vara

| # | Acción | Esperado | Origen |
|---|---|---|---|
| 3.1 | Mirar a una losa tapada sin mina y pulsar `probe` (clic izq. o Espacio) | Golpe de vara con impacto a 0,10 s (f3); la losa se abre y muestra su número 1–8 con su color. Suena `probe_tap` y `tile_reveal` | T.3, §20.17, §20.45 (`character.probe_impact_delay_s` 0,10) |
| 3.2 | Primer sondeo de la partida | Arranca el cronómetro; la pista de controles se desvanece en 0,3 s | §20.37–38 |
| 3.3 | Tras el primer sondeo, abrir F1 | Exactamente 15 minas; el primer sondeo y sus 8 vecinas sin mina | §20.3–4 |
| 3.4 | Sondear una losa con bandera y una ya abierta | Nada cambia; suena aviso `blocked_tap`; el resaltado destella | §20.20, T.3 |
| 3.5 | Mantener `probe` pulsado 2 s | No repite la acción | §20.24 |
| 3.6 | Mirar fuera del tablero y pulsar `probe` y `flag` | Sin resaltado, sin acción, sin sonido | §20.14 |
| 3.7 | Tras sondear, intentar moverse a los 0,10 s y a los 0,20 s | Bloqueo de 0,15 s (`probe_action_lock_s`): a 0,10 s no se mueve, a 0,20 s sí | T.3, §20.25 |

## Punto 4 — Cascada de casillas vacías

| # | Acción | Esperado | Origen |
|---|---|---|---|
| 4.1 | Sondear un 0 (el primer sondeo siempre lo es) | Se abren en anillos visibles desde el punto de sondeo todas las losas conectadas por ceros y su borde de números; la animación termina en ≤ 0,6 s | §20.18, §5.4 |
| 4.2 | Sondear un 0 con una bandera dentro de su alcance | La bandera se quita, la losa se abre, el contador sube 1 por cada bandera quitada | §20.19 |
| 4.3 | Oír la cascada | `cascade_reveal` suena una sola vez, sea cual sea el tamaño | §20.45 |
| 4.4 | Pulsar R durante una cascada | Reinicia sin dejar losas abriéndose en el tablero nuevo | §20.35 |

## Punto 5 — Lanzar y quitar bandera (las 6 pruebas B de T-401)

Valores de `mole.flag_throw_*` en `board.json`; `flag_throw_enabled` = true.

| # | Acción | Esperado | Origen |
|---|---|---|---|
| 5.1 | Pulsar `flag` (clic dcho. o F) sobre una losa tapada y cronometrar con vídeo/frames | Tento saca bandera del carcaj, suelta a 0,23 s (f7), impacto a 0,68–0,83 s. **La losa pasa a `FLAGGED` en el impacto, no antes.** Contador de 15 a 14 en ese frame; suena `flag_throw_impact` ± 1 frame | T.8, §20.56, `mole.flag_throw_release_s` 0,23, `mole.flag_throw_flight_min_s` 0,45 / `mole.flag_throw_flight_max_s` 0,60 (claves reales en `board.json` › `mole`; el cotejo T-555 N2 las daba sin prefijo por error) |
| 5.2 | **B1** 10 toques rápidos de `flag` sobre la misma losa | 1 bandera y 9 avisos de bloqueo; 0 banderas duplicadas; contador 14 | T-401 B1; T.8 «Entrada durante el gesto» |
| 5.3 | **B2** Pulsar `flag` sobre una losa ya marcada (sin bandera en el aire). Luego con la bandera aún en el aire | Quita la bandera con el gesto de siempre (clip `flag`, 0,12 s), sin lanzamiento, contador +1. Con la bandera en el aire: bloqueado | T-401 B2; T.8 |
| 5.4 | **B3** Lanzar y pulsar R a mitad de vuelo; repetir 5 veces | Todo desaparece en el mismo frame: sin bandera huérfana, contador 15, carcaj con 3 banderas. 5 de 5 | T-401 B3; T.8 «Reinicio» |
| 5.5 | **B4** Lanzar y pausar (Esc) en vuelo; luego otro lanzamiento y derrota en otra losa | Con pausa: todo congelado, aterriza al reanudar. Derrota con bandera en el aire (si se logra): la bandera se borra | T-401 B4; T.8 «Pausa» |
| 5.6 | **B5** Tras la suelta, caminar y girar cámara; intentar `probe`/`flag` antes del impacto; antes de la suelta (< 0,23 s) intentar moverse | Tras la suelta camina y la cámara gira; `probe` y `flag` bloqueados hasta el impacto; antes de la suelta no se mueve | T-401 B5; T.8 |
| 5.7 | **B6** Lanzar a una losa a distancia mínima y a la máxima del rango | El vuelo es algo más largo en la lejana (≈ 0,45 s vs ≈ 0,60 s) | T-401 B6; T.8 fórmula `FlagThrowMath.flight_time`; rango 1,05–3,05 m de T-003-core.md (líneas 73 y 263); `mole.flag_throw_near_m` 1,5 / `flag_throw_far_m` 3,0 |
| 5.8 | Mirar el carcaj al lanzar | 3 banderas en reposo; baja a 2 al sacar; vuelve a 3 a los 0,60 s de la pulsación; nunca < 2 | T.8 «Carcaj», `flag_quiver_refill_s` 0,60 |
| 5.9 | Poner 17 banderas (con 17 lanzamientos) | Contador «−2» con signo menos tipográfico (U+2212) | §20.22, §11 |
| 5.10 | Poner una bandera antes del primer sondeo | Permitido; no arranca el cronómetro ni oculta la pista | §20.23 |
| 5.11 | Con `mole.flag_throw_enabled = false` (si QA lo cambia en `board.json`) | Vuelve el golpe de vara a 0,12 s sin tocar nada más. No bloquea M2 | T.8 «Interruptor», §20.56 |

## Punto 6 — Mirar (cámara de vigilancia)

| # | Acción | Esperado | Origen |
|---|---|---|---|
| 6.1 | Mantener Tab (o rueda pulsada) | Corte seco al plano de vigilancia con el tablero entero a la vista, filtro CRT y «REC»; al soltar, corte seco a la misma cámara de antes | V-12 |
| 6.2 | En «Mirar» pulsar `probe`, `flag` y mover | Tento no se mueve, no sondea, no pone bandera (sin sonido, sin cola); el cronómetro sigue corriendo; los glifos miran a la cámara sin girar | V-13 |
| 6.3 | En «Mirar» pulsar R; luego Esc | R reinicia; Esc cierra «Mirar» y pausa | V-14 |
| 6.4 | Cámara normal: girar con ratón, rueda | Valores iniciales 3,2 m, 25°, FOV 50°, Tento a la izquierda del centro. Límites: distancia 2,4–4,5 m, inclinación 10°–50°; no atraviesa paredes ni enseña el exterior | V-7, V-9 |
| 6.5 | Con la cámara por defecto, leer números a oscuras (4 filas delanteras y 2 columnas a cada lado) | Todos se leen del derecho sin error (el aspecto final de luz es M3: solo se juzga que se lee) | V-11, V-15 |

## Punto 7 — Victoria con la lata

Para llegar rápido a victoria, QA usa `debug.seed = 1234` y F1 para abrir las 85 losas seguras.

| # | Acción | Esperado | Origen |
|---|---|---|---|
| 7.1 | Abrir la losa segura número 85 | Cronómetro parado; las 15 minas quedan con bandera; contador 0; Tento hace `victory` (2 golpes de vara en f9 y f18 ± 1 frame); a 0,8 s aparece el panel con `victory_0X` y el tiempo = cronómetro | T.5, §20.26, T-5 |
| 7.2 | **Primera victoria:** cronometrar la lata | A t = 1,2 s baja el gancho con la lata 0417 abierta y vacía; **se para a t = 2,6 s ± 1 frame** frente a Tento; sube a t = 3,1 s; a t ≤ 4,2 s no hay gancho en cuadro. Tento no la toca | T.5 T-4, `chip.deliver_start_s` 1,2 / `descend_s` 1,4 / `ascend_s` 1,0 |
| 7.3 | Mirar la pantalla de deuda (CRT) en la victoria | DEBE 3.072 de 0,0 a 1,4 s; DEBE 3.124 desde 1,4 s hasta el corte (nunca acaba por debajo de la deuda inicial) | T.5 T-6, `house._debt_rule`, `ledger_win_interest_at_s` 1,4 |
| 7.4 | En `WON`, intentar mover, `probe`, `flag`; mover cámara; Mirar; Esc | Tento no se mueve ni actúa; la cámara sí; Mirar, R y Esc funcionan | T.5 «Control», §20.27 |
| 7.5 | **Segunda victoria** (tras R) | No baja gancho ni lata | T.5 «Control y reentrada» |
| 7.6 | R en t = 0,5 / 2,0 / 3,3 s de la bajada de la lata | Reinicia en < 1 s sin gancho, cable ni lata en la sala | T-4 |
| 7.7 | Oír la victoria | Suena `win_jingle` con la música más baja; hay golpe metálico de lata al pararse (si no existe, `stamp_house_01` bajado de nivel, T.7) | §20.26, T.7 |

## Punto 8 — Derrota con caída

| # | Acción | Esperado | Origen |
|---|---|---|---|
| 8.1 | Sondear una mina (F1 para localizarla) | t=0 empieza `defeat`: Tento cae boca abajo, vara se le escapa; cronómetro parado; control bloqueado salvo R | T.4 paso 1, §20.28 |
| 8.2 | Cronometrar con vídeo/frames | Fogonazo a 0,35 s ± 1 frame (0,1 s); negro a 0,45 s ± 1 frame (opacidad 1 en un frame); negro hasta 0,85 s; minas reveladas a 0,65 s dentro del negro; opacidad 0,25 ± 0,05 a 0,975 s y 0 a 1,10 s ± 1 frame; mensaje a 1,35 s ± 1 frame | T.4 T-2; `flash_at_s`, `black_at_s`, `mines_reveal_at_s`, `image_return_s`, `message_at_s` (fichero de datos citado en el anexo, bloque `defeat_eyes`; Tento usa los mismos valores por T.4 «Datos») |
| 8.3 | Mirar el plano final de derrota | Cargas en rojo apagado; banderas erróneas con cruz; las banderas sobre minas igual; Tento tumbado en `defeat_loop`, arnés torcido sobre la espalda, bigotes caídos, vara floja a un palmo de la mano, inmóvil (criterio cualitativo, sin cifra) | T-2, T-003-core.md T.4 paso 4 (línea 82), §20.29 |
| 8.4 | Oír 10 s tras la derrota (con `audio_reset` antes de sondear; leer `audio_counts` a `phase == 3` + 1,5 s y a 10 s) | Suenan: `orox_eye_crackle` exactamente 1 vez (clip `orox/orox_eye_crackle_01.ogg`, en t = 0, antes del fogonazo de 0,35 s), `mine_explosion` 1, `sting_lose` 1. No suena: tos, respiración, ni ningún otro `orox/*` (zumbido, pasos, palma). Ningún uniform de ojos escrito. Segunda derrota tras R: otra vez exactamente 1 crepitar (reentrada). Una victoria: 0 crepitares. *Actualizado T-609 según D-039 (BUG-007)* | T.4 T-2, D-039 (T-294), D-055 a; `test_orox_defeat.gd` |
| 8.5 | Mover/girar cámara en derrota | Tento bloqueado; la cámara sí gira y acerca | §20.31 |
| 8.6 | Pulsar R a t = 0,2 / 0,4 / 0,6 / 1,0 / 2,0 s | Reinicia en < 1 s, sin restos de negro, fogonazo ni panel, Tento de pie en `idle` | T-3, §20.32 |
| 8.7 | Cinemática de derrota (si existe en build) | No impide R | T.4 paso 6 |

## Punto 9 — R para reiniciar (< 1 s) y reentrada

| # | Acción | Esperado | Origen |
|---|---|---|---|
| 9.1 | En partida (`PLAYING`), pulsar y soltar R antes de 0,6 s | No reinicia; la barra circular sube y se oculta | §8.4, §20.33 |
| 9.2 | En partida, mantener R 0,6 s | Reinicia; barra circular muestra el progreso 0 a 1 | §8.4, `restart` mantenido |
| 9.3 | En `WON` o `LOST`, una pulsación de R | Reinicia al instante (< 1 s), aunque no hayan acabado las secuencias | §20.32 |
| 9.4 | Tras reiniciar | Todo tapado; sin banderas ni minas visibles; Tento en la salida mirando al norte; cámara yaw 0; contador 15; cronómetro 00:00; pista de controles **no** reaparece si ya hubo sondeo en la sesión | §20.34, §20.36 |
| 9.5 | **R 10 veces seguidas** (mezcla: 5 en `PLAYING` mantenido, 5 en `WON`/`LOST`) | Cada una en < 1 s; mismo estado inicial cada vez; log con 0 errores; sin nodos huérfanos (banderas, gancho, lata) | R6 plan; T.4 T-3; T.5 T-6 |
| 9.6 | **Reentrada ganar–R–perder–R–ganar** (una sola secuencia, sin cerrar el juego) | Los tres desenlaces dan su secuencia completa y correcta; **la lata baja solo en la primera victoria, no en la segunda**; ningún gancho/lata/negro/panel residual entre pasos; 0 errores en el log | T.5 T-4; T-383, D-058 a |
| 9.7 | Diez derrotas seguidas con R | La misma secuencia cada vez (tiempos de 8.2) | T.4 T-3 |
| 9.8 | Diez victorias seguidas con R | Siempre DEBE 3.072 a 3.124 (nunca 3.124 antes de 1,4 s) | T.5 T-6 |
| 9.9 | R durante una pausa | Se ignora; al entrar en pausa el progreso de R vuelve a 0 | §8.4 |

## Punto 10 — Pausa

| # | Acción | Esperado | Origen |
|---|---|---|---|
| 10.1 | Pulsar Esc en partida | Cronómetro parado; cursor libre; panel con «Pausa / Esc: seguir / Q: salir» sobre velo negro al 50 %; música −8 dB; suena `ui_click` | §12, §20.42, §20.47 |
| 10.2 | Pulsar Esc de nuevo | Reanuda donde estaba; recaptura el cursor; suena `ui_click` | §12 |
| 10.3 | Pausar durante una animación (vuelo de bandera, `defeat`, cascada) y reanudar | Todo congelado y sigue donde estaba | §12, T.8 «Pausa» |
| 10.4 | En pausa pulsar `probe`, `flag`, mover | Ignorado | §12 |
| 10.5 | En pausa activar el interruptor de temblor de cámara con T; salir | Con T apagado, el temblor de cámara no ocurre en la derrota; con T encendido sí. **No verificado hasta ahora** | V-10, §9.5 |
| 10.6 | Quitar el foco de la ventana | El juego se pausa; recuperar el foco **no** reanuda | §12, §20.43 |
| 10.7 | Pulsar Q en pausa | Cierra el juego. (Probar el último, al acabar) | §12 |

## Punto 11 — HUD (contador de 15 minas y tiempo)

| # | Acción | Esperado | Origen |
|---|---|---|---|
| 11.1 | Poner 1 bandera | Contador 14 con rebote de escala de 0,1 s en el impacto | §11 |
| 11.2 | Quitar la bandera | Contador 15 | §20.21 |
| 11.3 | Mirar el cronómetro tras 65 s de partida | «01:05» formato `mm:ss` | §11, §20.37 |
| 11.4 | Pausar 5 s y reanudar | El cronómetro no cuenta durante la pausa | §12 |
| 11.5 | HUD en victoria y derrota | Cronómetro parado; el panel de victoria muestra el mismo tiempo | §20.26 |
| 11.6 | Mirar el HUD | Sin etiquetas de texto (solo icono + valor); iconos legibles | §11 (lo de arte final es M3) |

## Punto 12 — Mando

**Se verifica; no bloquea M2.** GDD v4 (D-075) mantiene el mando como «deseable» (gdd.md líneas 227 y 271); spec §20.49 «deseable, no bloquea el MVP». Hace falta un mando conectado; si QA no tiene, el estado es «no verificable» con motivo, no «fuera de alcance».

| # | Acción | Esperado | Origen |
|---|---|---|---|
| 12.1 | Con el mando, mover el stick poco y a fondo | Dos marchas: lenta 0,65 m/s y rápida 1,25 m/s (umbral 0,91 m/s, stick cuantizado) | gdd.md línea 238; T.2 |
| 12.2 | Sondear (`probe`), poner/quitar bandera (`flag`), reiniciar (mantener `restart`), pausar, Mirar con los botones del mando | Cada acción hace lo mismo que con teclado y ratón; mismos bloqueos y mismos tiempos | gdd.md tabla de controles (línea 227); §20.49 |
| 12.3 | Girar la cámara con el stick derecho | Mismos límites que 6.4 | V-7 |
| 12.4 | Jugar una ronda corta con el mando | Sin errores en el log; el bucle se completa. Un fallo es BUG no bloqueante | §20.49 |

## Criterios transversales (cierran la pasada)

| # | Acción | Esperado | Origen |
|---|---|---|---|
| T.1 | Revisar el log tras toda la pasada | 0 errores nuevos de juego. Los falsos rojos de autoloads en `test_run` del editor son BUG-T541 y se anotan aparte | PIPELINE modo desarrollo |
| T.2 | Tests automáticos (`test_run`) | 0 fallos reales; BUG-003 sigue como rojo a propósito (T-184) y se cita | T-473 (411 tests) |
| T.3 | Cruzar los 12 puntos | Cada uno con estado y evidencia; bloqueantes abiertos como BUG-NNN | T-546.3 |

---

## Obsoleto (Orox)

No aplican en M2 (`use_orox = false`). QA no los usa y no abre bug por ellos.

| Criterio antiguo | Por qué no vale |
|---|---|
| V-1 (1,9 m/s ± 0,1; cruce en 10,6 s), V-2 (mando 0,65 a 1,9), V-3 (0 a 1,9 en ≤ 0,1 s), V-5 (0,65, 1,15 y 1,9) | Velocidad de Orox. Obsoleto (Orox). Para Tento vale T.2 (1,25 m/s) |
| V-8 (cámara a 1,9 m/s) | Obsoleto (Orox) por la cifra; la lectura de cámara vale con 1,25 m/s |
| V-21, §20.28 versión «T-272» (Orox de pie con ojos apagados, O-2; el crepitar visual de ojos y su uniform) | Obsoleto (Orox). Vale la derrota de Tento (T.4). Solo el sonido del crepitar sigue vigente por D-039 (8.4) |
| §20.50–54, 57 con 3,0 m/s, `run`, `walk` 1,2 m/s | Velocidades y clips de Orox. Obsoleto (Orox) |
| O.2, O.3 (palma plana), O.4 (muerte de Orox), O.5 (entrega y montaje del chip, `chip_take`, `chip_mount`, anclaje, piloto, destello de ojos), O.6 | Parte O aparcada. Obsoleto (Orox). Para la entrega de la lata vale T.5 |
| `crackle_s`, `crackle_off_windows_u`, `crackle_peak_power`, `eyes_after`, `eyes_hum_after_db`, `hum_return_s` | Claves de Orox. Obsoleto (Orox): el código las ignora con `use_orox = false` |
| Sonidos `orox/*` (menos `orox_eye_crackle` en la derrota), respiración, tos (D-055 a) | Obsoleto (Orox). Si suenan en M2, es un fallo de Tento (8.4). Excepción vigente: D-039 (T-294) fija el crepitar `orox_eye_crackle` en la derrota, 1 vez. Actualizado T-609 |
| Fichero `orox.json` (copias en `design/data/` y `game/data/`) | Solo se lee su bloque `defeat_eyes` (8.2) y `chip` (7.2), que Tento reutiliza por T.4 «Datos» y T-4 |
| §20.7, §20.39, §20.41, §20.58 con texto de Orox (cámara 45°/10 m, 3,0 m/s) | Obsoleto (Orox). Valen V-7, V-11 |
| GDD §9 casilla «Orox... ojos azules emisivos, anclajes para chips» | Obsoleto (Orox). Para Tento: GDD v4 (T-546.2) |

## Fuera de M2 (ya dicho, aquí para que QA no lo abra)

- Arte final y aspecto de Tento, sala, lata v2 y UI. Luz: sala oscura T-388. Audio final y escucha del CEO (T-049y-e). Férula (reservada, sin modelo). SFX de frenada (T-530), bigotes (T-540), hoja de balanceo de cabeza (T-542). Todo M3.
- Bugs menores BUG-001, BUG-002, BUG-004 (cosméticos): QA confirma solo que ninguno bloquea el bucle.

## Hoja de contacto sugerida (1 imagen)

Una rejilla de 6 vistas, a cámara de juego: (1) arranque con HUD 15 / 00:00; (2) cascada abierta; (3) bandera clavada con contador 14; (4) «Mirar»; (5) victoria con la lata frente a Tento; (6) derrota con Tento tumbado.
