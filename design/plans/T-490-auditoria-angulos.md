# T-490 — Auditoría de ángulos (L-353)

Autor: Kenji (game-designer). Regla: todo ángulo dice nodo, eje, signo y sentido visual. Fuente de verdad de la tapa: `game/scripts/mole/tento_can_scene.gd:43` (`can_lid_open_deg = -6.0`).

## 1. Relación pose base / gesto de la tapa de `can_0417`

| Concepto | Valor | Tipo | Dónde |
|---|---|---|---|
| Pose base (reposo) | tapa abierta **96,9°** (~97°; `prop_check` 95–100°) | absoluto, ya en la geometría del glb | libretas/director-creativo.md T-487 |
| Cerrar la tapa | **+97° sobre X** desde el reposo | absoluto, desde la pose base | libretas/artista-3d.md T-391 |
| Gesto E5 | **−6° en `can_0417_lid.rotation.x`** | **delta** sobre el reposo; negativo = abre más | `tento_can_scene.gd:43`, `:230` |
| Pico del gesto | 96,9° + 6° ≈ **102,9°** de apertura | resultado | — |

Las tres fuentes son coherentes una vez separado absoluto (97°) de delta (−6°). Fórmula del código: `rotation.x = deg_to_rad(can_lid_open_deg) * sin(lu*PI)`, 0,35 s, vuelve al reposo. El «+6» antiguo era el error; `rotation.x` positivo cierra y está prohibido en el gesto.

## 2. Ediciones hechas en `design/specs/` (estado: corregido)

| fichero:línea | texto | problema | corrección | estado |
|---|---|---|---|---|
| T-442-eventos-lata.md:21 (E1) | «balanceo ya existente (4°, 2 oscilaciones)» | sin nodo ni eje | `Can0417`, `rotation.z`, péndulo simétrico ±4°, `rotation.y` = 0 | corregido |
| T-442:24 (E4) | «±3°» | sin eje | `Can0417.rotation.x`, X local, simétrico, sin signo propio | corregido |
| T-442:25 (E5) | «−6° respecto al reposo» | faltaba la relación con los 96,9° | añadida pose base 96,9° absoluta, delta −6°, pico ≈102,9°, cerrar = +97° | corregido |
| T-442:26 (E6) | «−4° (hacia atrás de Tento)» | sentido visual sin eje ni signo en Godot | `Can0417.rotation.x` −4°; X negativo baja el lado −Z; **[A verificar en juego]** que coincida con «hacia atrás de Tento» | corregido, verificación pendiente |
| T-442:71 | «inclina la lata (−4°)» | sin nodo/eje | `Can0417.rotation.x` −4° | corregido |
| T-442:102–103 | «3° de reposo», «tirón de 4°», «cede −6°» | mezcla de signos y ejes | ±3° X, −4° X, balanceo de bajada `rotation.z`; tapa = delta sobre 96,9° | corregido |
| T-442:115 (A5) | «Rotación de `Can0417` en el log» | magnitud ambigua | `abs(Can0417.rotation.x)` | corregido |
| T-003-core.md:107 y :463 | «balanceo de 4° (`chip.hook_sway_deg`)» | sin nodo/eje | nodo del gancho, `rotation.z`, ±4° simétrico | corregido |
| T-003:204 | `flag_throw_wobble_deg` 12, `rest_tilt_deg` 2 | sin nodo/eje/signo | vara, `rotation.z` en el plano de lanzamiento, ±12° con decaimiento; reposo 2° hacia el lado de procedencia | corregido; corregido en T-520: tilt>0 = punta hacia Tento |
| T-003:311, :342 | `_visual.rotation.x < 0` | sin sentido visual | X negativo = torso hacia atrás, hocico sube (malla mirando a −Z) | corregido, superada por T-499/T-501 (signos medidos: anticipación X+ = torso atrás/hocico arriba; latigazo X− = torso delante/hocico abajo) |
| T-003:524, :526 | `bulb_sway_deg`, `bulb_sway_defeat_deg` | sin nodo/eje | nodo bombilla, `rotation.z`, péndulo simétrico | corregido |
| T-003:701 | `pitch_min/max_deg` 10/50 | sin sentido | elevación sobre el suelo; más grados = más cenital | corregido |
| T-003:729 | `defeat_cam_pitch_deg` 38 «Inclinación fija» | sin sentido | misma convención de elevación | corregido |
| T-003:1663 | «inclinación de ±8° hacia la aceleración» | sin nodo/eje/signo | visual, X local; acelerar = torso adelante (X+), frenar = atrás (X−) | corregido, superada por T-499/T-501 (signos medidos: acelerar X−, frenar X+; ojo: el código no implementa esta inclinación, T-503) |
| T-003 (43°/26°/5° de palos) | ángulos **desde el suelo** | correctos, pero chocan con art/plans T-037.A14 (desde la vertical) | convención del diseño = **desde el suelo**; ver §3 | **superada por T-507** |
| T-003:69, :71, :390, :856–857 (T-507) | «43° / 26° / 5° del suelo» | `tento_v31_A14_gestures.py` (l.56, 469, 1318) los mide desde la **vertical**; el juego es la referencia | T-003 stick: referencia vertical, T-507. `probe_stick_deg` 43° (47° suelo), `flag_stick_deg` 26° (64° suelo), `flag_clip_stick_deg` 5° (85° suelo); valores sin cambio | corregido |
| T-003:597 (T-511) | «tronco inclinado 6–10° hacia la pierna buena» sin referencia | añadido «desde la vertical», roll lateral hacia la derecha; confirmado por `tento_v31_B1_geo.py:6` («trunk leaning right 8deg»; solo confirma 8°, no el rango 6–10) | corregido |
| T-003:590 (T-511) | «pie girado 10° hacia dentro» | sin nodo/eje/referencia; no hay script que lo mida | — | sin verificar |
| T-037.A14dd-mastil-plantado.md:28 (T-511) | «el mástil se inclina 6° hacia el lado contrario a la cámara» | sin referencia ni eje; ningún script/gd lo mide (A14kk:59 fija `flag_mast.tilt_deg` = 0,0, lo contradice) | T-514: valor único `mole.flag_throw_rest_tilt_deg` 2° desde la vertical (88° desde el suelo), eje horizontal ⟂ al tiro, punta hacia Tento; 6° de A14dd y `flag_mast.tilt_deg` 0,0 marcados obsoletos (la clave no la lee ningún script) | corregido (T-514); signo del código pendiente de ingeniería |
| orox.md:33, T-049-cine.md:21 (T-511) | cabeza 15–20°, tampón 1–2° | narrativa, sin sentido ni eje | — | sin verificar |
| orox_v3_eyes.md:113, :293 | grados de matiz (hue) | no son rotaciones | — | sin cambio |

