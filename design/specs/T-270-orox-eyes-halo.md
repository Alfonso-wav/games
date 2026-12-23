# T-270 — Ojos de Orox: halo en banda H 17–26 (claves nuevas para el controlador)

> Orox aparcado (T-364, CEO 2026-12-17). No se lee con `use_orox = false`.

Kenji (game designer) · 2026-12-16 · Modo desarrollo. Datos: `design/data/orox_eyes.json` **v1.2**.
Fuentes: `research/knowledge/T-254-pulso-ojo.md` § T-265 (puntos 1–5), dato de Miriam de T-269 (por el coordinador), L-250, `game/scripts/mole/orox_eye_controller.gd`.
Estilo: `studio/IDENTIDAD.md` y brief Orox v3 (T-209.1). Ojos incrustados; el halo es un resplandor tenue, nunca un flash.

## 1. Regla y modelo
- **Regla que manda (v1.2, T-269):** el halo `H` (`ring_L_p90`) queda **entre L* 17 y 26 en norm, deut y prot**. Los límites medidos son P9 ≤ 27 y P10 ≥ 15; 17–26 es la banda de diseño con margen.
- **Prot sale ~2,5 L* más alto que norm con la misma k.** Por eso la banda en norm es **17,0–23,5** (23,5 + 2,5 = 26). Deut: según el dato de T-269 no se desvía como prot; el cálculo plano de T-265 §3 daba −1,1 L*. Si se confirma ese −1,1, el valle de deut queda en ~16,0, que sigue cumpliendo P10 (≥ 15). Ver § 6.
- **Halo = canales `iris` y `light`.** El glow de limbo sigue al iris (`limbal_ring_emission_mult`), así que el iris cuenta como halo (lectura conservadora).
- **Reposo de diseño del halo: L* 20,1 en norm (ventana 20,0–20,2)**, en idle, fase 0, sin presión, a `near_m`. Lo calibra la tech-artist. El JSON solo lleva multiplicadores sobre ese reposo.
- **Techo:** `iris_mult_max = light_mult_max = 1,29`. Y(23,5)/Y(20,2) = 0,039484/0,030391 = 1,299; uso 1,29 para dejar margen de redondeo.
- **Suelo:** el valle F tiene que ser ≥ Y(17)/Y(20,0) = 0,023023/0,029890 = 0,770.
- Conversión: `Y = ((L*+16)/116)³`. Picos con reposo 20,2: `L* = 36,2·∛F − 16`. Valles con reposo 20,0: `L* = 36,0·∛F − 16`. Prot = norm + 2,5.
- `F = mult_estado · (1 + mult_add_presión·p) · (1 ± breath_amp_halo) · spike`, recortado a 1,29.
- **Referencia que pasa (T-269):** halo `#2A78FF·(0,40 ± 0,055)` en sRGB. En plano son L* 17,5–24,0 en norm (Y ×1,28 / ×0,76 sobre k 0,40; cálculo mío). Nuestro idle (Y ×1,22 / ×0,78) queda dentro de ese recorrido.
- **Corrección a Carlos (T-265 §4):** el pulso L* 19 → 26 es Y 0,02747 → 0,04747, **×1,73**, no ×2,0.

**Historial:** la v1.1 usaba reposo L* 21 y techo ×1,52 (P9 ≤ 27 solo en norm). Con prot +2,5 ese pico daría 29,5, así que la v1.1 queda sustituida.

## 2. Decisiones
1. **Amplitudes separadas.** `breath_amp_halo` va a `iris` y `light`; `breath_amp_core` va a `core`. Idle: halo 0,22 y núcleo 0,03 (núcleo L* 89,1 ± 0,5, P6 ≥ 88 ✓).
2. **La banda no deja sitio para que el halo cambie de brillo entre estados.** Un estado con pulso pleno (±0,22) necesita un mult entre 0,99 y 1,00. Por eso los estados vivos se distinguen por **`breath_hz`** y por el **núcleo** (`core_mult`, `core_scale`), no por el brillo del halo. Cada estado lleva su `breath_hz`, porque el medidor lo lee por estado (P5).
3. **Estados (halo):**
   - `idle` y `walk`: 1,00 / 0,22.
   - `run`: 1,01 / 0,21.
   - `probe`: 1,06 / 0,04.
   - `flag` y `flag_v5`: 1,05 / 0,04.
   - `unflag`: 1,02 / 0,06.
   - `victory` y `victory_loop`: **1,06 / 0,21**, antes 1,30 / 0,12. La victoria sube por el núcleo (1,20 y escala 1,10) y por el ritmo de 0,20 Hz.
   - En todos los casos, `breath_amp` (legacy) es igual a `breath_amp_halo`.
