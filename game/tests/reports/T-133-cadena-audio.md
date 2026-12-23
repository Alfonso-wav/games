# T-133 — Cadena de audio en partida (sin tocar nada)

- Autor: Fernando (gameplay-programmer). Solo lectura: `audio.gd`, `room_audio.gd`, `tile.gd`, `typewriter_label.gd`, `round_end_card.gd`, `cine_audio_pool.gd`, `board.json`, `cine_shots.json`, `default_bus_layout.tres`. Sin editor.
- Fórmula: efectivo (LUFS) = LUFS fichero (T-126) + bus dB + volume_db del player + atenuación 3D. `*` = LUFS por RMS (fichero < 0,4 s, indicativo).
- Buses (`default_bus_layout.tres`): Master 0 (sin entrada, sin limitador), Music 0, SFX 0, UI 0, Ambience 0, AmbientPressure −3 (+ paso bajo 600–12000 Hz según presión). Ningún bus compensa nada.
- Atenuación 3D: solo 3 players son AudioStreamPlayer3D (neon_buzz, crt_hum, neon_flicker de losa). Ninguno fija unit_size (10 por defecto) ni attenuation: modelo inverso. Estimo −3 dB a 3–5 m (Godot ~ 1/(1+d/unit_size)); es estimación. El resto son AudioStreamPlayer 2D: 0 dB de atenuación.
- Umbrales: INAUDIBLE < −24 efectivo; flojo −24 a −20; alto: SFX > −9, fondos > −14. Sin duck (los de pausa/derrota/victoria restan 6–8 dB solo a la música).
- Los `*_db` de `audio.gd` y los de board.json (T-073) se fijaron para ficheros que entonces eran más fuertes; T-094c/T-126 los dejó 15–25 dB más bajos. Los offsets quedaron obsoletos y se suman a un fichero ya bajo.

## Hallazgo principal

La música está en −17 efectivos (0 dB de bus, sin duck en juego). Casi todo lo demás queda entre −22 y −41. Pasos −29 a −34, férula −36 a −38, ambiente de sala −41, zumbido neón −40, capas de presión −32 a −37, acúfeno de derrota −33. La música tapa 10–25 dB por encima del resto: por eso «no se oye el juego». Un solo sonido está en banda (mine_explosion −15). Ninguno queda alto.

## Tabla

