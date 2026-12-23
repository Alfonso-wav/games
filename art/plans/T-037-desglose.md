# T-037 — Desglose de arte: buscaminas 3D «DarkYneo» (v2.0)

Directora de arte: Carla Banks · 2026-12-14 · Fuente de verdad: `art/style-guide/minesweeper3d/style-guide.md` **v2.1**
(parte A = identidad del estudio, parte B = este juego). Manda sobre ella `studio/IDENTIDAD.md`.

## Actualización T-037.2b (guía v2.1, alineada con el GDD v2.0) — manda sobre las tablas de abajo

Donde una fila de abajo diga otra cosa, vale esto. Las referencias §B… son ahora a la v2.1.

| ID | Cambio |
|---|---|
| T-037.A1 | Sala de §B1.2 v2.1: interior **22 × 22 m**, techo **16 m**, canaleta de 1 m con rejilla y escalón de 0,3 m, compuerta de rejilla al sur, estantería de CRT al norte, cámara de vigilancia en la esquina norte, respiradero con lamas al este, **una** bombilla desnuda a 8 m y riel del foco. Fuera tulipas, puerta de chapa, sillas y bidones. Props a escala ×6,67 |
| T-037.A2 | Fuera los tablones. Baldosa hidráulica con roseta central y motivo por cuadrante (tapada), cajón de cemento oscuro `ms_pit` (abierta), azulejo de pared, ladrillo con salitre. Criterio: ΔL\* ≥ 25 entre `ms_tile_base` y `ms_pit` en el albedo |
| T-037.A3 | Luces L1–L6 de §B1.3 v2.1 (bombilla única, foco con recorte, CRT, respiradero, números, balizas). Añade O1 a los criterios |
| T-037.A4 | Glifo provisional de **0,9 m**, base a **0,5 m**, grosor **0,12 m**; giro ω = 45 + 255·\|sen φ\| °/s (§B5.3); recorte del foco `ms_gobo` en vez del marco `ms_target`. Criterio F1e: ≥ 65 % legible |
| T-037.A5 | Materiales sucios de pelo, piel y ojos sobre el proxy. **Sin casco ni chaleco** (si la malla v2 los tiene, se ocultan) |
| T-037.A6 | Clips provisionales `idle` y `walk_limp` **con la vara de muleta en la mano derecha** y la pierna izquierda arrastrada. Velocidad: la de la cuenta de Kenji (T-037.5); se mide contra el rango visual de §B3.6 |
| T-037.A8 | Imagen objetivo con el vestuario de §B3.4 v2.1: arnés, tubo de lata con balizas, etiqueta con precinto, férula de alambre, vara de hierro de 1,15 m en la mano derecha. Cadera a 0,40 m y hombros de 0,66 m (§B3.2). Criterio T6 |
| T-037.A9 | Esculpido: cicatriz del muslo izquierdo, calvas de roce del arnés, vibrisas largas con una rota, una garra partida; accesorios (arnés, férula, trapos, etiqueta) ≥ 300.000 |
| T-037.A10 | Accesorios rígidos: arnés, tubo y 4 balizas, etiqueta y precinto, férula, vara. Presupuesto §B3.7 v2.1 (32.000) |
| T-037.A11 | Atlas de accesorios con `ms_harness`, `ms_tin`, `ms_tag`, `ms_lead`, `ms_splint_rag` |
| T-037.A12 | Huesos nuevos: tubo, etiqueta (muelle) y vara con objetivo IK; fuera el hueso de carcaj |
| T-037.A13 | Mapas de detalle: poros, cuero cuarteado, trapo, metal rayado (fuera la lona) |
| T-037.A14 | Clips del GDD §10: `idle`, `idle_var_1` (rasca la férula), `idle_var_2` (mira al foco), `walk_limp`, `walk_limp_slow`, `probe`, `flag`, `victory`, `defeat`. **Fuera `turn_in_place` y `walk_limp_fast`** |
| T-037.A16 | Sala final de §B1.4 v2.1: azulejo y ladrillo, canaleta, compuerta, estantería y carcasas de CRT, cámara de vigilancia, respiradero con lamas, bombilla y riel del foco. **Fuera el neón «SONDA» y el bordillo de vigas** |
| T-037.A17 | `hydraulic_tile` (tapa con LOD + cajón), `number_glyphs` (tubo de neón con marco, 0,9 m, grosor 0,12 m), `percussion_charge` (lata con fulminante), `beacon` (varilla, trapo, piloto). Fuera `trapdoor`, `mine_device` y `flag_rag` |
| T-037.A18 | Texturas: baldosa con 4 variantes de desgaste del mismo dibujo, azulejo, ladrillo con salitre, decals v2 (carteles de apuestas, humedad, óxido, cruz de baliza errónea, código de la etiqueta); **contenido de los CRT**: cuotas, «PAGA», plano de vigilancia, nieve (textos de narrativa); **HUD de vigilancia** (tipografía OFL, `ms_hud`) y barra «mantén R». Fuera arte del neón «SONDA» |
| T-037.A19 | Shaders: `dy_crt` también a pantalla completa para «Mirar» (§B7.2), piloto de baliza que late, brillo de la carga, recorte y contorno del foco, apertura de la tapa con polvo, VFX de detonación con fogonazo. Fuera el LED de mina y el neón con parpadeo |

