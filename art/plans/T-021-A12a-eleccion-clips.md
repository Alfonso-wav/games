# T-021.A12a — Elección de clips UAL para Tento

Yumiko Abad (animador) · 14-12-2026 · Sin Blender (criterio sobre el informe E4b, las capturas y los números).
Manda la spec T-003 v1.4 §6.5 y §14, y el brief v2.1 §4. Todo a 30 fps.

## 1. Decisión en una línea

UAL sirve para **idle** (base + capa) y para **datos de referencia** del tronco y los brazos de `walk`/`run`.
`walk`, `run`, `victory` y `defeat_loop` son **propios pose a pose**. `defeat` mezcla los 8 primeros frames de
UAL con poses propias. Una capa aditiva **no arregla el paso**: ver §3.

## 2. Tabla de decisión

| Clip | Decisión | Origen | Frames | Qué hace falta |
|---|---|---|---|---|
| `idle` | **UAL1 `Idle`** + `idle_style_add` | UAL (75 f) retemporizado a 90 f (TimeScale 0,833, respiración más lenta, le va a la pera). Descartado `Idle_Torch` (38 f: habría que ralentizar 0,42x) y `Idle_FoldArms` (atraviesa la barriga) | 90, bucle | Capa de 3 claves: `RightLowerArm` flexión del codo +70° en X local (la mano sube; vara de pie en la mano); peso en la pierna izquierda (`Hips` Y local −4°: lado izq. arriba, cae la cadera de la pierna libre; rodilla der. flexionada); `LeftUpperArm` abducción 10–15° (el codo se separa del costado hacia fuera, +X; eje del rig UAL **[a verificar en el rig]**; aire a la barriga). Horneada |
| `walk` | **Propio** (A4). `Walk` de UAL solo como referencia | Poses clave propias; torso, brazos y curva de cadera tomados de `Walk` | 20 | §3. `footstep` f0 y f10 |
| `run` | **Propio** (A4). `Jog_Fwd` como referencia (no `Sprint`) | Idem | 10 | §3. `footstep` f0 y f5 |
| `victory` | **Propio**, sin clip UAL como base | 7 poses clave (§4) | 36, no bucle | Golpes de vara en f9 y f18; último frame = f0 de `victory_loop` |
| `victory_loop` | **UAL1 `Idle_Torch`** + `victory_style_add` | Retemporizado a 60 f (TimeScale 0,63: balanceo lento de satisfecho). `Dance` descartado: es fiesta, el brief pide orgullo | 60, bucle | Capa: pecho fuera (columna +8–10°), hombros atrás, cabeza alta, vara de pie. El meneo de hocico es de `snout`, no existe en UAL: claves propias |
| `defeat` | **Mixto**: `Hit_Knockback` f0–8 + poses propias | f0–8 de UAL a velocidad nativa (8 f = 0,27 s, el empujón hacia atrás); f8 sentado con *squash* propio | 24, no bucle | §5. Descartado `Sitting_Enter`: sentarse en una silla invisible, con las piernas a 90°, no es caer de culo |
| `defeat_loop` | **Propio** | Brief: «Propio». `Sitting_Idle` solo de referencia de respiración | 60, bucle | Piernas hacia delante, cabeza en círculo pequeño, bigotes caídos, casco torcido |

Condición para `defeat`: no he visto `Hit_Knockback` más allá de la tira. Antes de adoptar f0–8 hay que mirarlos
frame a frame; si el cuerpo no sale limpio hacia atrás, f0–8 también son propios. No cambia el plazo.

## 3. `walk` y `run`: por qué no basta una capa aditiva

Números (guía §7.2: pierna 0,35 m; informe E4b §3, escala 0,349):

| | UAL escalado | Spec | Desajuste |
|---|---|---|---|
| `Walk` | paso 0,22 m (0,63 piernas), 40 f | 0,40 m (1,14 piernas), 20 f | paso x1,8, ciclo /2 |
| `Jog_Fwd` | paso 0,91 m (2,6 piernas), 28 f | 0,50 m (1,43), 10 f | paso x0,55, ciclo /2,8 |
| `Sprint` | paso ~1,05 m, 20 f | 0,50 m, 10 f | paso x0,48 (peor que `Jog`) |

- Una capa aditiva suma un desplazamiento por hueso. No multiplica la zancada ni cambia el ciclo, y el apoyo
  sigue en las fases de UAL. El problema es de **amplitud y de tiempo**, no de estilo.
