# T-429 — Foley del gesto de lanzar la bandera (Tento)

Clip: `flag_throw`, 16 f a 30 fps. Marcadores: `grab` en f3 (0,10 s), `release` en f7 (0,23 s).
Generado con audio-studio (Stable Audio 3), sfx, cfg 1, 3 candidatos por familia. Elegidos por envolvente y cresta, sin escucha.

| Nombre | Fuente WAV | OGG | Duración | Pico WAV / OGG | LUFS OGG |
|---|---|---|---|---|---|
| tento_flag_strap_01 | audio/source/sfx/tento_flag_strap_01.wav | game/assets/audio/sfx/tento_flag_strap_01.ogg | 0,50 s | -2,5 / -1,6 dBFS | -22,4 |
| tento_flag_strap_02 | audio/source/sfx/tento_flag_strap_02.wav | game/assets/audio/sfx/tento_flag_strap_02.ogg | 0,50 s | -2,5 / -2,6 dBFS | -23,0 |
| tento_flag_strap_03 | audio/source/sfx/tento_flag_strap_03.wav | game/assets/audio/sfx/tento_flag_strap_03.ogg | 0,50 s | -2,5 / -2,5 dBFS | -22,6 |
| tento_throw_effort_01 | audio/source/sfx/tento_throw_effort_01.wav | game/assets/audio/sfx/tento_throw_effort_01.ogg | 0,60 s | -3,5 / -3,8 dBFS | -14,3 |
| tento_throw_effort_02 | audio/source/sfx/tento_throw_effort_02.wav | game/assets/audio/sfx/tento_throw_effort_02.ogg | 0,60 s | -2,5 / -2,5 dBFS | -17,8 |
| tento_throw_effort_03 | audio/source/sfx/tento_throw_effort_03.wav | game/assets/audio/sfx/tento_throw_effort_03.ogg | 0,60 s | -6,2 / -6,7 dBFS | -14,8 |

Procedencia: `<nombre>.json` junto a cada WAV (prompt y semilla de audio-studio). Masters originales en `audio/source/_generated/`.
Pie de arrastre: no se genera nada; se reutiliza `footstep_drag_01..03.ogg`.

## Tiempos sugeridos (respecto a grab f3 = 0,10 s y release f7 = 0,23 s)

- **tento_flag_strap_0x (roce de correa):** reproducir desde t = 0,00 s (f0), antes de grab. El roce de tela entra hacia 0,25 s del fichero (0,35 s en la 03), a la altura de release, y el tirón de la correa acaba hacia 0,40–0,50 s. Así la correa suena al sacar la bandera y no tapa el lanzamiento. Variar 01/02/03 entre sacadas.
- **tento_throw_effort_0x (esfuerzo):** reproducir en release, t = 0,23 s. El golpe de presión está al inicio del fichero (0,00–0,10 s), y la cola llega a ~0,83 s, bajo el impacto de `flag_throw_impact`. Si el CEO quiere que el esfuerzo anticipe el lanzamiento, probar en grab (0,10 s).
- Mezcla: `throw_effort_01` y `03` quedan a -14/-15 LUFS, algo por encima de `flag_draw` (-16,3). Si tapa `flag_whoosh` en la revisión in-game, bajar `volume_db` de su reproductor (headroom: pico OGG -3,8 y -6,7 dBFS, sin riesgo de recorte) antes que reexportar.

## Criterio y riesgos

- 6 OGG en `game/assets/audio/sfx/`, ninguno recorta (pico OGG máximo -1,6 dBFS). Duraciones dentro de rango (strap 0,50 s; effort 0,60 s en el límite superior).
- Sin voz humana reconocible: revisado por envolvente y prompt (sin palabras de voz); la escucha final la hace el CEO in-game.
- Nivel: pico igual a `flag_draw` (-1,5 dBFS en su WAV) con margen de 1 dB en los nuevos; LUFS de la correa más bajo (-22 frente a -16) por su cresta alta; es intencionado: seco y discreto.
- No integrado en escenas. Lo cablea `gameplay-programmer` en T-392.3.