→ **diseño** (resuelto por el GDD v2.0): ficción, vara-muleta, carga, UI y vista «Mirar».
Quedan **[→ Johannes]**: los trucos de luz invisibles (§B1.3), el disuelto del glifo al cruzarlo
Tento (§B5.3). **[→ Kenji, T-037.5]**: velocidad dentro del rango visual de §B3.6 y cadera a 0,40 m.
→ **ingeniería**: cámara del GDD §7 (sin balanceo de cojera), vista «Mirar», recorte del foco con
deslizamiento de 0,08 s, giro frenado de §B5.3. Fuera el binding del marcador a los CRT.
→ **audio**: además de lo de abajo, golpe metálico de la vara al apoyarse (muleta). Fuera el crujido
de la trampilla y el zumbido del neón «SONDA»; entra el raspado de cemento de la tapa.

**Regla para todos:** lee la parte A entera y la sección de la parte B que te toca antes de abrir
ninguna aplicación. Todo se juzga **en Godot y a cámara de juego** (`C01`), no en renders de Blender.
Nada se da por hecho hasta que su `.glb`/`.png` en `game/` es más nuevo que la fuente (L-024).

## Puestos

| Puesto | Persona | App | Qué hace en T-037 |
|---|---|---|---|
| `artista-3d` | Paco | Blender | Sala, trampilla, baldosa, mina, bandera, glifos, accesorios rígidos de Tento, retopología y UV, proxy de pelo |
| `character-artist` | (nuevo puesto) | Blender | Imagen objetivo de Tento, esculpido de alta densidad, horneados y texturas 4K del personaje, mapas de pelo |
| `animador` | Yumiko | Blender | Clips provisionales con cojera, rig v3, pesos y juego completo de clips |
| `artista-2d` | Miri | GIMP | Texturas tileables, trim sheet, baldosa hidráulica, atlas de decals, neón, contenido de los CRT, mapas de detalle |
| `lookdev-artist` | (nuevo puesto) | Godot | Luz, niebla, postproceso y todos los shaders `dy_*` |
| `tech-artist` | Miriam | Godot | Importación, LOD, compresión, VoxelGI, rendimiento y guion de capturas `C01–C07` |
| `director-arte` | Carla | — | Revisiones R1–R3 |

**Una sola instancia por aplicación** (CLAUDE.md): Paco, Yumiko y el character-artist comparten
Blender; la lookdev-artist, Miriam e ingeniería comparten el editor de Godot. Las columnas «Carril»
dicen qué puede ir en paralelo: **B** = Blender, **G** = GIMP, **D** = Godot.

---

## Vía rápida — iteración 1: resultado visible en Godot (objetivo: 1 jornada)

