# T-516 — Inventario del rig de Tento: bigotes y cabeza para T-506 R3 / R4

Autor: Paco (artista-3d). 2026-12-18. Solo lectura: no se ha guardado ningún .blend ni se ha exportado nada.
Identidad: `studio/IDENTIDAD.md` (hiperrealista, imperfecto, cuento oscuro): unos bigotes que se mueven con inercia suman, pero un abanico rígido de 8 pelos aleteando como una pala resta.

## 1. Fuentes y método

| Qué | Dato |
|---|---|
| glb que usa el juego | `game/assets/models/characters/tento_v31.glb` (34,8 MB, 18-dic 09:49). Lo carga `game/scenes/mole/mole.tscn`. |
| .blend de origen | `art/source/3d/characters/tento_v31_flag_throw_base.blend` (18-dic 09:48): mismos 33 huesos, mismos 13 clips y mismas 15 mallas que el glb. |
| `mole_v2_rig.glb` / `mole_v2_rig.blend` | Rig viejo (31 huesos, un solo hueso `whisker` de 0,06 m). Solo lo usa `mole_v2.tscn`. **No es el rig de juego.** |
| `mole.blend`, `mole_v2.blend` | Sin armature. Nada que medir. |
| Scripts (solo lectura, reentrantes) | `art/source/3d/characters/_scripts/T516_glb_bones.py` (parseo del JSON del glb, Python del sistema `-I`), `T516_rig_dump.py`, `T516_whisker_dump.py`, `T516_anim_range.py`, `T516_axes.py` (`blender.exe -b <blend> --python <script>`). |
| Godot | Docs `SpringBoneSimulator3D` y `SkeletonModifier3D` (docs.godotengine.org, rama latest, leídas hoy). |

Medición de pose: en el .blend, evaluando cada frame de cada Action (30 FPS). El glb se ha verificado en estructura (huesos, jerarquía, skin, canales y JOINTS/WEIGHTS por malla), no se han decodificado los valores de sus curvas.

## 2. Huesos relevantes (medidos)

Longitud = `bone.length` del .blend (m). Todos con `use_deform=True`, sin constraints, `rotation_mode` QUATERNION. «En glb» = nombre presente en `skins[0].joints` de `tento_v31.glb` (33 joints, skin `Tento_rig`).

| Hueso | Padre | Longitud | Deforma | Conectado | En glb | Pesos en malla |
|---|---|---|---|---|---|---|
| `Neck` | `Chest` | 0,081 | sí | sí | sí (idx 17) | `Tento_game`: 1.381 vértices, **peso máx 0,50** (medias 0,28); es un hueso de transición, nunca domina |
| `Head` | `Neck` | 0,243 | sí | sí | sí (idx 16) | `Tento_game`: 2.438 vértices (media 0,42, máx 1,0); 1.046 vértices lo tienen como dominante; 974 mezclados Head+Neck y 702 Head+snout (>0,05). `Tento_eyes` y `Tento_lids` al 1,0. Arnés/etiqueta también |
| `snout` | `Head` | 0,505 | sí | sí | sí (idx 15) | `Tento_game`: 1.280 vértices (media 0,52); 579 dominantes. `Tento_whiskers`: 360 vértices (media 0,60) |
| `whisker_L` | `snout` | 0,150 | sí | no | sí (idx 13) | `Tento_whiskers`: 230 vértices (media 0,65, máx 1,0) |
| `whisker_R` | `snout` | 0,150 | sí | no | sí (idx 14) | `Tento_whiskers`: 230 vértices (media 0,65, máx 1,0) |
| `lid.L` / `lid.R` | `Head` | 0,044 | sí | no | sí (idx 11, 12) | `Tento_lids`: 52 vértices c/u al 1,0 |

Posición de reposo (espacio armature Blender, +Z arriba, -Y delante): `Head` cabeza (-0,03, -0,06, 1,11), apunta casi horizontal hacia delante (dir 0,12, -0,99, -0,08); pivote en la base del cráneo, bueno para cabeceo y giro. `whisker_L` cabeza (0,05, -0,638, 1,025), dir (0,96, -0,13, -0,24), hueso lateral hacia fuera; `whisker_R` simétrico (-0,042, -0,637, 1,027). Ninguno de los dos tiene hijos: **cada bigote-hueso es una cadena de 1 hueso sin cola**.

