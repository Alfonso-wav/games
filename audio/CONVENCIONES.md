# Convenciones de audio

Fuente de verdad de la nomenclatura de ficheros de audio. Lo fija el Productor (T-241, 2026-12-16).

## Sidecars (ficheros `.json` que acompañan a un audio)

| Tipo | Patrón | Dónde | Quién lo escribe | Ejemplo |
|---|---|---|---|---|
| Sidecar de generación (audio-studio) | `<nombre>.wav.json` | `audio/source/_generated/` | audio-studio (`generate_audio`, `edit_audio`) | `audio/source/_generated/orox_eye_hum_raw_01.wav.json` |
| Sidecar de proceso de audio-studio | `<nombre>.ogg.json` | `audio/source/_generated/` | audio-studio (`process_audio`) | `audio/source/_generated/cane_strike_01.ogg.json` |
| Sidecar de procedencia del asset final | `<nombre>.json` | junto al `.wav` final, en `audio/source/sfx/` o `audio/source/music/` | sound-designer | `audio/source/sfx/orox_eye_hum_01.json` junto a `orox_eye_hum_01.wav` |

**Regla:**

1. Lo que escribe audio-studio se queda como lo escribe: `<nombre>.wav.json` (y `.ogg.json` de `process_audio`). No se renombra.
2. Un asset final (el `.wav` que se exporta a `game/assets/audio/`) lleva su sidecar como `<nombre>.json`, con el mismo nombre base que el `.wav`, en la misma carpeta. Ese sidecar guarda procedencia: `title`, `prompt_used`, `seed`, `raw_source` (la generación cruda de `_generated/`), la cadena de proceso (`post`, `post_notes`) y el estado de la semilla (`seed_status`, `seed_check`).
3. No hay sufijos extra (`_meta`, `_info`) ni otra extensión delante de `.json`.
4. `audio/source/_generated/` está en `.gitignore`. Los sidecars de allí se conservan en disco, pero no van al repositorio.

**Qué no es un sidecar final:** los `.wav` de `_generated/` (candidatos), y `audio/source/sfx/_orig/` (respaldos de masters antes de una rotación o re-exportación).

## Inventario al cierre de T-241

- `audio/source/_generated/*.wav.json`: 186. Se quedan (audio-studio).
- `audio/source/_generated/*.ogg.json`: 67. Se quedan (process_audio). El `.ogg` sin sidecar de T-241, `mine_explosion_T120_antes.ogg`, lo tiene desde T-250 (`mine_explosion_T120_antes.ogg.json`, escrito a mano: respaldo del mine_explosion cómico de T-094b).
- `audio/source/sfx/orox_eye_hum_01.json` y `orox_eye_hum_02.json`: cumplen la regla. No se renombran.
- Ningún sidecar final de `audio/source/` incumple la regla: no hubo renombres.

## Referencias

- Ningún fichero del repositorio cita por nombre los `.wav.json` ni los `.ogg.json` de `_generated/` salvo las notas de briefs y reportes, que son texto histórico. No hay referencias en código ni en `game/`.
- Los `.import` de Godot (`game/assets/audio/sfx/orox/*.ogg.import`) no referencian los sidecars.

## Relacionado

- Biblioteca de audio: `tools/lib/INDEX.md`.
- Briefs y reportes: `audio/briefs/`, `audio/reports/`.
