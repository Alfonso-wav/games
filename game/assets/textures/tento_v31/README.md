# Tento v3.1 de juego: plan de materiales y puesta en Godot (T-037.A10p)

Preparado por Miriam (tech-artist). Nada de esto está ejecutado: espera la entrega de Bruno
(`art/source/3d/characters/tento_v31_game.blend` con rig de v2, horneado y pelo con `fur_bake`).
Todos los PNG de esta carpeta son datos, no color (salvo albedo y `fur_tip`).

## 1. Mapas que entran

| Fichero (esta carpeta) | Origen | Canales | Espacio de color |
|---|---|---|---|
| `tento_v31_albedo.png` | Bruno (horneado) | RGB color base | sRGB |
| `tento_v31_normal.png` | Bruno (alto a bajo poli) | RGB tangente, **OpenGL (Y+)** | lineal |
| `tento_v31_orm.png` | Bruno | R = AO horneado, G = rugosidad, B = metal (0) | lineal |
| `tento_v31_curv.png` | Bruno | R = curvatura (convexo/cóncavo, 0,5 neutro) | lineal |
| `tento_v31_masks.png` | Bruno | R = suciedad, G = piel/cuero vs. tela, B = desgaste | lineal |
| `tento_v31_flow.png` | `fur_bake` | RG flujo tangente (0,5 neutro), B apelmazado, A largo | lineal |
| `tento_v31_density.png` | `fur_bake` | R densidad (p99 = 1), G ID de mechón | lineal |
| `tento_v31_tip.png` | `fur_bake` (`--tip-encoding srgb`) | RGB color de punta | sRGB |

`fur_bake` se lanza con `--godot-out game/assets/textures/tento_v31 --prefix tento_v31`; produce `_flow`, `_density`, `_tip`
y `_sheet` (la lámina no se importa al juego: borrarla de aquí o dejarla fuera con `.gdignore` en una subcarpeta). Resolución 1024
para el pelo; 2048 para albedo/normal/ORM si el presupuesto de VRAM lo deja (la pasa Fernando; ver sección 4).

## 2. Cableado

### Piel (StandardMaterial3D, el material `Tento_skin` del glb se sustituye por una instancia del estudio)
- `albedo_texture` = `_albedo`, `normal_enabled`, `normal_texture` = `_normal`.
- `orm_texture` = `_orm`: AO en R (`ao_texture_channel = RED`), rugosidad en G, metal en B. `ao_enabled = true`.
- `_curv` y `_masks` no los lee StandardMaterial3D: los consume el shader de lookdev (desgaste y suciedad). Si Lookdev no los quiere,
  no se importan (no inflar el juego).
- Sin sombreado de sub-superficie hasta que lo pida Lookdev.

### Pelo (`game/shaders/characters/dy_fur_shell.gdshader`)
El shader **hoy no tiene samplers**: todo es procedural (`density`, `clump_*`, `fur_color`, `tip_color`). Para usar el horneado hace falta que
Lookdev (Hugo/Lourdes, quien lo mantenga) añada tres uniforms y los lea sobre `UV`:
```
uniform sampler2D flow_tex  : hint_default_black, filter_linear_mipmap, repeat_disable;   // RG = flujo, B = apelmazado, A = largo
uniform sampler2D density_tex : hint_default_white, filter_linear_mipmap, repeat_disable; // R = densidad, G = mechón
uniform sampler2D tip_tex : source_color, hint_default_white, filter_linear_mipmap, repeat_disable;
```
- `flow_tex.rg * 2 - 1` curva la hebra (sustituye al `droop` uniforme); `.a` multiplica `fur_length`; `.b` sube `sparse_amount` local.
- `density_tex.r` multiplica `density` (umbral de la capa: `step(shell_t, hash * density_tex.r)`); `.g` sustituye a `clump_scale` como ID de mechón.
- `tip_tex.rgb` mezcla `fur_color -> tip_color` por `shell_t` (la punta sale del color horneado, no del uniform).
- Se asignan en `lookdev_tento.gd` donde ya hace `set_shader_parameter(&"fur_length", ...)`; cada copia de capa comparte los mismos uniforms.
- Las UV de las capas son las de la malla de juego: **mismas UV que el horneado** (fur_bake usa la UV activa de la malla; comprobar `uvmap`).
- Si Lookdev no cambia el shader, los tres PNG no se usan y el pelo sigue procedural. No bloquea la importación.

