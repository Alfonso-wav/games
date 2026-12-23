# T-454 — Maquetas de mezcla de la lata 0417 (v2, sustituye a la v1)

Cuatro maquetas de 5,0 s, pico −2,0 dBFS (WAV y OGG). Las de la v1 se han borrado.

## Reloj de la maqueta
- 0,00 s = t 1,2 s de la secuencia (la lata entra del gancho).
- **Cobro (`can_paid`) = 1,40 s de la maqueta** (t 2,6 s). Los «+» se cuentan desde el cobro, en segundos.

## Común a las cuatro
- E1 `can_0417_rattle_02` desde 0,00 s, −14 dB rel. al cobro. Fade de 60 ms según spec, de 1,35 a 1,41 s (t 2,55 a 2,61). El rattle ya vale unos −69 dB en 1,40 s, y el silencio de 1,30 a 1,40 s mide −58 dB: no rompe el silencio antes del set_down.
- `tento_can_drop_01` en el cobro, 0 dB (referencia, sin cambio).
- E3 `can_0417_set_down_01` en el cobro o en cobro + 0,14 s: −4 dB rel. (−6 de T-440 + 2 de la propuesta).
- E5 `can_0417_lid_creak_01` en cobro + 0,14 s (1,54 s de la maqueta): −7 dB rel. con offset +3 dB, o −9 dB rel. con offset +1 dB.
- E6 `can_0417_rattle_02` en 3,1 s de la secuencia (1,90 s de la maqueta), −8 dB rel. Es el tirón del gancho, para oír si la tapa tapa el traqueteo.

## Qué cambia en cada maqueta
| Maqueta | Golpe de set_down (E3) | Crujido de la tapa (E5) |
|---|---|---|
| A1 | en el cobro (fotograma 0) | cobro + 0,14 s, offset +3 dB (−7 rel.) |
| A2 | en el cobro (fotograma 0) | cobro + 0,14 s, offset +1 dB (−9 rel.) |
| B1 | cobro + 0,14 s | cobro + 0,14 s, offset +3 dB (−7 rel.) |
| B2 | cobro + 0,14 s | cobro + 0,14 s, offset +1 dB (−9 rel.) |

Pregunta 1 (A frente a B): ¿el asa toca la garganta en la parada o 0,14 s después?
Pregunta 2 (+3 dB frente a +1 dB): ¿cuánto tapa el crujido al traqueteo del tirón de E6?

Ficheros: `audio/source/sfx/previews/T-454/` (WAV 24 bit) y `production/capturas/T-454/` (OGG q6).
