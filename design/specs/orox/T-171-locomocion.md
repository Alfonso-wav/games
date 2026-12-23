# T-171 · Locomoción de Orox (amplía T-145.7)

> Orox aparcado (T-364, CEO 2026-12-17). No se lee con `use_orox = false`.

Kenji (game-designer) · 2026-12-16 · Modo desarrollo · Datos: `design/data/orox/locomotion.json` (copiar a `game/data/`, L-011).
Identidad (`studio/IDENTIDAD.md`): Orox se mueve sigiloso y con peso. Nada de rebotes ni exageración. Pilar: presencia física creíble, sin dibujo animado.

## 1. Fuente
Clips de T-165 en `orox_block_rig.glb`, 30 fps, bucle exacto, patinaje 0 mm. Sustituyen el bob procedimental de `OroxPoser` (T-164b).

| Clip | Frames | Ciclo | Velocidad de autor | Excursión de apoyo (`stance_excursion_m`) | Cadencia de pasos |
|---|---|---|---|---|---|
| idle | 90 | 3,0 s | 0 | – | – |
| walk | 16 | 0,533 s | 0,97 m/s | 0,32 m | 3,75 pasos/s |
| run | 12 | 0,400 s | 2,25 m/s | 0,36 m | 5,0 pasos/s |

`stance_excursion_m` (antes «zancada/paso», `stride_per_step_m`) es lo que recorre el pie en apoyo respecto al cuerpo (`sh` en la fórmula), **no** la longitud de paso. Cadencia × excursión no da la velocidad (3,75 × 0,32 = 1,2 ≠ 0,97). El código usa siempre `author_speed_mps`.

Comprobación: v = 2·sh / (duty · T) → walk 2·0,16/(0,62·0,533) = 0,97; run 2·0,18/(0,40·0,40) = 2,25. Coincide con T-165.

## 2. Estados y umbrales (velocidad real horizontal, m/s)
- **idle**: v < 0,08 (entra) ; sale al superar 0,15. Histéresis para que no parpadee.
- **walk**: de 0,15 a 1,30 solo walk.
- **mezcla walk/run**: de 1,30 a 1,70, peso run = (v − 1,30) / 0,40, peso walk = 1 − peso run. Se evita el salto de zancada.
- **run**: v ≥ 1,70 solo run.
- Suavizar la velocidad que alimenta el animador: aceleración 6 m/s², frenada 8 m/s² (Orox arranca y para con inercia, no en seco). La velocidad es la **real horizontal** del cuerpo (`Vector2(velocity.x, velocity.z).length()`), no la del input, para no patinar contra paredes.
- **Tiempo mínimo en estado** `idle_min_dwell_s = 0,1`: tras entrar en idle o en Move no se permite la transición contraria hasta pasados 0,1 s. Anti-parpadeo con ruido de velocidad; la histéresis cubre casi todo.
- **Velocidad objetivo mínima** `min_target_speed_mps = 0,34` (decisión del punto 2, ver §3): si el input pide moverse, el objetivo nunca queda entre 0 y 0,34 m/s; es 0 (zona muerta del stick) o ≥ 0,34.

### 2b. Estructura de AnimationTree (T-172)
- StateMachine de dos estados: `Idle` y `Move`. Dentro de `Move`, un BlendSpace1D con walk en 0,97 y run en 2,25 m/s (`blend_space.points_mps`, `min_space` 0, `max_space` 2,25, interpolado) y `sync_mode = cyclic_mutable`; después un único TimeScale a la salida del BlendSpace.
- Idle no es punto del BlendSpace: conserva sus tiempos de mezcla (§4) y el arranque en frame de apoyo.
- Valor de entrada del BlendSpace: no la velocidad directa, sino `lerp(0,97; 2,25; clamp((v − blend_start)/(blend_end − blend_start), 0, 1))` (campo `blend_space.input_mapping`). Así se respeta el reparto de §2 (walk puro hasta 1,30, run puro desde 1,70).
- `sync_mode = cyclic_mutable` funciona porque walk y run tienen contacto de talón en fase 0 (izq.) y 0,5 (dcho.). Si cambia un clip, deben conservarse esos contactos.
- Condiciones: el script calcula con la histéresis de §2 los booleanos `moving` y `not_moving` y los escribe en `parameters/conditions/`; transiciones Auto, `switch_mode` Immediate con el `xfade_time` de §4.
- [DECISIÓN PENDIENTE de verificación técnica, T-164d]: nombre del parámetro del TimeScale, longitud de ciclo con Cyclic Mutable y que el escalado no se duplique; probar en 4.8 con test headless (v = 0,97 y 2,25 → 2 pasos por ciclo).

