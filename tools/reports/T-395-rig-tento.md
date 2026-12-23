# T-395 — Auditoría de rig de Tento para flag_throw (T-392.3)

Autora: Miriam (tech-artist). Medido con Blender 5.3 sin interfaz sobre el glb de juego
`game/assets/models/characters/tento_v31.glb` (34,9 MB, 15 dic 22:48). Nada modificado.

## 1. Fuentes
- Juego: `game/assets/models/characters/tento_v31.glb`, instanciado como `Visual/Pivot/Model` en `game/scenes/mole/mole.tscn`. `use_orox=false` por defecto (Tento activo).
- .blend probables de origen: `art/source/3d/characters/tento_v31_game_rig_d.blend` (15 dic 22:46, 2 min antes del glb) y `tento_v31_game_anim.blend` (clips; 14 dic, más viejo). Verificar con Paco cuál es la fuente de los clips actuales; yo solo medí el glb.
- Exportadores en `tools/lib/blender/`: `export_tento_v31.py`, `export_rig_glb.py`.
- Animador: `game/scripts/mole/mole_animator_tree.gd` (AnimationTree por código) y `mole_animator.gd` (constantes de clip). Marcadores en `game/data/minesweeper3d/board.json`, no en el glb.
- Unidades: 1 u = 1 m, escala objetos 1,0, sin transformaciones pendientes. Armature `Tento_rig`, 33 huesos, 15 mallas skinneadas (todas con 33 grupos de vértices). Tento_game 13 167 vértices. Altura ~1,38 m (cuerpo), más el mástil.

## 2. Ejes (importado en Blender, Z arriba)
- Tento mira a **-Y de Blender** (hocico en y -0,64). Espalda = **+Y**. Su izquierda = **+X** (LeftUpperArm x +0,16).
- Cada hueso apunta a lo largo de su Y local; los brazos bajan en diagonal (no hay T-pose): UpperArm baja ~ -0,2 z y 0,12 x hacia fuera. Roll no alineado a ejes (ver tabla); los huesos del brazo tienen X local con componentes en los 3 ejes. Consecuencia: **no animar por ejes de mundo; rota en la pose del hueso con el gizmo en "Local" y compara contra `flag_v5`**.

## 3. Huesos (cabeza -> cola, espacio armature; cadena)
| Zona | Hueso (padre) | Cabeza | Cola | Longitud |
|---|---|---|---|---|
| Raíz | `Hips` (sin padre, no hay hueso root) | 0,00 0,075 0,48 | 0,00 0,09 0,64 | 0,16 |
| Columna | `Spine` (Hips) | 0,00 0,09 0,64 | -0,02 0,05 0,86 | 0,22 |
| | `Chest` (Spine) | -0,02 0,05 0,86 | -0,05 -0,01 1,05 | 0,20 |
| | `Neck` (Chest) / `Head` (Neck) | 1,05 / 1,11 z | | 0,08 / 0,24 |
| Brazo dcho. | `RightUpperArm` (Chest) | -0,16 -0,02 0,98 | -0,29 -0,07 0,81 | 0,22 |
| | `RightLowerArm` | -0,29 -0,07 0,81 | -0,38 -0,13 0,76 | 0,12 |
| | `RightHand` | -0,38 -0,13 0,76 | -0,48 -0,23 0,52 | 0,28 |
| | `stick` (RightHand): bastón/vara | -0,46 -0,22 0,51 | -0,45 -0,21 0,78 | 0,28 |
| Brazo izdo. | `LeftUpperArm` (Chest) | 0,16 -0,02 0,98 | 0,28 -0,07 0,82 | 0,21 |
| | `LeftLowerArm` | 0,28 -0,07 0,82 | 0,38 -0,13 0,77 | 0,13 |
| | `LeftHand` | 0,38 -0,13 0,77 | 0,43 -0,18 0,65 | 0,13 |
| Carcaj | `quiver` (Chest) | 0,10 0,44 0,71 | 0,04 0,45 0,85 | 0,15 |
| | `flag_1..4` (quiver): banderas sueltas | y 0,47, z 1,25 | | 0,15 |
| | `mast_root` -> `mast_ext` -> `mast_flag` (quiver): mástil | 0,04 0,45 0,85 | | 0,15 / 0,84 / 0,84 |
| Piernas | Left/Right `UpperLeg`, `LowerLeg`, `Foot`, `Toes` | | | |
| Cara | `lid.L/.R`, `snout`, `whisker_L/_R` (Head) | | | |

