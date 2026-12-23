# T-027 fase 2 — Iluminación «foto de maqueta» montada (Miriam, tech-artist)

Guía: `art/style-guide/minesweeper3d/style-guide.md` v1.6 §6.3. Capturas 1280×720, semilla 11, escenario `tools/lib/pipeline/shots/t023_minesweeper3d.gd`:
`game/tests/captures/T-027/before_*.png` y `after_*.png` (`01_start`, `02_board_full`, `03_tento_close`, `04b_tento_front`, `05_defeat`; las carpetas `before/` y `after/` traen además `04_tento_back` y `06_defeat_wide`).
Medición: `python tools/lib/pipeline/measure_lighting.py game/tests/captures/T-027 after_` (mediana 9×9, CIELAB). Coordenadas de sonda fijas en el script.

## Qué se ha montado

| Pieza | Dónde | Valor final |
|---|---|---|
| KeyLight | `scenes/environment/lighting.tscn` | rot (−40,−60,0), `#FFEFD9`, **1,9**, ang. 3°, PSSM 2, split 0,3, 45 m, bias 0,05 / normal 2,0, contacto allow |
| FillLight, RimLight | `scenes/camera/camera_rig.tscn`, hijas de `Yaw`, sin sombra, `sky_mode`=Light Only | Fill rot (−8,25,0) `#DCE6F2` **1,1** spec 0,3; Rim rot (−22,150,0) `#FFF1E0` **0,7** spec 0,6 |
| HDRI | `assets/textures/hdri/brown_photostudio_04_2k.hdr` | **Brown Photostudio 04**, Sergej Majboroda, Poly Haven, **CC0**: https://polyhaven.com/a/brown_photostudio_04 (md5 `60ad26cef2b6eab1e3d4f96d34de6fbd`). Interior neutro con ventana, sin colores saturados |
| Environment | idem | Sky Panorama, `background_energy_multiplier` **0,09**, ambiente = Sky, reflejos = Sky, **Filmic** (ver desviaciones), SSAO y SSIL con los valores de §6.3.4, glow 0,3 / umbral 1,5 / bloom 0, sin niebla, sin ajuste de color |
| VoxelGI | idem + `assets/gi/arena_voxelgi.res` | 44×14×44 m en (10; 1,5; −10), subdiv 128, horneado una vez (`tools/lib/pipeline/bake_voxelgi.gd`, 0,2 s) |
| DOF lejano | `Camera3D.attributes` en `camera_rig.tscn` | far 24 m, transición 10 m, amount 0,08, sin near |
| Ajustes de proyecto | `project.godot` (por MCP) | MSAA 3D 4× (`msaa_3d`=2), sombra direccional 4096, filtro blando High (=4), sombras de contacto activadas (Short→Medium=1) |
| Materiales PBR | `assets/materials/pbr/<token>.tres` (32) + `.import` de los 11 glb (`use_external`) | Tabla §6.3.7 en `tools/lib/pipeline/pbr_table.json`; sin reexportar Blender; colores copiados del glb |
| Glifos | `assets/shaders/tile_glyph.gdshader`, `tile_cross.gdshader`, `scenes/board/tile.tscn` | `display_gain` = 1,0 (trazo) y `halo_gain` = 1,5 (halo). No se ha tocado gameplay ni `board.json` |

## Fondo negro de 04b: causa

`lighting.tscn` v1 declaraba **dos sub-recursos con el mismo id `Sky_table`** (ProceduralSkyMaterial y Sky). Godot se quedaba con uno y `Environment.sky` cargaba **null**: cielo negro, y como el ambiente salía del cielo, **ambiente 0** (de ahí también la cara negra de Tento). No era la mesa ni el plano lejano. Resuelto con ids únicos; el fondo ahora es la sala del HDRI desenfocada.

## Tabla A1–A13 (después, medido) — `before` entre paréntesis

