# T-464 — Audio del lanzamiento de bandera (clip flag_throw de Tento)

Autor: Alfonso (sound-designer). Fecha: 2026-12-18.
Spec: `design/specs/minesweeper3d/T-003-core.md` §T.8.6 (E-1 a E-13) y §T.8.4.
Encargo: auditoría de solo lectura del audio. No se tocó código ni escenas. No se generó audio nuevo.

## Momentos y claves

| Momento (clip, 30 fps) | Tiempo | Clave en spec / marca | Clave en código (`audio.gd`) | Fichero OGG publicado | Estado |
|---|---|---|---|---|---|
| Agarre: mano a la bandera del carcaj | f3 = 0,100 s | marca `grab` (`flag_throw_marks.grab = 3`) → `flag_draw` | `THROW_SFX_MARKERS[&"flag_draw"]` → `flag_draw` | `game/assets/audio/sfx/flag_draw.ogg` (+ `_02`, `_03`) | Existe |
| Suelta: bandera al aire, whoosh | f7 = 0,233 s | marca `release` (`flag_throw_marks.release = 7`) → `flag_release` | `flag_release` → `flag_whoosh` | `game/assets/audio/sfx/flag_whoosh.ogg` (+ `_02`, `_03`) | Existe |
| Clavado: punta de metal contra la losa | impacto 0,68–0,83 s | `flag_stick` | `flag_stick` → `flag_throw_impact` (fallback `mast_plant`) | `game/assets/audio/sfx/flag_throw_impact.ogg` (+ `_02`, `_03`) | Existe |

Notas de nombres: la spec usa los nombres de evento (`flag_release`, `flag_stick`). El fichero se llama
`flag_whoosh` e `flag_throw_impact`. El mapeo vive en `THROW_SFX_MARKERS` de `game/scripts/autoload/audio.gd`.
Se mantienen los nombres de fichero ya entregados; no hace falta renombrar nada.

Foley de Tento (no pedido en el encargo, pero suena en el mismo lanzamiento): `tento_flag_strap_01..03` (marca
`flag_strap`, f0) y `tento_throw_effort_01..03` (marca `flag_effort`, = release). Existen en WAV y OGG.
Comprobado: `tento_throw_effort_01..03.ogg` existen en `game/assets/audio/sfx/` y coinciden con `tento_effort_clips`.

## Niveles medidos (OGG publicado, `apad=pad_dur=2` antes de ebur128; TP = true peak)

| Fichero | Integrada (LUFS) | Pico real (dBTP) | Max volumedetect (dBFS) | Criterio ≤ −1 dBFS |
|---|---|---|---|---|
| flag_draw.ogg | −16,5 | −1,6 | −1,9 | Cumple |
| flag_draw_02.ogg | −16,6 | −1,4 | −1,7 | Cumple |
| flag_draw_03.ogg | −16,4 | −1,5 | −1,6 | Cumple |
| flag_whoosh.ogg | −19,8 | −1,7 | −1,7 | Cumple |
| flag_whoosh_02.ogg | −20,2 | −1,6 | −1,6 | Cumple |
| flag_whoosh_03.ogg | −19,8 | −1,5 | −1,6 | Cumple |
| flag_throw_impact.ogg | −27,9 | −1,6 | −1,7 | Cumple |
| flag_throw_impact_02.ogg | −28,0 | −1,5 | −1,7 | Cumple |
| flag_throw_impact_03.ogg | −27,9 | −1,5 | −1,5 | Cumple |

Lectura: los tres momentos cumplen pico ≤ −1 dBFS en todas las variantes (margen 0,4–0,6 dB). El impacto
mide ~11 LU por debajo del draw en integrada, por ser un golpe corto y normalizado por pico; el volumen
de partida lo compensa en código (`throw_sfx_db`: draw −2,0, whoosh −1,0, impact +4,5). No se toca aquí.

Medición de referencia (mismo criterio que T-436): se mide el OGG publicado, no el WAV.

## Creado en esta tanda
Nada. Los tres momentos ya tienen fuente WAV (`audio/source/sfx/`) y OGG publicado.

## Pendiente
- Ninguno de audio. Los OGG de Tento están completos.
- Ninguna clave de la spec falta en código: `flag_draw`, `flag_release` y `flag_stick` están mapeadas.
