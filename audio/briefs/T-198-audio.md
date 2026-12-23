# Brief de audio — T-198 · Tic del ojo izquierdo de Orox

Spec: `design/specs/orox/T-191-tic-ojo.md` (pulso sin² 0,35 s, pausa aleatoria 4–11 s).
Fuente de tono: `studio/IDENTIDAD.md` (lúgubre, hiperrealista, cyberpunk). Nunca cómico.

| Nombre | Evento que lo dispara | Duración | Carácter | Bucle | Prioridad |
|---|---|---|---|---|---|
| `orox_eye_tic_01` a `_03` | Inicio del tic del ojo izquierdo (OroxEyeTic) | ≤ 0,4 s | Chisporroteo eléctrico seco y cercano: filamento o LED que falla dentro de una carcasa pequeña de tela y plástico. Sutil | No | Media |

**Notas de integración (para gameplay-programmer):**
- Se sortea una variación por tic, sin repetir la anterior.
- Sonido en el mismo instante de `trigger()` / inicio del pulso, sin cola ni solape.
- Volumen de referencia: pasos de Orox (`orox_step_walk_*` ≈ −30,5 LUFS medidos con 2 s de relleno).
  Este tic debe quedar en el mismo rango o algo por debajo.
- Clave en `audio.gd`: no tocada. Propuesta en el informe.

**Formato:** WAV en `audio/source/sfx/`, OGG en `game/assets/audio/sfx/ (planos, sin subcarpeta)`, pico ≤ −1 dBFS, sin clics en bordes.
