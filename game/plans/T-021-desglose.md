# T-021 — Desglose de ingeniería: Tento v2 (dirección A · Capataz)

Autor: lead-programmer · Fecha: 2026-12-13 · Para: Productor ejecutivo
Entradas: `art/concepts/tento_v2/propuesta.md` (§A), `production/reports/T-019-pipeline-animacion.md`
(§2–§5, criterios Q1–Q11), `production/lecciones.md` (L-002, L-004), `game/scripts/mole/mole.gd`,
`game/scripts/mole/placeholder_poser.gd`, `game/scenes/mole/mole.tscn`, `tools/lib/INDEX.md`.

> **IDs (L-006):** desde el 2026-12-13 las subtareas de ingeniería llevan el prefijo **E**
> (`T-021.E1`…`T-021.E12`), igual que en `production/backlog.md`. Antes eran `T-021.1`…`T-021.12`,
> que chocaban con los de arte y diseño. Diseño = `D`, arte = `A`, CEO = `C`.

## Nota de datos: `board.json` v3 (T-021.D1, game-designer)
Diseño cambió claves de `character` y añadió secciones. **T-021.E7 debe leerlas** (y llevar
`GameConfig.SUPPORTED_VERSION` de 2 a 3; hasta entonces el juego rechaza el fichero entero, arranca
con los valores por defecto y fallan 2 tests de `smoke`):
- `walk_anim_reference_speed_mps` → **`walk_anim_speed_mps`** (1,2) y **`run_anim_speed_mps`** (3,0):
  son las v_autor de `walk` y `run` para el `TimeScale` (Q2). Nuevas `walk_stride_m` 0,40 y `run_stride_m` 0,50.
- **`walk_run_threshold_mps` = 2,1**: velocidad con run al 50 % en la BlendSpace1D; por debajo,
  `footstep` de walk; desde ahí, de run.
- Nueva sección **`animation`** (tiempos y transiciones de los clips): la fuente de los valores de
  `MoleAnimatorTree`, no constantes en código.
- **Sin `turn_in_place`** ni `turn_anim_threshold_deg`: `mole.gd` todavía tiene `ANIM_TURN` y
  `_turn_anim_threshold_deg` (líneas 18, 60, 228, 263); se borran en E7.
- `footstep_fallback_interval_s` → `footstep_fallback_distance_m` (respaldo por distancia, no por tiempo);
  `mole.gd:270` aún lee la clave vieja.
- `max_speed_mps` 4,0 → 3,0, `acceleration_mps2` 30 → 20, `deceleration_mps2` 40 → 30 (solo números).

## Estado
- **E5 (GDScript) hecho** el 2026-12-14: `game/addons/studio_lib/anim/anim_metrics.gd` (`AnimMetrics`),
  tests en `game/tests/studio_lib/test_anim_metrics.gd`. Falta la versión bpy (tech-artist), que debe
  devolver el mismo esquema JSON (cabecera del script GDScript).

## Principios
- **L-002:** el primer hito es un ciclo de andar visible en Godot con malla en bloque (T-021.E6).
  Nada de malla final ni de AnimationTree definitivo se aprueba antes.
- **L-004:** Capataz tiene la cadera a 0,32 m → paso ≈ 0,4–0,5 m. Ingeniería no fija la velocidad:
  la pide a diseño (T-021.D1) y la absorbe con `TimeScale` (Q2).
- Las medidas se hacen por script (muestreo de huesos a 120 Hz), no a ojo. Los umbrales son los de
  T-019 §5.
- `mole.gd` deja de conocer al poser y al AnimationTree: habla con un único nodo `MoleAnimator`
  (misma interfaz que hoy usa con `MolePlaceholderPoser`: `play(anim)`, `get_length(anim)`,
  `snap_to_rest()` + `set_locomotion_speed(v)`). Así el cambio de placeholder a modelo real es
  cambiar un nodo, no reescribir el personaje.

## Carriles (una instancia por aplicación)
- **Carril Blender:** T-021.E3 → T-021.E5 → T-021.E10 (y los de arte → arte). Nunca dos a la vez.
- **Carril Godot:** T-021.E1 → T-021.E4 → T-021.E6 → T-021.E7 → T-021.E8 → T-021.E9 → T-021.E11 → T-021.E12.
- Sin app (código puro, se puede solapar con cualquiera): T-021.E2.
- Un agente de Blender y uno de Godot sí pueden ir en paralelo (por ejemplo T-021.E3 con T-021.E1).

## Tabla