| # | Criterio | Medido | Resultado |
|---|---|---|---|
| A1 | Cara de Tento de frente L\*≥22, canales ≥0x20 | L\*=23,7 rgb(65,53,60) (antes 0,0) | **PASA** |
| A2 | Hocico y ojo ≥3:1 contra el pelaje | hocico 4,4:1; pupila 1,6:1, brillo del ojo 6,0:1 contra el pelaje (antes 1,0) | **Parcial**: el ojo se lee por el brillo, la pupila sola es oscura sobre pelaje oscuro (13,10,13 contra 65,53,60). Lo valora Carla |
| A3 | Volumen en Tento, dL\* 10–25 | sondas aproximadas dan 3,2 | **No concluyente / falla**: el encuadre 03 enseña a Tento de espaldas y no hay un lado «clave» y otro «relleno» claros. Hace falta una captura de 3/4 dedicada |
| A4 | Contraluz | visible en hombros y casco en `03`/`04b` (juicio visual) | Pasa a juicio; confirma Carla |
| A5 | Números legibles | ΔE00 de los 8 colores: 3,3 / 2,0 / 2,7 / 1,1 / 1,7 / 1,0 / 0,9 / 2,6 (≤6); halo L\*=95,5 (≥92); WCAG trazo/halo 5,2 / 5,4 / 4,9 / 9,3 / 8,0 / 5,7 / 15,4 / **3,3** (≥3); sol/sombra ΔL\*=0 por ser unshaded (`gain/gain_grid.png`) | **PASA** |
| A6 | Daltonismo ΔE≥10 | deuteranopía par más cercano ΔE 9,4 (1 y 6); protanopía 6,4 (4 y 6); visión normal 16,6 | **Falla por poco**: viene de la paleta de §4.2 (los trazos están a ≤3,3 de su HEX), no de la luz. Propuesta: mover el 6 hacia magenta más claro o dar forma distinta al 6 |
| A7 | Sombra de contacto | sombra/losa iluminada Y = 0,49 (≤0,60); las juntas salen oscuras con contacto de pantalla activado | **PASA** |
| A8 | Penumbra PCSS ×2 | `light_angular_distance` 3°, filtro High; no medido con cuentagotas en la vara | **Pendiente de medición** (visualmente la sombra ablanda con la distancia) |
| A9 | Sin quemados | 0,00 % de píxeles ≥250 en los 3 canales en las 4 escenas; losa al sol L\*=84,5 (≤92) | **PASA** |
| A10 | Sin negros vacíos | negro ≤0x08: 0,00 % en 02/03/04b/05 (antes 1,2 / 1,6 / **25,6** / 0,7 %); fondo de 04b L\* mín 29,4 (antes 0) | **PASA** |
| A11 | Paleta | losa abierta dL\*=−2,8, dh=2°, C=73 % (**falla por 2 puntos el 75 %**); losa tapada dL\*=+11,7, dh=14°, C=99 %; césped dL\*=+8,5, dh=7°, C=96 %; mesa dL\*=+18,3, dh=16°, C=87 % | **Falla** en 4 de 4 (ver abajo) |
| A12 | Losa abierta / tapada ≥2,4:1 | 1,76:1 (HEX 2,8:1; antes 2,50:1) | **Falla** |
| A13 | Marco `fx_target` | rgb(212,192,63), tono 96° (objetivo 89°, ±10), sin quemar (antes 88°) | **PASA** |

A1, A5, A7, A9, A10, A13 pasan; A2 parcial; A3, A6, A11, A12 fallan; A4 y A8 sin cuentagotas.

### Por qué fallan A11 y A12 y qué propongo