| sonido | fichero LUFS | bus | volume_db | atenuación 3D est. | efectivo | veredicto | origen del volume_db |
|---|---|---|---|---|---|---|---|
| music_field_loop | -17 | Music 0 | 0 | 0 | -17 | ok | Music player, sin duck |
| footstep_good_01 | -25.6 | SFX 0 | -6 | 0 | -31.6 | INAUDIBLE | step_good_db |
| footstep_good_02 | -23.4 | SFX 0 | -6 | 0 | -29.4 | INAUDIBLE | step_good_db |
| footstep_good_03 | -28.4 | SFX 0 | -6 | 0 | -34.4 | INAUDIBLE | step_good_db |
| footstep_bad_01 | -20.8* | SFX 0 | -6 | 0 | -26.8 | INAUDIBLE | step_bad_db |
| footstep_bad_02 | -27.5 | SFX 0 | -6 | 0 | -33.5 | INAUDIBLE | step_bad_db |
| footstep_bad_03 | -23.8 | SFX 0 | -6 | 0 | -29.8 | INAUDIBLE | step_bad_db |
| footstep_drag_01 | -18.3 | SFX 0 | -14 | 0 | -32.3 | INAUDIBLE | step_drag_db |
| footstep_drag_02 | -14.5 | SFX 0 | -14 | 0 | -28.5 | INAUDIBLE | step_drag_db |
| footstep_drag_03 | -19.1 | SFX 0 | -14 | 0 | -33.1 | INAUDIBLE | step_drag_db |
| cane_strike_01 | -21.2 | SFX 0 | -9 | 0 | -30.2 | INAUDIBLE | cane_db |
| cane_strike_02 | -18.6 | SFX 0 | -9 | 0 | -27.6 | INAUDIBLE | cane_db |
| cane_strike_03 | -20.6 | SFX 0 | -9 | 0 | -29.6 | INAUDIBLE | cane_db |
| cane_slam_01 | -21.3 | SFX 0 | -6 | 0 | -27.3 | INAUDIBLE | victory_hit_dbs[0] |
| cane_slam_02 | -20.2 | SFX 0 | -3 | 0 | -23.2 | flojo | victory_hit_dbs[1] |
| splint_creak_01 | -23.4 | SFX 0 | -14.5 | 0 | -37.9 | INAUDIBLE | step_splint_db |
| splint_creak_02 | -21.7 | SFX 0 | -14.5 | 0 | -36.2 | INAUDIBLE | step_splint_db |
| splint_creak_03 | -23.3 | SFX 0 | -14.5 | 0 | -37.8 | INAUDIBLE | step_splint_db |
| selector_flicker_01 | -22.7* | SFX 0 | -4 | 0 | -26.7 | INAUDIBLE | flicker_db |
| selector_flicker_02 | -23.7* | SFX 0 | -4 | 0 | -27.7 | INAUDIBLE | flicker_db |
| selector_flicker_03 | -22.4* | SFX 0 | -4 | 0 | -26.4 | INAUDIBLE | flicker_db |
| probe_tap | -18.8* | SFX 0 | -3 | 0 | -21.8 | flojo | probe_hit_db |
| tile_reveal | -18.3 | SFX 0 | -4 | 0 | -22.3 | flojo | tile_open_db |
| cascade_reveal | -27.8 | SFX 0 | 0 | 0 | -27.8 | INAUDIBLE | player por defecto |
| flag_plant | -24.4 | SFX 0 | 0 | 0 | -24.4 | INAUDIBLE | player por defecto |
| flag_remove | -24.1* | SFX 0 | 0 | 0 | -24.1 | INAUDIBLE | player por defecto (en cascada -6) |
| blocked_tap | -17.5* | SFX 0 | 0 | 0 | -17.5 | ok | player por defecto |
| mine_explosion | -15 | SFX 0 | 0 | 0 | -15 | ok | player por defecto |
| win_jingle | -15.9 | SFX 0 | 0 | 0 | -15.9 | ok | sting_win_db |
| lose_sting | -17.2 | SFX 0 | -2 | 0 | -19.2 | ok | sting_lose_db |
| ui_click | -26.7* | UI 0 | 0 | 0 | -26.7 | INAUDIBLE | pausa; ALWAYS |
| tento_pant_loop | -23 | SFX 0 | -6 | 0 | -29 | INAUDIBLE | pant_db |
| tento_cough_01 | -15.3 | SFX 0 | -12 | 0 | -27.3 | INAUDIBLE | cough_db (fuera del cine) |
| tento_cough_03 | -16.8 | SFX 0 | -12 | 0 | -28.8 | INAUDIBLE | cough_db (fuera del cine) |
| mast_extend | -28.9 | SFX 0 | 0 | 0 | -28.9 | INAUDIBLE | mast_sfx_db |
| mast_banner | -16.8 | SFX 0 | -10 | 0 | -26.8 | INAUDIBLE | mast_sfx_db |
| mast_plant_neon | -23.9 | SFX 0 | 0 | 0 | -23.9 | flojo | mast_sfx_db (variante neon, por defecto) |
| mast_unflag_neon | -20.6 | SFX 0 | -3 | 0 | -23.6 | flojo | mast_sfx_db (variante neon, por defecto) |
| mast_plant | -23.2 | SFX 0 | 0 | 0 | -23.2 | flojo | solo si mast_sfx_neon=false |
| mast_unflag | -22.7 | SFX 0 | -3 | 0 | -25.7 | INAUDIBLE | solo si mast_sfx_neon=false |
| neon_flicker | -27.3 | SFX 0 | -6 | -3 | -36.3 | INAUDIBLE | tile.gd dissolve_sound_db, AudioStreamPlayer3D unit_size 10 |
| typewriter_key_short_01 | -19* | SFX 0 | -10 | 0 | -29 | INAUDIBLE | typewriter_label sfx_volume_db |
| typewriter_key_short_02 | -20.1* | SFX 0 | -10 | 0 | -30.1 | INAUDIBLE | idem |
| typewriter_key_short_03 | -21.6* | SFX 0 | -10 | 0 | -31.6 | INAUDIBLE | idem |
| typewriter_key_short_04 | -19.3* | SFX 0 | -10 | 0 | -29.3 | INAUDIBLE | idem |
| typewriter_return | -20.8 | SFX 0 | -10 | 0 | -30.8 | INAUDIBLE | idem |
| stamp_house_01 | -23.7 | SFX 0 | -6 | 0 | -29.7 | INAUDIBLE | round_end_card sfx_volume_db (en cine: -5) |
| stamp_house_02 | -22.2 | SFX 0 | -6 | 0 | -28.2 | INAUDIBLE | idem |
| pencil_sign | -17.3 | SFX 0 | -6 | 0 | -23.3 | flojo | idem (en cine: -5) |
| room_ambience | -23.4 | Ambience 0 | -18 | 0 | -41.4 | INAUDIBLE | room_audio room_ambience_db |
| neon_buzz_loop | -17.6 | Ambience 0 | -19 | -3 | -39.6 | INAUDIBLE | AudioStreamPlayer3D max 8 m |
| crt_hum_loop | -21.6 | Ambience 0 | -14 | -3 | -38.6 | INAUDIBLE | AudioStreamPlayer3D max 6 m (en cine: SFX -5) |
| amb_pressure_l0_room | -26 | AmbientPressure -3 | -8 | 0 | -37 | INAUDIBLE | level_db l0, siempre; + paso bajo 600-12000 Hz |
| amb_pressure_l1_drone | -16.4 | AmbientPressure -3 | -13 | 0 | -32.4 | INAUDIBLE | level_db l1 a pressure>=0.45 |
| amb_pressure_l2_pulse | -18.6 | AmbientPressure -3 | -12 | 0 | -33.6 | INAUDIBLE | level_db l2 a pressure>=0.65 |
| amb_pressure_l3_strain | -18.3 | AmbientPressure -3 | -11 | 0 | -32.3 | INAUDIBLE | level_db l3 a pressure>=0.9 |
| tinnitus_loss | -9.2 | SFX 0 | -24 | 0 | -33.2 | INAUDIBLE | partida: tinnitus_db (fuera del cine); cine/tarjeta: -14 |
| hinge_rust | -17.6 | SFX 0 | -5 | 0 | -22.6 | flojo | cine pool default |
| cam_beep_01 | -18.5 | SFX 0 | -5 | 0 | -23.5 | flojo | cine pool default |
| cam_beep_02 | -17.5 | SFX 0 | -5 | 0 | -22.5 | flojo | cine pool default |
| chapter_cut_01 | -19.9 | SFX 0 | -5 | 0 | -24.9 | INAUDIBLE | cine pool default |
| chapter_cut_02 | -20.8 | SFX 0 | -5 | 0 | -25.8 | INAUDIBLE | cine pool default |
| coin_wet_tile | -28.4 | SFX 0 | -5 | 0 | -33.4 | INAUDIBLE | cine pool default |
| crt_power_on | -26.3 | SFX 0 | -5 | 0 | -31.3 | INAUDIBLE | cine pool default |
| defeat_drain | -18.9 | SFX 0 | -5 | 0 | -23.9 | flojo | cine pool default |
| relay_click | -19.3 | SFX 0 | -5 | 0 | -24.3 | INAUDIBLE | cine pool default |
| hatch_slam | -17.5 | SFX 0 | -5 | 0 | -22.5 | flojo | cine pool default |
| tento_breath_01 | -15.4 | SFX 0 | -10 | 0 | -25.4 | INAUDIBLE | cine sfx_level_db |
| tento_breath_02 | -17.3 | SFX 0 | -10 | 0 | -27.3 | INAUDIBLE | cine sfx_level_db |
| tento_cough_02 | -19.8* | SFX 0 | -12 | 0 | -31.8 | INAUDIBLE | cine sfx_level_db |
| crowd_murmur_loop | -30.4 | SFX 0 | -10 | 0 | -40.4 | INAUDIBLE | cine loop level_db (plano 6: -16) |
| footstep_dirt_01 | -27.3 | SFX 0 | 0 | 0 | -27.3 | inactivo | fallback _footstep; no suena (todas las marcas tienen familia) |
| footstep_dirt_02 | -26.5 | SFX 0 | 0 | 0 | -26.5 | INAUDIBLE | idem |
| footstep_dirt_03 | -29.2 | SFX 0 | 0 | 0 | -29.2 | INAUDIBLE | idem |
| cane_strike_soft_01 | -29.2 | SFX 0 | n/a | n/a | n/a | sin cablear | sin cablear |
| cane_strike_soft_02 | -27 | SFX 0 | n/a | n/a | n/a | sin cablear | sin cablear |
| cane_strike_soft_03 | -27 | SFX 0 | n/a | n/a | n/a | sin cablear | sin cablear |
| ear_ring | -11.3 | SFX 0 | n/a | n/a | n/a | sin cablear | sin cablear |
| target_tick | -22.3* | SFX 0 | -10 | 0 | -32.3 | inactivo | target_tick_db; desactivado (target_tick_enabled=false) |

