# T-529 — Disparo del SFX de frenazo de Tento

Revisión T-534 (2026-12-18, Johannes): variante y jitter pasan a un AudioStreamRandomizer (vía T-532 de Carlos); sin `_brake_last` ni lógica manual. Las 9 claves `sfx_brake_*` se mantienen y todas tienen uso.

Pilar: Tento pequeño, con peso, nada caricaturesco (studio/IDENTIDAD.md). Clips: `tento_brake_01..03.ogg` (T-528, arrastre corto de patitas metálicas sobre losa, 0,3–0,6 s). Implementa gameplay-programmer tras T-525, en `mole.gd` junto a `_step_accel_lean`; reproduce vía autoload `Audio` (reutilizar el patrón de `footstep_drag`).

## Señal de disparo
Decisión: **deceleración cruda sobre umbral**, no el pico del muelle. Motivo: con ω=20, ζ=1 el pico X+ llega ~0,1 s después y depende del tope de 8°; la deceleración cruda es inmediata, medible sin editor y no cambia si se retoca el muelle. El retardo de 0,05 s alinea el sonido con el inicio visible del cabeceo.

Dentro de `_step_accel_lean`, justo tras calcular `raw` (y solo si `_accel_primed` ya estaba activo antes de este frame):
- Dispara si `raw <= -sfx_brake_decel_threshold_mps2` **y** `_accel_prev_fwd_mps >= sfx_brake_min_speed_mps` (velocidad previa, la de antes de frenar) **y** `cooldown <= 0`.
- Solo avance (`prev > 0`): frenar marcha atrás o acelerar atrás no suena.
- Con decel 30 m/s² y vmax 1,25 m/s el frenazo dura ~0,04 s: un solo disparo por parada (el cooldown absorbe el resto).

## Magnitud, volumen y pitch
`m = clampf(prev_speed / max_speed_mps, 0, 1)` (velocidad perdida, 0–1).
- Volumen: `volume_db = lerpf(sfx_brake_db_min, sfx_brake_db_max, m)` → -15 dB (frenazo leve) a -6 dB (parada a tope).
- Pitch base: `pitch_scale = lerpf(sfx_brake_pitch_light, sfx_brake_pitch_heavy, m)` (1,10 a 0,92), sin jitter manual. Más grave y pesado cuanto más rápido iba. El jitter lo pone el Randomizer (ver abajo).
- Ambos se asignan al reproductor `TentoBrake` en cada llamada, antes de `play()`.

## Variantes y jitter (AudioStreamRandomizer, T-532/T-534)
Sin índices ni `_brake_last`. `Audio` construye un `AudioStreamRandomizer` con los 3 clips de `audio.clips.tento_brake` (vía `_make_randomizer`) y fija:
- `playback_mode = PLAYBACK_RANDOM_NO_REPEATS` (3 streams: no repite el anterior).
- `random_pitch = 1.0 + sfx_brake_pitch_jitter` = 1,03 (rango geométrico 0,971–1,03).
- `random_volume_offset_db = 0.0` (`_make_randomizer` lo pone a `step_random_volume_db`; sobrescribir).
Reproductor `TentoBrake` en bus SFX (`BUS_SFX`), `max_polyphony = 1` (el frenazo nuevo corta la cola del anterior; nadie cambia de tono a media cola). API: `Audio.play_tento_brake(m)`; `mole.gd` solo la llama tras el retardo y el cooldown. Fragmento de referencia en `research/knowledge/gameplay-programmer.md` § T-532.
Nota: `random_pitch` del Randomizer MULTIPLICA con el `pitch_scale` del reproductor. **Confirmado en T-535**: pitch efectivo = `pitch_scale` × factor aleatorio (rango 0,971–1,03). Con m=1: 0,92 × 0,971–1,03 = 0,893–0,948.

## Reentrada
No suena al empezar ni tras reset: el primer frame tras `_reset_accel_lean()` solo muestrea (`_accel_primed = false`), así que no hay disparo. `_reset_accel_lean()` además pone `_brake_cooldown = 0.0`, `_brake_delay = -1.0` y cancela cualquier sonido pendiente. Derrota y victoria ya llaman a `_reset_accel_lean()` (mole.gd 793, 816): sin frenazo al congelarse. Cambio de nivel = nuevo Mole, sin estado heredado. El sonido en curso termina solo (≤0,6 s), no se corta.

## Claves nuevas (`mole`, en ambos board.json, tras `accel_lean_spring_zeta`)
```
"sfx_brake_decel_threshold_mps2": 18.0,
"sfx_brake_min_speed_mps": 0.45,
"sfx_brake_cooldown_s": 0.35,
"sfx_brake_delay_s": 0.05,
"sfx_brake_db_min": -15.0,
"sfx_brake_db_max": -6.0,
"sfx_brake_pitch_light": 1.10,
"sfx_brake_pitch_heavy": 0.92,
"sfx_brake_pitch_jitter": 0.03
```
Uso de cada clave: threshold, min_speed, cooldown y delay en `mole.gd`; db_min/db_max y pitch_light/pitch_heavy en `play_tento_brake` (por llamada); pitch_jitter → `random_pitch = 1.0 + jitter` del Randomizer. Ninguna clave queda sin uso.
Rutas de clips en `audio.clips.tento_brake` (lista de 3 `res://assets/audio/sfx/tento_brake_0N.ogg`). Valores iniciales: 18 = 60 % del tope de deceleración (30), así que un giro suave o soltar la tecla a baja velocidad no suena.

## Casos de test (headless, `test_t529_brake_sfx.gd`; stub del reproductor que cuenta llamadas)
1. Parada desde 1,25 m/s (decel 30): exactamente 1 disparo; `m≈1`, `volume_db ≈ -6 ± 0,1`.
2. Parada desde 0,3 m/s (< min_speed 0,45): 0 disparos.
3. Dos paradas separadas 0,2 s (< cooldown): 1 disparo. Separadas 0,5 s: 2 disparos.
4. Recurso (en `Audio`, tras `_build_tento_brake`): el stream del reproductor `TentoBrake` es `AudioStreamRandomizer` con `playback_mode == PLAYBACK_RANDOM_NO_REPEATS`, `streams_count == 3`, `random_pitch` ≈ 1,03 (±0,001) y `random_volume_offset_db == 0.0`; el reproductor tiene `max_polyphony == 1` y bus SFX. El índice del clip no se lee (no se testea).
4b. Pitch base: `Audio.play_tento_brake(1.0)` deja `pitch_scale` del reproductor en 0,92 ±0,001 y `volume_db` en -6 ±0,1. Con `m=0`: 1,10 y -15. Nota: se testea el `pitch_scale` base (sin jitter); el pitch efectivo al sonar con m=1 es 0,92 × 0,971–1,03 = 0,893–0,948 (con m=0: 1,10 × 0,971–1,03 = 1,068–1,133). T-530 usa estas mismas cifras y no testea el factor aleatorio.
5. Reentrada: tras `_reset_accel_lean()` en pleno frenazo, 0 disparos en los 3 frames siguientes y `_brake_cooldown == 0`. Arrancar el nivel y acelerar durante 2 s: 0 disparos.
6. Desaceleración suave (decel real 12 m/s², bajo umbral 18) desde vmax: 0 disparos. Frenar en marcha atrás: 0 disparos.

## Assets
Los 3 .ogg de T-528 (ya en curso). Sin assets nuevos. [DECISIÓN PENDIENTE] ninguna; si tras oírlo pesa poco, subir `sfx_brake_db_max` a -4 sin tocar código.
