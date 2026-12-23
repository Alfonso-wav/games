# T-153 — Convención única de sockets de Orox (Carla Banks, directora de arte)

Cierra el choque entre el brief T-145.1 §7 y la implementación T-149 (Miriam). Manda esta nota; ambos se alinean con ella.

## Decisiones

1. **Nombres.** `socket_<zona>` o `socket_<zona>_L|_R`. Minúsculas, inglés, sufijo de lado **en mayúscula con guion bajo**,
   igual que los huesos del rig (`forearm_L`, `shin_R`). Sin puntos (glTF y Godot los limpian). El mirror de huesos
   de Blender reconoce `_L/_R`. Se descarta `socket_arm_l` (T-149): `arm` no es hueso del rig (es `forearm`/`upper_arm`)
   y el sufijo en minúscula rompe la correspondencia con el hueso padre.
2. **Ejes: una sola corrección, en código.** `AttachModule.attach()` aplica +90° en X. El hueso y el glb **no** llevan
   corrección. Motivo: T-149 lo midió (delta 0,0 m al mover el esqueleto, L-187), vale para los 6 sockets y los N
   módulos a la vez, y un roll compensado en cada hueso obligaría a Bruno a rehacerlo y a cada módulo a saberlo.
   Prohibido sumar un roll o una rotación en el glb: duplicaría el giro.
3. **Ruta.** `game/assets/models/characters/orox_modules/<nombre>.glb` (convención `models/<categoria>/`).
   Fuente: `art/source/3d/characters/orox_modules/<nombre>.blend`. `game/assets/models/modules/` queda solo para
   fixtures de test; no se usa en producción.
4. **Empties `_viz`.** No son hijos de hueso (L-187: generan `BoneAttachment3D` espurio). Cuelgan del objeto
   Armature con *Copy Transforms* al hueso socket, en la colección `orox_viz`, excluida de la exportación.
   No llegan al glb. El hueso real es el único socket que ve Godot.
5. **Longitud del hueso:** 0,05 m (brief), no 0,1 m (T-149, que era del fixture). `use_deform = false`.

## Ejes del socket (Blender, reposo)
+Y = normal saliente del cuerpo (cola del hueso). +Z = «arriba» de la tabla. +X = Y × Z (se deduce; no se fija a mano).
Módulo: mismos ejes, origen en el centro de la cara de contacto (plano Y = 0), escala 1, transformaciones aplicadas.

## Tabla final

| Nombre (hueso) | Hueso padre | +Y (sale) | +Z (arriba) | Ruta del módulo | `_viz` |
|---|---|---|---|---|---|
| `socket_back` | `chest` | atrás | hacia la cabeza | `…/characters/orox_modules/<n>.glb` | `socket_back_viz`, hijo de Armature, no exporta |
| `socket_forearm_L` | `forearm_L` | fuera del dorso | hacia el codo | ídem | `socket_forearm_L_viz`, ídem |
| `socket_forearm_R` | `forearm_R` | fuera del dorso | hacia el codo | ídem | `socket_forearm_R_viz`, ídem |
| `socket_temple_R` | `head` | fuera y 15° atrás | hacia el techo | ídem | `socket_temple_R_viz`, ídem |
| `socket_belt_L` | `hips` | fuera | arriba | ídem | `socket_belt_L_viz`, ídem |
| `socket_shin_L` | `shin_L` | delante y 30° fuera | hacia la rodilla | ídem | `socket_shin_L_viz`, ídem |

Nodo en Godot: `Att_<socket>` (BoneAttachment3D, hijo directo del Skeleton3D), con el módulo como hijo.

## Adenda T-153c (hallazgos de T-159, `tools/pipeline/tests/T-159/make_rig.py`)

Cambia la decisión 4 y precisa la 2. Manda esta adenda.

1. **`_viz` ocultos.** Cada empty `_viz` lleva `hide_viewport = True`. Excluir la colección `orox_viz` no basta: el
   exportador arrastraba los hijos del Armature igualmente.
2. **Export glTF con `use_visible=True`** (más `use_selection=False`, `export_def_bones=False`). Es lo que deja fuera los `_viz`.
   Se comprueba: el glb no contiene ningún nodo `*_viz` ni `BoneAttachment3D` espurio.
3. **Roll de hueso con `align_roll`.** Tras fijar cabeza y cola (+Y), el roll se fija con `bone.align_roll(Vector(+Z de la tabla))`.
   No se escribe `roll` a mano. +X sigue derivándose de Y × Z.
4. **Corrección de +90° X: solo en `AttachModule.attach()`.** Ni en el hueso, ni en el glb, ni en el `_viz`.
5. **Sockets espejo: no se añaden. Quedan 7 en el rig, no 8** (los 6 de la tabla + `socket_palm_R`, ver abajo).
   Justificación: ningún chip usa `temple_L` ni `shin_R` (T-145.8: palm → `socket_forearm_R`, reticle → `socket_temple_R`),
   la sien solo derecha es asimetría de diseño (T-145.1 §7), y `make_rig.py` ya prueba que el espejo sale por el mismo
   código, así que añadirlos el día que un módulo los pida cuesta una línea y ningún rediseño.
6. **`socket_palm_R`** (hueso `hand_R`, +Y fuera de la palma, +Z hacia los dedos): ancla de reserva para el parche de palma
   y el cable de `palm`. No lo ocupa ningún módulo estático (el parche va pesado a la mano, T-145.8 §2). `palm.glb` sigue en
   `socket_forearm_R`. Mismas reglas de nombre, longitud 0,05 m y `use_deform = false`.

## Siguiente paso: cambios de Miriam (tech-artist, `tools/`)
- `tools/pipeline/docs/sockets-modulos.md`:
  - punto 1: ejemplos `socket_back`, `socket_forearm_L`, `socket_temple_R`; borrar `socket_head` y `socket_arm_l`; sufijo `_L/_R`.
  - punto 2: cola del hueso 0,05 m (no 0,1), `use_deform` falso, +X derivado de Y × Z (no «lado izquierdo»).
  - punto 4: ruta `game/assets/models/characters/orox_modules/`.
  - añadir: empties `_viz` fuera de huesos y fuera del export (hoy dice solo «nada de empties hijos de hueso»; precisar que existen como ayuda en `orox_viz`).
  - añadir: el exportador debe conservar huesos sin deformación (comprobar `export_def_bones`).
  - punto 5: se mantiene el +90° X; añadir «única corrección, no repetir en hueso ni glb».
- `tools/lib/pipeline/attach_module.gd`: **sin cambio de lógica**. Solo actualizar el docstring (ejemplo con `socket_forearm_L`,
  referencia a T-153) y, opcional, validar el nombre con regex `^socket_[a-z]+(_[LR])?$` avisando con `push_warning`.
- Tests T-149 (`make_fixtures.py`, `test.gd`): renombrar `socket_arm_l`, `socket_head` a la convención y mover los glb de prueba si apuntan a `models/modules/`.
- `tools/lib/INDEX.md`: ajustar la entrada de `attach_module` a las nuevas rutas y nombres.
