# T-155 — Audio del sondeo con la palma (Orox, D-018) — lista de audio

Modo desarrollo. Carácter: lúgubre, seco, sala húmeda, toque cyberpunk. Sin bucle.

| Nombre | Evento que lo dispara | Duración | Carácter | Bucle | Prioridad |
|---|---|---|---|---|---|
| orox_palm_press_01 | Orox apoya la palma en la losa | 0,55 s | Guante de tela sobre losa fría y húmeda, golpe suave y corto | No | Alta |
| orox_palm_pulse_01 | Cada pulso de la cifra sentida (se repite N veces) | 0,28 s | Pulso táctil grave, latido eléctrico apagado, encadenable | No (encadenable) | Alta |
| orox_palm_lift_01 | Orox retira la palma | 0,45 s | Roce leve de tela al despegar | No | Media |

Fuentes: `audio/source/sfx/orox/<nombre>.wav` (master WAV a pico -1,5 dBFS).
OGG: `game/assets/audio/sfx/orox/<nombre>.ogg`.
Candidatos descartados (3 por sonido) en `audio/source/_generated/orox_palm_*_v#.wav`.
Integración: pendiente, gameplay-programmer.