## 3. Ajustes de importación (los `.import` los genera el editor; Fernando)

| Mapa | Compress | Mipmaps | Otros |
|---|---|---|---|
| albedo, tip | VRAM Compressed (BPTC en escritorio) | sí | `srgb` automático |
| normal | VRAM Compressed, `normal_map = 1` (Enabled) | sí | no cambiar a sRGB; si el normal sale con banding, Lossless |
| orm, curv, masks | VRAM Compressed | sí | **no** sRGB, `detect_3d = false`, `roughness`: dejar en Detect |
| flow, density | **Lossless** (los datos de dirección se rompen con BPTC) | sí, sin `srgb` | filtro lineal |

- Proceso: `process/fix_alpha_border = true` en albedo y tip; `process/hdr_as_srgb = false` en todos.
- El `.glb` (`tento_v31.glb.import`): igual que `tento_v2_limp_test.glb.import` (`animation/import=true`, `animation/fps=30`,
  `animation/trimming=false`, `import_rest_as_RESET=false`, `meshes/ensure_tangents=true`, `skins/use_named_skins=true`,
  `nodes/apply_root_scale=true`, `generate_lods=true`), salvo `materials/extract=0` (materiales dentro del glb hasta que Lookdev
  fije los suyos). Marcar el bucle de `idle_limp`, `walk_limp`, `walk_limp_slow` con `animation/loop_mode=1` por clip en `_subresources`
  (el glb no lleva marcas de bucle).
- Marcas: el exportador glTF **no** lleva `pose_markers`. Las marcas `step_bad / step_good / drag_start / stick_plant` viven en
  el `.blend`; en el juego salen de `design/data/minesweeper3d/board.json` (ver sección 5), no del glb.

## 4. Cambio en `mole.tscn` (`game/scenes/mole/mole.tscn`, Fernando)

Hoy: `Model` = `mole_v2_rig.glb`, y `clip_source` = `tento_v2_limp_test.glb` con `clip_overrides` idle→idle_limp, run→walk_limp, walk→walk_limp_slow.

1. `[ext_resource ... id="4_rig"]`: apuntar a `res://assets/models/characters/tento_v31.glb` (el uid lo reescribe el editor).
2. **Quitar `clip_source` y `clip_overrides`**: el propio modelo ya lleva los tres clips y los usa `MoleAnimatorTree` directamente
   (`clip_aliases` de `idle -> idle_grip` pasa a `idle -> idle_limp`, o se deja `idle_limp` como clip principal). Ojo con los
   demás clips que pide el árbol (`victory`, `defeat`, `probe`, `flag`, `idle_grip`, ...): **este glb solo exporta los 3 de cojera**.
   Mientras Bruno/Yumiko no entreguen el resto, mantener la fuente de clips v2 y solo cambiar `clip_source`/`clip_overrides` a
   `tento_v31.glb`, que debe llevar los mismos nombres de hueso. Decisión para Fernando: **(A)** `Model` = v31 + `clip_source` = v31
   (mismo glb, los clips de `mole_v2_rig` ya no existen en el modelo) o **(B)** primero ampliar el glb v31 con los clips v2 restantes
   (`export_rig` con más entradas en `CLIPS`). Recomendada **B** si el árbol falla con clips ausentes; **A** para una prueba rápida.
3. Quitar `transform = Transform3D(-1,0,0, 0,1,0, 0,0,-1, ...)` de `Model` solo si la orientación del v31 sale ya mirando a -Z (ver lista 6).
4. Reasignar el material de piel (sección 2) y pasar las texturas de pelo en `lookdev_tento.gd`.

## 5. board.json: frames de marcas (Diseño, `design/data/minesweeper3d/board.json`; copia a `game/data` la sincroniza Ingeniería)

Los clips v3b son más largos que los v2 (`walk` 24 f, `run` 14 f hoy). Las marcas hay que reescribirlas:

| Ranura | Clip | N (30 fps) | `*_footstep_frames` | `*_drag_start_frame` |
|---|---|---|---|---|
| `run` | `walk_limp` | 20 | `[0, 7]` (step_bad f0, step_good tg = 7) | `8` (tL) |
| `walk` | `walk_limp_slow` | 30 | `[0, 10]` | `12` |
| `stick_plant` | ambos | N - 1 / N - 2 (f19 / f28) | **no la lee nadie hoy**; pedir a Fernando una clave `<clip>_stick_plant_frame` | - |

(`MoleAnimatorTree` solo conoce `footstep`, `drag_start`, `impact` y `plant`.) Las cifras de paso y velocidad de autor (`limp_step_*_m`,
`*_author_speed`) se recalculan con `limp_report` y se las pasan a Diseño.

## 6. Lista de comprobación para quien ejecute

1. `python tools/lib/blender/export_tento_v31.py --verify <glb>` (sin Blender) tras cada exportación: devuelve clips, huesos, tamaño y errores.
2. **Antes de exportar** (Blender sin interfaz):
   `blender.exe -b art/source/3d/characters/tento_v31_game.blend --python tools/lib/blender/export_tento_v31.py -- [--body <malla>] [--fallback]`
   - Si imprime `MESHES: [...]`, pasar el nombre real con `--body` (por defecto `tento_body`).
   - Si faltan huesos: **no renombrar aquí**, devolver a Bruno con la lista (`missing`).
   - Si `failed_checks` no está vacío: ver el criterio; `--fallback` activa pasos 0,48/0,28; solo `--force` exporta con fallo (para pruebas).
3. **Tamaño:** peso del glb (objetivo < 8 MB con texturas externas; el glb no incrusta imágenes salvo las del material de piel); triángulos
   de la malla de juego y nº de skins = 1. `verify_glb` da `images` y `materials`.
4. **Escala 1 m:** `size_xyz_m` del verify con altura Y entre 0,55 y 1,10 m (Tento mide ~0,5-0,6 con vara); ningún hueso con escala ≠ 1;
   objeto armature con escala 1 y rotación 0 en el .blend (transformaciones aplicadas por Bruno antes de rigear; se comprueba con `calibrate_v3`: cadera ~0,46, pierna 0,36).
5. **Orientación:** +Y arriba en el glb (lo da el exportador); el personaje mira a **-Z** en Godot. En Blender, de frente a -Y... comprobar con una
   captura del editor con `Model` sin la rotación de 180 grados de `mole.tscn`; si mira al revés, dejar esa rotación como hoy.
6. **Nombres de hueso frente a `MoleAnimatorTree`:** tiene que haber los 25 de `REQUIRED_BONES` (los de `mole_v2_rig`: `Hips`, `Spine`, `Chest`,
   `Neck`, `Head`, `Left/Right` `UpperArm`, `LowerArm`, `Hand`, `UpperLeg`, `LowerLeg`, `Foot`, `Toes`, `stick`, `quiver`, `flag_1..3`, `snout`).
   El AnimationPlayer del glb referencia las pistas por `Skeleton3D:<hueso>`: un hueso renombrado deja la pista muerta sin error visible.
   En Godot: `logs_read` y buscar `AnimationPlayer: node/bone not found`; contar pistas con el verify (`channels`).
7. **Clips:** `idle_limp` 108 f (3,6 s), `walk_limp` 20 f, `walk_limp_slow` 30 f; solo esos tres (verify avisa si sobra alguno, L-023).
   Comprobar en el editor que `loop_mode` es lineal en los tres (si no, el idle salta).
8. **Marcas:** `step_bad` f0, `step_good` f7 / f10, `drag_start` f8 / f12, `stick_plant` f19 / f28 existen en el .blend (`act.pose_markers`);
   en el juego se verifican contra `board.json` (sección 5): `step_*` ↔ `*_footstep_frames`, `drag` ↔ `*_drag_start_frame`.
   `stick_plant` sin consumidor: anotar como pendiente, no es un fallo del glb.
9. **Material:** sin `Tento_skin` embebido a oscuras; el pelo (curvas o partículas) NO se exporta (filtro de nombres `hair/fur/pelo/strand`):
   se pinta con `dy_fur_shell`. Si Bruno deja el pelo en una malla (`tento_hair*`), tampoco entra.
10. **Prueba visual:** captura del editor a cámara de juego con el clip `walk_limp` (1-3 capturas, modo desarrollo) y `logs_read` sin errores.