Sin cablear / inactivos: cane_strike_soft_01..03, ear_ring (sin llamada en código ni datos); footstep_dirt_01..03 (solo si llega una marca sin familia: no ocurre); typewriter_key_01..04 (el label usa `typewriter_key_short_*`); target_tick (target_tick_enabled=false). Los tres cane_strike_soft y ear_ring están en el listado T-126 de 83 pero no suenan nunca.

## Resumen de veredictos

- INAUDIBLE (< −24): 56 sonidos de partida y cine (todos los pasos, férula, bastón, cascade, ui_click, flag, mástil, teclas, sellos, ambiente, neón, capas de presión, acúfeno, cine: chapter_cut, breath, cough, murmullo, coin, crt_power_on).
- Flojo (−24 a −20): probe_tap −21.8, tile_reveal −22.3, hinge_rust, cam_beep, hatch_slam, defeat_drain, relay_click, cane_slam_02, pencil_sign, mast_plant/unflag_neon (limite).
- En banda: mine_explosion −15, win_jingle −15.9, lose_sting −19.2, music −17.
- Altos: ninguno en partida. tinnitus_loss −9.2 LUFS de fichero (T-126 «alto») queda en −33 por el −24 de código: bajarlo en fichero sin tocar el código lo deja mudo.

## Corrección propuesta

