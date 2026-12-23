# T-592 — Asentamiento al frenar (Tento)

Identidad: `studio/IDENTIDAD.md` (lúgubre, hiperrealista, imperfección). Decisión: spec `design/specs/minesweeper3d/T-003-core.md` V.3 [v2.0.8].

**Qué es:** pequeño gesto de peso cuando Tento pasa de moverse a v = 0. La física no cambia (30 m/s², parada en 0,033–0,050 s, ≤ 2 cm). El peso se ve en el cuerpo, no en el suelo.

**Para qué:** que la parada en seco se lea como inercia sin que Tento resbale ni cambie de casilla (pilar de lectura del tablero).

**Criterios medibles:**
- Duración total 0,15–0,25 s (9–15 frames a 60 Hz; 4–6 f a 24 fps).
- Es solo mesh/esqueleto: la raíz (colisión y casilla) no se desplaza; desplazamiento de raíz = 0 m.
- Medio paso de asentamiento: el pie adelantado carga el peso, torso baja 1–2 cm y rebota < 0,5 cm. La cojera se conserva (la pierna mala asienta más tarde, 2–3 f).
- Se mezcla sobre `idle` o la pose de parada de la marcha en curso; vale para slow y fast (en fast, amplitud x1,5 máx.).
- Cancelable: cualquier entrada nueva lo corta en el mismo frame, sin pop visible (mezcla ≤ 3 f).
- Sin rebote de dibujo animado: una sola oscilación, amortiguada.
- Se sincroniza con el SFX de frenazo (retardo previsto 0,05 s, T-529): el impacto del pie cae en ese retardo.

**Entrega:** clip en el `.blend` de Tento y export glb según convenciones del estudio; el disparo y la mezcla en el juego los cablea Ingeniería. Autor: `artista-3d`.