Ejes locales (columnas X y Z del hueso en espacio armature, reposo): `Chest` X (0,97 0,15 0,20); `RightUpperArm` X (0,55 0,59 -0,59); `RightHand` X (0,80 0,36 -0,48); `LeftHand` X (0,80 -0,36 0,48); `quiver` X (0,83 0,42 0,36). La mano derecha lleva la vara: ojo, la mano que más alcanza el carcaj ya es la derecha.
Cadenas FK, sin IK ni controles en el glb (solo huesos de deformación; `use_deform=True` en los 33). Sin hueso `root`: el desplazamiento lo da el nodo `Visual/Pivot` en Godot.

## 4. Clips en el glb
Blender importa a 24 fps; el juego lee **30 fps** (`animation.fps` en `board.json`). Longitud real = frames/24 s; frames de juego = s x 30. Todos animan los 33 huesos (set completo; **un clip nuevo debe animar el mismo set** para que el AnimationTree no deje huesos en reposo).

| Clip | Blender frames (@24) | Seg. | Frames @30 | Bucle |
|---|---|---|---|---|
| `flag_v5` | 9,6 | 0,40 | 12 | no |
| `flag` (v4) / `probe` | 9,6 | 0,40 | 12 | no |
| `unflag` | 12 | 0,50 | 15 | no |
| `victory` | 28,8 | 1,2 | 36 | no |
| `victory_loop` | 48 | 2,0 | 60 | sí (por `.import`/código) |
| `defeat` / `defeat_loop` | 12 / 48 | 0,5 / 2,0 | 15 / 60 | no / sí |
| `idle_limp` | 86,4 | 3,6 | 108 | sí |
| `walk_limp_slow` / `walk_limp` | 24 / 16 | 1,0 / 0,667 | 30 / 20 | sí |
| `cine_lying` | 48 | 2,0 | 60 | no |
Idle/walk/run del juego = `idle_limp`/`walk_limp_slow`/`walk_limp` por `clip_overrides` (cojera).
Las claves de los clips caen cada 0,8 f (Blender) = 1 f del juego a 30 fps: Paco debe animar a **30 fps con la escena a 30** o conservar la rejilla de 0,8 (si trabaja a 24 y exporta, las marcas se desfasan).

## 5. Convención de marcadores
- **No van en el glb** (el glb no trae pose markers ni pistas de método). Viven en datos y se resuelven a `frame/30 s`.
- `MoleAnimatorTree.V5_MARK_FRAMES` (`mole_animator_tree.gd:48`): `flag_v5` {collar 2, banner 3, plant 4, release 5}; `unflag` {grab 3, stow 13}. Overrides por `board.json` sección `mole`: `flag_v5_marks` / `unflag_marks` (`V5_MARK_KEYS`).
- Para `flag_throw` hace falta registrar: constante `ANIM_FLAG_THROW` en `mole_animator.gd`, entrada en `V5_MARK_FRAMES`/`V5_MARK_KEYS`, `GATED_CLIPS`, `EVENT_CLIPS` y `P_CLIP_POSITION` (nodo de árbol). Eso es código: lo hace Fernando, no Paco. Sugerencia de marcas: `grab` (mano en el carcaj), `release` (suelta, nombre ya usado en flag_v5 y sin sonido asignado en `Audio.MAST_SFX_MARKERS`), opcional `stow`.
- Test de referencia: `game/tests/core/test_flag_v5_marks.gd`.
- Paco entrega al ingeniero una tabla `marca -> frame @30` (el glb no la guarda).

## 6. Hueco del carcaj
- **Ya existe**: hueso `quiver` (hijo de Chest), malla `Tento_quiver` (bbox x -0,21..0,19, y 0,37..0,54, z 0,65..1,27), `Tento_flags` (x -0,26..-0,03, z 1,13..1,50: banderas asomando por el lado derecho), `Tento_harness` (arneses), `Tento_mast`. **No hay que añadir hueso ni malla**: la bandera a lanzar es una de `flag_1..4` o una malla nueva sobre `quiver`.
- Espalda del cuerpo: superficie y máxima (x ±0,15): 0,34 (z 0,7), 0,32 (0,8), 0,29 (0,9), 0,27 (1,0). Carcaj a partir de y 0,37 -> holgura 3–10 cm: no atraviesa en reposo; el carcaj se inclina con el torso (Chest rota ~11°).
- Zona de alcance: la mano derecha en `flag_v5` f0 está en (-0,30; 0,27; 1,02) = junto al carcaj lado derecho (banderas); la izquierda queda (-0,09; -0,18; 0,70) delante. Mejor mano para sacar: **RightHand** (ya hace ese recorrido en `flag_v5`/`unflag`), pero lleva `stick`: mirar cómo lo resuelve `flag_v5` (la vara no atraviesa el cuerpo) antes de definir el gesto.
- Pivot sugerido del agarre: base del hueso `flag_1..4` (z ~1,25, y 0,47). Tirador sobre el hombro derecho: la mano pasa ~(-0,3, 0,4, 1,3) -> (-0,3, -0,2, 1,3).

