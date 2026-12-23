# T-081i — Neón del mástil y encuadre de la banderola (Carla, directora de arte)

Entrada: `production/capturas/t081h/mastil_neon_t081h.png` (a 2 m). No existe guía de estilo `art/style-guide/*.md` con regla de mástil; mandan identidad DarkYneo, L-076 (AgX) y libreta (neón = núcleo estrecho, sin gominola).

## Decisión 1 — Emisión: SUBIR a 2,4
- `energy` emisión del neón del mástil: **1,6 → 2,4**. Color emisivo sin cambio (rojo oscuro).
- Razón: a 8–9 m el trazo es ~1 píxel y se pierde; el mástil es información de juego. 2,4 lo hace legible sin lavarse.
- Techo duro: **2,5**. L-076 avisa de que con AgX los emisivos saturados por encima de ~2× se lavan. 3,0 se descarta: vira a naranja/rosa y rompe el rojo sangre del estudio. Si a 2,4 se ve rosa, bajar a 2,2.
- Prohibido: bloom, halo extra o luz por mástil (85 mástiles; el neón debe leerse como trazo, no como farola). No tocar el grosor del trazo.
- Dónde: override `.tres` en `FlagMasts.mast_material` (no editar el glb). Con LOD real (`using_lod`) el material embebido se respeta si no hay override: confirmar que el override se asigna solo al neón (superficie emisiva), no al poste (L-lección de `material_override`).

## Decisión 2 — Encuadre: NO tocar la cámara; ajustar la altura del mástil si hace falta
- Cámara de juego (`camera_rig.gd`: FOV, distancia, pivote) intacta: es de otros sistemas y la captura de cine/gameplay ya está equilibrada.
- Un corte parcial de la banderola a menos de 2 m es aceptable (sensación Little Nightmares: el mundo no se compone para el jugador).
- Condición: a la distancia de juego habitual (3–4 m) deben verse enteros el **trazo de neón y al menos el 60 % inferior de la banderola**. Si no, bajar `height_m` del mástil **0,15 m** (un único paso; no más) en vez de mover cámara.
- Neón siempre en la mitad inferior-media de la banderola, nunca en el borde superior (donde se corta).

## Quién aplica
`lookdev-artist`: material `.tres` con emisión 2,4 y comprobación a 2 m y 8–9 m (2 capturas, cámara de juego). Si falla el encuadre, ajusta `height_m -0,15` y repite 1 captura. Aprobación posterior: solo si cambia el aspecto del rojo.

## Criterio de aceptación
- A 8–9 m el neón es visible como trazo (≥2 px de largo) y sigue rojo, no rosa/blanco.
- A 2 m no satura ni brilla como baliza.
- Banderola: trazo + 60 % inferior en cuadro a 3–4 m.
