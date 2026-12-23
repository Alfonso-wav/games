# T-235 — Ojos de neón de Orox v3: comportamiento por estado

> Orox aparcado (T-364, CEO 2026-12-17). No se lee con `use_orox = false`.

**Versión 1.1 · 2026-12-17 (T-270.1: derrota exenta de la banda de halo, D-038 a)** · Game designer (Kenji) · Modo desarrollo.
Datos: `design/data/orox_eyes.json` (manda sobre esta spec si difieren en un número).
Fuentes: orden del CEO (esferas encastradas, azul neón intenso), `art/briefs/orox/T-209-orox-v3.md` §4,
`studio/IDENTIDAD.md`, D-019 y `design/specs/orox/T-191-tic-ojo.md` (tic), L-229 (umbral de glow),
`game/scripts/mole/mole.gd`, `mole_animator.gd`, `orox_eye_tic.gd`, `game/scenes/mole/mole.tscn`.
Referencias: `design/reference/orox/T-235-referencias.md`.
La reciben T-209.5 (materiales en Godot) y `gameplay-programmer` (integración).

## 1. Objetivo y pilar

Los ojos son la única fuente de luz propia de Orox, un cuerpo negro-azulado en salas oscuras.
Tienen tres funciones:

- **Leerse:** que Orox se encuentre en cualquier plano.
- **Contar el estado del personaje sin texto:** tensión, esfuerzo, fallo y alivio.
- **Ser el defecto visible del cuerpo de segunda mano:** el tic de D-019.

Pilares «el cuerpo cuenta» e identidad: lúgubre y cyberpunk, imperfecto, nunca gracioso.

**Regla de oro: el color no cambia nunca.** El azul es la identidad. La emoción va solo en la energía, el pulso y el núcleo.

**Aclaración de alcance.** El encargo hablaba de estados de enemigo: alerta, persecución, ataque y aturdido. En el script no existen. Orox es el personaje **jugable** (`Mole`, `CharacterBody3D`). Esta spec cubre solo los estados reales del script.

La «amenaza» que leen los ojos no es la de Orox hacia el jugador. Es el peligro del tablero que Orox siente. Esa capa es una **[PROPUESTA]** (§6) y sale de un dato que ya existe: `PressureMeter.display_pressure()`.

## 2. Estados que existen en el script

| Fuente | Estado | Cómo entra |
|---|---|---|
| `MoleAnimator` (`state_changed`) | `idle`, `walk`, `run` | `mole.gd::_update_locomotion` según la velocidad |
| `MoleAnimator` | `probe` | acción de sondeo |
| `MoleAnimator` | `flag`, `flag_v5`, `unflag` | acciones de bandera |
| `MoleAnimator` | `victory`, `victory_loop` | `_on_game_won` |
| `MoleAnimator` | `defeat`, `defeat_loop` | `_on_mine_exploded` |
| `Events` | `look_view_changed(active)` | vista «Mirar» |
| `Events` | `game_paused` / `game_resumed` | pausa |
| `Events` | `cine_state_changed(active)` | cinemática (`set_cine_control`, `cine_pose`) |
| `Events` | `defeat_blackout_changed(active)` | negro de derrota: empieza en `flash_s` = 0,1 s y dura `black_cut_s` = 0,4 s (`board.json`) |
| `Events` | `board_reset` | reinicio de ronda |
| Capa | tic (`OroxEyeTic`) | temporizador propio (T-191) |
| Marcadores | `impact`, `plant` | `marker_reached` del animador |

Los estados del animador son **base**: solo hay uno activo. Los eventos son **modificadores** que se suman encima. El tic y los picos son **capas**.

**Escucha recomendada.** El estado base se lee de `animator.state_changed`, conectado directamente. No se usa `Events.mole_anim_state`, porque `mole.gd` lo silencia durante las cinemáticas y en cine también hay que seguir los clips de `cine_pose`.

