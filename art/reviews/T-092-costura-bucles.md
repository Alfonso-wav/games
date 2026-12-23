# T-092 — Costura de bucles de Tento v31 (Yumiko, animador)

Fuente medida: `.\art\source\3d\characters\tento_v31_game_anim.blend`. Medicion en solo lectura, Blender sin interfaz; no se reexporta ni se guarda.
Salto = diferencia de pose entre el primer y el ultimo frame del rango del clip. Umbrales: > 2.0 grados o > 0.5 cm.

## idle_limp
accion no encontrada

## walk_limp
accion no encontrada

## walk_limp_slow
accion no encontrada

## Propuesta de correccion (solo si hay SALTO; no aplicada)

- Ultimo frame duplicado del primero (salto 0 pero doble pose en el cierre): quitar el ultimo key del rango exportado (clip 0..N-1) y dejar que LOOP_LINEAR cierre N-1 -> 0.
- Salto residual: reescribir las claves de los huesos marcados en el ultimo frame con las del primero y mezclar los 3-4 frames previos (smoothstep) hacia ellas; la raiz, igual.
- Despues, reexportar con `export_tento_v31.py` (lo hace tech-artist) y repetir esta medicion con `--glb`.