Qué verá el CEO al terminar: **el tablero actual dentro de un sótano cerrado y oscuro**, con tres
bombillas que hacen charcos de luz, niebla volumétrica con haces, neón y CRT, grano de película,
cámara cercana por encima del hombro, trampillas y baldosas con textura, **números 3D emisivos
girando** y **Tento v2 con pelo por capas, sucio, que cojea y respira**. Sin esculpido nuevo
todavía: es la prueba de luz, materiales y cámara, que es lo que más cambia la imagen.

| ID | Subtarea | Responsable | Entregable (ruta) | Depende de | App / carril | Criterio de aceptación |
|---|---|---|---|---|---|---|
| T-037.A1 | Bloque de la sala (§B1.2–B1.4): muros, bóveda, vigas, tuberías, puerta, rejilla, cajas para el banco de CRT, 3 tulipas, estantería y bidones en bloque. Materiales provisionales **CC0** (Poly Haven / ambientCG: ladrillo, hormigón, chapa oxidada) con licencia y enlace apuntados | artista-3d | `art/source/3d/environment/cellar_room_block.blend` → `game/assets/models/environment/cellar_room_block.glb` + `art/source/3d/environment/LICENSES.md` | — | Blender · B | Planta 27 × 27 m, techo 7 m, tablero 20 × 20 centrado en el origen (anexo §10). Sala cerrada sin huecos de luz salvo la rejilla. ≤ 120.000 triángulos. Captura en Godot desde `C04` |
| T-037.A2 | Texturas provisionales de juego: tablones para la trampilla (albedo/normal/ORM), baldosa hidráulica con 2 variantes de dibujo, hormigón con charcos (máscara), atlas de decals v1 (humedad, goteos, 4 plantillas de texto inventado, grietas) | artista-2d | `art/source/2d/textures/*.xcf` → `game/assets/textures/{trapdoor_planks,hydraulic_tile_a,hydraulic_tile_b,concrete_wet,decals_v1}_{albedo,normal,orm}.png` | — | GIMP · G | 2.048², tileables sin costura visible a 2 × 2 repeticiones. Albedos dentro de §A3.1 (30–240 sRGB). Valores medios: tablón ≈ `dy_wood_old`, baldosa ≈ `ms_tile_open` (ΔL\* ≥ 25 entre los dos en el albedo) |
| T-037.A3 | Montaje de luz y atmósfera (§A2, §B1.3): L1–L6, ambiente, AgX, VoxelGI, SSAO/SSIL/SSR, niebla volumétrica con FogVolume en los haces, `dy_post` (grano, aberración, viñeta, LUT). Empieza con cajas CSG como muros y cambia a A1 cuando llegue | lookdev-artist | `game/scenes/lookdev/cellar_look.tscn`, `game/assets/shaders/dy_post.gdshader`, `game/assets/environments/cellar_env.tres` | (A1 para el montaje final) | Godot · D | D1, D2, D3 de §B6.2 en `C01` con el tablero actual. F1 y F2 no empeoran respecto a la v5 |
| T-037.A4 | Shaders de primera pasada: `dy_layered_grime` (trampilla y bordillo), `dy_wet_surface`, `dy_emissive_glyph` con **giro modulado, flotación y fase por celda en el vertex shader** (§B5.3), charco de luz por decal, marco de objetivo `ms_target`. Números con `TextMesh` 3D (fuente OFL, profundidad 0,08 m, dos caras) mientras llegan los glifos finales | lookdev-artist | `game/assets/shaders/dy_{layered_grime,wet_surface,emissive_glyph}.gdshader`, `game/scenes/lookdev/numbers_test.tscn` | A2, A3 | Godot · D | F1 (a, b, c, e) en `C01`. Ningún número en espejo. `C05` sin fotogramas de canto ilegibles más del 25 % del tiempo |
| T-037.A5 | Tento v2 provisional con look nuevo: `dy_fur_shell` (16 capas, sobre la malla actual como proxy), materiales sucios de ropa y casco, ojos húmedos, luz de personaje L5 y L6 | lookdev-artist | `game/assets/shaders/dy_fur_shell.gdshader`, `game/assets/materials/tento_v2_dark/*.tres` | A3 | Godot · D | En `C02`: pelo visible con raíz más oscura (T2 parcial), brillo en ojos y nariz. El pelaje se separa del fondo por la contra. GPU ≤ 14 ms |
| T-037.A6 | Clips provisionales `idle` y `walk_limp` sobre el rig v2 actual (§B3.6) | animador | `art/source/3d/characters/mole_v2_anim.blend` (acciones nuevas `idle_limp`, `walk_limp`) → `game/assets/models/characters/mole_v2.glb` | A1 (por carril de Blender) | Blender · B | T4 y T5 de §B6.2 medidos en el rig. Sin romper los clips existentes (`probe`, `flag`…) |
| T-037.A7 | Importación y rendimiento de la iteración 1: A1, A2 y A6 en Godot, compresión, `gi_mode` (sala estática, resto desactivado), bake de VoxelGI, guion de capturas `C01–C07` relanzable (L-018) | tech-artist | `game/assets/…` importados, `tools/lib/pipeline/capture_darkyneo.*` (o ampliación de `godot_shoot`), `game/tests/captures/T-037/it1/` | A1, A2, A6; antes que A3 cierre | Godot · D | P1 (fps, ms, VRAM anotados con el modelo de GPU). Capturas `C01–C07` generadas por script |
| T-037.R1 | **Revisión 1** (luz, sala, materiales, cámara, look provisional de Tento) | director-arte | `art/briefs/T-037-review.md` | A3–A7 | — | Veredicto con D1–D4, F1, F2, M1, P1 y J. Lista de cambios para la vía completa |

