# T-465 — Plan de integración en Godot de la lata can_0417

**Para:** Miriam (tech-artist, Sonnet; es integración, no shader nuevo). **Entra tras:** T-391 (Paco, glb) y T-433 (etiqueta, opcional).
**Autor:** Johannes (director creativo), 2026-12-18. **Identidad:** `studio/IDENTIDAD.md` (lúgubre, luz de cine, imperfección). **Estilo:** guía de minesweeper3d + brief `art/briefs/T-391-can_0417.md`.
**Lee antes:** brief T-391 §2, §4, §7b, §8; spec `design/specs/minesweeper3d/T-442-eventos-lata.md` §2, §5; L-068 (caché de import), L-104 (materiales oscuros), L-337 (dónde NO sustituye), L-342 (SpotLight sin sombra atraviesa el prop).

## 0. Hallazgo clave (leído en el código)

`game/scripts/mole/tento_can_scene.gd` (T-426/T-439/T-444) **ya está cableado** para la lata real: `CAN_REAL_SCENE = res://assets/models/props/can_0417.glb`, `pick_can(ResourceLoader.exists(...))` elige el real a `can_real_scale = 1.0` y `can_real_slot_local = (0; −0,462; 0)`, y busca `can_0417_grip` y `can_0417_lid` con `find_child`. **Basta con que el glb exista e importe bien**: el cambio de asset es automático. El trabajo de Miriam es verificar, ajustar valores y material, no reescribir. No toques el script salvo los `@export` de §3.

## 1. Dónde sustituye y dónde NO

Uso de `can_peach_syrup` en `game/` (Grep de hoy, fuera de `.import`):

| # | Fichero | Nodo / const | Decisión |
|---|---|---|---|
| 1 | `game/scripts/mole/tento_can_scene.gd` | `CAN_REAL_SCENE` → nodo `PawnHook/Can0417` (instanciado en `_spawn_hook`) | **SÍ sustituye** (automático al existir el glb). Es el cobro de la primera victoria |
| 2 | `game/scripts/mole/tento_can_scene.gd` | `CAN_SCENE` (const) y `can_scale = 0.6` | **NO se borra**: queda como *fallback* cuando `can_0417.glb` no existe (`pick_can(false)`). Test `test_t426_throw_clip_can.gd` lo comprueba |
| 3 | `game/scenes/cine/cine_stage.tscn` | `ExtResource("1_can")`, nodo `Shot02_Can/CanPeachSyrup` | **NO sustituye** (§7b del brief, opción A de T-441). Lata-carga de la cinemática: transform (9,858; 0,05; 0,437), giro 132°, `Steam`, `Shot02_CanRim` no se tocan |
| 4 | `game/assets/models/props/can_peach_syrup.glb` y su `.import` | — | **NO se borra ni se modifica** |
| 5 | `game/assets/models/characters/orox_modules/pawn_hook.glb` | posible lata propia o nodo `can_lid` (0; 0,20; 0,0375) | Comprobar (§2 paso 3). Si existen, **ocultar** (`visible = false` en el nodo, sin editar el glb) para no tener dos latas (A11 de T-442) |

Nodos de la escena en juego (en runtime, bajo `TentoCanScene`, top_level): `PawnHook` → instancia de `pawn_hook.glb` + `Can0417` (raíz del glb de la lata, con `can_0417_grip`).
**Prohibido:** meter el glb en `cine_stage.tscn`, renombrar nodos de tests, o apuntar `CAN_SCENE` a la 0417.

## 2. Pasos (orden de trabajo)