### A. Arreglar en código/datos (bus o volume_db) — Gameplay, sin tocar ficheros

Hotfix A1 (reversible, sin esperar a T-134), todo en `game/default_bus_layout.tres`:
1. Master (bus 0): añadir AudioEffectHardLimiter (ceiling −1 dB). Sin él, subir ganancia sobre ficheros con TP −1 recorta.
2. Music: −7 dB (−17 → −24).
3. SFX: +9 dB (pasos −31.6 → −22.6; cascade −27.8 → −18.8; cane_strike −30 → −21; mina −15 → −6 con limitador; sting_win −15.9 → −6.9).
4. UI: +9 dB (ui_click −26.7 → −17.7). Ambience +9 (room −41 → −32, crt/neón ~ −30). AmbientPressure −3 → +6 (capas −37..−32 → −28..−23).
5. Revisar mine_explosion/win_jingle tras A1: con +9 quedan sobre −9; bajar sus volume_db (`audio.gd`: sting_win_db 0 → −6, player MineExplosion → −6).
Estimado tras A1: pasos −22 a −26, ambiente −30 a −32, música −24. El techo es el limitador: los picos se aplastan un poco.

A2 (tras T-134 nivelar ficheros, rehacer offsets): con SFX a −16.5 LUFS, `volume_db = efectivo_objetivo − LUFS_nuevo`. Objetivos propuestos: golpes/stings/mina −15; pasos good/bad −20; drag −22; bastón −18; ui/flags/probe/tile −18; férula −26; flicker −24; teclas −24; tos −20, respiración −22, jadeo −26; ambiente sala −30; neón/CRT −32 (ya con 3D); capas de presión l0 −30 y l1–l3 −26; música −22; acúfeno −22. En el código: `step_good_db`/`step_bad_db` −6 → −3.5, `step_drag_db` −14 → −5.5, `cane_db` −9 → −1.5, `step_splint_db` −14.5 → −9.5, `flicker_db` −4 → −7.5, `tinnitus_db` −24 → −5.5, `pant_db` −6 → −9.5 (valores aproximados, con ficheros en banda; recalcular con la medida real de T-134).
A3: `cine_shots.json` sfx_level_db: añadir entradas para chapter_cut, cam_beep, hatch_slam, coin_wet_tile, crt_power_on, defeat_drain, relay_click (hoy caen en el −5 por defecto del pool) cuando se nivelen.
A4: `AudioStreamPlayer3D`: fijar `unit_size` en neon/CRT/losa si se quiere atenuación predecible (10 por defecto es muy suave; con max_distance 6–8 m hay corte seco).
A5: `typewriter_label.gd` `sfx_volume_db` −10 y `round_end_card.gd` −6: son offsets sobre ficheros bajos; recalcular en A2.