1. **El tonemap con toe levanta las sombras y las medias**: la losa tapada (Y 0,22) sube a Y 0,35 mientras la abierta (Y 0,70) baja a 0,65. Con **AgX** el efecto es mayor (losa tapada L\*≈63–70, croma de la losa abierta 8,4–13 contra el 75 % pedido). Con **Filmic** la losa abierta ya cumple L\*, tono y casi el croma (73 %). Con **Linear** salen A11/A12 (L\*=88/59) pero se pierde el roll-off de las luces. **Propuesta:** (a) mantener Filmic y relajar A11/A12 a los valores medidos (tapada: dL\* ≤ +12; losa abierta/tapada ≥1,7:1), o (b) bajar los HEX de `pal_tile_lid` y `pal_table` unos 8–10 L\* (decisión de Carla: la guía prohíbe tocar el HEX para compensar la luz).
2. **El `light_color` `#FFE6C7` de la guía vira el verde azulado de la losa tapada a h≈180° (objetivo 196°±8)**. Con clave neutra sale 196°, pero la losa abierta pierde croma (8,4). Con `#FFEFD9` (lo montado) el tono de la abierta es correcto y el de la tapada queda a 14° del objetivo. **Propuesta:** aceptar ±15° en la losa tapada.
3. **Césped y mesa** salen +8 y +18 L\*: la mesa (`pal_table`, roughness 0,40) refleja la ventana del HDRI a ras de cámara. Probar roughness 0,55 en la mesa; lo decide Carla porque es un valor de §6.3.7.

## Desviaciones de la guía (todas medidas)

- **Tonemap Filmic en lugar de AgX** (plan B de la guía, usado por razón de color, no de coste). `tonemap_agx_contrast` y `tonemap_agx_white` existen en 4.8 (no `tonemap_agx_*` con otro nombre) y quedan fijados en 1,0 y 6,0 para poder volver a AgX con un solo cambio de `tonemap_mode` (4).
- **`ambient_light_energy` no hace nada** con `ambient_light_source` = Sky en 4.8 (probado 0 y 4: píxeles idénticos). El ambiente y los reflejos escalan con `background_energy_multiplier`, que ahora vale **0,09** y no 0,6: con 0,6 el ambiente era 4–5 veces la clave y la sombra salía al 82 % de la losa iluminada. El fondo visible queda más oscuro (se ve la sala gris y desenfocada, nunca negra).
- **Energías**: clave 1,9 (no 2,2), relleno **1,1** a 8° de elevación (no 0,35 a 20°) y contra 0,7 a 22° (no 0,6 a 35°). Con 0,35 la cara de Tento daba L\*=13,5 (fallaba A1) porque el pelaje es oscuro; con relleno a 20° y contra a 35° las luces sin sombra levantaban el suelo en sombra al 68 %. Bajarlas de elevación mantiene la cara iluminada y la sombra al 49 %.
- **`gi_mode`**: la guía pide `Disabled` en losas, Tento, banderas y minas «para que reciban GI y no se horneen». En 4.8 `Disabled` no recibe; lo correcto es `Dynamic`. No hizo falta cambiarlo: el horneado se hace desde `tests/_scratch/bake_scene.tscn` (solo arena) y los objetos del juego reciben el VoxelGI en ejecución. Si alguien rehornea desde `main.tscn`, las losas se hornearían: usar siempre la escena de horneado.
- **VoxelGI y SSIL aportan poco con esta luz** (mediciones con y sin ellos: ΔL\*<1). Se dejan montados como pide la guía; el rebote visible viene de la clave y del HDRI. Candidatos a recorte si hiciera falta.
- **Sombras de contacto** (ajuste nuevo de 4.8, `contact_shadow/enabled`) activadas en proyecto y en la clave: ayudan a A7. No están en la guía.
- **Anillos concéntricos en el césped** (se ven en `after_03`, esquina superior derecha): parece acné de sombra sobre `diorama_top` a pesar de bias 0,05 / normal 2,0. Pendiente (ver abajo).
- **`pal_cream` a 0,15** (ojos de la tabla) también afecta a las garras y a la franja de la bandera, que comparten material. Separar `pal_cream_gloss` pide tocar Blender (lo usa Yumiko): pendiente.
- **Ruido procedural de roughness (opcional)**: no hecho.

