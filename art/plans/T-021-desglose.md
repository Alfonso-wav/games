# T-021 — Desglose de arte: producir Tento v2, dirección A «Capataz»

Director de arte · 13-12-2026 · Rev. T-021.A0: IDs con prefijo de arte `T-021.A*` (L-006) y tiempos según
spec v1.3 §14. Para el Productor (copiar al backlog bajo T-021).
Brief: `art/briefs/minesweeper3d/brief_tento_v2.md` (v2.1) · Guía: `art/style-guide/minesweeper3d/style-guide.md` §7 v2.
Lecciones que aplican a todas las subtareas: L-001 a L-009.

Las piezas de otros departamentos llevan su ID del backlog entre paréntesis: `.D*` diseño, `.E*` ingeniería.

## Orden obligatorio (R6, L-002)

```
Fase 1  malla en bloque riggeable ─► revisión de atractivo ─► rig ─► walk/run de prueba
Fase 2  PRUEBA DE ANDAR EN GODOT ─► HITO: aprueban director de arte y CEO   (si falla en hombros o cadera → dirección C)
Fase 3  modelo de detalle ─► revisión ─► rig transferido
Fase 4  animaciones finales (propias + librería Quaternius + capa de estilo) ─► revisión final en Godot
```

La malla en bloque, el rig y la prueba de andar **no esperan a Quaternius**: el `walk` y el `run` de
prueba son propios, pose a pose. La librería solo entra en la fase 4 y solo para `idle`, `victory`
y `defeat` (y para `walk`/`run` si mejora lo propio).

## Tabla de subtareas