## 7. Riesgos
1. **Cojera**: Tento cojea; el clip no debe cargar peso en la pierna mala (`walk_limp*`, `idle_limp` cargan en el lado de la vara). Los clips de acción mantienen pies del idle y solo se mueve torso/brazos.
2. **Root motion**: ninguno. `Hips` en `flag_v5` sube/baja 0,07 m (z 0,407–0,476) y `y` fijo; mismo criterio para `flag_throw`: Hips y pies sin deslizar en XY.
3. **Escala**: 1,0 en todo; 1 u = 1 m. No aplicar escala a objetos ni huesos al exportar.
4. **Set de huesos**: 33 huesos animados en cada clip; si Paco usa un .blend distinto (`_anim` es de hace 3 días) el export puede perder huesos del carcaj (`quiver`, `flag_*`, `mast_*`): comprobarlo.
5. **Vara en la mano derecha** y **mástil** (`Tento_mast` se oculta desde la marca `plant` por código en `mole.gd`): `flag_throw` no debe mostrar el mástil.
6. **fps**: marcas en frames @30, clip a 30 fps (ver §4).
7. **Colisión de la mano con el carcaj/arnés** al ir a la espalda: la mano debe pasar por fuera del hombro (x < -0,25).
8. **Cámara de juego**: el gesto se ve desde delante/arriba; lanzar por encima del hombro debe leerse en silueta (comprobar con `shots/` del pipeline).

## 8. Borrador de brief técnico para Paco (T-392.3)
- **Entregable**: clip `flag_throw` en el .blend de rig vigente (confirmar con Fernando/Miriam si es `tento_v31_game_rig_d.blend`) y re-export a `game/assets/models/characters/tento_v31.glb` con el exportador `tools/lib/blender/export_tento_v31.py` **sin cambiar huesos, nombres, jerarquía ni orientación**; acción única `flag_throw`, 30 fps, no bucle.
- **Longitud**: 0,6–0,8 s (18–24 f @30), arranca y acaba en la pose de `idle_limp` f0 (para el fundido de entrada/salida del OneShot).
- **Gesto**: (1) mano derecha a la espalda al carcaj (`quiver`) con ligero giro de Chest/Spine (<= 20°); (2) saca una bandera (`flag_1..4`; si hace falta que salga de la mano, animar su hueso con la mano durante la fase agarrar); (3) lanza por encima del hombro derecho, brazo extendido hacia delante-arriba; (4) vuelve a idle.
- **Marcas** (frames @30, a entregar en una tabla): `grab` ~f4, `release` ~f10–12 (punto de máxima extensión, cuando se instancia la bandera en Godot). Opcional `stow`.
- **Reglas**: 1 u = 1 m, escala 1,0; Hips sin traslación en XY (z +-0,07 máx.); pies estáticos; no mostrar mástil; no atravesar el cuerpo ni el carcaj (holgura 3–10 cm); no animar huesos de cara salvo `lid` (parpadeo) y `snout`.
- **Criterios**: el glb sigue con 33 huesos y el resto de clips intactos (comparar nombres y longitudes con la tabla §4); contact sheet de 4–6 vistas (frente, 3/4, perfil, espalda) en `game/tests/captures/T-392.3/`; sin errores en el log.
- **Entrega a Fernando** (código, aparte): registrar `ANIM_FLAG_THROW`, marcas, `GATED_CLIPS`/`EVENT_CLIPS`, árbol; el prop de bandera que sale volando se instancia en Godot en `release` (nodo propio top_level, nada cuelga del esqueleto).

## 9. Fuente vigente (T-399, Miriam, 2026-12-17)
Medido con Blender 5.3 sin interfaz, sin guardar, y parseando el JSON del glb.

| Fuente | Huesos | Acciones | Mallas |
|---|---|---|---|
| `tento_v31.glb` (15-12 22:48) | 33 (incl. `quiver`, `flag_1..4`, `mast_root/ext/flag`, `stick`, `lid.L/R`, `whisker_L/R`) | 12: idle_limp 108f, walk_limp 20, walk_limp_slow 30, cine_lying 60, probe 12, flag 12, flag_v5 12, unflag 15, victory 36, victory_loop 60, defeat 15, defeat_loop 60 | 15 `Tento_*` (flags, quiver, harness, mast, stick...) |
| `tento_v31_game_rig_d.blend` (15-12 22:46) | 20 (sin props) | 0 | Tento_game, Tento_high, Tento_toes |
| `tento_v31_game_rig_c.blend` / `_anim.blend` / `_rig.blend` | 20 | 0 | idem |
| `tento_v31_mast_rig.blend` (15-12 06:04) | 33 (los mismos que el glb) | solo `flag` 12f y `unflag` 15f | 16 `Tento_*` (incl. Tento_high) |