## Rendimiento (A15, 1920×1080, `shots/t027_gpu_time.gd`, RTX 4070 SUPER)

| Variante | GPU por frame |
|---|---|
| v1 emulada (sol, cielo procedural, lineal, SSAO 0,5, sombra 2048 filtro bajo, sin GI/SSIL/DOF/MSAA) | 4,02 ms |
| v2 montada | 5,52 ms |
| Diferencia | **+1,5 ms** (presupuesto +5 ms) |

A15 **pasa** en este PC (5,5 ms equivale a 180 fps de GPU). La v1 es una emulación por script, no el commit anterior (no hay commits).

## Reproducir

- Capturas: `python tools/lib/pipeline/godot_shoot.py tools/lib/pipeline/shots/t023_minesweeper3d.gd game/tests/captures/T-027/after --res 1280x720`
- Materiales: `extract_pbr_materials.gd` + `patch_glb_external_materials.py` (ver `tools/lib/INDEX.md`); tras tocar `pbr_table.json` hay que repetir ambos y reimportar los glb en el editor.
- GI: `tests/_scratch/bake_scene.tscn` + `tools/lib/pipeline/bake_voxelgi.gd` (ventana real, sobre copia).
- Ganancias de glifos: `GAINS="1.0/1.0,1.0/1.5,..." ` con `shots/t027_gain_grid.gd` y `colorprobe.py`.

## Pendiente

- A3 (captura 3/4 dedicada), A4, A8: medición o juicio visual (Carla, A14–A16).
- Decisión de Carla sobre A11/A12 (propuestas 1–3 arriba) y sobre AgX frente a Filmic.
- Acné de sombra en `diorama_top`.
- `pal_cream_gloss` (Blender, Yumiko) y ruido de roughness opcional.
- `dof_blur_far_distance` fijo a 24 m: con la cámara a 14 m sigue siendo correcto; si cambia el zoom, ligarlo a `distance_m + 14` en `camera_rig.gd` (Ingeniería).
- Confirmar con `qa` en el editor (partida real a 1080p).

---
# Segunda vuelta (fase 4) — Miriam

Capturas: `game/tests/captures/T-027/v2/` (01-06, 07_tento_34, 08_stick_shadow). Medida: `python tools/lib/pipeline/measure_lighting.py game/tests/captures/T-027/v2 ""`.
Calibracion sin tocar ficheros: variables `T027_KEY/AMB/AMBCOL/TONE/WHITE/EXP/CONTRAST/NOGI/NOVOX/NOSSIL/LIDSPEC` en `shots/t023_minesweeper3d.gd`.