4. **Presión:** `iris_mult_add` y `light_mult_add` valen **0,05**, y `breath_amp_add_halo` vale **0** (también el legacy `breath_amp_add`). Con amplitud extra, el valle de idle con p1 bajaría de 17. La tensión se lee por el ritmo (`breath_hz_add` +0,35) y por el zumbido.
5. **Spikes:** `probe_impact` 1,10, `flag_plant` 1,10 y `mine_surge` 1,11. El tope de 1,29 recorta cualquier combinación. El surge se nota sobre todo en el núcleo (no cambia) y en el zumbido.
6. **Distancia: el halo queda FUERA de `distance_comp`** (`applies_to: ["core"]`). Con un techo de ×1,29, el ×1,6 lo consume todo y el pulso desaparece de lejos.
7. **Frecuencias sin cambios:** idle 0,25 Hz, walk 0,30, run 0,50, probe/flag/unflag 0,25, victory 0,20 y defeat 0,15. Con presión, f0 = `breath_hz + 0,35·p`, como mucho 0,85 Hz (≤ 3 Hz).
8. **`defeat` y `defeat_loop` quedan fuera de la banda** (halo 0,40 → L* ~12 en norm). El apagado de los ojos es el golpe narrativo de la derrota. **[DECISIÓN PENDIENTE]**, ver § 6.

## 3. Cálculo de cada pico y valle (norm; prot = +2,5)
| Caso | F | L* norm | L* prot |
|---|---|---|---|
| idle/walk p0, pico: 1,00·1,22 | 1,220 | 22,7 | 25,2 |
| idle/walk p0, valle: 1,00·0,78 | 0,780 | 17,1 | 19,6 |
| idle/walk p1, pico: 1,05·1,22 | 1,281 | 23,3 | 25,8 |
| idle/walk p1, valle: 1,05·0,78 | 0,819 | 17,7 | 20,2 |
| run p0, valle: 1,01·0,79 | 0,798 | 17,4 | 19,9 |
| run p1, pico: 1,01·1,05·1,21 | 1,283 | 23,3 | 25,8 |
| probe p1 + probe_impact: 1,06·1,05·1,04·1,10 | 1,273 | 23,2 | 25,7 |
| flag p1 + flag_plant: 1,05·1,05·1,04·1,10 | 1,261 | 23,1 | 25,6 |
| unflag p1, pico: 1,02·1,05·1,06 | 1,135 | 21,8 | 24,3 |
| victory, pico: 1,06·1,21 | 1,283 | 23,3 | 25,8 |
| victory, valle: 1,06·0,79 | 0,837 | 17,9 | 20,4 |
| mine_surge en cualquier estado (**recortado a 1,29**) | 1,290 | 23,4 | 25,9 |
| Cualquier combinación (tope `*_mult_max`) | ≤ 1,290 | ≤ 23,4 | ≤ 25,9 |
| defeat (fuera de banda) | 0,48 | 12,3 | 14,8 |

**Amplitud A_pp en norm con reposo 20,1** (P1 ≥ 5):

| Estado | Rango de F | A_pp |
|---|---|---|
| idle / walk | 0,78–1,22 | **5,3** |
| run | 0,80–1,22 | **5,1** |
| victory | 0,84–1,28 | **5,2** |

Con retención 0,8 la amplitud queda ≥ 4,1, por encima del suelo de cvd (4).

Probe, flag y unflag son gestos cortos (`enter_s` 0,15 y vuelta en 0,35 s). No dan una serie de 2 periodos, así que no se miden con P1; sí tienen que cumplir la banda.

