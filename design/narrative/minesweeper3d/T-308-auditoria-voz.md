# T-308 — Auditoría de voz de recibo (ui_text.json)

Autor: Johannes (director-creativo). Fecha: 2026-12-17. Regla: narrative.md §6 «Voz de recibo (T-302)».

Resumen: 99 claves, 2 incumplen (round_title_sub_09 regla 5, crt_new_odds regla 3). Comprobado por script: largo ≤ 25 en ES y EN (salvo excepciones), sin «!»/«¡», ≤ 2 frases, sin palabras vetadas. Cambios aplicados en ui_text.json (v2.5), claves y placeholders intactos. Pendiente: EN de crt_new_odds (propuesta). Fernando sincroniza game/data/minesweeper3d/ui_text.json (L-011).

| clave | texto actual (ES / EN) | regla incumplida | propuesta |
|---|---|---|---|
| game_title | El Cuarto de Abajo / The Downstairs Room | Ninguna (etiqueta/rótulo; ≤ tope) | — |
| character_name | Orox / Orox | Ninguna (etiqueta/rótulo; ≤ tope) | — |
| hud_mines_label | CARGAS / CHARGES | Ninguna (etiqueta/rótulo; ≤ tope) | — |
| hud_mines_value | {n} / {n} | Ninguna (etiqueta/rótulo; ≤ tope) | — |
| hud_timer_label | TIEMPO / TIME | Ninguna (etiqueta/rótulo; ≤ tope) | — |
| hud_timer_value | {mm}:{ss} / {mm}:{ss} | Ninguna (etiqueta/rótulo; ≤ tope) | — |
| hint_move | WASD: andar / WASD: walk | Fuera de alcance (instrucción neutra) | — |
| hint_camera | Ratón: cámara / Mouse: camera | Fuera de alcance (instrucción neutra) | — |
| hint_zoom | Rueda: zoom / Wheel: zoom | Fuera de alcance (instrucción neutra) | — |
| hint_look | Mantén Tab: Mirar / Hold Tab: Look | Fuera de alcance (instrucción neutra) | — |
| hint_probe | Clic / Espacio: sondear / Click / Space: probe | Fuera de alcance (instrucción neutra) | — |
| hint_flag | Clic der. / F: baliza / Right-click / F: beacon | Fuera de alcance (instrucción neutra) | — |
| hint_restart_hold | Mantén R: reiniciar / Hold R: restart | Fuera de alcance (instrucción neutra) | — |
| hint_pause | Esc: pausa / Esc: pause | Fuera de alcance (instrucción neutra) | — |
| restart_hold | Mantén R para reiniciar / Hold R to restart | Fuera de alcance (instrucción neutra) | — |
| restart_press | Pulsa R: otra ronda / Press R: next round | Fuera de alcance (instrucción neutra) | — |
| pause_title | Pausa / Paused | Fuera de alcance (instrucción neutra) | — |
| pause_resume | Esc: seguir / Esc: resume | Fuera de alcance (instrucción neutra) | — |
| pause_quit | Q: salir / Q: quit | Fuera de alcance (instrucción neutra) | — |
| pause_shake_on | Temblor de cámara: sí / Camera shake: on | Fuera de alcance (instrucción neutra) | — |
| pause_shake_off | Temblor de cámara: no / Camera shake: off | Fuera de alcance (instrucción neutra) | — |
| look_rec | REC / REC | Ninguna (etiqueta/rótulo; ≤ tope) | — |
| look_cam_label | CAM 2 · CUARTO DE ABAJO / CAM 2 · DOWNSTAIRS | Ninguna (etiqueta/rótulo; ≤ tope) | — |
| round_title_chapter | CAPÍTULO {n} / CHAPTER {n} | Ninguna (etiqueta/rótulo; ≤ tope) | — |
| round_title_line | CAPÍTULO {n}: {sub} / CHAPTER {n}: {sub} | Ninguna (etiqueta/rótulo; ≤ tope) | — |
| round_title_sub_first | EL LOTE 0417 / LOT 0417 | Ninguna | — |
| round_title_sub_01 | INTERESES / INTEREST | Ninguna | — |
| round_title_sub_02 | ARRIBA SE RÍEN / THEY LAUGH UPSTAIRS | Ninguna | — |
| round_title_sub_03 | LA CUOTA BAJA / THE ODDS DROP | Ninguna | — |
| round_title_sub_04 | QUINCE LATAS / FIFTEEN TINS | Ninguna | — |
| round_title_sub_05 | EL SUELO ESCUCHA / THE FLOOR LISTENS | Ninguna | — |
| round_title_sub_06 | LA BOMBILLA NO APUESTA / THE BULB DOESN'T BET | Ninguna | — |
| round_title_sub_07 | DEUDA A PLAZOS / DEBT IN INSTALMENTS | Ninguna | — |
| round_title_sub_08 | CUENTA HASTA OCHO / COUNT TO EIGHT | Ninguna | — |
| round_title_sub_09 | LA CASA INVITA / ON THE HOUSE | Regla 5: «invita» regala | APLICADA: ES «LA CASA PRESTA» / EN «THE HOUSE LENDS» (14/15 car.) |
| round_title_sub_10 | OTRA VEZ ABAJO / DOWN AGAIN | Ninguna | — |
| round_title_sub_11 | SILENCIO, QUE SONDEA / QUIET. PROBING. | Ninguna | — |
| round_title_sub_12 | LAS LATAS NO AVISAN / TINS DON'T WARN YOU | Ninguna | — |
| victory_01 | La casa paga. Poco. / The house pays. Barely. | Ninguna | — |
| victory_02 | Limpio. Arriba, silencio. / Clean. Upstairs, silence. | Ninguna | — |
| victory_03 | Hoy cobras tú. Algo. / You get paid. A little. | Ninguna | — |
| victory_time | Tiempo: {time} / Time: {time} | Ninguna | — |
| chip_received_01 | Chip prestado. Se cobra. / Chip on loan. Billed. | Ninguna | — |
| defeat_01 | Esa lata sí estaba. / That tin was there. | Ninguna | — |
| defeat_02 | Arriba aplauden. / Upstairs, applause. | Ninguna | — |
| defeat_03 | La casa cobra. Otra. / House collects. Again. | Ninguna | — |
| crt_odds_title | ¿SALE? / WALKS OUT? | Ninguna (etiqueta/rótulo; ≤ tope) | — |
| crt_odds_out | SALE  {a} A {b} / OUT  {a} TO {b} | Ninguna | — |
| crt_odds_stays | NO SALE  {a} A {b} / STAYS  {a} TO {b} | Ninguna | — |
| crt_hesitate | EL BICHO DUDA / THE BUG HESITATES | Ninguna | — |
| crt_odds_drop | LA CUOTA BAJA / THE ODDS DROP | Ninguna | — |
| crt_win_big | SALE / OUT | Ninguna | — |
| crt_pay | PAGA {n} FICHAS / PAYS {n} CHIPS | Ninguna | — |
| crt_loss_big | NO SALE / STAYS | Ninguna | — |
| crt_new_odds | CUOTAS NUEVAS / NEW ODDS | Regla 3: palabra «nuevo»/«new» | ES APLICADA: «OTRAS CUOTAS» (12). EN propuesta (no aplicada, alarga): «ODDS CHANGED» (12); la lógica de mecánica no cambia |
| crt_debt_lot | LOTE 0417 / LOT 0417 | Ninguna (etiqueta/rótulo; ≤ tope) | — |
| crt_debt | DEBE {n} / OWES {n} | Ninguna | — |
| crt_debt_pay | PAGA +{n} / PAID +{n} | Ninguna | — |
| crt_debt_interest | INTERESES +{m} / INTEREST +{m} | Ninguna | — |
| crt_debt_charge | REPOSICIÓN DE CARGA +{n} / CHARGE REPLACED +{n} | Ninguna | — |
| crt_no_signal | SIN SEÑAL / NO SIGNAL | Ninguna | — |
| crt_cam | CAM 2 · REC / CAM 2 · REC | Ninguna (etiqueta/rótulo; ≤ tope) | — |
| crt_ticker_01 | SILENCIO DURANTE EL TOC / QUIET DURING THE KNOCK | Ninguna | — |
| crt_ticker_02 | LA CASA NO FÍA / THE HOUSE GIVES NO CREDIT | Ninguna | — |
| crt_ticker_03 | APUESTAS ABIERTAS / BETS ARE OPEN | Ninguna | — |
| crt_ticker_04 | NO SE ADMITEN DEVOLUCIONES / NO REFUNDS | Excepción declarada (26, solo CRT) | — |
| crt_ticker_05 | EMPEÑOS EL REGRESO / EL REGRESO PAWNSHOP | Ninguna | — |
| crt_win_ticker | LA CASA PAGA / THE HOUSE PAYS | Ninguna | — |
| crt_loss_ticker | LA CASA COBRA / THE HOUSE COLLECTS | Ninguna | — |
| crt_ticker_06 | LOTE 0417: SIN DEVOLUCIÓN / LOT 0417: NOT RETURNABLE | Ninguna | — |
| crt_ticker_07 | EL CONTABLE REVISA / THE ACCOUNTANT CHECKS | Ninguna | — |
| crt_ticker_08 | LA DEUDA NO DUERME / DEBT NEVER SLEEPS | Ninguna | — |
| crt_ticker_09 | CUOTA 1 A 4. SIGUE ABAJO / ODDS 1 TO 4. STILL DOWN | Ninguna | — |
| crt_ticker_10 | SE ACEPTAN LATAS VACÍAS / EMPTY TINS ACCEPTED | Ninguna | — |
| crt_ticker_11 | EL BICHO NO ES SOCIO / THE BUG IS NOT A PARTNER | Ninguna | — |
| crt_ticker_12 | INTERESES SIN AVISO / INTEREST WITHOUT NOTICE | Ninguna | — |
| crt_ticker_13 | ARRIBA SE APUESTA FUERTE / UPSTAIRS BETS BIG | Ninguna | — |
| crt_ticker_14 | NADIE PREGUNTA POR 0417 / NOBODY ASKS ABOUT 0417 | Ninguna | — |
| crt_ticker_15 | PAGO A PLAZOS DE POR VIDA / LIFETIME INSTALMENTS | Ninguna | — |
| crt_ticker_16 | LA CASA TAMBIÉN APUESTA / THE HOUSE BETS TOO | Ninguna | — |
| crt_ticker_17 | CUOTAS SUJETAS A CHISPAS / ODDS SUBJECT TO SPARKS | Ninguna | — |
| crt_ticker_18 | ESCALERA: SOLO DE BAJADA / STAIRS: DOWN ONLY | Ninguna | — |
| crt_ticker_19 | EL SÓTANO NO TIENE HORA / THE CELLAR HAS NO CLOCK | Ninguna | — |
| crt_cam_1 | CAM 1 · COMPUERTA · REC / CAM 1 · HATCH · REC | Ninguna (etiqueta/rótulo; ≤ tope) | — |
| crt_cam_2 | CAM 2 · SÓTANO · REC / CAM 2 · CELLAR · REC | Ninguna (etiqueta/rótulo; ≤ tope) | — |
| crt_cam_3 | CAM 3 · CANALETA · REC / CAM 3 · CHANNEL · REC | Ninguna (etiqueta/rótulo; ≤ tope) | — |
| crt_cam_4 | CAM 4 · CAJA · REC / CAM 4 · CASHIER · REC | Ninguna (etiqueta/rótulo; ≤ tope) | — |
| crt_cam_shot7_sub | LOTE 0417 · BAJANDO / LOT 0417 · DESCENDING | Ninguna (etiqueta/rótulo; ≤ tope) | — |
| crt_fail_01 | SEÑAL PERDIDA / SIGNAL LOST | Ninguna (etiqueta/rótulo; ≤ tope) | — |
| crt_fail_02 | FALLO DE CINTA / TAPE FAULT | Ninguna (etiqueta/rótulo; ≤ tope) | — |
| crt_fail_03 | AJUSTE VERTICAL / VERTICAL HOLD | Ninguna (etiqueta/rótulo; ≤ tope) | — |
| crt_fail_04 | CÁMARA SIN RESPUESTA / CAMERA NOT RESPONDING | Ninguna (etiqueta/rótulo; ≤ tope) | — |
| cine_title_card | EL CUARTO DE ABAJO / THE DOWNSTAIRS ROOM | Ninguna (etiqueta/rótulo; ≤ tope) | — |
| cine_before_title | UNA HORA ANTES / ONE HOUR EARLIER | Ninguna (etiqueta/rótulo; ≤ tope) | — |
| cine_before_sub | LA CASA ABRE A LAS OCHO / THE HOUSE OPENS AT EIGHT | Ninguna (etiqueta/rótulo; ≤ tope) | — |
| round_title_sub_flag | LA PRIMERA BALIZA / THE FIRST BEACON | Ninguna | — |
| round_end_chapter | FIN DEL CAPÍTULO {n} / END OF CHAPTER {n} | Ninguna (etiqueta/rótulo; ≤ tope) | — |
| cine_signature | — el Contable / — the Accountant | Ninguna (etiqueta/rótulo; ≤ tope) | — |
| defeat_final | La casa cobra. Vuelve cuando quieras. / The house collects. Come back anytime. | Excepción declarada (cine) | — |

T-313 (cierre crt_new_odds): EN = «REPRICED» (8 car.), aplicado en ui_text.json v2.6. Sin «new», seca, voz de croupier; ES «OTRAS CUOTAS» intacto. Descartado «ODDS CHANGED» (12). Resultado: 99 claves, 0 incumplen. Pendiente: Productor sincroniza game/data (L-011).