## 3. Escalado de la velocidad del clip
- `walk.speed_scale = clamp(v / 0,97, 0,35, 1,30)` (antes mínimo 0,5).
- Con el AnimationTree de §2b se puede usar un solo TimeScale: `scale = clamp(v / v_autor(w), 0,35, tope)` con `v_autor(w) = lerp(0,97; 2,25; w)` y `w` = peso de run. Los topes siguen saliendo del JSON.
- **Patinaje a baja velocidad (decisión):** con mínimo 0,5 el pie iba a 0,485 m/s con v = 0,15 (3x la real). Se baja el mínimo a **0,35** (pie a 0,34 m/s mínimo) **y** se cuantiza el objetivo: `min_target_speed_mps = 0,34`, así no se mantiene en régimen una velocidad entre 0 y 0,34. Lo que queda es el tránsito por acelerar/frenar: de 0,15 a 0,34 m/s a 6 m/s² son ≈ 32 ms, imperceptible. Justificación: solo bajar el mínimo deja a 0,15 un pie a 0,34 (2,3x) sostenible con stick analógico; solo cuantizar obligaría a un ritmo a 0,5 que en un sigiloso se siente rápido; la fusión con idle exigiría un tercer peso en el árbol y rompería la separación Idle/Move de §2b. Con ambas medidas, el pie ≤ 2,3x la velocidad real solo ~30 ms y no hay régimen estable con patinaje. A 0,35 de escala el clip se ve lento pero sigue siendo un paso creíble (ciclo 1,52 s).
- `run.speed_scale = clamp(v / 2,25, 0,75, 1,0)`.
- Fuera del rango de mezcla el escalado es exacto (sin patinaje). Dentro de 1,30–1,70 ambos clips van en su tope (walk 1,26 m/s, run 1,69 m/s): patinaje máximo ≈ 4 % visible, aceptado a cambio de no deformar el paso. Idle a 1,0.
- Se sustituye `walk_clip_speed_per_mps = 0,6` de `orox_poser.gd` (calibrado al clip de prueba `walk_test`) por estas fórmulas.

## 4. Tiempos de mezcla (s)
| Transición | Tiempo |
|---|---|
| idle → walk | 0,18 |
| walk → idle | 0,25 |
| walk ↔ run | 0,20 / 0,25 (si no se usa el blend continuo de §2) |
| run → idle | 0,30 |
| acción (probe, flag…) entra / sale | 0,10 / 0,20 |
Al volver de idle a andar, empezar walk en el frame de apoyo más cercano (0 u 8) para que el primer paso suene en sincronía.

## 5. max_speed recomendada
**2,25 m/s** (run de autor). El config pedía walk 1,2 y run 3,0, pero el rig de Orox solo alcanza 0,357 m de pierna (T-165): subir a 3,0 daría patinaje del 33 %. Velocidad de paseo por defecto (input suave): **0,97 m/s**. [DECISIÓN PENDIENTE: si el CEO quiere run más rápido, pedir a Yumiko/Miriam un clip nuevo; no subir max_speed sin clip.]

## 6. Pasos para SFX (T-168)
Contactos de talón, fotograma del bucle (0 = L), a 30 fps:

| Clip | Pie izq. | Pie dcho. | Tiempo en ciclo |
|---|---|---|---|
| walk | f0 | f8 | 0,000 s / 0,267 s |
| run | f0 | f6 | 0,000 s / 0,200 s |

Despegue de punta (informativo): walk f10 (L) y f2 (R); run f5 (L) y f11 (R).
Cableado (T-172): **un solo detector en código**, no pistas de método por clip (en mezcla disparan los dos clips). Cada frame de física, con el estado `Move` activo y sin acción, `phase = get_current_play_position() / get_current_length()`. Hay paso cuando la fase cruza 0,0 (izq.) o 0,5 (dcho.), `footsteps.phase_contacts`, comparando fase anterior y actual y tratando `anterior > actual` como cruce de 0 (bucle). La fase es relativa al ciclo, así que no depende de speed_scale. `contact_frames` y `contact_times_s` quedan como referencia de autor. El clip de SFX se elige por peso de run (< 0,5 walk, si no run).
- Reproducir `orox_step_walk_*` desde el clip walk y `orox_step_run_*` desde run, uno aleatorio sin repetir el anterior; tono ±4 %.
- Volumen: lo fija `game/scripts/autoload/audio.gd` (`@export orox_step_walk_db` +1,2 dB, `orox_step_run_db` −1,3 dB; nivelado T-176b/T-173), no el JSON. En mezcla solo suena el clip con peso ≥ 0,5, sin escalado por peso. Un paso por contacto de fase (0 / 0,5); en Orox no hay respaldo por distancia.
- Cambio 2026-12-16 (T-182): retiradas de `locomotion.json` las claves `footsteps.volume_db` (walk −6, run 0) y `blend_scale_with_weight`; sustituidas por `levels_note`. Los −6/0 dB y el escalado por peso quedan obsoletos.
- Intervalo mínimo entre pasos 0,12 s (protege contra saltos de bucle).
- Pasos simétricos (como T-148). Sin pasos en idle ni durante acciones.

## 7. Casos límite
- v entre 0,08 y 0,15 sin estar andando: se mantiene idle (histéresis).
- Cambio brusco de dirección: la velocidad suavizada evita el chasquido de clip; la orientación del cuerpo es cosa del controlador.
- `snap_to_rest()`: parar clips, idle, sin SFX.
- Si falta el clip walk o run: caer al otro y registrar un aviso, no fallar.

## 8. Criterios de aceptación (QA)
1. En 0,97 m/s suena y se anima walk a velocidad de autor, sin patinaje visible.
2. A 2,25 m/s suena y se anima run a velocidad de autor.
3. Entre 1,30 y 1,70 m/s no hay salto de pose (mezcla continua).
3b. Con stick suave nunca se sostiene una velocidad entre 0 y 0,34 m/s; el walk mínimo escala 0,35.
3c. Un cambio idle↔Move no se revierte antes de 0,1 s.
4. Parar el movimiento vuelve a idle sin pasos fantasma.
5. Cada contacto de pie coincide con un SFX (±1 fotograma) y nunca hay dos a menos de 0,12 s.
6. `locomotion.json` copiado a `game/data/` y leído desde ahí (sin números fijos en el script).

## 9. Assets
Ninguno nuevo. Usa T-165 (clips) y T-168 (`orox_step_walk_*`, `orox_step_run_*`).