→ **ingeniería** (lo desglosa `lead-programmer`, imprescindible para la iteración 1):
- Cámara de tercera persona cercana de §B2 (distancia, pivote, desplazamiento, inclinación, FOV,
  colisión, retraso).
- Parámetro global de shader con la posición de Tento (para el desvanecido de números de §B5.3) y la
  animación de salida del número al destapar.
- Cambio de clip de locomoción a `walk_limp` y `TimeScale` según la velocidad que fije diseño.

→ **diseño** (Johannes, T-037.1): ficción de la sala, velocidad de Tento con cojera (§B3.6), vista de
mapa (§B2), mina improvisada (§B4), uso de la vara al cojear (§B3.4), UI diegética (§B7).

---

## Vía completa — iteraciones 2 y 3

### Tento v3 hiperrealista

| ID | Subtarea | Responsable | Entregable (ruta) | Depende de | App / carril | Criterio de aceptación |
|---|---|---|---|---|---|---|
| T-037.A8 | **Imagen objetivo de Tento v3**: esculpido rápido de cuerpo entero (≈ 200.000 polígonos) con ropa en bloque, renderizado en Godot con los shaders de A5 en `C02` y `C03` | character-artist | `art/source/3d/characters/tento_v3_concept.blend`, `art/concepts/tento_v3/target_C02.png`, `target_C03.png` | R1 | Blender · B (+ captura en Godot vía tech-artist) | Proporciones de §B3.2 (±5 %). Postura encorvada, pierna izquierda con rodillera, ojos pequeños. Aprobada por la directora de arte **antes** de A9 |
| T-037.R2 | **Revisión 2** (imagen objetivo) | director-arte | `art/briefs/T-037-review.md` (ampliado) | A8 | — | Aprobada / con cambios / rechazada. Si se aprueba, la imagen pasa a mandar sobre las medidas |
| T-037.A9 | Esculpido final de alta densidad: cuerpo (≥ 1 M), hocico con arrugas y fosas nasales, palas con callos y garras rotas, cicatrices y calvas de §B3.3; ropa (chaleco con desgarro y remiendo, venda) ≥ 300.000 | character-artist | `art/source/3d/characters/tento_v3_sculpt.blend` | R2 | Blender · B | Las imperfecciones de §B3.3 y §B3.4 están todas en el esculpido (lista marcada en el informe) |
| T-037.A10 | Retopología y UV del cuerpo y la ropa, accesorios rígidos (casco abollado, rodillera de chapa y cables, carcaj, banderas, vara) y **proxy de pelo** (≤ 8.000) + **tarjetas de guarda** (≤ 3.000) | artista-3d | `art/source/3d/characters/tento_v3.blend` | A9 | Blender · B | Presupuesto de §B3.7 (≤ 40.000 triángulos). Bucles en articulaciones, cara y la rodilla mala. UV sin solapes, densidad ≥ 2.048 px/m en el cuerpo |
| T-037.A11 | Horneados (normal, oclusión, curvatura, grosor) y texturas del personaje: cuerpo 4.096², dos atlas de 2.048² de ropa y accesorios; mapas de pelo (densidad, largo, dirección, color de punta, apelmazado) | character-artist | `art/source/3d/characters/tento_v3_textures.blend` + `game/assets/textures/tento_v3_{body,gear_a,gear_b}_{albedo,normal,orm,thickness}.png`, `tento_v3_fur_{density,length,flow,clump}.png` | A10 (+ A13 para mapas de detalle) | Blender · B | Paleta `ms_*` de §B8. Albedos dentro de §A3.1. Variación de rugosidad ≥ ±0,15. Pasa T1 en `C02` |
| T-037.A12 | Rig v3: esqueleto de `mole_v2_rig.blend` ajustado a las proporciones nuevas, huesos nuevos (párpados, nariz ×2, mejillas, muelle de nuca y barriga, carcaj), pesos nuevos y correctivos de rodilla y hombro | animador | `art/source/3d/characters/tento_v3_rig.blend` | A10 | Blender · B | Perfil humanoide de Godot sin errores de retarget. Sin pellizcos en hombro ni en la rodilla mala en la pose más extrema de cada clip (L-029) |
| T-037.A13 | Mapas de detalle tileables: poros de piel, trama de lona, cuero cuarteado, chapa rayada | artista-2d | `art/source/2d/textures/detail_*.xcf` → `game/assets/textures/detail_{skin_pores,canvas,leather,metal_scratch}_normal.png` | — (en paralelo a A9) | GIMP · G | 1.024², tileables, normal en convención OpenGL (la de Godot) |
| T-037.A14 | Juego completo de clips con cojera (§B3.6): `idle`, `idle_var_1`, `idle_var_2`, `walk_limp`, `walk_limp_fast`, `turn_in_place`, `probe`, `flag`, `victory`, `defeat` | animador | `art/source/3d/characters/tento_v3_anim.blend` → `game/assets/models/characters/tento_v3.glb` | A12 | Blender · B | T4 y T5. Tiras `C06` con la cámara siguiendo al cuerpo (ampliación T-021.A13r4 de lecciones). Bucles sin frame duplicado (L-037) |
| T-037.A15 | Shaders finales del personaje: `dy_fur_shell` (flow, clumping, suciedad, humedad, inercia), `dy_fur_cards`, `dy_skin` (SSS + transmitancia + poros), `dy_eye`, `dy_cloth` | lookdev-artist | `game/assets/shaders/dy_{fur_shell,fur_cards,skin,eye,cloth}.gdshader`, `game/assets/materials/tento_v3/*.tres` | A11 | Godot · D | T1, T2 y T3 en `C02` y `C03`. GPU ≤ 14 ms con 16 capas (24 si hay margen) |