Jerarquía llegada al glb (translation local en el nodo, Y-up): `Chest > Neck (0,2015 Y) > Head (0,0806 Y) > snout (0,2427 Y) > whisker_L (0,05; 0,3438; 0,015) / whisker_R (-0,042; 0,3431; 0,014)`, `Head > lid.L, lid.R`. La traslación de cada hijo sale por +Y local, es decir, el eje del hueso es +Y local (dato útil para `end_bone_direction`).

Fins de pelaje: `tento_fins_head_skin_v31.glb` lleva solo 20 joints (sin `whisker_*`, `lid.*` ni mástil); se cuelga bajo el mismo `Skeleton3D` (lookdev_tento.gd), así que un modificador de cabeza también mueve las aletas vía `Head/Neck/snout`.

### Malla de bigotes (`Tento_whiskers`, 514 vértices, 942 tris)
- 16 tiras separadas (8 por lado), 4 en fila superior (z≈1,05) y 4 en fila inferior (z≈0,98) por lado.
- Longitud de tira 0,155–0,221 m; 29 vértices (≈8 anillos) las de la fila superior y 34 (≈11 anillos) las de la inferior.
- Todas abren en abanico: del arranque (y -0,59 a -0,70) a la punta varía ±0,10–0,15 m en Y (hacia delante o atrás) y 0,10–0,21 m en X hacia fuera.
- Pesos medidos por tira: raíz (primer 20 %) snout 0,97–0,98 / whisker 0,01–0,03; punta (último 20 %) snout 0,00 / whisker 1,00. Hay degradado a lo largo, pero **todo el bigote se mueve como un sólido rígido** alrededor de la cabeza del hueso `whisker_X`.

### Animación (medido en .blend, máx. ángulo de la pose respecto al reposo)
| Clip | Head | Neck | snout | whisker_L/R |
|---|---|---|---|---|
| walk_limp / walk_limp_slow / idle_limp | 5,0–5,2° | 4,6–5,4° | 0,8–0,9° | 0° (sin movimiento) |
| flag / flag_v5 / unflag / probe / victory / victory_loop | 4,3–8,2° | 3,1–5,9° | 0,5–20,5° (probe) | 0° |
| flag_throw | 7,9° | 10,0° | 8,5° | 0° |
| cine_lying / defeat / defeat_loop | 110–112° | 30° | 0,5–3,5° | **25–27°** (bigotes doblados en el tumbado) |
Los 13 clips traen canal para los 33 huesos (99 canales cada uno). `Head` es el hueso de cabeza que siempre se anima, con holgura de unos 5° en locomoción.

Referencia en el juego: `game/scripts/mole/quiver_modifier.gd` ya es un `SkeletonModifier3D` hijo del Skeleton3D, hay patrón en casa para R4.

## 3. ¿Valen para R3 y R4?

Lo que dice Godot (docs leídas hoy): `SpringBoneSimulator3D` define cadena con `root_bone` + `end_bone`; si root = end hay que activar `extend_end_bone` y fijar `end_bone_length` y `end_bone_direction`; sin ramas en Y; fricción y resortes por articulación o de cadena; `reset()` tras `AnimationPlayer.play()` sin fundido. `SkeletonModifier3D` corre siempre después del `AnimationMixer`; hijo del `Skeleton3D`; `influence` lo aplica el Skeleton3D (el modificador escribe a fuerza completa).