## 3. Modelo de valores (y por qué es reentrante)

### 3.1 Canales

Hay cuatro canales por ojo:

- `iris_energy` y `core_energy`: uniforms del ShaderMaterial, T-209.6a.
- `core_scale`
- `light_energy`: OmniLight de contacto del ojo.

Además, el zumbido tiene `volume_db` y `pitch_scale`.

### 3.2 Reposo

El reposo se lee **una sola vez**, al enlazar el ojo (`_bind_eye`), del material y de la luz. Los valores de referencia del brief son:

- iris 3,0–4,0 (el respaldo del script es 3,5)
- núcleo 6–8 (respaldo 7,0)
- `core_scale` 1,0
- luz 0,3–0,8

Estos valores **no se copian** en el JSON: el dueño es el material de T-209.5 (L-011).

### 3.3 Fórmula por fotograma

Para cada canal `c` de cada ojo:

```
objetivo_c      = reposo_c × mult_estado_c × comp_distancia_c × (1 + presión_c) × pico_c
respiración     = 1 + amp × sin(2π · f · reloj)
mostrado_c      = clamp(suavizado_c × respiración, límites) × tic_c
```

`suavizado_c` va del valor mostrado al empezar la transición hasta `objetivo_c`. Usa smoothstep en `enter_s` segundos.

### 3.4 Reglas de reentrada

1. **Objetivos absolutos.** Cada estado da un multiplicador sobre el **reposo guardado**, nunca sobre el valor actual. Entrar y salir de un estado 1000 veces deja exactamente `reposo × 1,0` en `idle`.
2. **Transiciones por tiempo.** Una transición es `lerp(desde, objetivo, smoothstep(t/enter_s))`. `desde` es el valor mostrado en el instante del cambio. Si llega otro cambio a mitad, se toma el valor mostrado de ese fotograma como nuevo `desde`. No hay saltos ni acumulación.
3. **Respiración con reloj único.** La fase sale de un reloj global que nunca se reinicia por estado. Si cambian `f` o `amp`, se interpolan con el mismo `enter_s`. Al cambiar de estado no se reinicia la fase, así que no hay saltos.
4. **El tic multiplica al final** (`× lerp(1, energy_factor, pulso)`) y no escribe en el valor base. `OroxEyeTic.restore()` sigue devolviendo todo al reposo.
5. **`board_reset` hace un *snap*.** Todo vuelve a `idle` en 0 s y se limpian picos, la secuencia de derrota y la presión. El zumbido se desliza en 0,3 s.
6. **Límites duros:**
   - iris y núcleo entre 0,25 y 1,9 × reposo: **nunca 0**, el ojo flaquea pero no se apaga (T-191)
   - `core_scale` entre 0,7 y 1,3
   - luz entre 0,2 y 1,8 × reposo

### 3.5 Color

El color es el mismo en todos los estados:

- iris `#1A6EFF` (rango cerrado `#1A6EFF`–`#2A78FF`; D-031 a, T-244. Se retira el tramo `#1A60FF`–`#1A6DFF`: con deuteranopía queda a 2,9 del 4)
- núcleo `#C8E4FF`
- anillo limbal con emisión × 0,2

**Prohibido:**

- virar a rojo o ámbar: es código de mina y de número
- salir del rango del iris por el lado violeta: R entre `0x1A` y `0x2A`, G entre `0x6E` y `0x78`, B = `0xFF`
- acercarse al número 1 (`#2FA8FF`): solo en visión normal se exige ΔE00 ≥ 10 (es una medida de color, no de daltonismo)
- confundirse con el 4 (`#6B2DFF`) en daltonismo: el color no es el criterio (el iris no puede cambiar). Se valida solo con el criterio E8 de abajo

En la captura, el anillo debe quedar con tono 210–235° y saturación HSV ≥ 0,55.

#### Criterio E8: ojo frente al 4 en daltonismo (D-031 a)