### Sala, losas y props finales

| ID | Subtarea | Responsable | Entregable (ruta) | Depende de | App / carril | Criterio de aceptación |
|---|---|---|---|---|---|---|
| T-037.A16 | Sala final y decorado: modelado definitivo de muros, bóveda, tuberías, banco de CRT (carcasas), neón «SONDA» (tubos), estantería, silla volcada, carro, bidones, puerta, rejilla, bordillo de vigas con escuadras | artista-3d | `art/source/3d/environment/cellar_room.blend` → `game/assets/models/environment/cellar_room.glb` + props sueltos en `game/assets/models/props/` | R1 | Blender · B | ≤ 300.000 triángulos. Todo prop a < 5 m del tablero con 3 capas de imperfección. Escala humana del mobiliario (§B1.2) |
| T-037.A17 | Trampilla (4 tablones, marco, remaches, argolla) con LOD, baldosa hidráulica, **glifos 3D** de dos caras (1–8, OFL), mina improvisada con LED, bandera de trapo | artista-3d | `art/source/3d/props/{trapdoor,floor_tile,number_glyphs,mine_device,flag_rag}.blend` → `game/assets/models/props/*.glb` | R1 | Blender · B | Presupuestos de §B4 y §B5.1. Glifo de 0,70 m, extrusión 0,08 m, se lee del derecho por las dos caras |
| T-037.A18 | Texturas finales del entorno: ladrillo y hormigón con humedad, trim sheet de madera y hierro (trampilla y bordillo), baldosa hidráulica con 4 dibujos, atlas de decals v2 (grafiti de plantilla, salitre, óxido que gotea, huellas de topo, aspa de bandera errónea), arte del neón y pantallas de los CRT (marcador, cronómetro, una corrupta) | artista-2d | `art/source/2d/textures/*.xcf` → `game/assets/textures/…` | A2, R1 | GIMP · G | 2.048² (decals y trim) y §A5.2. Texto siempre inventado. Ningún logo real |
| T-037.A19 | Shaders finales del entorno: `dy_layered_grime` con variación por instancia, `dy_crt`, neón con parpadeo, LED de mina, marco de objetivo, VFX de detonación (humo gris, polvo, chispas) y polvo del arrastre del pie | lookdev-artist | `game/assets/shaders/…`, `game/assets/vfx/…` | A16, A17, A18 | Godot · D | M1. Dos trampillas vecinas nunca iguales. Parpadeo sin estelas en la niebla (§A2.4) |
| T-037.A20 | Integración final: importación de A11–A19, LOD automáticos revisados, compresión, VRAM, bake de VoxelGI con la sala final, capturas `C01–C07` | tech-artist | `game/assets/…`, `game/tests/captures/T-037/final/` | A14, A15, A19 | Godot · D | P1 completo. `freshness.py` en verde para todos los assets de T-037 |
| T-037.R3 | **Revisión 3** (final): todos los criterios de §B6.2 | director-arte | `art/briefs/T-037-review.md` | A20 | — | Aprobado si pasan todos los que bloquean y J |

