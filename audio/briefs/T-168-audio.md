# T-168 — Pasos de Orox (lista de audio)

Dueño: sound-designer. Cableado: gameplay-programmer en T-164b (no cablear en escenas aquí).

| Nombre | Evento | Duración | Carácter | Bucle | Prioridad |
|---|---|---|---|---|---|
| `orox_step_walk_01`…`04` | Un paso de Orox al andar sigiloso (apoyo talón-punta, cada ~0,27 s, 2 pasos por ciclo de 16 f) | 0,44 s | Suela blanda, roce de tela, grano fino, sala de hormigón seca. Sin eco largo | No | Alta |
| `orox_step_run_01`…`04` | Un paso de Orox al correr (cadencia 12 f) | 0,36 s | Talón de cuero con impacto seco y roce de tela. Sala de hormigón, cola corta | No | Alta |

Fuente: `audio/source/sfx/orox/orox_step_{walk,run}_0N.wav` (24 bit, 44,1 kHz).
Export: `game/assets/audio/sfx/orox/orox_step_{walk,run}_0N.ogg`.
Niveles: grupo walk con pico máximo −8 dBFS; grupo run con pico máximo −1 dBFS. Relación walk/run se mantiene por diseño; el `volume_db` del reproductor lo fija gameplay-programmer (L-181: calcular con LUFS medidos sobre la cadena completa).
Generación: Stable Audio 3, `sfx`, 4 variaciones por tipo, semillas en `audio/source/_generated/orox_step_{walk,run}_v*.wav.json`.
