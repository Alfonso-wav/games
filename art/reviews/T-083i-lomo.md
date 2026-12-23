# T-083i — Revisión lomo de Tento (rebote ámbar), Carla
Veredicto: APROBADO CON CAMBIOS (SUBIR).
Ámbar dentro de paleta, no aclara el pelo y el borde de terciopelo funciona: el contorno de la cabeza se lee mejor que en before.
Pero el centro del lomo sigue casi negro y plano; la forma solo se lee por el borde, no por volumen.
Cambio: `bounce_energy` 2.0 → 2.6 y `bounce_edge_bias` 0.3 → 0.2 (más relleno hemisférico, menos solo-borde). No tocar `bounce_color`.
Tope: luminancia del recorte ≤ ~0,040; si pasa de ahí, volver a 2.3. Debe seguir lúgubre, no iluminado.
