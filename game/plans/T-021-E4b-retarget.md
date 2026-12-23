# T-021.E4b — Importar Quaternius UAL y biblioteca de animaciones (fase 1)

Autora: Miriam (tech-artist). Sin Blender. Fase 2 (aplicar al rig de Tento) queda para después de A3.

## 1. Importación

- `game/assets/animations/quaternius_ual/`: `UAL1_Standard.glb`, `UAL2_Standard.glb` (versiones sin root motion), `LICENSE_UAL1_CC0.txt`, `LICENSE_UAL2_CC0.txt`.
- Los dos glb tienen la misma estructura: `Armature/Skeleton3D` (65 huesos estilo UE5 Mannequin), `Mannequin` (malla) y `AnimationPlayer` con 43 clips cada uno.
- **El mapeo NO es automático**: Godot solo automapea desde el diálogo de importación (UI), no al importar un fichero. Se hizo a mano y queda guardado:
  - `ual_bone_mapping.json` (perfil -> hueso glb) y `ual_humanoid_bone_map.tres` (`BoneMap` + `SkeletonProfileHumanoid`).
  - 53 de los 56 huesos del perfil mapeados. Sin equivalente: `LeftEye`, `RightEye`, `Jaw`. Los 12 huesos `*_leaf` y `ball_leaf_*` no están en el perfil y conservan su nombre.
  - Tabla resumida: root->Root, pelvis->Hips, spine_01/02/03->Spine/Chest/UpperChest, neck_01->Neck, Head->Head, clavicle->Shoulder, upperarm/lowerarm/hand->UpperArm/LowerArm/Hand, thumb_01..03->Metacarpal/Proximal/Distal, index/middle/ring_01..03->Proximal/Intermediate/Distal, pinky_01..03->Little*, thigh/calf/foot/ball->UpperLeg/LowerLeg/Foot/Toes (L y R).
- Opciones en `*.glb.import` (`_subresources/nodes/PATH:Armature/Skeleton3D`): `retarget/bone_map`, `retarget_method` = Overwrite Axis, `normalize_position_tracks` = true, `reset_all_bone_poses_after_import` = true, Fix Silhouette desactivado. (Nombres de opción de 4.8 tomados del código fuente de 4.4; las opciones por defecto ya coinciden.)
- Verificado tras reimportar (0 errores): huesos renombrados a nombres Humanoid, esqueleto expuesto como `%GeneralSkeleton`, pistas de clip `%GeneralSkeleton:<Hueso>`, posición solo en `Hips`. `root_node` del player = `..`.
- Cadera del maniquí a 0,9167 m. Normalize Position Tracks escalará por la altura de cadera del rig destino.

## 2. Candidatos (capturas a cámara de juego)

Cámara: pitch 45 grados, FOV 60, distancia 6 m (zoom mínimo del juego; a 10 m el modelo ocupa ~12 % de la imagen), cámara detrás del topo, modelo girado a 3/4 trasero, maniquí a escala 0,78 (altura de Tento 1,40 m). Cinco fases por clip; filas de arriba (lejos) a abajo (cerca) en el orden de la tabla. Capturas en `game/tests/captures/T-021/E4b_<clip>_candidates.png`.

| Clip spec | Candidato 1 (provisional en la biblioteca) | Candidato 2 | Notas |
|---|---|---|---|
| `idle` (3 s) | UAL1 `Idle` (2,5 s) | UAL1 `Idle_Torch` (1,27 s, puño en alto: encaja con la vara) | `Idle_FoldArms` (UAL2) descartado: los brazos cruzados atraviesan la barriga de pera |
| `walk` (0,667 s) | UAL1 `Walk` (1,333 s) | UAL1 `Walk_Formal` (1,333 s, menos bote de cadera, brazos más quietos) | Casi idénticos; `Walk_Carry` descartado (brazos en alto) |
| `run` (0,333 s) | UAL1 `Jog_Fwd` (0,933 s) | UAL1 `Sprint` (0,667 s) | Ver §3: Sprint encaja mejor en velocidad |
| `victory` | UAL2 `Idle_Rail_Call` (2,5 s, brazo en alto llamando) | UAL1 `Jump` (2,5 s, brazos abiertos) | **No hay «cheer» en UAL.** Ninguno es un gesto de dos golpes de vara: es el punto más flojo; probablemente lo tiene que construir Yumiko con capas |
| `victory_loop` | UAL1 `Dance` (1,0 s, bucle) | — | Provisional |
| `defeat` | UAL1 `Sitting_Enter` (1,3 s, acaba sentado: encaja con «sentado de culo») | UAL2 `Hit_Knockback` (0,83 s, cae hacia atrás y acaba tumbado) | `Death01` descartado (muerte, no cómico) |
| `defeat_loop` | UAL1 `Sitting_Idle` (1,67 s, bucle) | — | Provisional |

`probe` y `flag` no son de UAL: en la biblioteca hay relleno (`Punch_Jab`, `Interact`) hasta T-021.A2 (marcados `placeholder` en la tabla).

## 3. Velocidad de autor (AnimMetrics + regresión propia)

Método: clips en sitio muestreados a 120 Hz con `AnimMetrics.sample_animation`, dirección +Z (el maniquí mira a +Z). Como el Q2 de AnimMetrics depende de que la detección de apoyos funcione a la velocidad de prueba, se contrastó con una regresión lineal de la z del pie (y de la punta) durante el apoyo: velocidad del pie respecto a la raíz = velocidad de autor.