Nota: T-003:1264 (`rotation.y = −deg_to_rad(ángulo_visual)`), :1463 (yaw horario desde el norte) y :1490 ya cumplen la regla.

## 3. Correcciones para `art/plans/` (para el director-creativo; no editadas por mí)

| fichero:línea | problema | corrección propuesta |
|---|---|---|
| T-465-integracion-can_0417.md:64–66, 85, 104 | tapa con «+6» o sin eje/signo | Escribir «`can_0417_lid.rotation.x` = −6° (delta sobre la pose base 96,9°; negativo abre más; positivo cierra, prohibido)» |
| T-471-verificacion-can_0417.md:30, 38 | «abre hacia fuera» sin eje | Sustituir por «abre más: rotation.x negativo, pico ≈102,9°» |
| T-021-A12a-eleccion-clips.md:16, 70, 75, 76 | ángulos de clip sin nodo/eje/sentido | Añadir hueso/nodo, eje local, signo y sentido (sube/baja) a cada ángulo |
| T-037.A14-gestos-v31.md:28–34, 51–57, 60, 169, 172 | ángulos de sonda (55–65°) y bandera (40–50°) medidos **desde la vertical**; el diseño (T-003) los mide **desde el suelo** (sonda 43°, bandera 26°, clip 5°) | Declarar la referencia en cada cifra y convertir: desde la vertical = 90° − desde el suelo. ~~Unificar a «desde el suelo»~~ **obsoleta (T-507: la convención vigente es desde la vertical)**; comprobar si 55–65° vertical (= 25–35° suelo) contradice los 43° de T-003 |
| T-037.A14ee-flag-v5.md:12, 21–24, 34, 51–52, 66, 105 | mismo conflicto vertical/suelo; ángulos sin hueso/eje | Misma regla: referencia explícita + hueso + eje + signo |
| T-037.A6v3-cojera.md:59–71, 76, 91–93, 163–165, 175, 307–309 | roll/pitch/hike sin sentido visual ni signo | Para cada valor: hueso, eje local, signo, sentido (cadera sube/baja, pie hacia dentro/fuera) |