| ID | Subtarea | Responsable | Entregable (ruta) | Depende de | App | Criterio de aceptación |
|---|---|---|---|---|---|---|
| T-021.E1 | **Sonda de API 4.8.** Confirmar en la versión del proyecto, con `api_manage get_class`, clases y propiedades: `TwoBoneIK3D` (o el nombre real de la familia `IKModifier3D`), `SpringBoneSimulator3D`, `LookAtModifier3D`, `LimitAngularVelocityModifier3D`, `BoneConstraint3D`, `BoneMap`, `SkeletonProfileHumanoid`, `AnimationNodeBlendSpace1D.sync`, `AnimationNodeTimeScale`, `AnimationNodeOneShot` (fadein/fadeout), `use_custom_timeline`. Sin abrir escenas. | gameplay-programmer | `game/plans/T-021-api-4.8.md` (tabla clase → existe sí/no → propiedades usadas → diferencia con la doc 4.6) | — | Godot | Las 11 clases tienen fila; cada nombre que use T-021.E7/E9 sale de esta tabla. Si alguna no existe, alternativa escrita (por ejemplo IK por `BoneConstraint3D` o por código) |
| T-021.E2 | **Interfaz `MoleAnimator` y refactor de `mole.gd`.** Clase base con `play`, `get_length`, `snap_to_rest`, `set_locomotion_speed`, señal `marker_reached(name)` (`impact`, `plant`, `step_l`, `step_r`). `MolePlaceholderPoser` pasa a implementarla; `mole.gd` usa `@export var animator: MoleAnimator` y borra las ramas `animation_player`/`placeholder_poser`. Los tiempos `probe_impact_delay_s` y `flag_move_lock_s` siguen en `board.json`. | gameplay-programmer | `game/scripts/mole/mole_animator.gd`, `game/scripts/mole/placeholder_poser.gd`, `game/scripts/mole/mole.gd`, `game/scenes/mole/mole.tscn` | — | ninguna (la escena se toca en el carril Godot tras .1) | El juego actual se comporta igual (QA: sondear, banderar, ganar y perder con el placeholder). `mole.gd` no contiene la palabra `placeholder`. 0 errores en `logs_read` |
| T-021.E3 | **Proxy de prueba (sin librería).** Script bpy que crea un esqueleto humanoide de juego con las proporciones Capataz (2,3 cabezas, cadera 0,32 m, piernas 0,30 m, ≤ 30 huesos + `whisker.L/R` 2 huesos + `stick`), roll +Y al hijo, T-pose, malla en bloque (cajas/cápsulas pesadas al 100 % a su hueso) y 1 clip `walk_test` de 8 poses hecho por datos. Exporta glb. Una segunda variante con **nombres de hueso distintos** para probar el retarget. | tech-artist | `tools/lib/blender/rig_humanoid_game.py`, `game/assets/models/_proto/tento_proxy.glb`, `game/assets/models/_proto/proxy_alt_names.glb` | — | Blender | ≤ 30 huesos que deforman, ≤ 4 influencias, importa en Godot sin errores de skin (Q10). Altura total 1,40 m ±2 cm. Función registrada en `tools/lib/INDEX.md` |
| T-021.E4 | **Prueba técnica de retarget (temprana, sin Quaternius).** Importar ambos proxies con `BoneMap` + `SkeletonProfileHumanoid`, *Overwrite Axis* y *Normalize Position Tracks*; pasar `walk_test` del esqueleto «alt» al de Tento como `AnimationLibrary` compartida. Documentar los ajustes del `.import` que funcionaron. | tech-artist | `game/assets/models/_proto/*.glb.import`, `game/assets/animations/tento_shared.tres`, nota en `tools/lib/INDEX.md` (sección pipeline) | T-021.E1, T-021.E3 | Godot | El clip reproduce en el esqueleto destino sin huesos girados > 5° respecto a la fuente en 3 frames muestreados; 0 errores de importación. Si el automapeo falla, la lista de huesos que hubo que mapear a mano queda escrita |
| T-021.E4b | **Retarget real con Quaternius UAL 1+2** (`idle`, `walk`, `jog/run`, cheer, caída/sentarse) al proxy. Medir velocidad de autor `v_walk`/`v_run` de cada clip. Guardar licencia CC0 junto a los ficheros. | tech-artist | `game/assets/animations/tento_shared.tres`, `game/assets/animations/LICENSE_quaternius.txt`, `game/plans/T-021-velocidades-autor.md` | T-021.E4, **descarga del CEO** en `art/source/3d/libraries/quaternius_ual/` | Godot | Los 5 clips presentes. `v_autor` medida (zancada ÷ ciclo) con 2 decimales. **Bloqueado hasta la descarga** |
| T-021.E5 | **Herramienta de métricas.** `anim_metrics` en dos versiones: bpy (sobre la acción horneada) y GDScript (muestreo de `get_bone_global_pose` a 120 Hz en juego). Devuelve JSON con Q1 patinaje, Q2 error de velocidad, Q4 curva de cadera, Q5 continuidad de bucle, Q8 picos de tiempo. | tech-artist (bpy) + lead-programmer (GDScript, en `studio_lib`) | `tools/lib/blender/anim_metrics.py`, `game/addons/studio_lib/anim/anim_metrics.gd` | T-021.E3 | Blender / ninguna | Sobre `walk_test` devuelve un JSON con los 5 campos; un clip con un pie deslizado a propósito 5 cm da Q1 = fallo |
| T-021.E6 | **Escena de prueba de andar (hito de aprobación visual).** Escena aislada con el proxy, cámara **igual que la del juego** (mismos parámetros que la escena principal), suelo con la rejilla de losas, el proxy recorriendo una línea recta a `v_walk` y `v_run` y un circuito en L con parada. Script que guarda 24 capturas por ciclo y lanza `anim_metrics.gd`. | gameplay-programmer | `game/scenes/tests/walk_test.tscn`, `game/scripts/tests/walk_test.gd`, `production/reports/T-021-walk-test/` (capturas + JSON, lo copia el Productor; el agente deja el JSON en `game/tests/out/walk_test.json`) | T-021.E2, T-021.E4 (T-021.E4b para la versión con clips reales) | Godot | **Q1** pie en apoyo ≤ 2 cm XZ a ambas velocidades; **Q3** transiciones idle↔walk↔run ≤ 0,15 s; **Q4** 2 mínimos y 2 máximos de cadera por ciclo, amplitud ≥ 3 cm; secuencia de capturas legible desde la cámara de juego. Aprobación visual: director-arte + CEO (→ arte) |
| T-021.E7 | **AnimationTree de Tento.** StateMachine: `Locomotion` (BlendTree: BlendSpace1D idle/walk/run por velocidad, Sync cíclico; `TimeScale` = v_real / v_autor; OneShot `action` probe/flag con fade-in 0,05 s y fade-out 0,10 s) → `Victory`→`VictoryLoop`, `Defeat`→`DefeatLoop` (At End, sin xfade), xfade 0,15 s desde Locomotion. Implementación `MoleAnimatorTree` de la interfaz de T-021.E2. **Lee de `board.json` v3** `walk_anim_speed_mps`/`run_anim_speed_mps` (v_autor), `walk_run_threshold_mps` y la sección `animation`, y sube `GameConfig` a v3 (ver «Nota de datos»). Marcadores `impact`/`plant`/`step_l`/`step_r` como pistas de método añadidas en un post-import script (no depender de marcadores de Blender por glTF). | gameplay-programmer | `game/scripts/mole/mole_animator_tree.gd`, `game/scenes/mole/mole_animation_tree.tres`, `game/scripts/import/tento_post_import.gd`, `game/scripts/core/game_config.gd`, `game/scripts/mole/mole.gd` | T-021.E1, T-021.E2, T-021.E6 | Godot | Q2 error de velocidad ≤ 5 %; Q3 por inspección del `.tres`; Q8 `impact` 0,10 s ±1 f y `plant` 0,20 s ±1 f (desde el JSON de métricas); `footstep` sale de `step_l/r` y el temporizador de respaldo se puede apagar |
| T-021.E8 | **Sustitución de `placeholder_poser.gd`.** `mole.tscn` instancia el modelo con su `MoleAnimatorTree`; se borran el poser, su script, los `MeshInstance3D` provisionales y la propiedad. Se conserva la colisión. | gameplay-programmer | `game/scenes/mole/mole.tscn`, borrado de `game/scripts/mole/placeholder_poser.gd(.uid)` | T-021.E7 (con proxy) — se repite el enganche cuando llegue `mole.glb` final (T-021.E11) | Godot | Partida completa jugable (sondear, banderar, ganar, perder, reiniciar) sin errores en `logs_read`; `grep placeholder game/` = 0 resultados |
| T-021.E9 | **Capa procedural.** Hijos del `Skeleton3D` en este orden: `LookAtModifier3D` (head, snout → losa objetivo, límite de ángulo), `LimitAngularVelocityModifier3D` (≤ 360°/s), `SpringBoneSimulator3D` (`whisker.L/R`, `reset()` al entrar en victory/defeat), `TwoBoneIK3D` brazo derecho → punta de vara en la losa durante probe (influencia 0→1→0; opcional, v2). Fuera del esqueleto: inclinación hacia la aceleración ±8° y rebote al frenar en el nodo visual. Sin escalar el `Skeleton3D` ni sus padres. Valores en `@export`, ajustables. | gameplay-programmer | `game/scripts/mole/mole_procedural.gd`, `game/scenes/mole/mole.tscn` | T-021.E1, T-021.E8 | Godot | **Q11** error de mirada ≤ 10° y giro ≤ 360°/s; bigotes oscilan y se asientan en ≤ 0,6 s tras frenar; inclinación ±8° ±1°; Q1 sigue cumpliéndose con la capa activa |
| T-021.E9b | **Coste de la capa procedural.** Medir con `monitors_get` (`time/process`, `time/physics_process`) 600 frames con la capa activada y desactivada, en la escena de juego con un topo. | gameplay-programmer | `game/plans/T-021-coste-procedural.md` | T-021.E9 | Godot | Coste añadido ≤ 0,3 ms/frame de CPU por topo; si se pasa, se desactiva primero `TwoBoneIK3D` y se documenta |
| T-021.E10 | **Rig de juego sobre la malla Capataz final.** Reutiliza `rig_humanoid_game.py` y `skin_auto_clean.py` (regla de dos: se extrae aquí) con las articulaciones de la malla de arte; casco a `head` y vara a `stick` al 100 %; exporta `mole.glb` solo con huesos de deformación y las acciones de arte. | tech-artist | `tools/lib/blender/skin_auto_clean.py`, `game/assets/models/characters/mole.glb` | T-021.E3, → arte (malla Capataz en T-pose aprobada, acciones `probe`/`flag` y capas de estilo) | Blender | Q10; las 6 poses extremas de validación sin rotura visible (captura que revisa → arte); mismos nombres de hueso que el proxy para que la `AnimationLibrary` compartida valga sin cambios |
| T-021.E11 | **Integración de `mole.glb` final.** Importar con el mismo `BoneMap`, conectar a la `AnimationLibrary` compartida y a `MoleAnimatorTree`, volver a pasar la escena de prueba T-021.E6 con la malla final. | tech-artist (import) → gameplay-programmer (enganche) | `game/assets/models/characters/mole.glb.import`, `game/scenes/mole/mole.tscn` | T-021.E4b, T-021.E9, T-021.E10 | Godot | Q1–Q5, Q8, Q10, Q11 en verde en el JSON; Q7 sin interpenetración vara/manos–torso en ningún frame |
| T-021.E12 | **Revisión de código** de T-021.E2/E7/E8/E9 y limpieza de `studio_lib` (`locomotion_speed_sync.gd` si se usa dos veces). | lead-programmer | Veredicto en informe | T-021.E9b, T-021.E11 | Godot (solo `logs_read`) | **Aprobado** o lista fichero:línea; 0 errores en logs |