Medida en `game_cam` a 3,2 m, con Orox junto a un 4 y atravesándolo, con la captura pasada por deuteranopía y protanopía (Machado 1,0; con `--vienot`, también Viénot). Se mide con `tools/lib/pipeline/cvd_e8_measure.py` (`--eye X,Y --glyph X,Y [--base sin_orox.png]`). Pasa si cumple las cuatro, en normal, deuteranopía y protanopía (**v2, D-047 a, T-350.2**: el ojo se mide por su punto brillante, no por la mancha con halo y cara):

| Eje | Criterio | Cifra |
|---|---|---|
| Máscara | Todas las manchas del ojo se miden con L\* ≥ **65** (antes 30: incluía la cara del robot) | `cvd_e8_measure.py` con máscara 65 |
| Forma | Aspecto (ancho/alto) de la mancha del ojo (máscara 65) | **0,80–1,25 (cerrada, T-350.3).** Medido en la escena de prueba v3 (T-350.1): w/h 1,125 y `eig_ratio` 1,09–1,11 en normal, deuteranopía y protanopía (mancha de 9×8 px, ~57 px). Cabe con margen; la banda 0,80–1,80 se descarta (el núcleo no sale rasgado) |
| Escala | Área de la mancha del ojo (máscara 65) / área **lit del glifo 4 (L\* ≥ 30)** más cercano de la misma captura | **≤ 0,15** (antes ≤ 0,04). El numerador está medido: 56–57 px por ojo. El denominador se mide **con máscara 30**, no 65: con 65 el glifo son solo sus LEDs más brillantes (49–75 px) y el cociente da 0,76–1,16, que no significa nada. En T-244 el glifo lit medía ~800 px (→ ≈ 0,07, margen ×2). **Se fija en T-209.5** (re-medida con el glb integrado; hace falta que `cvd_e8_measure.py` calcule el área del glifo con máscara 30). Hasta entonces el criterio queda en ≤ 0,15 sin dato integrado |
| Núcleo | L\* del núcleo y su separación del brillo máximo del glifo 4 en la misma captura | núcleo ≥ **77** y al menos **5 L\*** por encima del brillo máximo del 4 |
| Halo | Anillo del ojo (corona de 4–10 px), mediana | ≤ **28 L\*** en visión normal (antes < 30, P9). **No se mide en la derrota** (apagado narrativo, D-038 a; §4) |
| Pareja | Dos núcleos a la distancia interocular del brief v3 | distancia medida = interocular ± 3 px (`--eye-dist`, `--eye-tol 3`), salvo oclusión. T-350.1 midió 38,1–38,3 px en la escena de prueba v3 (fuera de 35 ± 3): **se fija en T-209.5** con el glb integrado (puede ser la escena de prueba y no el modelo); no se ajusta el 35 ni la tolerancia antes |