1. `python tools/lib/blender/can_0417_check.py game/assets/models/props/can_0417.glb --strict --out production/capturas/T-465-can_check.json`; debe salir con código 0. Si FAIL, vuelve a Paco con la línea concreta, no lo arregles.
2. Reimportar en Godot (L-068): forzar reimport del glb y comprobar que `.godot/imported` es más nuevo que el glb (`tools/lib/pipeline/freshness.py`).
3. Abrir `pawn_hook.glb` en el árbol importado y listar nodos: ¿hay lata o `can_lid` propio? Si sí, ocultarlos desde la escena de `TentoCanScene` en `_spawn_hook` solo si el programador no lo ha hecho ya (si hay que tocar `.gd`, es un encargo de `gameplay-programmer` en Sonnet, no tuyo).
4. Medir en Godot la profundidad real de la garganta del gancho y la Z de `can_0417_grip` (informe de Paco). Recalcular `can_real_slot_local.y = −(garganta + Z_grip)`. Valor actual −0,462 = −(0,288 + 0,174). Se cambia en el `@export` del script **solo** si la diferencia es > 0,003 m (L-344: confirmar la unidad).
5. Material (§4), colisión (§5), autocontrol (§7), hoja de contacto.

## 3. Escala, origen y pivote

| Dato | Valor esperado | Cómo se comprueba |
|---|---|---|
| Escala | `can_real_scale = 1.0`; sin escalar en el glb ni en la escena | `Can0417.scale == Vector3.ONE` |
| Origen | `base_center` (Z=0 en la costura baja); la base queda en `can_real_slot_local` | `can_0417_check` + captura |
| Alto en juego | cuerpo 0,113 m; asa a 0,170–0,178 m; Ø 0,075 | medir con AABB de la malla |
| Pivote de giro | `can_0417_grip`, posición local en (0; 0,170–0,178; 0), ≤ 0,005 del eje | `_can_pivot` ≈ (0; 0,174; 0) tras `_spawn_hook`; si cae en (0;0;0) falta el Empty: avisar |
| Etiqueta | «0417» mira a +Z de Godot (−Y de Blender), hacia Tento y la cámara | `rotation.y == 0` del nodo `Can0417` por frame (A6) |

Si `can_0417_grip` falta, el script cae a (0;0;0): no es válido para entregar, se devuelve a Paco.

## 4. Material y texturas