| Clip | Ciclo | AnimMetrics (Q2 implícita) | Regresión pie / punta | **Velocidad de autor (maniquí)** | Escalada a Tento (x0,349) |
|---|---|---|---|---|---|
| `Walk` | 1,333 s | 0,95 m/s (err. 4,9 %) | 0,92 / 0,96 | **0,94 m/s** | 0,33 m/s |
| `Walk_Formal` | 1,333 s | 0,95 | 0,92 / 0,96 | 0,94 m/s | 0,33 m/s |
| `Jog_Fwd` | 0,933 s | 5,26 (solo evalúa >4,9) | 5,5 / 5,9 | **5,6 m/s** | 1,95 m/s |
| `Sprint` | 0,667 s | no fiable (apoyos de 0,06 s) | punta 8,8-9,1; pie no fiable | **~9 m/s** (±0,5) | ~3,1 m/s |

Escala a Tento: cadera de Tento 0,32 m (guía §7.2) / cadera del maniquí 0,9167 m = **0,349**. Es una estimación: la velocidad real sale de la zancada del rig retargeteado, que se medirá en la fase 2 con AnimMetrics.

**TimeScale resultante** (v_juego / v_autor escalada):

| Clip | a v = 1,2 m/s | a v = 3,0 m/s | Ciclo efectivo / pasos por s | Spec |
|---|---|---|---|---|
| `Walk` | **3,6** (a 0,6 m/s: 1,8) | — | 0,37 s / 5,4 pasos/s | 0,667 s, 3 pasos/s, paso 0,40 m |
| `Jog_Fwd` | — | **1,54** | 0,61 s / 3,3 pasos/s (paso 0,91 m) | 0,333 s, 6 pasos/s, paso 0,50 m |
| `Sprint` | — | **0,97** | 0,69 s / 2,9 pasos/s (paso 1,0 m) | idem |

**Hallazgo importante (para Yumiko y Fernando):** no encajan con la spec solo con TimeScale.
- El paso del maniquí es humano (walk: paso 0,66 de pierna; jog: ~2,9 piernas). La spec pide 1,3 piernas al andar. A 1,2 m/s el walk de UAL iría a 5,4 pasos/s (pasitos de 0,22 m) y el jog a 3,3 pasos/s con zancadas de 0,9 m.
- `MoleAnimatorTree` usa `walk_anim_speed_mps`/`run_anim_speed_mps` (1,2 y 3,0) a la vez como posiciones del BlendSpace1D y como «velocidad de autor» en `gait_time_scale`. Con UAL esos dos valores dejan de coincidir: hacen falta las velocidades de autor medidas (0,33 y 1,95 o 3,1 m/s) separadas de las de juego.
- Las marcas `footstep` de `board.json` (walk f0 y f10, run f0 y f5) están en frames de clips de 20 y 10 frames. Los clips UAL tienen otro ciclo (40 y 28 o 20 frames a 30 fps): hay que volver a medir los contactos (no hecho: pendiente de decidir qué candidato se usa).
- Opciones: (a) aceptar la cadencia y recalcular las marcas con los clips elegidos; (b) que Yumiko alargue el paso con una capa (más apertura de piernas) sobre `Walk`; (c) retemporizar los clips a los ciclos de la spec (el paso seguiría corto). Recomiendo (b) para `walk` y `Sprint` para `run`.

## 4. Biblioteca

- `game/assets/animations/tento_ual_library.tres`: 9 clips con los nombres de §14: `idle`, `walk`, `run`, `probe`, `flag`, `victory`, `victory_loop`, `defeat`, `defeat_loop`. `loop_mode` LINEAR en `idle`, `walk`, `run`, `victory_loop`, `defeat_loop`; NONE en el resto. Faltan los aditivos `blink` y olfateo (vienen con el modelo).
- Generada desde `ual_clip_table.json` (cada fila con su `alt`). Para cambiar un clip: editar la fila y volver a llamar `HumanoidRetargetTools.build_library_file(tabla, salida)`.
- Los clips van con pistas `%GeneralSkeleton:<Hueso>`: el rig de Tento debe exponer su Skeleton3D como nodo único `GeneralSkeleton` (o se reescriben las rutas en la fase 2).
- Longitudes nativas UAL, sin retemporizar: `get_length` y las marcas de `MoleAnimatorTree` dependen de ello (ver §3).
- Tests nuevos: `game/tests/animations/test_tento_ual_library.gd` (nombres, loop_mode, las pistas resuelven a huesos reales, se reproduce sobre el rig UAL1). **61 de 61 en verde** (59 anteriores + 2).

## 5. Herramientas

- `game/addons/studio_lib/anim/humanoid_retarget_tools.gd` (`HumanoidRetargetTools`; movida desde `assets/animations/tools/` en T-014b, mismo UID), registrada en `tools/lib/INDEX.md` (sección godot). Se usa ya dos veces (UAL1 y UAL2) y servirá para `mole.glb` en E11.
- Escenario de captura: `game/tests/_scratch/ual_stage.tscn` + `ual_stage.gd`, configurado por `game/tests/out/stage_cfg.json` (filas de clips, fases, yaw, distancia). Recargar la escena (`force_reload`) y `editor_screenshot` source `cinematic`. Es scratch, pero reutilizable para la fase 2.

## Pendiente / riesgos
- Elegir candidatos (Yumiko). Biblioteca provisional.
- Estimación 0,349 por confirmar con el rig real. Marcas de pasos por rehacer.
- Victory sin gesto de «cheer»: probablemente hay que fabricarlo.
- Los ficheros `.glb` pesan 7,6 y 8,1 MB (CC0, aceptable).