- **Suelo del núcleo:** L\* ≥ **77** a cámara de juego en todo estado, incluido el valle del tic (antes 85). En la derrota (núcleo × 0,45) solo se admite por debajo durante la secuencia de §5.3 (`defeat_eyes`, que no cambia).
- **Si falla el halo o la escala** (halo demasiado grande en deuteranopía), se reduce el halo (`glow_intensity` o el sprite de distancia). El color del iris y el multiplicador del núcleo no se tocan. Si baja el halo y choca con el pulso, manda P1 (≥ 4 L\* en daltonismo) y se acepta el anillo en 30–32.
- **Captura B (Orox atravesando el 4):** el glifo se disuelve, así que solo exigen Pareja, Núcleo ≥ 77 y Forma del ojo. «Núcleo − glifo ≥ 5», Escala y Halo-vs-glifo no aplican. Pasa E8 si A cumple todo y B cumple esas tres.
- **RETIRADOS en T-350.2 (D-047 a):** caída núcleo → anillo ≥ 60 L\* y «el 4 no da ese salto» (la cifra pasa a dato informativo); aspecto alto/ancho del glifo ≥ 1,50. Motivo: L-296, umbrales escritos sin cruzar con la geometría real a 720p (cámara de juego a 3,2 m). Medido en T-244 (propuesta `design/reviews/T-350-e8-umbrales.md`): núcleo 79–82,5 (nunca 85), caída 47–49 (la cara iluminada entra en la corona de 4–10 px con ojos a ~35 px de distancia y ~10 px de ancho), glifo → anillo 67–68 (el 4 son LEDs sueltos sobre suelo casi negro, el criterio estaba invertido) y h/w del glifo 1,20 (cámara en picado ~30°, y el ojo en deuteranopía da 1,21–1,29, así que no discrimina). El brillo máximo del 4 es estable en 71–72 L\*, 7–10 por debajo del núcleo.
- **Cifras medidas (T-350.1, `game/tests/captures/T-350/T-350_e8_resumen.json` y `v3_base/v3_e8.json`):** escena de prueba v3 con iris 3,5 y núcleo 7,0: núcleo 80–88 L\*, núcleo − glifo 7,9–13,5, anillo (mediana) 10–12, forma 1,125. **El juego v2 actual no cumple el anillo (31–36) y no se ajusta: lo sustituye la v3.** Con v3 el anillo p90 sale en 28–32; el criterio es la mediana (≤ 28), así que pasa.
- **Estado del E8 (T-350.3):** Máscara, Forma, Núcleo y Halo **cerrados**. Escala (denominador con máscara 30) y Pareja (38,3 px) **se fijan en T-209.5** con el glb integrado. No quedan [DECISIÓN PENDIENTE] abiertas en este apartado.
- **Sincronía de datos:** la nota de `distance_comp` ya dice 77 en `design/data/orox_eyes.json` (v1.4). Falta la copia `game/data/orox/orox_eyes.json` (L-011): ver informe T-350.3.

#### Regla de canal (B): el latido es de los ojos

- Ningún emisivo de lectura (números 1–8 y sus decals) varía de energía en reposo: variación de su L\* en 6 s de vídeo ≤ 1 (`--glyph-max 1`, check P3).
- En `idle`, la luminancia del halo (corona 4–10 px, percentil 90) oscila a 0,25 Hz (periodo 4 s) con amplitud pico a valle de 5–10 L\* en visión normal y ≥ 4 L\* en deuteranopía y protanopía (`--pulse-min 5 --pulse-min-cvd 4 --pulse-max 10`, check P1), con 85 fotogramas a 10 fps (2 periodos).
- Se conserva al menos el 80 % de esa amplitud entre visión normal y daltonismo (`--ret-min 0.8`, P2).
- Límite de fotosensibilidad: nunca más de 3 subidas por segundo (§5.3). No se toca `probe`/`flag`, donde el ojo deja de respirar a propósito (amp 0,02).
- Solo es refuerzo temporal: con AgX el núcleo está saturado y una captura fija no lo ve. Sirve en movimiento; la identificación en imagen fija la lleva E8. Las cifras `idle.amp` de `design/data/orox_eyes.json` no cambian hasta que la medida de T-244.3 diga lo contrario (0,06 → 0,08 como remedio previsto).

## 4. Tabla por estado base

Multiplicadores sobre el reposo. `hum_db` es relativo a `hum.base_volume_db`.