- **1 material** `ms_can_0417` (L10). Texturas ya en `game/assets/textures/`: `can_0417_albedo.png`, `can_0417_normal.png`, `can_0417_rough.png` (1024 px máx.).
- Importación Godot: albedo con compresión VRAM *Lossless/Sin pérdida* si el reborde sangra (si no, VRAM Compressed); `normal` marcada como *Normal Map* (detect 3D) y convención OpenGL (Y+) igual que `pawn_hook` (comparar con el gancho: mismo sentido de abolladuras); `rough` leída como canal verde/roughness según cómo la hornee Paco (comprobar y apuntarlo).
- Ajustes del material (`StandardMaterial3D`, sin shader nuevo): `metallic` 0,85 en hojalata (el atlas lo gobierna si hay mapa; si no, 0,85 fijo en la carcasa y ≤ 0,2 donde hay óxido), `roughness_texture` = `can_0417_rough`, `normal_enabled = true`, `normal_scale` 1,0 (hasta 1,3 si las abolladuras no se leen), `cull_mode = disabled` solo si la tapa o la etiqueta despegada muestran caras traseras (la tapa es una lámina fina). Sombras: `cast = on`.
- **Calibrar contra el gancho:** poner la lata junto a `pawn_hook.glb` bajo la luz real (bombilla L1 #FFB46B, ≈10 W a 0,5 m; L-104). La hojalata debe leerse como la del gancho (mismo `ms_tin`), no más clara: sRGB 90–120, reflejo ≤ L* 55. Lo único que brilla es el barniz interior y el filo de la tapa.
- Sin luz propia, sin emisión, sin *rim* añadido. El `SpotLight3D` sin sombra atraviesa el prop (L-342): comprobar que las luces que iluminan el cobro tengan sombra o no entren dentro de la lata.

## 5. Colisión

**No hace falta.** La lata es un hijo visual de un nodo `top_level` movido por código (lerp de altura, balanceo), sin `PhysicsBody`, sin raycast ni interacción. Tento no la toca (T.5). No añadir `CollisionShape3D` ni `StaticBody3D`, y no activar *generate collision* en el import del glb.

## 6. Encaje con T-442/T-444

| Marca | Lo que necesita del modelo | Qué comprueba Miriam |
|---|---|---|
| E1 (1,2 s) `can_hook_spawned`, rattle −14 dB | Lata colgada, ya en el gancho al instanciar | La lata es hija de `PawnHook` al nacer; no aparece suelta ni en el origen del mundo |
| E3 (2,6 s) `can_paid`, set_down | Asa apoyada en la garganta tras la parada | A t = 2,7 s el asa toca el fondo de la garganta (sin hueco visible ni penetración > 3 mm) |
| E4 (2,6–3,2 s) balanceo: `Can0417.rotation.x` ±3°, X local, simétrico (sin signo propio: la lata cabecea adelante y atrás por igual) | Pivote en `can_0417_grip`, cabeceo en X | La lata gira sobre el asa, no sobre la base; no se desplaza > 0,01 m lateral |
| **E5 (2,74 s) tapa: `can_0417_lid.rotation.x` = −6°** (delta sobre la pose base 96,9°; negativo abre más, pico ≈ 102,9°; positivo cierra, **prohibido**) | `can_0417_lid` como nodo propio con **origen en la bisagra (+Y Blender)** | Ver abajo |
| E6 (3,1 s) `can_lift_started`, tilt: `Can0417.rotation.x` = −4° (X negativo baja el lado −Z de la lata; **[A verificar en juego]** que se lea «hacia atrás de Tento», T-490 §2) | Igual pivote | Tilt 0,2 s, `rotation.y` = 0 (sin giro sobre Y) |

**E5 (la tapa):** el brief T-391 permite malla única y `max_materials = 1`; el modelo único es lo esperado. Decisión:
- Si el glb trae `can_0417_lid` (hijo con origen en la bisagra): el script ya hace `rotation.x = deg_to_rad(can_lid_open_deg)·sin(lu·π)` con `can_lid_open_deg = −6.0` (`tento_can_scene.gd`, líneas 43 y 230). La tapa está abierta 96,9° en la geometría: un `rotation.x` **negativo la abre más** (sube y se aleja de la boca); uno **positivo la cierra y está prohibido**. Valor definitivo: **−6°**; no tocar la lógica. Spec: `design/specs/minesweeper3d/T-442-eventos-lata.md`, E5 (T-485).
- Si es malla única: **E5 queda solo sonido** (spec §5 y script lo toleran: `_lid_node = null`). No se pide a Paco separarla: el vaivén de E4 ya sacude la tapa y el crujido suena igual. Se apunta en el informe; el CEO decide en la revisión si quiere el giro visual (entonces es un retoque de Paco de ~10 llamadas).
- Nunca animar el reborde dentado en vertex ni meter huesos.

Nombres que el script busca con `find_child(..., true, false)`: exactamente `can_0417_grip` y `can_0417_lid`. Si el exportador antepone prefijo (p. ej. `can_0417_grip` renombrado `Empty`), el pivote falla en silencio.

## 7. Criterios de aceptación (autocontrol, a cámara de juego, 1 hoja de contacto)

Cámara de juego del cobro, 1 hoja de contacto (herramienta T-163, `tools/lib/INDEX.md`) con 4 recuadros: t = 1,5 (baja) / 2,0 / 2,7 (parada) / 3,4 s (sube). Salida: `production/capturas/T-465-can_0417-ingame.png`. Ruta de prueba: escena de victoria de Tento con `UserPrefs` KEY_CHIP_SHOWN borrada solo en el test.

| # | Criterio | Medida |
|---|---|---|
| I1 | `can_0417_check.py --strict` sale con 0 sobre el glb de `game/` | código de salida |
| I2 | En el árbol hay **exactamente una lata** colgada del gancho y `can_peach_syrup` no aparece bajo `TentoCanScene` | listar hijos de `PawnHook` a t = 2,7 s (A11) |
| I3 | `Can0417.scale == (1,1,1)`; altura del AABB 0,170–0,195 m | AABB en juego |
| I4 | A t = 2,7 s el asa apoya en la garganta: hueco ≤ 3 mm y sin penetración > 3 mm; la lata cuelga a −0,462 ± 0,003 m en local del gancho | medir en captura ortogonal o con AABB |
| I5 | `_can_pivot` ≈ (0; 0,174 ± 0,004; 0) tras `_spawn_hook` y `abs(Can0417.rotation.x)` ≤ 3,2° en el balanceo E4; en el tilt E6, `Can0417.rotation.x` llega a −4° y nunca baja de −4,3° (negativo = baja el lado −Z) | `Can0417.rotation.x` en el log |
| I6 | Sin giro sobre Y: `rotation.y == 0` en todo el tramo y «0417» a −Y visible en la captura de t = 2,7 | log y captura |
| I7 | Hojalata a cámara de juego: sRGB 90–120 de mediana en el cuerpo (excluyendo óxido y etiqueta), L* del reflejo ≤ 55 | cuentagotas sobre la captura de t = 2,7 |
| I8 | Interior legible: el barniz ámbar es el único brillo; ningún píxel del exterior pasa de L* 55 | captura de t = 2,0 |
| I9 | 1 material, 0 errores y 0 *warnings* nuevos en el log de Godot al importar y al ejecutar la secuencia, y los tests existentes (`test_t444_can_events`, `test_t426_throw_clip_can`) siguen verdes | log y tests |
| I10 | Reentrada: ganar → R → ganar (marca borrada solo en el test) deja una lata, sin duplicados, y R a t = 2,7 s no deja `Can0417` ni gancho (A8/A9) | hijos de `TentoCanScene` tras R |
| I11 | Con `can_0417.glb` renombrado temporalmente, el juego vuelve al placeholder sin error (fallback) | arrancar sin el glb (restaurar después) |

Sin ronda de directora ni revisión interna: el CEO revisa en el juego (T-195). Miriam entrega la hoja de contacto con la medida de I3–I8 al lado y avisa de cualquier criterio en FAIL.

## 8. Fuera de alcance y no tocar

- `cine_stage.tscn` y `Shot02_Can` (decisión del Productor sobre el plano de la cinemática: si más adelante se quiere la 0417, es otro encargo).
- Edición del `.gd` (salvo `@export`) y de `pawn_hook.glb`.
- Audio (T-440/T-444) y offsets de dB.
- No subir de modelo: es integración (Sonnet). Subir solo tras 2 fallos técnicos del mismo puesto.

## 9. Riesgos

- Pose base de la tapa (absoluta, horneada en la geometría; apertura medida desde la tapa cerrada sobre la boca, giro sobre la bisagra en X): ≤ 100° (hoy 96,9°) desplaza el origen ≤ 0,007. Si Paco entrega más abierta, `can_0417_check` fallará. El gesto E5 (−6° en `can_0417_lid.rotation.x`) es un delta en juego y no cuenta para este tope.
- Si Paco no entrega `can_0417_grip` o lo nombra distinto, el pivote cae a la base y el cabeceo se ve falso.
- Cambiar `can_real_slot_local` por redondeo de unidades (cm vs m) es el fallo más probable (L-344).

## Nota de cambio

- 2026-12-18 (T-487): E5 corregido de «+6°» a **−6°** (tabla §6 y párrafo E5). La tapa `can_0417_lid` está abierta 96,9°; `rotation.x` negativo la abre más y positivo la cierra (prohibido). Coherente con `can_lid_open_deg = -6.0` (`tento_can_scene.gd`) y con la spec `design/specs/minesweeper3d/T-442-eventos-lata.md` §E5 (T-485). Eliminada la frase «si va al revés, invertir el signo».