| ID | Subtarea | Responsable | Entregable (ruta) | Depende de | App | Criterio de aceptación |
|---|---|---|---|---|---|---|
| T-021.A0 | Alinear el brief v2 con spec v1.3 §14 y GDD v1.3 §10; renombrar IDs; marcar briefs v1 obsoletos | director-arte | `brief_tento_v2.md` v2.1; este desglose; avisos en `brief_3d.md` y `brief_animation.md` | D (spec v1.3 aprobada) | ninguna | Sin `flag_move_lock_s` ni `turn_in_place`; marcas en frames a 30 fps |
| T-021.A1 | Malla en bloque riggeable de A: cuerpo único con Skin/subdivisión y retopo, loops de deformación definitivos, piezas rígidas (casco, chaleco, carcaj y 3 banderitas, vara), colores planos de la paleta, T-pose | artista-3d | `art/source/3d/characters/mole_v2_block.blend`; capturas en `art/source/3d/_previews/tento_v2/T-021.A1_*.png` (turnaround en color y en matcap, 2 a cámara de juego sobre losa tapada y destapada) | — | Blender | 0 n-gons; ≤ 4.000 tris; medidas de guía §7.2 ±5 %; loops del brief §2 presentes; matcap sin manchas; ojos y hocico visibles en las capturas a cámara de juego; ninguna pieza hecha uniendo primitivas en el cuerpo |
| T-021.A2 | Revisión parte 1 (atractivo) de la malla en bloque. Si aprueba, su turnaround pasa a ser la imagen objetivo (R1) | director-arte | `art/briefs/minesweeper3d/T-021-review.md` §1 | A1 | ninguna (lee PNG) | Las 4 preguntas de atractivo del brief §6 contestadas con capturas; contraste de ojos y hocico ≥ 3:1 medido en la captura. Si falla la silueta, vuelve a concepto (no se parchea) |
| T-021.A3 | Rig humanoide por script (lista de huesos del brief §3), pesos automáticos y limpieza, 6 poses extremas | animador | Rig dentro de `mole_v2_block.blend`; `art/source/3d/_previews/tento_v2/T-021.A3_pose_*.png` | A2 | Blender | ≤ 30 huesos que deforman; ≤ 4 influencias por vértice; piezas rígidas al 100 % a su hueso; en las 6 poses, nada atraviesa el torso y la sección de deltoides y cadera es ≥ 70 % de la de reposo |
| T-021.A4 | `walk` (20 f, 1,2 m/s) y `run` (10 f, 3,0 m/s) de prueba, pose a pose, en el sitio, a 30 fps; exportación glb | animador | Acciones en `mole_v2_block.blend`; `game/assets/models/characters/mole_v2_block.glb`; tiras `T-021.A4_walk.png` y `T-021.A4_run.png` (cámara de juego y perfil, con número de frame) | A3, D1 | Blender | Brief §4 y guía §7.5: paso 0,40 / 0,50 m, ≤ 6 pasos/s; `footstep` en f0/f10 (`walk`) y f0/f5 (`run`); contact-down-passing-up visibles en la tira; rebote de cadera 0,03–0,05 m en `run`; regla de anchura ≤ 0,85 m |
| T-021.A5 | → ingeniería (E6): importar `mole_v2_block.glb` en Godot (BoneMap humanoide), ponerlo en el tablero con mezcla walk/run por velocidad y `TimeScale`, y sacar secuencias a cámara de juego (8 frames de `walk` y 8 de `run`, de espaldas y en 3/4) más primeros planos de hombro y cadera; medir el deslizamiento del pie | ingeniería (lo desglosa el lead-programmer) | Ruta que fije ingeniería (propuesta: `game/tests/captures/T-021/`) | A4 | Godot | Las secuencias existen y se ven a la distancia de juego; deslizamiento del pie de apoyo ≤ 0,03 m por paso medido por script |
| T-021.A6 | **HITO — revisión de la prueba de andar**: atractivo en movimiento (¿se mueve con peso?), deformación de hombros y cadera, contraste medido en Godot, giro sin patinazo. Decide **seguir con A o pasar a C** | director-arte (+ director-creativo, D5) → CEO (vía Productor, con capturas: L-003) | `T-021-review.md` §2 | A5 (E6) | ninguna (lee capturas) | Aprobado por director de arte **y** CEO. Si hombros o cadera fallan los criterios del brief §6, se cierra A y se rehace el desglose para C. Si el giro patina, primero `visual_turn_speed_dps` a 720 (spec §14), no un clip |
| T-021.A7 | Modelo de detalle sobre la malla en bloque aprobada (misma topología base y mismas proporciones): ojos con párpado, palas y garras, hocico, casco con nervio y franja, chaleco, carcaj y banderitas, bigotes, vara; UVs | artista-3d | `art/source/3d/characters/mole_v2.blend`; capturas `T-021.A7_*.png` (mismas vistas que A1) | A6 (A aprobada) | Blender | ≤ 4.500 tris con vara; ≤ 10 materiales por objeto con nombre de token; 0 n-gons; matcap limpio; UVs sin solapes; silueta igual a la del bloque aprobado (superpuesta, ±5 %) |
| T-021.A8 | Revisión en dos partes del modelo de detalle | director-arte | `T-021-review.md` §3 | A7 | ninguna (lee PNG) | Parte 1 (atractivo) aprobada antes de mirar números; parte 2 según brief §6 |
| T-021.A9 | Transferir el rig y los pesos del bloque al modelo de detalle (Data Transfer + limpieza), repetir las 6 poses extremas y pasar `walk`/`run` de prueba | animador | `art/source/3d/characters/mole_v2_anim.blend`; `T-021.A9_pose_*.png` | A8 | Blender | Mismos criterios que A3; `walk` y `run` de prueba se ven igual o mejor que en el bloque |
| T-021.A10 | → CEO: descargar Quaternius UAL 1 y UAL 2 (CC0, versión sin root motion; UAL2 Source recomendada) en `art/source/3d/libraries/quaternius_ual/` | CEO (lo gestiona el Productor) | Carpeta con los ficheros | — (en cuanto se pueda; solo bloquea A12) | ninguna | Ficheros presentes y licencia CC0 anotada |
| T-021.A11 | `probe`, `flag` y `blink` pose a pose (IK en Blender, horneado a FK), según brief §4 «Gestos» | animador | Acciones en `mole_v2_anim.blend`; tiras `T-021.A11_*.png` con número de frame | A9 | Blender | `probe` 12 f con `impact` en f3 y escucha del hocico en f4–9 (nada antes del toc); `flag` 12 f con `plant` en f4 (`flag_impact_delay_s` = 0,12 s, ±1 f), bandera clavada con la vara y palmadita al carcaj en f5–12; `blink` 5 f; sin `LINEAR` en el cuerpo; overlap de 1–2 f en cabeza, hocico y carcaj; la punta de la vara cae dentro de la losa de delante |
| T-021.A12 | → ingeniería (E4b): retarget de los clips UAL (idle, cheer, caída/sentarse y, para comparar, walk/jog) a `mole_v2` en Godot y `AnimationLibrary` compartida; capturas de cada clip a cámara de juego para que el animador elija | ingeniería (lo desglosa el lead-programmer) | Ruta de ingeniería | A9, A10 | Godot | Clips retargeteados sin poses rotas; capturas entregadas. Puede ir **en paralelo con A11** (otra app) |
| T-021.A13 | `idle` (90 f), `victory` (36 f) → `victory_loop` (60 f) y `defeat` (24 f) → `defeat_loop` (60 f): UAL + capas aditivas (2–4 claves) o propias; `walk`/`run` de UAL si se adoptan. Exportación final | animador | Acciones `*_add` en `mole_v2_anim.blend`; `game/assets/models/characters/mole_v2.glb`; tiras `T-021.A13_*.png` | A11, A12 | Blender | Brief §4: golpes de `victory` en f9 y f18; `defeat` cae sentado en f8 (mínimo obligatorio; banderitas volando y estornudo, deseables); último frame de `victory`/`defeat` = primero de su bucle; brazos y palas no atraviesan el cuerpo; regla de anchura en `idle`/`walk`/`run`; el carácter de A se reconoce (seguro, con peso, orgulloso) |
| T-021.A14 | → ingeniería: `AnimationTree` (blendspace por velocidad, `OneShot` de `probe`/`flag` y olfateo, victoria y derrota con bucle), marcas `footstep`/`impact`/`plant` por post-importación, capa procedural (look-at, muelles, inclinación) y mezcla de capas aditivas | ingeniería (lo desglosa el lead-programmer) | Escena del jugador en `game/` | A13 | Godot | Criterios de T-019 §5 y spec §14; secuencia de capturas en juego entregada |
| T-021.A15 | Revisión final en dos partes, en Godot y en movimiento | director-arte → CEO | `T-021-review.md` §4 | A14 | ninguna | Aprobado, o Aprobado con cambios con lista concreta |