| Estado | iris × | núcleo × | `core_scale` | luz × | respiración (Hz / amp) | entrada (s) | hum dB | hum pitch | Qué lee el jugador |
|---|---|---|---|---|---|---|---|---|---|
| `idle` | 1,00 | 1,00 | 1,00 | 1,00 | 0,25 / 0,06 | 0,50 | 0 | 1,00 | Máquina en espera: un piloto que respira despacio |
| `walk` | 1,00 | 1,00 | 1,00 | 1,00 | 0,30 / 0,04 | 0,40 | 0 | 1,00 | Igual que el reposo: andar no es noticia |
| `run` | 1,08 | 1,05 | 0,95 | 1,08 | 0,50 / 0,05 | 0,40 | +1 | 1,03 | Esfuerzo: el ojo trabaja más |
| `probe` | 1,15 | 1,10 | 0,85 | 1,15 | 0,25 / 0,02 | 0,15 | +1,5 | 1,02 | Concentración: pupila cerrada, el ojo deja de respirar |
| `flag` / `flag_v5` | 1,10 | 1,05 | 0,90 | 1,10 | 0,25 / 0,02 | 0,15 | +1 | 1,02 | Decisión: firme, menos que al sondear |
| `unflag` | 1,05 | 1,00 | 0,95 | 1,05 | 0,25 / 0,03 | 0,15 | +0,5 | 1,00 | Rectificar: apenas un gesto |
| `victory` / `victory_loop` | 1,30 | 1,20 | 1,10 | 1,30 | 0,20 / 0,08 | 0,60 | +2 | 1,05 | Alivio: el ojo se abre y se calienta, sin fiesta |
| `defeat` / `defeat_loop` | 0,40 | 0,45 | 0,80 | 0,40 | 0,15 / 0,20 | secuencia §5.3 | −4 | 0,82 | Avería: fluorescente que muere; queda una brasa |

**Vuelta tras una acción.** Al acabar `probe`, `flag`, `flag_v5` o `unflag`, el animador vuelve a la locomoción. Se usa `action_return_s` = 0,35 s.

**Comprobación de glow (L-229).** El umbral es 1,4 en `dark_room` y 1,5 en `lighting`; el pico pedido es al menos 2 × umbral, es decir ≥ 3,0.

- Con iris 3,5 en reposo, todos los estados salvo la derrota quedan por encima de 3,0. Con el valle de la respiración en `idle` se queda en 3,29.
- En la derrota el iris baja a 1,4, por debajo del umbral, y el halo se pierde. Es **a propósito**: el ojo deja de irradiar y solo queda la esfera.
- **Exención de la derrota (D-038 a, T-270.1, CEO 2026-12-17): «Sí, es un apagado narrativo».** El halo de la derrota puede salir de la banda estable L\* 17–26 (P9, halo ≤ 27) y del suelo 15 (P10), y se apaga con los ojos (~12 en normal, ~15 en protanopía; `halo.peaks`, caso `defeat`, F = 0,48). Es un momento narrativo de corte seco, estilo montaje Tarantino (`studio/IDENTIDAD.md`), no un fallo de brillo. **La derrota queda exenta de la medida de banda** (`states.defeat`, `states.defeat_loop` y `defeat_sequence`). Sigue valiendo el techo por arriba (`ceiling_L` 27, mult ≤ 1,29). Valores numéricos sin cambios. Dato: `halo.defeat_exempt`.
- Si T-209.5 fija el reposo en 3,0, el valle de `idle` baja a 2,82. **[DECISIÓN PENDIENTE]**: reposo del iris ≥ 3,2 en T-209.5 (recomendado 3,5) para que el halo no tiemble con la respiración.

## 5. Modificadores, picos y secuencias

### 5.1 Picos (marcadores y eventos)

Un pico multiplica el iris (y, con él, el núcleo y la luz) con un ataque y una caída en tiempo fijo. Termina siempre en × 1,0. Si llega otro pico antes, se reinicia desde el valor mostrado, sin sumar.

| Pico | Disparo | iris × | ataque | caída |
|---|---|---|---|---|
| `probe_impact` | marcador `impact` | 1,25 | 0,03 s | 0,12 s |
| `flag_plant` | marcador `plant` | 1,20 | 0,03 s | 0,10 s |
| `mine_surge` | `Events.mine_exploded` | 1,80 | 0,02 s | 0,06 s |

### 5.2 Modificadores de evento