| Receta | Hueso | ¿Vale tal cual? | Motivo medido | Qué hace falta |
|---|---|---|---|---|
| **R3** bigotes | `whisker_L`, `whisker_R` | **Sí, nivel mínimo.** 2 cadenas de 1 joint | Existen, deforman, llegan al glb, hijos de `snout` (que ya se mueve hasta 20° en `probe`, así que hay excitación). Sin cola: `extend_end_bone = true`, `end_bone_direction` +Y del hueso, `end_bone_length` ~0,15–0,20 m (las tiras miden 0,155–0,221 m) | Nada en rig. En Godot: 2 `SpringBoneSimulator3D` chains, `reset()` al cambiar de clip |
| R3 bigotes | idem | **No da calidad objetivo** | 8 tiras por lado se mueven rígidas como un abanico: parece una pala que aletea, no pelos | Propuesta W1/W2 abajo |
| **R3** cadena 2 joints | (no existe) | No | No hay segundo hueso por bigote | Propuesta |
| **R4** cabeza | `Head` | **Sí** | Existe, deforma (2.438 vértices), animada en los 13 clips, sin constraints, padre `Neck` conectado, pivote en la base del cráneo, hijos `snout`, `lid.*`, y los whiskers heredan | Nada en rig |
| R4 cabeza (reparto cuello/cabeza) | `Neck` | Opcional | Peso máx 0,50, bone corto (0,081 m): rotar solo `Neck` apenas se nota; mejor repartir 30/70 `Neck`/`Head` si se quiere cadena | Nada en rig |
| R4 ejes | `Head` | Cuidado | Ejes locales de `Head` en reposo (Blender, espacio armature): X→(-0,38, -0,12, 0,92) ~arriba, Y→(0,12, -0,99, -0,08) ~delante, Z→(0,92, 0,08, 0,39) ~lateral. Eje de giro (yaw) en local es X, no Y, y el hueso está rodado | Calcular las rotaciones en espacio global/padre (como `fins_v31_test.gd:set_head_yaw`) y no en ejes locales a ojo; **validar la conversión de ejes a Godot en runtime** (no medida) |

Pendiente de verificar fuera del alcance de este inventario: que el glb tenga los mismos valores de curva que el .blend en los clips de tumbado (solo se verificó estructura).

## 4. Propuesta de huesos (R3 con calidad)

El Head (R4) no necesita huesos nuevos. Para bigotes:

| Opción | Huesos nuevos | Segmentos | Pesos aproximados | Coste de rig (estimado) |
|---|---|---|---|---|
| **W0** (sin cambio) | 0 | 1 joint por lado, `extend_end_bone` | Los actuales | 0 h rig · ~0,5 h Godot (programador) |
| **W1 (recomendada)** | 8: `whisker_L_up_1`, `whisker_L_up_2`, `whisker_L_lo_1`, `whisker_L_lo_2` y los 4 `_R`; reemplazan a `whisker_L/R` | 2 por cadena, 4 cadenas (fila superior e inferior por lado). Padre de `_1`: `snout`; padre de `_2`: `_1` | Se reparte el peso `whisker_X` actual por `t` a lo largo de la tira (0 raíz, 1 punta) a la fila por z: `_1` = peso·(1 − smoothstep(0,25; 0,70; t)), `_2` = peso·smoothstep(0,25; 0,70; t); `snout` se queda con el degradado de raíz ya existente | ~1,0 h script de huesos/pesos, 0,5 h trasvase de las curvas de `whisker_L/R` (25–27°) a `_up_1/_lo_1` en `cine_lying`, `defeat`, `defeat_loop`, 0,3 h `check_skin_weights.py` + hoja de contacto, 0,5 h reexport coordinado por tech-artist (glb de 34,8 MB, 13 clips). **≈2,3 h** |
| W2 (alta calidad) | 32: `whisker_{L,R}_{01..08}_{a,b}` uno por tira | 2 por tira, 16 cadenas | Por tira y por anillo: `a` t<0,5, `b` t≥0,5 con mezcla de 0,2 de t | ≈1,5 h script + 0,5 h curvas + 0,3 h verificación + 0,5 h export. **≈2,8 h**; 16 cadenas de spring en Godot (coste de CPU bajo pero configuración más larga) |

Recomendación: W0 ya, para probar R3 mañana sin tocar el rig; si el CEO lo ve en el juego como pala, pasar a W1. W2 solo si se enseña el hocico de cerca (cine). Riesgo común: cualquier hueso nuevo cambia el glb de 34,8 MB y cada clip del glb (los 13) tiene que llevar canal o dejar el hueso en reposo, hay que re-exportar con el tech-artist y volver a pasar `quiver_modifier`/tests (`game/tests/mole/test_mole_v31_clips.gd`).

### Fuera de alcance / no hecho
No se ha tocado ningún .blend ni glb, ni se ha probado un `SpringBoneSimulator3D` en Godot (eso es del `gameplay-programmer`/`tech-artist`).
