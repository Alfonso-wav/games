# T-471 — Verificación de can_0417 cuando llegue el glb (Miriam)

Estado 2026-12-18: `can_0417.glb` y texturas aún NO existen (T-391 en curso). Todo lo de abajo se ejecuta al llegar. Plan base: `art/plans/T-465-integracion-can_0417.md`.

## Hallazgos previos (sin glb)
- `pawn_hook.glb` (glTF leído con Python): nodos `can_lid` (Empty, 0; 0,20; 0,0375), `hook_chip_slot` (Empty), `hook_root`, `pawn_hook` (única malla), `pawn_hook_rig`. **No trae lata ni tapa con malla: no hay nada que ocultar.** `can_lid` del gancho es Empty sin malla y está en otro subárbol: `find_child("can_0417_lid")` sobre `Can0417` no lo confunde. Sin retoque de gameplay-programmer.
- `tento_can_scene.gd`: `CAN_REAL_SCENE = res://assets/models/props/can_0417.glb` (l.18), `can_real_slot_local = (0; -0,462; 0)` (l.27), `find_child("can_0417_grip")` (l.251) y `find_child("can_0417_lid")` (l.253), nodo `Can0417` hijo de `PawnHook`. Fallback: `CAN_SCENE = can_peach_syrup.glb` (l.16) vía `pick_can(ResourceLoader.exists(...))` intacto.
- Material listo: `game/materials/ms_can_0417.tres` (metallic 0,85, rough 0,55, normal_enabled, sin emisión, sin texturas). Texturas esperadas (plan T-465 §4): `game/assets/textures/can_0417_albedo.png`, `_normal.png`, `_rough.png`. El encargo T-471 citaba `can_0417_label_albedo.png`: confirmar con Paco el nombre real; si es «label», renombrar en el .tres, no en el plan. Al llegar, asignarlas al .tres (`material_manage set_param` o `resource_manage assign`); normal: `normal_map=1` en el .import, convención OpenGL; albedo lossless si sangra el reborde.
- Si el glb trae material embebido `ms_can_0417`, aplicar este .tres como `surface_material_override` desde la escena heredada (o ajustar el embebido a los mismos valores). 1 solo material (I9).

## Comandos (en orden, desde `.`)
```
# I1 — geometría/nombres (Python puro, no abre Blender)
python tools/lib/blender/can_0417_check.py game/assets/models/props/can_0417.glb --strict --out production/capturas/T-465-can_check.json ; echo $?
# frescura del import (L-068): .godot/imported más nuevo que el glb
python tools/lib/pipeline/freshness.py game/assets/models/props/can_0417.glb
# nodos del glb: nombres exactos can_0417_grip / can_0417_lid, 1 malla can_0417*
python -I -c "import json,struct;d=open('game/assets/models/props/can_0417.glb','rb').read();l=struct.unpack('<I',d[12:16])[0];j=json.loads(d[20:20+l]);[print(i,n.get('name'),'mesh' if 'mesh' in n else '',n.get('translation'),n.get('scale')) for i,n in enumerate(j['nodes'])];print('materials',[m.get('name') for m in j.get('materials',[])])"
# I9 — tests existentes (con Godot libre, via MCP): test_run suite t444_can_events y t426_throw_clip_can
```
Código de salida 0 = I1 OK. FAIL: devolver a Paco con la línea concreta, no arreglar. `--strict` convierte SKIP en FAIL: los criterios de píxel/óxido/dientes (L3, L7-L9) salen SKIP, se miran en captura; si strict los marca FAIL, ejecutar sin `--strict` y apuntar los SKIP.

## Matriz I1–I11
| # | Cómo | Quién/cuándo |
|---|---|---|
| I1 | comando 1, exit 0 | ya, sin Godot |
| I2 | en juego a t=2,7 s: `game_eval` `get_node("…/TentoCanScene/PawnHook").get_children()` → 1 `Can0417`, ningún `can_peach_syrup` | Godot libre |
| I3 | `Can0417.scale == Vector3.ONE`; AABB alto 0,170–0,195 (MeshInstance3D.get_aabb) | Godot libre |
| I4 | `Can0417.position.y == -0,462 ± 0,003` y garganta -0,288 + Z grip; hueco/penetración ≤ 3 mm en captura ortogonal. Si Z grip real ≠ 0,174 en >0,003: cambiar solo `@export can_real_slot_local.y` (= -(0,288+Z)); confirmar unidad m (L-344) | Godot libre |
| I5 | `_can_pivot` ≈ (0; 0,174 ± 0,004; 0) tras `_spawn_hook`; `abs(Can0417.rotation.x)` ≤ 3,2° en el balanceo E4 (simétrico); en el tilt E6 `Can0417.rotation.x` llega a −4° y nunca baja de −4,3° (negativo = baja el lado −Z) (log) | Godot libre |
| I6 | `Can0417.rotation.y == 0` todo el tramo; «0417» a -Y Blender visible en captura t=2,7 | Godot libre |
| I7 | mediana sRGB 90–120 del cuerpo en captura t=2,7 (sin óxido/etiqueta), reflejo L* ≤ 55; comparar con el gancho (`ms_tin`) bajo L1 #FFB46B | captura |
| I8 | captura t=2,0: único brillo = barniz ámbar interior; exterior ≤ L* 55 | captura |
| I9 | 0 errores/warnings nuevos en `logs_read source=editor` y `game`; tests t444/t426 verdes; 1 material | Godot libre |
| I10 | ganar→R→ganar: 1 lata; R a t=2,7 sin `Can0417` ni gancho (hijos de `TentoCanScene`) | Godot libre |
| I11 | renombrar temporalmente `can_0417.glb` (y su `.import`) → arranca con `can_peach_syrup`, 0 errores; restaurar y reimportar | Godot libre |

Tapa (E5): si existe `can_0417_lid`, comprobar que `can_lid_open_deg` (−6) abre más: `can_0417_lid.rotation.x` negativo, delta sobre la pose base absoluta de 96,9°, pico ≈ 102,9° de apertura (positivo cierra: prohibido); si no, E5 solo sonido (anotar). Luces del cobro con sombra o fuera del volumen de la lata (L-342). Hoja de contacto T-163 (4 recuadros t=1,5/2,0/2,7/3,4) → `production/capturas/T-465-can_0417-ingame.png`.
No tocar: `game/scenes/**`, `cine_stage.tscn`, `can_peach_syrup.glb`, `pawn_hook.glb`.