| Evento | Ojos | Zumbido | Transición |
|---|---|---|---|
| `look_view_changed(true)` | sin cambio de estado; actúa la compensación por distancia (§5.4) | −6 dB | 0,40 s (igual que `look.transition_s` de presión) |
| `game_paused` | **congelados**: el nodo es pausable y nada avanza, tampoco el tic | −10 dB; el reproductor va en `PROCESS_MODE_ALWAYS` | 0,25 s |
| `game_resumed` | siguen desde donde estaban | vuelve | 0,25 s |
| `cine_state_changed(true)` | siguen los clips de `cine_pose` con la misma tabla; la presión se apaga | 0 dB | 0,30 s |
| `defeat_blackout_changed(true)` | se mantienen; la pantalla está negra | **corte seco** a −80 dB | 0,02 s |
| `defeat_blackout_changed(false)` | arranca la secuencia de derrota (§5.3) | vuelve con la derrota | 0,60 s |
| `board_reset` | *snap* a `idle` | se desliza a `idle` | ojos 0 s, zumbido 0,30 s |

Los dB de los modificadores se **suman** a los del estado. Si hay varios activos a la vez, se suman todos. Al salir de un modificador se resta lo que sumó; nunca se guarda el «valor previo».

### 5.3 Secuencia de derrota (montaje)

El corte de la derrota es el momento Tarantino del juego. Va en este orden:

1. **t = 0, `mine_exploded`.** Pico `mine_surge` × 1,8: el ojo se sobrecarga en el mismo fotograma de la explosión.
2. **t = 0,1 s, empieza el negro.** El zumbido se corta en seco: el silencio es el corte de montaje. Los ojos pasan sin transición al primer valor de la secuencia (× 0,25).
3. **t = 0,5 s, acaba el negro (plano de derrota).** Arranca la secuencia, con interpolación lineal entre claves. El multiplicador se aplica a iris, núcleo y luz:

| t (s) | 0,00 | 0,10 | 0,30 | 0,55 | 0,70 | 1,00 | 1,15 | 1,60 | 2,40 |
|---|---|---|---|---|---|---|---|---|---|
| × | 0,25 | 0,90 | 0,30 | 0,75 | 0,28 | 0,60 | 0,30 | 0,45 | 0,40 |

   - Son tres destellos que se apagan en 1,15 s (≈ 2,6 destellos/s, por debajo del límite de 3/s por fotosensibilidad). El último valor, 0,40, coincide con el estado `defeat`.
   - El zumbido vuelve en 0,6 s a −4 dB y baja de pitch de 1,0 a 0,82 en 1,5 s, como un motor que se queda sin tensión.
4. `defeat_loop` se queda en 0,40 con una respiración lenta e irregular (0,15 Hz, amplitud 0,20). Es una brasa, no un ojo apagado.

**Respaldo.** Si `defeat_blackout_changed(false)` no llega en 0,70 s tras `mine_exploded`, la secuencia arranca igual. Si llega `board_reset` durante la secuencia, se aborta con *snap* a `idle`.

**Tic en derrota.** Durante la secuencia y en `defeat_loop` el tic **no** actúa (`tic.active_in_states`): el fallo ya es total y no hay que doblarlo.

### 5.4 Compensación por distancia (brief E7)

`d` es la distancia de la cámara activa a la cabeza de Orox.

```
comp = 1 + 0,6 · clamp((d − 2,4) / 2,1, 0, 1)
```

Vale × 1,0 a 2,4 m y × 1,6 a 4,5 m. Solo afecta al iris y al núcleo; la luz de contacto no cambia.

Así el halo de 4–10 px a 3,2 m no se pierde a 4,5 m. Si T-209.5 resuelve el halo con un sprite aditivo, la compensación pasa a `mult_at_far` = 1,0 **[DECISIÓN PENDIENTE de T-209.5]**.

## 6. [PROPUESTA] Presión del tablero en los ojos

