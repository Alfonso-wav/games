# T-032 — Revisión de T-027 (Junior Isla)

Resultado: **Aprobado**, con un cambio mío (DOF).

1. **board.json:** copiado de `design/data/` a `game/data/` (L-011/L-062). Tests: 89/89 en verde.
2. **Vignette:** `CanvasLayer` capa 0, bajo el HUD (capa 1). `ColorRect` con `mouse_filter = 2` (IGNORE): no tapa el ratón. Shader de un solo `smoothstep` por píxel: coste despreciable. Encaja con ARCHITECTURE.md (añadido al árbol §3 y a §11).
3. **pal_board_joint.tres:** emisión = albedo (×0,95) como falso rebote. Es un material y no un sistema; aceptado. Aviso: no sube con la luz de la escena, así que si se cambia el sol hay que recalibrarlo.
4. **tile_highlight.gdshader:** `frame_gain` 1,2 y `frame_tint` compensan el Filmic en un material unshaded. Correcto. Board no toca esos uniforms; los valores por defecto bastan.
5. **DOF:** 21,8 m fijos con zoom 6-14 m desenfocaban losas lejanas a zoom alto (a 14 m el borde lejano pasa de 21,8). Decisión: atarlo. `camera_rig.gd` fija `dof_blur_far_distance = distance_m + 11,8` (constante `DOF_FAR_MARGIN_M`). A 10 m da 21,8, el valor calibrado por Miriam. La escena no cambia.

Pendiente: Miriam debería repetir una captura a zoom 14 m para confirmar que no cambia el aspecto calibrado.