- `Icosphere`: no existe en ningun .blend ni en el glb. No hay que tratarlo.
- **Ningun .blend contiene el estado vigente.** El glb no sale de un .blend guardado: lo genera `tools/lib/blender/build_tento_v31.py` (12 pasos) sobre copias en `%TEMP%`, partiendo de `tento_v31_game_rig_c.blend` y fusionando props, extras, mastil, cojera, gestos A14, `flag_v5` y piel v31d. La carpeta `%TEMP%/tento_v31_build/` ya no existe. `_rig_d` y `_anim` NO sirven: no tienen `quiver`, `flag_*` ni `mast_*` ni ninguna accion (exportar desde ellos pierde 13 huesos y los 12 clips). `_anim` es el mas viejo (14-12).
- **Recomendado:** `tento_v31_mast_rig.blend` como base visual solo para posar/probar el gesto (tiene los 33 huesos y el carcaj). No guardar ahi ni exportar desde ahi. Las acciones finales deben nacer de la cadena.
- **Diferencias mast_rig vs glb:** faltan 10 clips (idle_limp, walks, cine_lying, probe, victory*, defeat*, flag_v5) y la piel v31d; mismo set de huesos.
- **Reexportar antes de animar: si.** Hace falta un .blend completo y reproducible. Plan (mio, antes de que Paco empiece, ~5 llamadas): `python tools/lib/blender/build_tento_v31.py --no-copy-to-game` y entregar a Paco `<work-dir>/08_skin.blend` (33 huesos, 12 clips, piel v31d) en una ruta estable, p. ej. `art/source/3d/characters/tento_v31_flag_throw_base.blend`. Despues anado un paso `flag_throw` al build (patron del paso 07 `flag5`: script + `CLIPS_FLAG5`-like) para que el clip se reexporte con el resto y no se pierdan los 12 existentes. Verificar el glb final: 33 huesos, 13 clips, longitudes de la tabla.
- Riesgo: si Paco anima en `_rig_d` o `_anim` y exporta con `export_tento_v31.py`, el glb pierde carcaj, banderas, mastil y clips. No hacerlo.

### 9b. Base para `flag_throw` lista (T-399b, Miriam, 2026-12-17)
- **Base de Paco:** `art/source/3d/characters/tento_v31_flag_throw_base.blend` (Blender 5.3). Medido por script: 33 huesos, 12 acciones (idle_limp, walk_limp, walk_limp_slow, cine_lying, probe, flag, flag_v5, unflag, victory, victory_loop, defeat, defeat_loop; todas con fake user), 30 fps, piel v31d. Sale de `build_tento_v31.py` (08.blend) + `tools/lib/blender/tento_v31_save_base.py` (idle_limp y las dos walks no viven en el 08: las crea el export; el script las construye y guarda). Las mallas van ligeras (sin hebras ni Tento_high), como en el export.
- **Como guarda Paco:** abrir la base, crear la accion con nombre exacto `flag_throw` (36 f, 30 fps, `use_fake_user`, marcas pose_markers `grab`/`release` f16/`stow` opcional), empezar y acabar en la pose de `idle_limp` f0. **Guardar sobre el mismo fichero** (`tento_v31_flag_throw_base.blend`) con la accion `flag_throw` dentro; el rango de exportacion es el `frame_range` de la accion. No renombrar huesos ni tocar la jerarquia. No exportar glb a mano.
- **Como se reexporta:** `python tools/lib/blender/build_tento_v31.py --no-copy-to-game` (o sin el flag para copiar al juego). El build lee esa ruta por defecto (o `--flag-throw-blend <x.blend>`); si tiene `flag_throw` la trae por append al 08.blend, exporta 13 clips (`--flag-throw-clip`) y verifica con `--with-flag-throw`. Sin la accion el glb sale con los 12 clips de siempre. Comparar: `python -I tools/lib/blender/tento_v31_glb_compare.py <glb_juego> <glb_nuevo> --allow-extra-clips flag_throw`.
- **Verificado:** build sin accion = glb del juego (33 huesos, 12 clips, canales y duraciones iguales); dos builds seguidos = mismo resultado; con una `flag_throw` de prueba (36 f) sale 33 huesos y 13 clips. Aun NO se ha sobrescrito el glb del juego.
