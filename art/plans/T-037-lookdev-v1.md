# T-037.A3–A5 — Look-dev v1 (primera pasada) · Ximena Rauch, look-dev

Guía aplicada: `art/style-guide/minesweeper3d/style-guide.md` v2.1 (§A2, §A6, §B1.3, §B4, §B5, §B7.2).
Capturas (ventana de juego 1091 × 614, cámara de juego salvo la 03): `game/tests/captures/T-037/lookdev_v1/`
`01_vista_normal.png` · `02_cerca_numero.png` · `03_tento_cerca.png` (cámara de detalle a 1,6 m) · `04_C08_mirar.png`.
Antes: `game/tests/captures/T-037/01_vista_normal.png`, `02_cerca_numero.png` (Fernando).

## Entorno (`dark_room.tscn › WorldEnvironment`)
| Ajuste | Valor | Por qué |
|---|---|---|
| Tonemap | AgX, exposición 1,15, contraste 1,2 | Rango alto sin quemar la bombilla; sin autoexposición |
| Ambiente | Color `#0E1218` × 0,10 | Solo evita el negro absoluto de cerca |
| SSAO | radio 0,8 · intensidad 2,0 · light_affect 0,2 | Contacto en juntas y pies |
| SSIL | radio 2,5 · intensidad 0,8 | Rebote de color de los charcos de número |
| SSR | 48 pasos | Agua del cajón y charcos (rugosidad 0,06) |
| Glow | umbral HDR 1,15 · intensidad 0,55 · bloom 0,02 · Softlight · niveles 2–5 (nivel 1 a 0) | Solo brillan fuentes; sin el nivel 1 el número no se emborrona |
| Niebla volumétrica | densidad 0,018 · albedo `#A39C94` · anisotropía 0,6 · largo 40 · detail spread 2 · reproyección 0,9 · emisión mínima fría | Polvo que dibuja los conos |
| FogVolumes (3/8) | `FloorMist` caja 28 × 2,4 × 29, densidad 0,035, caída por altura 0,6 · `BulbHaze` elipsoide 9 × 5 × 9, densidad 0,04 · `VentBeam` elipsoide en el eje del haz, densidad 0,07 | Bruma baja, halo de bombilla, rayos del respiradero |

## Luces (las seis del GDD; 3 con sombra)
| # | Nodo | Valores |
|---|---|---|
| L1 bombilla | `BulbAnchor/Bulb/BulbLight` | `#FFB46B` · 9,0 · rango 20 · atenuación 1,6 · niebla 1,4 · sombra (blur 1,2, light_size 0,12). Filamento emisivo ×40 |
| L2 foco gobo | `board.tscn › Highlight/GoboLight` (nuevo) | SpotLight a 4,6 m sobre la losa objetivo, 19°, energía 9, `light_projector` = máscara cuadrada (GradientTexture2D cuadrado, borde 0,585–0,612) · sombra · niebla 0,35. Color de `board.json › target_spot` (`ms_gobo` / `ms_gobo_flag`) |
| L3 CRT | `Monitors/CrtLight` | `#7DCCBF` · 1,2 · niebla 0 (parpadea) |
| L4 respiradero | `Vent/VentLight` | `dy_neon_magenta` `#FF2E88` · 5,0 · 16° · niebla 6,0 · sombra |
| L5 números | decal `GlyphPool` por losa (radio 0,8 m, emisión 0,9 × color del número) | Sin luces reales |
| L6 balizas | pendiente (no hay modelo de baliza) | — |
| Trucos de cine | `camera_rig › RimLight` `#9FD4E0` × 1,2 (capa hero) · `FillLight` 0,1 · luz de ojos `L6_EyeLight` 0,4 en la cámara (capa 3) | |

## Shaders y materiales
- `game/shaders/surfaces/dy_layered_grime.gdshader`: procedural, 6 tipos (hormigón, baldosa hidráulica, cajón `ms_pit` con angular oxidado, pared azulejo/ladrillo, metal pintado gastado, tela). Capas: base → desgaste → grietas → suciedad por altura y cavidad → humedad (charcos con rugosidad 0,06) → bump por derivadas. Variación por instancia con `NODE_POSITION_WORLD`.
  Materiales: `game/materials/environment/{tile_hydraulic,tile_pit,room_floor,room_wall,room_ceiling}.tres`.