- La alternativa (ganancia x1,8 sobre la rotación de las piernas, retemporizar, y fijar los pies con IK) ya es
  rehacer las piernas. Con las piernas propias no se gana nada con la capa.
- El TimeScale tampoco (L-017): retemporizar `Walk` a 20 f da la cadencia (3 pasos/s) pero con paso de 0,22 m;
  los pies patinarían ~45 % del paso, contra el límite de 0,03 m del brief §6.
- Aceptar la cadencia de UAL (opción a de Miriam) rompe la spec: 5,4 pasos/s con pasitos, y en `run` zancadas de
  2,6 piernas, que es un salto (L-004).
- Estimación a confirmar en Blender: la cadera escalada de `Walk` sube y baja ~1,4 cm; T-019 Q4 pide ≥ 3 cm.
  Otro motivo para tener las piernas y la cadera propias.
- Para el paso de la spec, cada pierna oscila ≈ ±35° en `walk` (2·0,35·sen θ = 0,40) y ≈ ±45° en `run`.

**Método (A4):** importo `UAL1_Standard.glb` de `art/source/3d/libraries/quaternius_ual/` en una escena aparte.
Copio de `Walk` y de `Jog_Fwd` los ángulos de `spine`, `chest`, `head`, brazos y la curva de la cadera en las
fases contact, down, passing y up, que no dependen de la longitud de pierna. Las piernas van con IK de pie
y paso de la spec, y se hornean a FK. Las poses salen como datos (`pose_keys_from_data`), con *easing*,
overlap en cabeza, hocico y carcaj (2–3 f en `run`) y la pera: balanceo de cadera ±6°, vara al hombro con el
brazo derecho casi quieto. Eso mantiene lo que UAL tiene bueno (arcos, contra-rotación) con el paso de Tento.

**Plan B** (si A6 rechaza el andar propio): UAL `Walk` retemporizado a 20 f con ganancia x1,8 en piernas y pies
con IK, y `Jog_Fwd` a 10 f con ganancia x0,55. Más trabajo y peor encaje con el brief; solo si hace falta.

**Provisional:** hasta que lleguen los propios, `tento_ual_library.tres` sigue con `Walk` y `Jog_Fwd`. Sirven para
probar el árbol, no para aprobar el movimiento.

## 4. `victory` (36 f), poses clave

No hay «cheer» en UAL, y ningún clip trae el golpe de vara vertical. De `Idle_Rail_Call` me quedo solo con la
idea del brazo en alto. Poses (hueso → qué), con 3 f de bajada y rebote `BACK` en cada golpe:

| Frame | Pose |
|---|---|
| f0 | Pose de `idle` (el fundido de 0,15 s entra desde ahí) |
| f6 | Vara arriba a una mano por encima de la cabeza, de puntillas, `Spine`+`Chest` X local −5° en total (extensión: la columna se arquea hacia atrás, carga el golpe) |
| f9 | **Golpe 1**: vara al suelo, cuerpo baja 2 cm, remate `BACK` |
| f14 | Sube la vara a media altura, hombros arriba |
| f16 | Carga del segundo, algo más alta que f6 |
| f18 | **Golpe 2, más fuerte**: cuerpo baja 4 cm y rebota, `BACK` más marcado, carcaj con 2 f de retraso |
| f24 | Pecho fuera: `Chest` X local −8° (extensión: el pecho sube y se abre, hombros atrás; la v1 lo escribía «+8°»), empieza el meneo de hocico (f24–36) |
| f30 | Pecho al máximo: `Chest` X local −10°; cabeza alta (`Head` X local negativo = barbilla arriba) |

Convención (T-497, la de A6v3 §3): `Hips`/`Spine`/`Chest` X local positivo = el tronco se inclina hacia delante; negativo = extensión hacia atrás. `Neck`/`Head` X positivo = baja la barbilla. Esta tabla es del rig v2/UAL (histórica): si se reutiliza en Tento v31, comprobar el signo con un frame suelto. El «columna +8–10°» de `victory_loop` (§2) es la misma extensión: `Chest` X −8 a −10°.
| f36 | **= f0 de `victory_loop`** (se hornea desde el bucle ya hecho, no al revés) |

## 5. `defeat` (24 f)