## Lo que no es de ingeniería (lo desglosa su responsable)
| ID | Pieza | Departamento | Bloquea a |
|---|---|---|---|
| T-021.D1 | Velocidad de juego del topo (3 m/s trote o 4 m/s carrerita), zancada y cadencia de `walk`/`run` según L-004; se escribe en `board.json` — **hecho: 3,0 m/s, `board.json` v3** | → diseño (game-designer) | T-021.E6 (umbrales a 2 velocidades), T-021.E7 |
| T-021.A1 | Malla Capataz en T-pose, extremidades separadas, loops en articulaciones, casco y vara aparte | → arte (artista-3d) | T-021.E10 |
| T-021.A2 | Acciones `probe` y `flag` pose a pose; capas aditivas de estilo sobre walk/run/victory/defeat | → arte (animador) | T-021.E10, T-021.E11 |
| T-021.A3 | Aprobación visual de la secuencia de T-021.E6 y de las poses extremas de T-021.E10 | → arte (director-arte) + CEO | T-021.E7 en adelante (con malla final) |
| T-021.C1 | Descargar Quaternius UAL 1+2 (versión sin root motion) a `art/source/3d/libraries/quaternius_ual/` | → CEO | T-021.E4b |

## Sin Quaternius / con Quaternius
- **Se puede hacer ya:** T-021.E1, E2, E3, E4, E5, E6 (con `walk_test` hecho por datos), E7 y E8 con el
  proxy, E9 y E9b. Es decir, toda la tubería, la escena de prueba y la capa procedural.
- **Espera a la descarga:** T-021.E4b y, por tanto, la versión de T-021.E6 con clips reales (la que se
  presenta al CEO como hito L-002) y T-021.E11.
- **Riesgo:** si el automapeo de nombres de UAL a `SkeletonProfileHumanoid` falla, T-021.E4 ya habrá
  dejado escrito cómo mapear a mano; plan B: retarget en Blender (`retarget_bake.py`, tech-artist).

## Orden recomendado de lanzamiento
1. En paralelo: T-021.E1 (Godot) + T-021.E3 (Blender) + T-021.E2 (código) + T-021.D1 (diseño).
2. T-021.E4 → T-021.E5 (bpy en Blender, GDScript sin app) → T-021.E6 (primer hito con proxy).
3. T-021.E7 → T-021.E8 → T-021.E9 → T-021.E9b.
4. Cuando llegue la descarga: T-021.E4b → repetir T-021.E6 con clips reales → aprobación (→ arte/CEO).
5. Cuando arte entregue: T-021.E10 → T-021.E11 → T-021.E12 → qa.