→ **audio** (sound-designer): roce del pie arrastrado, zumbido del neón, zumbido de los CRT, goteo,
ambiente del sótano, crujido de la trampilla al abrirse.
→ **ingeniería**: binding del marcador a los CRT (si diseño aprueba §B7), decal o partícula de la
marca de arrastre, cámara con balanceo opcional.

## Orden de lanzamiento recomendado (respeta una instancia por app)

```
Día 1  B: A1 ──────────► A6
       G: A2 ─────────────────►
       D: A3 (con CSG) ► A4 ► A5 ► A7 (importa A1, A2, A6) ──► R1
Luego  B: A8 ► (R2) ► A9 ► A10 ► A11 ► A12 ► A14        A16 ► A17 (entre huecos de Tento)
       G: A13 ► A18
       D: A15 (tras A11) ► A19 ► A20 ──► R3
```

El carril de Blender es el cuello de botella (tres puestos). Si el Productor puede alternar, conviene
meter A16 y A17 de Paco mientras el character-artist esculpe A9 en otra sesión de Blender **solo si
el CEO lo autoriza**: hoy la regla es una sola instancia.

## Notas para el Productor
- `lookdev-artist` y `character-artist` aún no existen en `.claude/agents/`. Hay que crearlos y fijar
  su propiedad de carpetas. Propuesta: el character-artist escribe en `art/` (como el resto de arte)
  y la lookdev-artist en `game/assets/shaders/`, `game/assets/materials/`, `game/assets/environments/`,
  `game/assets/vfx/` y `game/scenes/lookdev/` (hoy son carpetas de ingeniería: requiere orden del
  CEO).
- Las bibliotecas de pelo por capas de terceros (SO FLUFFY, Squiggles Fur) son MIT: la lookdev-artist
  puede partir de una, con la licencia apuntada, o escribir `dy_fur_shell` desde cero.