Aplicado: capa hero (`scripts/vfx/hero_layer.gd` en Visual de Tento y Flag/Mine/MineBroken de `tile.tscn`; Fill/Rim `light_cull_mask=2`; nombre de capa en project.godot); Rim spec 0,3; losa tapada 0,60/0,35; mesa 0,55/0,4; `diorama_top` cast_shadow Off (resuelve los anillos; no hizo falta tocar contacto ni bias); bandera legible en 02.
Descubierto: la mesa usaba `assets/materials/table_wood.tres` (#C49A6C, rough 0,9), no `pal_table`: era la causa del +18 L* de la mesa. Ahora usa el HEX (#A8784E) con 0,55/0,4.

DESVIACIONES (decide Carla):
1. Tonemap **Linear** (no Filmic): Filmic da A12 max 1,82-1,96 con cualquier clave (key 1,9: 1,82; 2,4: 1,74), ACES 1,66 y Reinhard 1,81; Linear 2,4. Con Filmic la losa abierta no llega a L* 84 sin hundir A12. Linear + contraste 1,15 (Environment.adjustment) da A12 2,52. Sin roll-off, por eso la clave baja a 1,1 y `halo_gain` pasa de 1,5 a 1,0 (con 1,5 el halo quemaba 1,4-2,8 % de la imagen).
2. Ambiente: fuente **Color** #E6EBF2, energia 0,6 (no Sky). Con Sky hacia falta un multiplicador ~4 que habria quemado el fondo; ademas la sombra a 38-45 % no salia (con 0,14 salia al 5 %). `background_energy_multiplier` queda en 0,14 (fondo y reflejos).
3. Clave 1,1 (no mas), contraste 1,15 en Environment.
4. VoxelGI no rehorneado: resta ~2 L* a la losa abierta, sin interes visual; sigue montado.

---
# Tercera vuelta (fase 6, v3 «foto de maqueta», prioridad al realismo) — Miriam

Capturas: `game/tests/captures/T-027/v3/` (01, 02, 02b_board_yaw90, 03, 04, 04b, 05, 06, 07, 08) y lámina `v3/compare_02.png` (antes / v1 / v2 / v3).
Medida: `python tools/lib/pipeline/measure_lighting.py game/tests/captures/T-027/v3 "" v3 game/tests/captures/T-027/gain3/gain_grid.png` (módulo nuevo `measure_lighting_v3.py`; resultado guardado en `v3/medidas_v3.txt`). `gain3/gain_grid.png` se genera con `GAINS="1.0/1.0,1.0/1.0,1.0/1.5,1.0/1.0,1.0/1.0"`.
Variables de calibración nuevas en `shots/t023_minesweeper3d.gd`: `T027_SKYC/AMBSRC/AMBE/AMBHEX/SAT/AOAFF/AGXC/DOFD/DOFT/DOFA/DGAIN/HGAIN`.

## Ajustes aplicados (guardados en escenas)

| Qué | v2 | v3 | Fichero |
|---|---|---|---|
| Tonemap | Linear | **Filmic** (AgX probado: F1 trazo/halo 2,9 a 3,1 y lámina más gris, descartado) | `lighting.tscn` |
| Clave | 1,1 | **1,9** (`#FFEFD9`, 3°, rumbo 240°, elev. 40°) | idem |
| Exposición / contraste | 1,0 / 1,15 | **1,05 / 1,08**, saturación 1,0 | idem |
| Ambiente | Color `#E6EBF2` 0,6 | **Mezclado**: Sky + color, `sky_contribution` 0,5, energía 0,7, `background_energy_multiplier` 0,25. Sí responde en 4.8 (a diferencia del Sky puro) | idem |
| Color del ambiente | `#E6EBF2` | **`#CFE0F7`** (desviación del brief: con `#E6EBF2` R5 daba 3,7; con `#CFE0F7` da 6,9) | idem |
| `ssao_light_affect` | 0,15 | **0,30** | idem |
| DOF lejano | 24 m / 10 m / 0,08 | **21,8 m / 6 m / 0,30** (foco pasado el bordillo de la vista de juego; el tablero entero nítido) | `camera_rig.tscn` |
| Mesa | `#A8784E` | **`#C49A6C`** (en `pal_table.tres` y `table_wood.tres`, que es el que usa el nodo) | materiales |
| `halo_gain` | 1,0 | **1,5** (con 1,0 el 8 gris daba 2,6:1; con 1,5 da 3,5:1). `display_gain` 1,0 | `tile.tscn` |
| Marco `fx_target` | sin ganancia | `frame_gain` 1,2 y `frame_tint` (1; 0,9; 0,45) antes del tonemap: Filmic lo viraba a h 98 y le quitaba croma, y el rojo de la bandera lo superaba | `tile_highlight.gdshader` |

Sin tocar: HEX de paleta, capa hero, materiales v1.7, `diorama_top` sin sombra, Rim spec 0,3.

## Tabla F1–F2, R1–R11 (medido en v3)

| # | Medido | Resultado |
|---|---|---|
| F1a | Trazo/halo WCAG, 8 colores en parche: 5,5 / 5,8 / 5,2 / 10,5 / 9,0 / 6,2 / 18,1 / **3,5** (el 8). En 02, 1 y 2 en situación: 4,7 y 4,9 | **PASA** (≥3) |
| F1b | Tono a ≤6° del HEX (≤20°); croma 88 / 108 / 102 / 116 / 108 / 111 / 70 % (≥50 %); el 8 con C\*=0 | **PASA** |
| F1c | Mismo número al sol y en sombra: dispersión L\* 0,0 (unshaded) | **PASA** |
| F1d | ΔE00 mínimo entre números 17,5 (3 y 5; su HEX da menos, 20 o más) | **PASA** |
| F1e | El 1 más lejano está a ~20 m, antes del foco lejano (21,8 m): sin DOF; el glow no lo alcanza (umbral 1,5) | **PASA** por construcción; confirmar a ojo |
| F1f | Prueba de vistazo | Pendiente de Carla |
| F2a | Abierta al sol / tapada al sol: ΔE00 **26,5**, ΔL\* **19,5** (abierta L\*=84,9, tapada 65,4) | **PASA** (margen justo en ΔE00: 25) |
| F2b | Abierta en sombra / tapada al sol: ΔE00 **23,5** (sombra L\*=52,1) | **PASA** |
| F2c | Miniatura `v3/02_mini_320.png` | Pendiente de Carla |
| R1 | 03: sombra bajo Tento / losa iluminada Y = 0,27 | pasa (≤0,50); juntas y bordillo, a juicio |
| R2 | 02: sombra de Tento / abierta iluminada Y = 0,31 (objetivo 25–40 %) | pasa; franja de las tapadas, a juicio |
| R3 | 02 sin HUD: p2 L\*=20,5, p98 L\*=90,0 | pasa (≤25 y ≥85) |
| R4 | Brillo del barniz entre `02` y `02b`: no medido con cuentagotas fiable (el encuadre cambia de geometría) | a juicio de Carla con `02`/`02b` |
| R5 | 02: b\* sol 17,0 / sombra 10,1 = **6,9**; 03: 5,9 (sombra neutra-azul) | pasa (≥5) |
| R6 | Penumbra de la vara (08) | no medida; PCSS 3° sin cambios |
| R7 | Quemado 0,00 % y negro 0,00 % en las 8 capturas | **PASA** |
| R8 | DOF: césped y mesa del fondo suaves en 02 (esquinas superiores), tablero nítido; 01 y 04b con fondo desenfocado | a juicio de Carla |
| R9 | 04b pelaje frontal L\*=25,9 (≥18); 07 volumen y contraluz no medidos | pelaje pasa; resto a juicio |
| R10 | Marco amarillo rgb(229,205,39), h=95° (objetivo 89° ±10), C\*=77,1 = máximo de la imagen (la bandera roja da menos), sin quemar | **PASA** |
| R11 | GPU 1080p, `t027_gpu_time.gd`: **4,14 ms** (v1 emulada 4,02 ms: +0,12 ms; v2 5,52 ms). ≈240 fps de GPU | **PASA** |
| J | `v3/compare_02.png` | Lo juzga Carla |

Tests de Godot: 89 de 89 en verde (los errores del log del editor son los casos negativos de `studio_core`).

## Notas y riesgos

- **Ambiente `#CFE0F7`** en vez de `#E6EBF2`: lo pide R5 (sol b\* − sombra b\* ≥ 5). Carla decide si lo acepta.
- **F2a justo**: ΔE00 26,5 frente a 25. Más contraste (1,10) daba 27,5 pero baja R3/p2; se dejó en 1,08.
- **Marco amarillo**: `frame_gain`/`frame_tint` valen solo para Filmic; si se cambia el tonemap hay que recalibrar. El destello bloqueado (`fill_alpha` alto) conserva parte del tinte.
- **DOF fijo** (21,8 m) calibrado para la cámara por defecto (14 m, 55°); con otro zoom conviene ligarlo a `distance_m` en `camera_rig.gd` (Ingeniería, pendiente desde la fase 2).
- VoxelGI no rehorneado; sigue aportando poco.

---
# Cuarta vuelta (fase 8, v4, «foto de maqueta») — Miriam

Capturas: `game/tests/captures/T-027/v4/` (01, 02, 02b, 03, 04, 04b, 05, 06, 07, 08), lámina `v4/compare_02.png` (v1 / v3 / v4) y medidas en `v4/medidas_v4.txt`.
Medida: `measure_lighting.py game/tests/captures/T-027/v4 "" v3 game/tests/captures/T-027/gain4/gain_grid.png` y `measure_lighting_v4.py v4 <sin vigneta> <control curb 0,40>`. Parche de 8 colores regenerado en `gain4/gain_grid.png`.

## Ajustes aplicados (guardados en escenas)

| Cambio | v3 | v4 | Fichero |
|---|---|---|---|
| 1 Sol | elev. 40°, rumbo 240°, 1,9 | **elev. 28°, rumbo 240°, 2,2**; `shadow_bias` 0,05 (igual), `shadow_normal_bias` 2,0 a **1,0** | `lighting.tscn` |
| 2 Exposición / contraste | 1,05 / 1,08 | **0,95 / 1,12** | idem |
| 3 SSAO | radio 0,8, intensidad 1,5 | **radio 0,35, intensidad 5,5** (`light_affect` 0,30) | idem |
| 4 Saturación | 1,0 | **0,92** | idem |
| 5 Viñeta | no existía | `CanvasLayer` capa 0 (HUD en la 1) con shader `screen_vignette.gdshader`, alfa 0,11 en la esquina; nodo `Vignette` en `main.tscn` | `scenes/ui/vignette.tscn`, `assets/shaders/screen_vignette.gdshader`, `scenes/main/main.tscn` |
| 6 Bordillo | roughness 0,40 | **0,30** (`pal_curb` y `pal_curb_cap`) | `assets/materials/pbr/` |
| 7 Contra | `RimLight` 0,7 | **6,5** (solo capa hero) | `camera_rig.tscn` |
| (ambiente) | `#CFE0F7`, 0,7 | **`#A8C5F4`, 0,5**: con 0,92 de saturación y 28° la sombra de Tento subía a R2 0,42 y R5 3,5; con esto vuelven a pasar | `lighting.tscn` |

Sin tocar: HEX de paleta, F1/F2 (solo medidos), DOF, capa hero, `halo_gain`, marco `fx_target`.

## Hallazgos que cambian el plan

- **El `shadow_normal_bias` de 2,0 se comía el relieve.** Con 2,0 la losa abierta salía 4 L\* más oscura y las tapadas no proyectaban nada. Con 1,0 y bias 0,05 la abierta queda en 77–78.
- **Cambio 1, franja de ≥ 12 %: no se puede con la geometría actual.** El escalón entre tapada y abierta es de **5 cm** (tapa a +0,05 m, abierta a 0,00; `lid_drop_m` 0,05). A 28° la sombra mide 5 / tan 28° = 0,094 m, y con el rumbo de 240° llega a 0,08 m: **un 4 % de la losa** (1,9 m), y cae dentro de la junta oscura de 10 cm. Medido: 4 px de 87 = 4,6 %. Para el 12 % hace falta un escalón de ≥ 12 cm a 28° (o un sol a ≈ 12° con el escalón actual). Es decisión de Ingeniería y Diseño (`lid_drop_m` está pensado ≤ 0,03 en T-003 §5.2 porque Tento pisa a y = 0,05). No lo he tocado.
- **Cambio 4, césped C\* ≤ 42: no se puede con la saturación 0,92–0,95.** El césped sale a C\* 51 (L\* 71); el croma lo da el albedo `#8DB255` (C\* ≈ 54). Con saturación 0,80 daría 45 y bajaría el croma de los números (F1b). Hace falta tocar el albedo del césped (paleta, decide Carla).

## Tabla de medidas v4

| # | Medido | Resultado |
|---|---|---|
| F1a/b | 1 y 2 en `02`: 5,1 y 5,7 (≥ 3); croma 84 % y 101 %; 8 colores 3,8 a 18,9:1, tono ≤ 7° (el 7, neutro, sale a «44 %» por ruido de C0 ≈ 0; ajustado en el script) | **PASA** |
| F1d | ΔE00 mínimo entre números 17,2 | **PASA** |
| F2a | ΔE00 28,2, ΔL\* 20,2 (abierta 77,2, tapada 57,0) | **PASA** |
| F2b | 25,3 (sombra L\* 48,0) | **PASA** |
| R1 / R2 / R5 / R5b | 0,23 / 0,32 / 5,7 / 7,7 | **PASA** (R5 varía ±1 entre ejecuciones, la posición de Tento no es idéntica) |
| R3 / R7 / R10 | p2 11,4, p98 87,4; quemado 0 % y negro 0 %; marco h 95, C\* 74,3 | **PASA** |
| 1a Sol 28° y 2,2 | elevación leída en el nodo 28,0° | hecho |
| 1b Franja de las tapadas | 4,6 % (objetivo ≥ 12 %) | **NO** (geometría, ver arriba) |
| 1c Sombra de Tento | casco 1,43 m − pies 0,05 m = 1,38 m; / tan 28° = 2,60 m = **1,30 losas** | **PASA** |
| 2 Abierta al sol / p98 / p2 | L\* 77,2 (77–81) / 87,4 (≥ 85) / 11,4 (≤ 22) | **PASA** (abierta en el límite inferior) |
| 3 Pie de tapada / de bordillo | tapada: franja a 2/3/4 px L\* 54/66/71 frente a 79: −25 / −13 / **−7,9**; bordillo: −18 / −17 / **−8,9** | **PASA con reparo** (el 3.er píxel de la tapada, 7,9 frente a 8) |
| 4 Césped | C\* 51,3, L\* 71,3 (objetivo ≤ 42 y ≤ 70) | **NO** (albedo, ver arriba) |
| 5 Viñeta | esquina inferior izquierda ΔL\* **6,8**; superior izquierda 8,0; superior derecha 6,0; inferior derecha 3,6 (depende del contenido); centro 0,0 | **PASA** en la esquina pedida |
| 6 Bordillo | subida máxima del brillo con 0,30 frente a 0,40: +11,0 L\* en `02` y +9,9 en `02b`; ningún píxel llega a +12 | **PARCIAL**; el cuentagotas no aísla el canto, juzga Carla con `02`/`02b` |
| 7 Contra de Tento | hombro L\* 57,3 frente al pelaje de al lado 47,1: **+10,2** (con 5,0 daba +7,1) | **PASA** |
| 8 Vara entera (`08`) | encuadre a 3,6 m / 58°, Tento a 315° (vara hacia el sol): vara y quiver enteros. Sombra de la vara: profundidad L\* ~17 en el arranque frente a ~15 poco definida en la punta | R6 a ojo (se ve más difusa y más clara en la punta); **no medible con fiabilidad** porque la sombra de la vara se solapa con la del cuerpo |
| GPU (R11) | no se ha vuelto a medir; SSAO con radio menor y la viñeta (un quad) no deberían subir de +0,2 ms | por confirmar si Carla lo pide |

Tests de Godot: 89 de 89 en verde.

## Notas y riesgos

- **Viñeta = `CanvasLayer` con shader**: lo pedía el brief, avisar a Junior (lead-programmer) para que revise `main.tscn` (nodo `Vignette` antes del `HUD`).
- **`shadow_normal_bias` 1,0 y bias 0,05** son nuevos; con valores menores (0,6 / 0,01) aparece acné en las losas (L\* −3).
- **Ambiente `#A8C5F4`**: otra desviación del color de una luz respecto a la guía v1.9 (`#CFE0F7`). Carla decide si la acepta.
- Escenario `t023_minesweeper3d.gd`: `08` pasa a 3,6 m / 58° con Tento a 315° (variables `T027_08*`).