**Fuera de arte, en paralelo:**
- **→ diseño:** velocidad a 3,0 m/s y spec §14 ya hechas (D1, spec v1.3). Carcaj que no se vacía:
  decidido (GDD §4).
- **→ ingeniería (lead-programmer):** A5, A12 y A14, más dejar de referenciar `mole.glb` v1 cuando
  llegue `mole_v2.glb` (ver riesgo de nombre en el brief §5 / spec §14).
- **→ VFX:** humo del estornudo en `defeat` (brief VFX aparte, cuando toque).

**artista-2d:** sin subtareas en T-021. Tento v2 no lleva texturas de imagen; el retrato para la
UI, si se pide, será una tarea aparte.

## Uso de aplicaciones (una instancia de cada a la vez)

- **Blender:** A1 → A3 → A4 → A7 → A9 → A11 → A13, en serie. Nunca dos a la vez.
- **Godot:** A5 → A12 → A14, en serie.
- Pares en paralelo permitidos: **A11 (Blender) con A12 (Godot)**. A10 (descarga del CEO) corre en
  paralelo con todo.
- Las revisiones (A2, A6, A8, A15) y A0 solo leen; no abren aplicaciones.

## Plan B (si A6 falla en hombros o cadera)

Se cierran A7 a A15 de A. El director de arte reescribe guía §7 y brief para C «De cuerda» (piezas
rígidas, sin pesos) y se rehace el desglose desde la malla en bloque. Aprovechables: el rig base, la
cadena de importación en Godot y la cuenta de locomoción (C anda por bamboleo a cualquier velocidad).