f0–8: `Hit_Knockback` (o propio) con empujón hacia atrás, pies fuera del suelo en f4–6. **f8: cae sentado** con
*squash* de cadera (-3 cm, escala Y de `hips` 0,9 solo en f8–10, sin muelle activo: guía de T-019). f8–14 rebote
de asiento. f14–24 asienta hasta la pose de `defeat_loop` f0. Casco torcido desde f10 (solo el casco). Deseables
con holgura: banderitas en arcos y estornudo (f18–24). **Mínimo obligatorio**: cae de culo y se queda sentado.

## 6. Marcas `footstep` (frames a 30 fps)

| Clip | Ciclo | Marcas | Pie |
|---|---|---|---|
| `walk` (final) | 20 f | **f0, f10** | izquierdo f0, derecho f10 |
| `run` (final) | 10 f | **f0, f5** | izquierdo f0, derecho f5 |

Coinciden con `board.json` (`walk_footstep_frames`, `run_footstep_frames`): no cambia nada en ingeniería.

Para los clips UAL provisionales no he podido medirlos (sin Blender ni Godot). Regla para Miriam: marca = primer
frame del apoyo, el de mínima altura del tobillo con velocidad vertical ≈ 0 (AnimMetrics). Sea `c0` el contacto
del pie izquierdo: `Walk` (40 f) → `c0` y `c0 + 20`; `Jog_Fwd` (28 f) → `c0` y `c0 + 14` (simetría de la
marcha, ±1 f). Son solo para el provisional.

## 7. Qué necesita cada uno

**Fernando (gameplay-programmer, E7c)**
- Velocidad de autor ≠ punto del BlendSpace (L-017). Provisional UAL: `Walk` **0,33 m/s** (ciclo 1,333 s),
  `Jog_Fwd` **1,95 m/s** (ciclo 0,933 s); estimados con escala 0,349, a confirmar con el rig real.
  Con ellos el `TimeScale` sale 3,6 y 1,54: cadencia fea, solo para probar.
- Clips finales: autor = 1,2 m/s (`walk`, 20 f) y 3,0 m/s (`run`, 10 f), iguales a los puntos del
  BlendSpace. Los valores de §6.5 valen tal cual, sin retocar la spec. Un par de claves en `board.json` para
  la velocidad de autor, separadas de `walk_anim_speed_mps`/`run_anim_speed_mps`, y las longitudes reales de
  los clips al calcular `gait_time_scale()` (L-015); cuando entren los propios, los dos pares coinciden.
- `idle` (90 f) en Blend2 fuera del BlendSpace. `victory`/`defeat` sin bucle → `*_loop` a final de clip.
- Marcas: §6, desde `board.json`. Las de `impact`, `plant` y los golpes de `victory` (f9, f18) son de referencia.

**Miriam (tech-artist)** — nombres finales en `tento_ual_library.tres` / `mole_v2.glb`
- `idle`, `walk`, `run`, `probe`, `flag`, `victory`, `victory_loop`, `defeat`, `defeat_loop`, `blink`,
  `idle_sniff_add`. Las capas de estilo (`*_style_add`) **se hornean**: no llegan al juego.
- Cambio en `ual_clip_table.json`: `idle` = `Idle`; `victory_loop` = `Idle_Torch` (no `Dance`); `victory` =
  `Idle_Rail_Call` solo como relleno hasta A13; `defeat` = `Hit_Knockback` (no `Sitting_Enter`);
  `defeat_loop` = `Sitting_Idle` como relleno. `walk`/`run` UAL (`Walk`, `Jog_Fwd`) quedan como provisional.
- Medir los contactos de `Walk` y `Jog_Fwd` (§6) solo si se va a usar el provisional más de unos días.
- Bucle perfecto: el frame N de cada clip cíclico es igual al f0; la longitud exacta es N/30 s.

## 8. Riesgos

- L-002: pose a pose sin ojo humano sale rígido. Mitigación: datos de UAL en tronco y brazos, *easing*, `BACK`,
  overlap, y tira de frames con número a cámara de juego y de perfil antes de entregar.
- `victory` es el clip más expuesto: todo propio y con dos golpes que han de caer en f9 y f18 (±1 f).
- Las velocidades provisionales son estimaciones (0,349). Las finales se miden con AnimMetrics en A5.
- No he visto los clips en movimiento: `Hit_Knockback` f0–8 e `Idle_Torch` retemporizado se aprueban con tira.

## 9. Siguiente paso

A3 → A4 (`walk`/`run` propios) y, más tarde, A13 (`idle`, `victory`, `defeat` y los dos bucles).
