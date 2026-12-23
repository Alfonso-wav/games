# T-550 — SFX del movimiento secundario de Tento (cabeceo, vara, bigotes)

Encargo: Jeff (Productor), modo desarrollo. Autor: sound-designer (Haiku 5.5). No se ha generado audio; la GPU queda libre. No se ha tocado `game/`.

Fuentes leídas:
- `design/specs/minesweeper3d/T-003-core.md`, tabla de claves `mole.*` de «Movimiento secundario y respuesta» (líneas ~1665–1702): `accel_lean_*`, `lean_total_max_deg`, `head_lean_*`, `whisker_*`, y el orden de ejecución 1–5.
- `design/plans/T-529-sfx-frenazo.md` (formato de referencia y nivel de `tento_brake`).
- `studio/IDENTIDAD.md`: lúgubre, hiperrealista, nada infantil.
- `game/data/minesweeper3d/board.json`: claves `accel_lean_*` y `whisker_*` ya presentes.
- `game/scripts/autoload/audio.gd`: sonidos de vara ya cableados (`mast_extend`, `mast_plant`, `mast_unflag` y variantes neón).

## Lo que hay que saber antes de elegir

1. **El cabeceo es pequeño.** `accel_lean_max_deg` = 8°, con muelle de ω 20 y ζ 1 (llega y se asienta sin rebote, ~0,1 s). El movimiento que lo causa ya suena: el frenazo (`tento_brake`, T-529) se dispara por deceleración cruda sobre 18 m/s². Un sonido más en la misma parada es redundante.
2. **La vara no tiene dinámica propia en la spec.** `stick` cuelga de `hand.R` y sigue al cuerpo, pero no hay muelle ni clave `mole.*` para su balanceo. Los únicos sonidos de vara son los de acciones (extender, banderín, plantar, desplantar), ya cableados. No se propone ninguno nuevo para el movimiento.
3. **Los bigotes casi no se mueven.** `whisker_*` está en provisional: el desplazamiento medido es de 0,04° fijos con la cadena de 1 joint, y T-540 sigue pendiente (criterio: > 1° al frenar de vmax a 0). Un bigote que tiembla y suena es, además, el terreno más fácil para caer en lo caricaturesco. Sin movimiento verificado no hay evento que sonorizar.
4. **La cabeza no tiene sonido propio.** `head_lean_*` contrarresta el 50 % del cabeceo para mantener la mirada. Sigue al cuerpo y su movimiento queda por debajo de lo audible.
5. **Ruido de cuero o tela con el cabeceo.** Es el único candidato con cuerpo físico: un jubón o cuero que roza al cargar peso hacia delante. Solo tiene sentido en el pico del cabeceo, no en cada frame.

## Candidatos

| # | Sonido | Evento / umbral (clave) | Duración | Nivel objetivo (LUFS, referencia `tento_brake` −16) | Variantes | Valoración |
|---|---|---|---|---|---|---|
| S1 | Roce de cuero o tela de jubón con peso que cambia de lado (fuente: capa de cuero y tela húmeda; material: cuero curtido sobre hueso; espacio: seco, cerca) | Flanco de subida de `\|accel_lean_deg\|` ≥ 6,0° (75 % de `accel_lean_max_deg` 8,0), ambos sentidos. Propuesta de clave nueva: `sfx_lean_threshold_deg` = 6,0. Retardo = `sfx_lean_delay_s` 0,05 s. Cooldown `sfx_lean_cooldown_s` 0,6 s | 0,35–0,50 s, fade de 60 ms | −24 (8 dB bajo `tento_brake`) | 2 | **Opcional.** Aporta peso a Tento solo si el cabeceo se ve en el juego. Si el CEO lo ve pequeño, no se hace |
| S2 | Cabeceo de cabeza con crujido de cuello (muelle) | Cualquier `head_lean` | — | — | — | **Ruido.** Rozaría lo cómico y no se ve. No se propone |
| S3 | Balanceo de vara contra el aire o la mano (silbido de madera) | Sin clave: la spec no tiene muelle para `stick` | — | — | — | **Ruido.** No hay evento fijado. Lo que suena de la vara ya es `mast_*` |
| S4 | Bigotes (roce de pelo o tic de fibra) | `whisker_*`, sin movimiento verificado (T-540 pendiente) | — | — | — | **Ruido y riesgo.** Ni se oye en la vida real, ni tiene evento fijo. No se propone hasta que T-540 pase |

**Recomendación: 0 sonidos nuevos.** Como máximo, S1 (`roce de cuero`) si el CEO ve el cabeceo en el juego y lo quiere más marcado. Se encarga en un segundo paso, no en este.

## Reglas si S1 se encarga (no hacer antes de la revisión in-game)

- **Señal.** Flanco de subida de `|accel_lean_deg|` por encima de 6,0° (solo en el frame en que cruza). Umbral y cooldown como claves nuevas en `board.json`; hoy no existen.
- **Volumen.** Fijo, sin depender de la velocidad: el cabeceo ya tiene su propio tope. El fichero va a −24 LUFS integrados (8 dB bajo los −16 de `tento_brake`). Si en juego sale fuerte, se baja con `sfx_lean_db` (reproductor), no reexportando.
- **Pitch.** Sin jitter manual; variación solo por el AudioStreamRandomizer (`random_pitch` 1,03, como `tento_brake`).
- **Reentrada.** Igual que T-529: `_reset_accel_lean()` deja cooldown a 0 y cancela el pendiente. Sin sonido tras derrota ni victoria.
- **Bus.** SFX, `max_polyphony = 1`.

## Claves propuestas (solo si S1 se hace)

```
"sfx_lean_threshold_deg": 6.0,
"sfx_lean_delay_s": 0.05,
"sfx_lean_cooldown_s": 0.6,
"sfx_lean_db": -12.0
```

Todas son nuevas y no existen en `board.json`. Ninguna queda sin uso.

## Aceptación (para el encargo futuro de S1)

1. Parada en tramo recto desde vmax: el sonido se dispara una vez, cuando el cabeceo supera 6°.
2. Un giro suave o una aceleración suave no dispara (|cabeceo| < 6°).
3. Medición sobre el OGG publicado (`apad` 2 s + `ebur128`): −24 ± 1 LUFS.
4. Revisión in-game del CEO antes de dar el sonido por bueno.

## Pendiente / riesgos

- No se ha oído ningún audio: ningún juicio de timbre es firme.
- Los bigotes dependen de T-540. Si ese test cambia el movimiento, reevaluar S4.
- La vara sigue sin muelle en la spec. Si se añade, reevaluar S3.
- El olfateo (`idle_sniff_add`) no entra aquí porque es parte del `idle`, no del movimiento secundario. Su sonido depende de la respiración, y T-261 tiene bloqueada la tos y la respiración de Tento.

Lección: ninguna nueva. Ver libreta.