### B. Arreglar en fichero — sound-designer (T-134)

Lista T-126 aplicable (subir a −16.5 LUFS con `alimiter`, medir OGG después): pasos good/bad/drag, cane_strike y cane_slam, splint_creak, selector_flicker, neon_flicker, cascade_reveal, coin_wet_tile, crt_power_on, flag_plant/remove, mast_*, typewriter_key_short_* y typewriter_return, ui_click, probe_tap, tile_reveal, stamp_house, tento_pant/cough, chapter_cut, cam_beep, relay_click, defeat_drain; fondo (−20,5): room_ambience, amb_pressure_l0, crowd_murmur.
Orden recomendado por impacto en partida: 1) pasos y férula, 2) cascade/tile/probe/flag, 3) ambiente y capas, 4) cine.
No tocar aún: tinnitus_loss y ear_ring (ver arriba) hasta decidir con el código; neon_buzz_loop −17.6 y amb_pressure_l1_drone −16.4 «altos» en fichero: en partida están a −39 y −32, no hay que bajarlos.
Sin llamada: cane_strike_soft_*, ear_ring, footstep_dirt_*, typewriter_key_01..04, target_tick (no gastar tiempo en nivelarlos).
Decidir música: la libreta fija −16, T-126 −18 a −23. A1 la deja en −24 efectivos; mi propuesta es −22.

### Riesgos

- Subir bus sin limitador clipea (TP medido −1.0 a −2.0).
- El ducking de música (−6/−8) sigue relativo al nivel nuevo, sin cambio.
- La atenuación 3D es estimación; no he medido en partida (editor ocupado). Un test con Godot puede leer `AudioServer.get_bus_peak_volume_left_db` en vivo para confirmar.

## Tras T-135

Aplicado A1 (Fernando, sin editor): `default_bus_layout.tres` con Master + AudioEffectHardLimiter (techo −1 dB), Music −7, SFX/UI/Ambience +9, AmbientPressure −3 → +6. `audio.gd`: `sting_win_db` 0 → −6; player MineExplosion −6 (antes 0). Efectivo = valor de la tabla + delta de bus + delta de player.

| sonido | antes | ahora | veredicto |
|---|---|---|---|
| música | −17 | −24 | ok (sin duck; banda −22 a −24) |
| pasos good/bad (6 ficheros) | −27 a −34 | −18 a −25 | ok / límite en 2 (good_03 −25.4) |
| pasos drag | −28.5 a −33 | −19.5 a −24 | ok |
| ambiente sala | −41.4 | −32.4 | audible, fondo |
| neón / CRT (3D) | −39.6 / −38.6 | −30.6 / −29.6 | audible, fondo |
| capas presión l0 / l1 / l2 / l3 | −37 / −32.4 / −33.6 / −32.3 | −28 / −23.4 / −24.6 / −23.3 | audible; l2 al límite |
| mine_explosion | −15 | −12 | ok (limitador −1 dB) |
| win_jingle | −15.9 | −12.9 | ok |
| lose_sting | −19.2 | −10.2 | alto-medio: no tocado (fuera de encargo); bajar `sting_lose_db` ~4 dB si molesta |

Notas: la música queda 0–10 dB sobre los pasos y 4–8 sobre ambiente (antes 10–25). Los pasos más flojos rozan −25: A2 (T-134) los nivela. Cálculo, no medido en partida.