- `game/shaders/fx/dy_emissive_glyph.gdshader`: cara emisiva en color casi puro (energía 1,7; el 8 a 1,2) y cantos de chapa oscura. **Arreglo del «1» = «11»:** el TextMesh doble deja ver la tapa interior en espejo del dígito trasero. Ahora se descartan las tapas interiores y las exteriores de espaldas con un test geométrico (no depende del winding).
- `game/shaders/fx/ms_gobo_outline.gdshader`: sustituye el marcador amarillo; solo dibuja la junta fina emisiva (respaldo). El relleno es luz real del foco.
- `game/shaders/post/dy_post.gdshader` (+ `scripts/vfx/post_fx.gd`, `CanvasLayer` −1 bajo el HUD): grano 0,045 a 1,5 px y 24 fps, más fuerte en sombras · aberración radial 1,6 px en las esquinas y 0 en el centro · viñeta 0,24 (más la 0,11 antigua de `vignette.tscn`) · gradación por curvas (sombras frías, altas luces ámbar, negros +1,2 %), con LUT opcional · modo «Mirar» (`crt_amount`): barrido 13 %, grano 0,08, viñeta 0,45, saturación 85 % y piloto REC.
- `game/shaders/characters/dy_fur_shell.gdshader` + `scripts/vfx/lookdev_tento.gd`: 16 capas (copias con skin compartido y sin sombra), 1.100 hebras por UV, largo 2,2 cm, mechones con tierra por debajo de 0,55 m, raíz oscura y punta `ms_fur_tip` apagada. Casco de chapa gastada, chaleco de lona, cuero, hierro, piel con SSS, ojos húmedos: `game/materials/tento_v2_dark/`.

## Texturas de Miri (A2), conectadas al cierre
`dy_layered_grime` tiene una capa base con texturas (`use_textures`, albedo/normal/ORM, `tex_size_m`, `tex_object_uv`, máscara de charco). Conectadas: `tile_hydraulic.tres` ← `hydraulic_tile_a_*` (1,9 m, coordenadas de objeto), `tile_pit.tres` ← `cement_pit_*`, `room_floor.tres` ← `concrete_wet_*` + `concrete_wet_puddle_mask` (4 m, mundo). Captura `05_vista_normal_texturas_a2.png`. Sin usar todavía: `hydraulic_tile_b_*` (alternancia por instancia) y `decals_v1_*`. **No he podido comprobar de cerca si la normal sale invertida**: es lo primero de la fase 2. Con texturas, el angular oxidado procedural del cajón queda tapado por la textura del cemento.

## Rendimiento (RTX 4070 SUPER, ventana de juego 1091 × 614, sin vsync, tablero con 24 losas abiertas)
| Caso | GPU ms | FPS |
|---|---|---|
| Todo (pelo 16 capas + niebla) | 1,63 | ≈ 214* |
| Sin pelo | 1,58 | ≈ 363 |
| Sin niebla (con pelo) | 1,53 | ≈ 370 |
| Sin pelo ni niebla | 1,50 | ≈ 377 |
*La primera muestra incluye el cambio de vsync: dato ruidoso. El coste GPU del pelo es ≈ 0,05 ms y el de la niebla ≈ 0,1 ms (malla de 2.990 triángulos). Muy por debajo de 14 ms. **Falta medir a 1920 × 1080 a pantalla completa** con el guion de capturas de A7.

## Pendiente
- Techo de la sala a 5,1 m: la cámara de «Mirar» (y = 14,5 m) queda encima. Arreglo provisional: `room_ceiling.tres › hide_up_faces`. Hay que subirlo a 16 m (ingeniería/level).
- Texturas de Miri (A2): cuando lleguen, se enchufan como capa base de `dy_layered_grime`.
- Tubo de neón modelado con electrodos, grapas y marco (B5.1). Hoy, TextMesh con canto de chapa.
- `dy_crt` en las pantallas de la pared, balizas L6, barrido de faros de L4, VoxelGI, LUT pintada.
- Pelo: mapas de densidad, largo y flujo de Tento v3. Las capas se ven algo granuladas de muy cerca: subir la densidad o usar TAA.
