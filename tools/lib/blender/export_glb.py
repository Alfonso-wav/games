"""Exporta el .blend abierto a glTF binario para Godot (T-023). No guarda el .blend.

IMPORTANTE (L-021): abrir el fichero y exportar van en LLAMADAS SEPARADAS. Tras
bpy.ops.wm.open_mainfile, dentro del mismo script bpy.context queda a medias y el exportador falla
con «'Context' object has no attribute 'active_object'». Con bl.py son dos invocaciones:
    python tools/lib/blender/bl.py --code "import bpy; bpy.ops.wm.open_mainfile(filepath=r'C:/.../tile_open.blend', load_ui=False)"
    python tools/lib/blender/bl.py --file tools/lib/blender/export_glb.py --code ...  (o exec + export_current)
Atajo: tools/lib/blender/export_glb_batch.py hace las dos llamadas por cada fichero de una lista.

Reglas del glb: +Y arriba, modificadores aplicados, 1 u = 1 m, solo objetos visibles, sin animaciones
salvo animations=True, sin camaras ni luces.
"""
import os

import bpy
from mathutils import Vector


def export_current(glb_path, animations=False, only=None):
    """Exporta la escena abierta a glb_path y devuelve la medida (m, ejes de Blender) y los triangulos.
    only: lista de nombres de objeto; si se da, solo se exportan esos (por ejemplo para partir curb.blend en piezas).
    Respeta la posicion de cada objeto en el .blend."""
    os.makedirs(os.path.dirname(glb_path), exist_ok=True)
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH" and o.visible_get()]
    if only:
        meshes = [o for o in meshes if o.name in only]
        for o in bpy.context.scene.objects:
            o.select_set(o in meshes)
    props = dict(
        use_selection=bool(only),
        filepath=glb_path,
        export_format="GLB",
        export_yup=True,
        export_apply=True,
        use_visible=True,
        export_animations=animations,
        export_cameras=False,
        export_lights=False,
        export_materials="EXPORT",
    )
    valid = bpy.ops.export_scene.gltf.get_rna_type().properties.keys()
    bpy.ops.export_scene.gltf(**{k: v for k, v in props.items() if k in valid})
    corners = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    dg = bpy.context.evaluated_depsgraph_get()
    tris = 0
    for o in meshes:
        me = o.evaluated_get(dg).to_mesh()
        tris += sum(len(p.vertices) - 2 for p in me.polygons)
        o.evaluated_get(dg).to_mesh_clear()
    mins = [min(c[i] for c in corners) for i in range(3)]
    maxs = [max(c[i] for c in corners) for i in range(3)]
    return {
        "glb": glb_path,
        "bytes": os.path.getsize(glb_path),
        "objects": len(meshes),
        "tris": tris,
        "size_xyz_blender": [round(maxs[i] - mins[i], 3) for i in range(3)],
        "min_xyz_blender": [round(v, 3) for v in mins],
        "unit_scale": bpy.context.scene.unit_settings.scale_length,
    }
