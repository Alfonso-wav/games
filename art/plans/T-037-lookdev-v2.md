# T-037.11 — Look-dev v2 (fase 2) · Ximena Rauch, look-dev

Base: `art/plans/T-037-lookdev-v1.md` y la integración de Fernando (`game/plans/T-037-integracion.md`, sala 22 × 22 × 16 m).
Capturas a cámara de juego (ventana 1091 × 614): `game/tests/captures/T-037/lookdev_v2/`
`01_vista_normal.png` · `02_pared_crt.png` (cámara de detalle a 5 m de la pared norte) · `03_baliza_cerca.png` (cámara de detalle a 1,5 m) · `04_mirar.png`.

## 1. Normales de Miri: no van invertidas; el fallo estaba en el TBN
- Las seis normales (`hydraulic_tile_a/b`, `concrete_wet`, `cement_pit`, `decals_v1`, `trapdoor_planks`) están en **convención OpenGL**. Lo he medido por la correlación entre ∂nx/∂fila y ∂ny/∂columna, que sale entre −0,76 y −0,85 (−1 = OpenGL, +1 = DirectX). Cumple L-075.
- El problema real era mío: `dy_layered_grime` proyecta en planar o en coordenadas de objeto, pero `NORMAL_MAP` usaba las tangentes de la `BoxMesh`, que no corresponden a esa proyección. Ahora usa un **marco cotangente por derivadas de pantalla** (T = dp/du, B = dp/dv) con el verde a −v. Vale para cualquier proyección y giro. Uniform de respaldo: `tex_normal_flip_y` (false).
- **Texturas sin mipmaps:** las 19 de 2.048² de A2 se importaban sin mipmaps y sin compresión (centelleo a distancia, ~16 MB cada una). Lo he cambiado: mipmaps en todas, VRAM en albedo, ORM y máscaras, y normales sin pérdida con mipmaps. **Esto toca `game/assets/textures/*.import`, que es carpeta del tech-artist: que lo valide.**

## 2. Alternancia de losas y decals (`dy_layered_grime`)
- **Variante B por instancia** (`use_variant_b`, `variant_b_ratio` 0,45) y **giro de 0/90/180/270°** por instancia (`rotate_per_instance`). Con 2 dibujos salen 8 losas distintas.
- **Capa de decals del atlas `decals_v1`** (4 × 4 celdas: humedad, corona, goteos, grietas, mancha, 4 plantillas). Se reparten por una rejilla en coordenadas legibles, así que el texto no sale en espejo y los goteos caen hacia abajo. Es una sola consulta por fragmento y no añade ningún nodo `Decal`. `decal_mask` elige las celdas por superficie. La humedad moja (baja la rugosidad) y las grietas suman cavidad. Las plantillas, por debajo de 5 m, se gastan.
  - Suelo: humedad + grietas + plantillas (celda 3 m, densidad 0,5). Losas: grietas + mancha (1,9 m, densidad 0,22, opacidad 0,7).
  - Paredes: todo el atlas (3,2 m, densidad 0,55). Techo: humedad + grietas (4 m).
- El agua aplana también el mapa de normales (un charco es un espejo).

## 3. Paredes y techo
- En el ladrillo, **escurrimientos verticales** (`wall_streaks`: verdín, agua y cal al pie). En azulejo y ladrillo, una **franja de salitre en el frente de evaporación** (`saltpetre_line_m` 2,6 m, irregular). La sal cristaliza donde se seca el agua que sube.
- Techo: hormigón algo más claro (base 0,11 → 0,16), mojado al 40 % y con decals de humedad.
- Geometría: `Room/PLACEHOLDER_Pipes` tiene 8 tuberías (3 horizontales en la pared norte, 2 en la oeste, 1 en la este y 2 bajantes en las esquinas), con el material `pipe_metal.tres` (metal pintado gastado, `surface_kind` 4). Son placeholders hasta que lleguen los modelos de Paco.

## 4. CRT (`game/shaders/fx/dy_crt.gdshader` + `game/scripts/vfx/crt_screens.gd` en `Monitors`)
- Shader: curvatura en barril, borde negro, líneas de barrido (220), máscara de tríadas, parpadeo con ruido, barra rodante, tirones de línea, persistencia del fósforo hacia la derecha, nieve y vidrio reflectante (rugosidad 0,12). Emisión 1,1–1,6 (L-076). El rojo de REC conserva su color.
- Contenido: un SubViewport de 320 × 240 por pantalla, con los textos de `ui_text.json` (claves `crt_*`, narrativa §4.3) en estado «ronda en curso».
  M1 cuotas (centro abajo): ¿SALE? / SALE 1 A 4 / NO SALE 3 A 1 · M2 vigilancia: ● CAM 2 · REC, código de tiempo y plano del tablero · M3 libro: LOTE 0417 / DEBE 3.112 · M4 nieve con SIN SEÑAL que parpadea · M5 avisos `crt_ticker_*` en rótulo corrido.
- Gancho para ingeniería: `show_state("round"|"hesitate"|"win"|"loss")` ya pinta M1. Falta conectarlo a `Events`.

## 5. Balizas L6 (guía v2.1)
- `tile.gd`: **decal emisivo rojo `PilotHalo`** de radio 0,4 m en la tapa, que late con el piloto (`beacon_halo_energy` 1,3). En «Mirar» las balizas se leen como manchas rojas que respiran.
- La emisión del piloto baja de ×4 a ×1,05 (pico ≈ 1,7): con AgX el rojo a ×6,4 se lavaba a naranja y blanco (L-076). **Toca `tile.gd`, de ingeniería: que lo revise el lead.**

## 6. Pelo
- `dy_fur_shell`: el `discard` binario pasa a **alpha to coverage** con el MSAA 2× del proyecto. Las hebras tienen un borde suave de un píxel (`fwidth`). Cuando una hebra mide menos de ~1,5 px, pinta su cobertura media (π r²) en vez de acertar o fallar. **No activo TAA:** emborronaría los números que giran, el temblor de cámara y el grano de `dy_post`.
- Falta una captura de cerca a 1,6 m para confirmar la mejora (no me han dado las llamadas).

## Escala de la sala nueva
La niebla (largo 40 m) cubre el tablero desde la cámara de «Mirar» (a ~21 m). La bombilla sigue a 4,2 m y el foco del gobo está por debajo del techo de 16 m. No hay luces por encima del techo (L-076).

## Rendimiento
Viewport de render a 1920 × 1080, vsync a 60 fps, tablero con zona abierta, 4 balizas, 5 CRT y pelo:
| Caso | GPU ms | CPU ms |
|---|---|---|
| Todo (v2) | **2,57** | 0,76 |
Antes, en v1 (1091 × 614): 1,63 ms. Con 3,5 veces más píxeles y los CRT, sigue muy por debajo de 14 ms. Los 5 SubViewports 2D de 320 × 240 cuestan menos que el ruido de la medida.

## Pendiente
- Estados de los CRT conectados a `Events` (ingeniería) y plano de vigilancia en vivo (M2 hoy es una rejilla).
- Captura del pelo de cerca y comprobación de la mejora del grano.
- Medir la GPU sin vsync y con el guion de capturas de A7.
- Cables con catenaria y soportes de las tuberías. Los modelos finales son de Paco.
- El cajón abierto se lee casi negro desde lejos: es lo que pide `ms_pit`, pero hay que revisar con Carla si hace falta algo de rebote de la bombilla.
- Las balizas siguen siendo un placeholder tipo «banderín de golf», pendientes del modelo de baliza (varilla corrugada, trapo y cápsula).