## 4. Aceptación

- `design/specs/`: 0 ángulos ambiguos tras las ediciones. Pendiente de verificación en juego solo el sentido visual de E6 (−4°), marcado **[A verificar en juego]**.
- Lista de `art/plans/` entregada (§3). Recibe: director-creativo.

## Resultado T-499

Medido en Godot 4.8 `--headless` (script suelto, `Basis` real, sin editor). Fórmula de arranque de la lata: `rotation.y = atan2(-f.x, -f.z)`, con `f` = hacia donde mira Tento.

| punto | esperado | medido | ok/cambiado |
|---|---|---|---|
| E6: −Z local de la lata | apunta en el sentido en que mira Tento (`f`) | −Z local = `f` con f=(0,0,−1) y f=(1,0,0) | ok |
| E6: `Can0417.rotation.x` = −4° | el lado −Z baja; la parte alta se inclina hacia −Z, es decir, se aleja de Tento hacia el fondo de la escena | dirección de la boca (0; 0,9976; −0,0698): +0,0698 en `f`, 0 en lateral | ok, sin cambio de signo. Matiz: «hacia atrás de Tento» se cumple como «se aleja de Tento, hacia el fondo»; si se quisiera hacia Tento (+Z), el signo sería +. |
| T-003:311/:342: malla mirando a −Z | `rotation.x` < 0 = torso hacia atrás, hocico sube | −Z confirmado (ARCHITECTURE.md:106, Model girado 180°). Con −10°: la vertical va a (0; 0,985; −0,174) y la dirección frontal a (0; −0,174; −0,985): el torso se inclina HACIA DELANTE y el hocico BAJA | **no coincide** con la spec (signo invertido) (2026-12-18, T-533: corregido en T-501/T-502; prueba: spec T-003:311/:342 con X+ = atrás y `mole.gd` `_step_lean`: anticipación `lean = +flag_throw_lean_back_deg…`, recoil `-flag_throw_lean_forward_deg…`) |
| T-003:1663: ±8° con la aceleración | acelerar = X+ (torso delante), frenar = X− | con +10° la vertical va a (0; 0,985; +0,174): el torso se inclina hacia ATRÁS. Acelerar = X− | **no coincide** con la spec (signo invertido) (2026-12-18, T-533: corregido en T-501 la spec y en T-505 el código; prueba: `_step_accel_lean`: `deg = -raw * accel_lean_gain_deg_per_mps2`, acelerar raw>0 da X−) |

Consecuencias, sin tocar la spec ni mole.gd (fuera del alcance de T-499):
- `mole.gd:1062` (`lean = -flag_throw_lean_back_deg…`) inclina hacia delante en la anticipación y hacia atrás en el latigazo. Está invertido respecto a la intención del comentario («se echa atrás»). (2026-12-18, T-533: corregido en T-502; prueba: `_step_lean` usa `lean = _ftf("flag_throw_lean_back_deg") * smoothstep(…)` positivo en anticipación y `-_ftf("flag_throw_lean_forward_deg")…` en recoil; ya no existe `lean = -flag_throw_lean_back_deg`; la línea 1062 es ahora ~1095)
- La spec T-003 :311, :342 y :1663 debe invertir el sentido: con la malla a −Z, X+ = torso/hocico hacia atrás/arriba, X− = torso hacia delante/hocico abajo.
- Propuesta para el game-designer y el CEO: decidir si se corrige `mole.gd:1062` (invertir los dos signos) y la spec. (2026-12-18, T-533: resuelto, spec en T-501 y código en T-502)

## Resultado T-501

T-003 :311, :342 y :1663 corregidos (X+ = torso atrás/hocico arriba; X− = delante/abajo; acelerar X−, frenar X+; anticipación del lanzamiento X+, D-070 A); E6 (`Can0417.rotation.x` −4°, la boca baja por −Z y se aleja de Tento hacia el fondo) se mantiene como estaba, la intención de E6 era «se aleja de Tento», sin cambio de signo.

## T-533 — arreglos propuestos

Ninguno. Los tres hallazgos (l.68, l.69, l.72) están corregidos en el código actual (T-502 anticipación/recoil, T-505 aceleración); ver anotaciones en línea. Sin mini-spec ni test nuevo: los signos ya los cubre `test_t505_accel_lean.gd` (6/6). Residual no cubierto por este plan: el signo del mástil plantado lo cerró T-520.