No es un estado nuevo: es un modulador continuo sobre un dato que ya existe. `p = PressureMeter.display_pressure()` (0..1), y solo actúa en `idle`, `walk`, `run`, `probe`, `flag`, `flag_v5` y `unflag`:

- iris × (1 + 0,12 p), núcleo × (1 + 0,08 p), luz × (1 + 0,10 p)
- respiración: `f` + 0,35 p Hz y `amp` + 0,04 p (en `idle` con p = 1: 0,60 Hz / 0,10)
- zumbido: pitch + 0,04 p
- capa `orox_eye_hum_02`: de −40 dB (p = 0) a −10 dB (p = 1), siempre en bucle

`display_pressure()` ya viene suavizada, con ataque 1,5 s y caída 4 s, así que no hace falta otro filtro. Se apaga en cine, victoria, derrota y pausa; en pausa se congela con el árbol.

**Por qué.** Es la única «amenaza» legible que tiene el juego: el jugador ve que el ojo de Orox late más rápido cerca de los números altos, sin un HUD extra.

**[DECISIÓN PENDIENTE — CEO/Productor].** El JSON la deja `enabled: true`. Si se rechaza, se pone `false` y el resto de la spec no cambia.

## 7. Capa del tic (T-191) en v3

- Los valores siguen en los `@export` de `OroxEyeTic`; este JSON no los duplica (L-011).
- Con la v3, el «mínimo 0,575» de T-191 §7 queda obsoleto: el mínimo es `valor_del_estado × energy_factor`.
- **Solo el ojo izquierdo y su luz (D-019).** **Riesgo detectado:** `orox_eye_tic.gd` en v3 recorre todos los `_eyes` y todas las luces, así que hoy el tic también afectaría al ojo derecho. Hay que limitarlo al izquierdo (gameplay-programmer).
- Activo en todos los estados base salvo `defeat` y `defeat_loop`. En pausa se congela; en cine sigue, y el montaje puede forzarlo con `trigger()` o apagarlo con `enabled = false` (T-191 §5).

## 8. [PROPUESTA] Parpadeo (`eye_blink`)

La shape key `eye_blink` existe en el brief v3: va de abajo arriba, según la ficha narrativa. La lista de foley T-148 ya pedía parpadeo «en reposo cada 4–7 s; con miedo, 2–3 rápidos», pero **no hay código que lo haga**. Propuesta para cuando se cablee:

- **Cuándo:** intervalo 4–7 s, en `idle`, `walk` y `victory_loop`.
- **Duración:** 0,19 s; al cerrar, emisión × 0,15 (la esfera queda tapada).
- **Ojo izquierdo:** 67 ms de retraso (2 fotogramas a 30 fps), como en T-148.
- **Sonido:** `orox_eye_blink_01` con el mismo retraso.
- **Derrota:** 2–3 parpadeos rápidos, separados 0,12 s, al acabar la secuencia (t = 2,4 s).
- **Tic:** no se solapa; si toca parpadeo durante un tic, se espera al final del tic.

## 9. Zumbido (T-217 / T-228)

- **Base:** `orox_eye_hum_01.ogg` siempre en bucle. **Capa:** `orox_eye_hum_02.ogg`, la capa de presión (§6). Si se rechaza la presión, `_02` no suena.
- **Reproductor:** `AudioStreamPlayer3D`, hijo del hueso de la cabeza, con `unit_size` 1,5 y `max_distance` 12 m.
- **Volumen de base:** `base_volume_db` = −6 dB sobre un fichero de −24 LUFS, **pendiente de nivelar a oído** (sound-designer). Tras nivelar, el valor bueno pasa al JSON y se quita el de aquí.
- **Pitch:** los cambios de pitch se deslizan en 0,3 s, salvo la derrota (1,5 s).
- **Riesgo:** `_01` tiene un impulso de 1 muestra en el empalme, a unos −50 dBFS. Lo corrige T-232; hasta entonces, con pitch < 1 el clic se oye más grave pero sigue siendo inaudible a −50 dBFS.

