# T-021.A13 fase 6 — Exportación de las animaciones finales de Tento v2

Autora: Miriam (tech-artist). Entrega para A14 (ingeniería, `AnimationTree`) y A15 (revisión en movimiento).

## 1. Fichero

- **Nombre usado: `game/assets/models/characters/mole_v2_rig.glb`** (reexportado encima). Es el que referencian `scenes/mole/mole.tscn`, `scenes/tests/rig_check.gd` y `tests/mole/test_mole.gd`. **No existe `mole_v2.glb`** (se evitó el duplicado).
- Fuente: `art/source/3d/characters/mole_v2_anim.blend`, sin guardar (se reabrió tras exportar para descartar los cambios en memoria). Script: `tools/lib/blender/export_rig_glb.py` (`export_rig`), llamada de exportación separada de la de apertura (L-023). 930 188 bytes, 31 huesos, 12 acciones.
- `mole_v2_rig.glb.import` reescrito: las ~256 ranuras de slice vacías por clip se sustituyen por una definición compacta (`slice_1` solo en los bucles). Materiales externos intactos.
- Reimportado desde el editor con el juego parado (L-068). Caché `.godot/imported/mole_v2_rig.glb-*.scn` posterior al glb. `freshness.py`: 0 desfasados. El comprobador de caché de T-035 no existe aún: se comprobó por fechas y leyendo los clips en el juego.
- Errores de la reimportación: «Animation not found: .» ×5 (conocido, inofensivo, L-037) y «Animation name "victory"/"defeat" already exists in library» ×2. Las dos librerías finales traen los 12 clips completos, así que no se pierde nada. Revisar en A14 si vuelve a salir tras una reimportación limpia (posible choque con los nombres `victory_loop`/`defeat_loop`).

## 2. Frame duplicado en los bucles: decisión

En `idle`, `victory_loop` y `defeat_loop` el último frame de Blender es igual al primero (diferencia máxima 0,0000 medida). Se **exporta sin el frame duplicado**: `idle` 0–89, `victory_loop` 0–59, `defeat_loop` 0–59. `walk` (0–17) y `run` (0–9) ya son ciclos de N frames con el último distinto del primero (diferencia 0,137 y 0,417 entre f0 y el último): se exportan tal cual.

Motivo: Godot interpola del último frame al primero al cerrar el bucle. Si el glb trajera el duplicado, esa pose saldría dos veces seguidas y el bucle tendría una pausa de un frame. Y la longitud: Godot toma la de la última clave (0,567 s en `walk`), así que en el `.import` cada bucle lleva `slice_1` 0→N frames con `loop_mode` lineal (L-037). Resultado medido en el juego: `idle` 3,000 s, `walk` 0,600 s, `run` 0,333 s, `victory_loop` 2,000 s, `defeat_loop` 2,000 s.

## 3. Clips (30 fps)

| Clip | Frames | Segundos (Godot) | Bucle | Tipo |
|---|---|---|---|---|
| `idle` | 90 (0–89) | 3,000 | lineal | base |
| `walk` | 18 (0–17) | 0,600 | lineal | base |
| `run` | 10 (0–9) | 0,333 | lineal | base |
| `probe` | 0–12 | 0,400 | no | una vez |
| `flag` | 0–12 | 0,400 | no | una vez |
| `blink` | 0–5 | 0,167 | no | aditivo |
| `victory` | 0–36 | 1,200 | no | una vez |
| `victory_loop` | 60 (0–59) | 2,000 | lineal | base |
| `defeat` | 0–24 | 0,800 | no | una vez |
| `defeat_loop` | 60 (0–59) | 2,000 | lineal | base |
| `idle_sniff_add` | 0–30 | 1,000 | no | aditivo |
| `idle_grip` | 0 | 0,001 | lineal | pose de reposo antigua; la usa `mole.tscn` (`idle` → `idle_grip`). Se mantiene hasta que A14 cambie esa escena |

`board.json` (solo leído, sin copiar): `walk_cycle_frames` 18, `run_cycle_frames` 10, `blink_frames` 5, `idle_sniff_add_frames` 30, `idle_sniff_interval_s` 4–8, `idle_sniff_fade_s` 0,1, `blink_interval_s` 3–6. Coinciden con el glb (blink 5 f + el frame de vuelta a reposo; sniff 30 f).

## 4. Marcadores (no viajan en el glb)

El exportador glTF no escribe los `pose_markers` de Blender. Tiempos en segundos para la post-importación o para pistas de método de A14:

| Clip | Marcador | Frame | Segundos |
|---|---|---|---|
| `probe` | `impact` | 3 | 0,1000 |
| `flag` | `plant` | 4 | 0,1333 |
| `victory` | `hit` | 9 | 0,3000 |
| `victory` | `hit` | 18 | 0,6000 |
| `defeat` | `impact` | 8 | 0,2667 |
| `walk` | `footstep` | 0 y 9 | 0,000 y 0,300 |
| `run` | `footstep` | 0 y 5 | 0,000 y 0,1667 |

## 5. Aditivos (`blink`, `idle_sniff_add`)

Llegan como pistas absolutas de hueso, no como deltas. El exportador muestrea todos los huesos (35 pistas por clip), pero medido en Godot: el frame 0 de ambos clips es **exactamente la pose de reposo del esqueleto** (0 huesos fuera de reposo), y solo se mueven `lid.L` y `lid.R` en `blink`, y `Neck`, `Head`, `snout` y `whisker` en `idle_sniff_add`. El resto son pistas constantes en reposo. Por tanto, tomados como delta respecto al primer frame o al reposo, son válidos y no deforman el resto del cuerpo. En el `AnimationTree` (A14) conviene usarlos con mezcla aditiva (`Add2`) y, si molesta el ruido, filtrar el nodo a esos huesos.

## 6. Huesos

31 huesos, 30 de deformación (según Blender). Nombres leídos en Godot, jerarquía del plan E4b (`game/plans/T-021-E4b-retarget.md`, nombres Humanoid): `Root, Hips, Spine, Chest, Neck, Head, LeftShoulder/UpperArm/LowerArm/Hand, RightShoulder/UpperArm/LowerArm/Hand, LeftUpperLeg/LowerLeg/Foot/Toes, RightUpperLeg/LowerLeg/Foot/Toes`, más los propios de Tento: `lid.L, lid.R, snout, whisker, quiver, flag_1, flag_2, flag_3, stick`. Coinciden con lo esperado. Esqueleto en `Armature/Skeleton3D`; `AnimationPlayer.root_node` = `..`. Las pistas usan rutas `Skeleton3D:<hueso>` del propio glb, no `%GeneralSkeleton`: la librería `tento_ual_library.tres` (E4b) no sirve tal cual con este rig.

## 7. Exenciones y márgenes para QA

- **Anchura, exentos:** `victory_loop` y `defeat_loop` superan el ancho de huella a propósito (vara a 0,66 m del lado). Aprobado por Carla en la revisión A13 (`art/reviews/minesweeper3d/T-021.A13-review.md`, `defeat_loop` aprobado con vara a 0,66 m). No contarlos como fallo.
- **Margen de `flag_3`:** 0,515–0,516 m frente al tope de 0,52 m: margen de 4–5 mm. Pasa, pero cualquier retoque de la bandera o del esqueleto obliga a repetir la medida.

## 8. Verificación

- Glb → Godot: 12 clips, duraciones y bucles de la tabla leídos del `Animation` importado en el juego en marcha.
- Capturas a cámara de juego (pitch 45°, FOV 60, 6 m, 3/4 trasero, el topo girado 180° como en el juego) en `game/tests/captures/T-021.A13/`: un PNG por clip (`idle`, `walk`, `run`, `probe`, `flag`, `blink`, `victory`, `victory_loop`, `defeat`, `defeat_loop`, `idle_sniff_add`) y `contact_sheet.png`. Frames: idle 1,5 s; walk 0,15; run 0,10; probe 0,10 (impacto); flag 0,133 (planta); blink 0,083; victory 0,30 (golpe); victory_loop 1,0; defeat 0,267 (impacto); defeat_loop 1,0; sniff 0,5. Ventana embebida 1091×614, no 1280×720. `blink` y `idle_sniff_add` se ven casi como reposo porque son deltas pequeños (párpados, cuello).
- Tests del proyecto (`test_run`): 92 de 93. Falla `smoke.test_game_data_matches_design_source`: `game/data/minesweeper3d/board.json` no coincide con el de `design/`. No es del glb; es el cambio de diseño pendiente de copiar a `game/data/` (A14, como indicó el encargo).
- Log del editor: sin errores nuevos tras la reimportación, salvo las dos clases anotadas en §1.

## 9. Pendiente / riesgos

- `mole.tscn`, `mole_animator_tree.gd` y los tests de `mole` siguen apuntando a `idle_grip`, `walk` y `run`: A14 debe pasar al conjunto nuevo.
- Marcadores a pistas de método en A14 (tiempos arriba).
- Comprobador de caché de T-035: no existe aún.