## 4. Claves para el gameplay-programmer
**Claves nuevas:**
| Clave | Dónde | Uso |
|---|---|---|
| `breath_amp_halo` | `states.<estado>` (todos) | Amplitud del aliento para `iris` y `light`. Glide como `_breath_amp` |
| `breath_amp_core` | `states.<estado>` (todos) | Amplitud del aliento para `core` |
| `breath_amp_add_halo` | `pressure_proposal` | Se suma a `breath_amp_halo` × p_eff (hoy 0) |
| `breath_amp_add_core` | `pressure_proposal` | Se suma a `breath_amp_core` × p_eff (hoy 0) |
| `distance_comp.applies_to` | ya existía, **no se leía** | Aplicar `_distance_comp()` solo a los canales listados (hoy `core`). Sustituye al `if ch != CH_LIGHT` |
| `breath.amp_by_channel` | informativa | Documenta la asignación |
| `halo.*` | informativa | Contrato de calibración (banda, reposo, tabla de picos); el controlador no la lee |

**Respaldo (no romper si faltan):**
- `amp_halo = row.get("breath_amp_halo", row.get("breath_amp", 0.0))`
- `amp_core = row.get("breath_amp_core", minf(row.get("breath_amp", 0.0), 0.03))`
- Las claves `breath_amp_add_*` caen a `breath_amp_add` si faltan.

**Cambio de función:** `breath_factor()` pasa a `breath_factor(ch)`. Lleva dos Glides de amplitud (halo y núcleo) con la misma `_phase`, y se actualizan en los tres sitios donde hoy se hace snap/go de `breath_amp` (enter, transición y board_reset).

**Claves que se conservan:** `states.*.{iris_mult, core_mult, core_scale, light_mult, breath_hz, breath_amp, enter_s, hum_db, hum_pitch}`, `action_return_s`, `transition.default_s`, `limits.*`, `distance_comp.{near_m, far_m, mult_at_far}`, `spikes.*`, `defeat_sequence.*`, `modifiers.*`, `pressure_proposal.*` (incluido `breath_amp_add`), `hum.*` y `tic.active_in_states`. No se ha borrado ninguna.

**Sincronizar:** copiar el JSON tal cual a `game/data/orox/orox_eyes.json`.

## 5. Criterios de aceptación
1. Con el controlador actualizado, `channel_mult(iris)` y `channel_mult(light)` nunca pasan de 1,29. Se comprueba con un test que barre estados × p ∈ {0, 1} × spikes × distancia ∈ {2,4, 4,5}.
2. En los estados vivos (todos menos defeat), el valle de `channel_mult(iris)` es ≥ 0,77 con p = 0.
3. `channel_mult(iris)` no cambia entre `distance_override_m` 2,4 y 4,5; `channel_mult(core)` sí (×1,6).
4. En idle, el aliento del halo oscila entre 0,78 y 1,22 y el del núcleo entre 0,97 y 1,03.
5. Un JSON sin las claves nuevas sigue funcionando con el respaldo.
6. Tech-artist:
   - H de reposo en norm a `near_m` dentro de 20,0–20,2.
   - Con la serie de idle: H entre 17 y 26 en norm, deut y prot, tanto a `near_m` como a `far_m`.
   - P5 con `breath_hz` del estado. A 0,20 Hz (victory), 2 periodos piden 100 fotogramas a 10 fps.
   - Si el reposo medido es otro, recalcular `*_mult_max = Y(23,5)/Y(H_medido)`.

## 6. Pendiente
- **[DECISIÓN PENDIENTE — director-creativo / CEO]** Derrota fuera de banda.
  - **A (recomendada):** se queda como está; el apagado del halo es el golpe narrativo y la derrota no se mide con la serie.
  - **B:** halo de derrota a 1,00 / 0,03 y `defeat_sequence.applies_to` solo `core`; el parpadeo de la derrota lo lleva el núcleo.
- **Tic:** `OroxEyeTic` multiplica por un factor ≤ 1 en los estados vivos. En el valle puede bajar el halo de 17. Hay que medir con el tic activo o excluir `iris`/`light` del tic. Lo decide el gameplay-programmer con la tech-artist.
- **Linealidad:** el cálculo da por hecho que el mult de emisión escala Y linealmente. Si el tonemap comprime en L* 17–26, la medida de la tech-artist manda.
- **Deut:** confirmar en la medida que deut no queda por debajo de norm. Con el −1,1 plano de T-265, el valle sería 16,0 (P10 ✓, fuera de la banda de diseño 17).
- **[DECISIÓN PENDIENTE — CEO in-game]** ¿El halo a L* 17–23,5 se lee en el juego?
- Assets: ninguno nuevo.