## 10. Casos límite

- **Acción interrumpida por una explosión** (sondeo sobre mina): `mine_surge` gana y luego entra la derrota. La vuelta de la acción se descarta.
- **R durante el negro:** `board_reset` llega antes de que acabe el negro → *snap* a `idle`. La secuencia no arranca: el respaldo de 0,70 s se cancela con el reset.
- **Victoria con presión alta:** la presión se apaga con 0,6 s de transición, sin saltos.
- **Pausa a mitad de la secuencia de derrota:** el reloj de la secuencia es pausable, así que se reanuda desde la misma clave.
- **Cambio de `idle` a `walk` cada fotograma** (stick en el umbral): el animador ya tiene `idle_min_dwell_s`, y además la transición parte del valor mostrado, así que no hay parpadeo.
- **Material sin los uniforms** (v2): no se aplica nada y no hay error, como hoy en `OroxEyeTic`.
- **Sin luces de contacto:** solo cambian los materiales y no hay error.

## 11. Feedback

- **Visual:** energía, `core_scale`, respiración y luz de contacto en la carcasa (ver referencias).
- **Sonoro:** zumbido 3D por estado, corte seco en el negro, tic y parpadeo con sus SFX existentes.
- **Hápticos:** ninguno.

## 12. Criterios de aceptación (verificables)

1. Cada estado del §2 tiene sus valores en `orox_eyes.json` y se aplican al entrar, medidos en `iris_energy` del material local.
2. **Reentrada:** con un test que alterna `idle`, `run`, `probe` e `idle` 200 veces y luego espera 1 s en `idle`, el iris queda en `reposo × (1 ± amp_idle)` con un error ≤ 1e-4 tras quitar la respiración. Lo mismo para núcleo, luz y `core_scale`.
3. `board_reset` en cualquier punto (también a mitad de la secuencia de derrota) deja `idle` en el mismo fotograma.
4. Ningún canal sale de `limits`; el iris nunca vale 0.
5. Secuencia de derrota: con un reloj de prueba, en t = 0,10 s el factor es 0,90; en t = 2,40 s es 0,40; ≤ 3 subidas por segundo.
6. El tic solo cambia el ojo izquierdo y su luz. El ojo derecho no varía durante un tic.
7. El zumbido cae a −80 dB ≤ 0,02 s tras `defeat_blackout_changed(true)`.
8. En pausa, ningún valor de ojo cambia entre dos fotogramas.
9. Color de captura (`godot_shoot.py` con `shots/t114f_orox_eyes.gd`, vistas `game_cam` y `eyes_2m`): anillo en tono 210–235° y saturación ≥ 0,55, en `idle` y en `victory_loop`.
10. 0 errores en el log con el material v2 (sin uniforms) y sin luces de contacto.

## 13. Assets

- **Ninguno nuevo** para lo obligatorio. Existen: `orox_eye_hum_01.ogg` y `_02.ogg` (T-217/T-228), `orox_eye_tic_01..03` (T-198), `orox_eye_blink_01` (T-148), y las shape keys `eye_blink` y `eye_tic` del brief v3, pendientes del glb v3.
- **Si T-209.5 elige el halo por sprite:** una textura aditiva de halo (`artista-2d`). La pide el Productor solo si T-209.5 la necesita.

## 14. Dónde se implementa (orientativo, no es código)

Un controlador de ojos (nodo hijo de `Mole`, junto a `OroxEyeTic`) que:

- lee `orox_eyes.json`
- escucha `animator.state_changed`, `marker_reached` y los `Events` del §2
- escribe los multiplicadores sobre el reposo capturado

`OroxEyeTic` se queda como capa final. La forma concreta (nodo nuevo o ampliar `OroxEyeTic`) la decide `gameplay-programmer`.
