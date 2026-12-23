extends Node
## Autoload «Events»: bus de señales globales. Solo declara señales; no tiene estado.
##
## Nombres y parámetros = tabla de eventos de la spec T-003 §13 (vinculantes: audio,
## animación y VFX se enganchan a ellos). No se renombran sin cambiar antes la spec.
## Quién emite cada una: ARCHITECTURE.md §5. Solo emite el dueño; los demás escuchan.
## Celdas: Vector2i(col, row).

@warning_ignore_start("unused_signal")

# --- Partida (emisor: GameState) ----------------------------------------------
## #1 Al arrancar y en cada reinicio. Todos vuelven a su estado inicial sin animación.
signal board_reset
## #7 Justo después de mines_placed: arranca el cronómetro.
signal timer_started
## #13 Cambia el número de banderas. value = minas − banderas (puede ser negativo).
signal mine_counter_changed(value: int)
## #16 Justo después de mine_exploded.
signal game_lost(cell: Vector2i)
## #18 Se abren todas las seguras. time_s = tiempo final.
signal game_won(time_s: float)
## T-273.4b: la linea del chip ya consumida (sale una sola vez, al encajar el chip); el HUD la añade al panel.
signal chip_line_ready(line: String)
## #22
signal game_paused
signal game_resumed

# --- v2 (emisor: GameState) -----------------------------------------------------
# Los emiten los setters GameState.set_looking(), set_blackout() y set_camera_shake()
# (M1/M2 de T-037). Nadie más emite estas señales: Main y CameraRig solo llaman al setter.
## Spec 2.0 V.6: entra (true) o sale (false) de la vista «Mirar». Audio: zumbido de CRT; HUD: «REC».
signal look_view_changed(active: bool)
## Spec 2.0 V.8: el negro de la derrota empieza (true) o se quita (false, al volver la imagen o con R).
signal defeat_blackout_changed(active: bool)
## T-274: fogonazo blanco de la derrota (0.1 s). Solo lo emite GameState.set_defeat_flash.
signal defeat_flash_changed(active: bool)
## Spec 2.0 V.5: interruptor del temblor de cámara (T en la pausa).
signal camera_shake_toggled(enabled: bool)
## T-341 (D-034 a): ajuste «Pulso de los ojos» de Orox (O en la pausa). Emisor: GameState.set_eye_pulse().
signal eye_pulse_toggled(enabled: bool)
## T-049i: entra (true) o sale (false) una secuencia de cine. Mientras dura, Tento, la cámara y R no
## responden y el HUD se oculta. Emisor: GameState.set_cine().
signal cine_state_changed(active: bool)
## T-049i (T4): empieza una ronda que no es la primera de la sesión. Emisor: GameState.new_round().
signal round_card_requested(round_index: int)

# --- Reinicio mantenido (emisor: Main) ------------------------------------------
## #20 Cada frame mientras se mantiene R en READY/PLAYING. 0..1.
signal restart_hold_progress(ratio: float)
## #21 Se suelta R antes de tiempo, se pausa o termina la partida.
signal restart_hold_cancelled

# --- Topo (emisor: Mole) --------------------------------------------------------
## #2 Cambia la losa objetivo o desaparece (has_target = false).
signal target_changed(cell: Vector2i, has_target: bool)
## #3 Cada apoyo de pie: marcas step_l/step_r del clip dominante (MoleAnimator) o respaldo por distancia.
signal footstep(kind: StringName)
## T-045h: estado de la máquina de animación de Tento fuera del cine (victory_loop, defeat_loop, Locomotion…). Emisor: Mole. Oyente: Audio.
signal mole_anim_state(state: StringName)
## T-037.A14r: marca de un clip de fin de partida (victory_hit) en su frame de board.json. Emisor: MoleAnimatorTree. Oyente: Audio. Mole no interviene.
signal mole_marker(marker: StringName)
## #4 Se pulsa sondear con objetivo COVERED.
signal probe_started(cell: Vector2i)
## T-378: la cuota de la casa da un paso por duda (sin sondear en PLAYING). Emisor: CrtScreens. Oyente: Audio.
signal hesitated
## #10 Se pulsa bandera con objetivo COVERED (placing = true) o FLAGGED (false).
signal flag_started(cell: Vector2i, placing: bool)
## #14 Sondear en OPEN/FLAGGED o bandera en OPEN. action = &"probe" o &"flag".
signal action_blocked(cell: Vector2i, action: StringName)

# --- Tablero (emisor: Board) ----------------------------------------------------
## #5 Impacto de la vara (lógica).
signal tile_probed(cell: Vector2i)
## #6 Primer sondeo válido, antes de abrir.
signal mines_placed(first_cell: Vector2i)
## #8 Presentación: empieza a abrirse un anillo de la cascada.
signal ring_opened(ring: int, cells: Array[Vector2i])
## #9 Presentación: cada losa al empezar a abrirse.
signal tile_opened(cell: Vector2i, number: int)
## #11 auto = true para las autobanderas de la victoria (presentación).
signal flag_placed(cell: Vector2i, auto: bool)
## #12 by_cascade = true si la quitó una cascada (presentación, en su anillo).
signal flag_removed(cell: Vector2i, by_cascade: bool)
## #15 Impacto sobre una mina.
signal mine_exploded(cell: Vector2i)
## #17 Presentación: 0,5 s tras la derrota.
signal loss_revealed(mine_cells: Array[Vector2i], wrong_flag_cells: Array[Vector2i])

# --- HUD (emisor: Hud) ----------------------------------------------------------
## #19 Panel de victoria o derrota visible.
signal result_panel_shown(won: bool)

# --- Extra de ingeniería (no está en la spec) ---------------------------------
## Emisor: CameraRig. Cuadrante de la cámara (0 N, 1 E, 2 S, 3 O) para girar los glifos.
signal camera_quadrant_changed(quadrant: int)

@warning_ignore_restore("unused_signal")
