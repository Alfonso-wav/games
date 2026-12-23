"""Reimporta los glb de T-629.14b y comprueba nombres, pivotes y triangulos: blender -b --factory-startup --python check_glb.py"""
import bpy
from mathutils import Vector

D = "./game/assets/models/environment/"
for n in ("study_floor_breach", "study_floor_breach_closed", "garden_burrow_mouth"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=D + n + ".glb")
    dg = bpy.context.evaluated_depsgraph_get()
    tot = 0
    print("GLB", n)
    for o in sorted(bpy.data.objects, key=lambda o: o.name):
        t = 0
        mats = []
        if o.type == "MESH":
            me = o.evaluated_get(dg).to_mesh()
            t = sum(len(p.vertices) - 2 for p in me.polygons)
            o.evaluated_get(dg).to_mesh_clear()
            mats = [m.name for m in o.data.materials if m]
        tot += t
        print("  ", o.type, o.name, "parent=", o.parent.name if o.parent else None, "loc=", tuple(round(c, 4) for c in o.matrix_world.translation), "tris", t, mats)
    print("  TOTAL", tot)
    mn = Vector((9, 9, 9))
    mx = Vector((-9, -9, -9))
    for o in bpy.data.objects:
        if o.type == "MESH":
            for c in o.bound_box:
                w = o.matrix_world @ Vector(c)
                mn = Vector((min(mn[i], w[i]) for i in range(3)))
                mx = Vector((max(mx[i], w[i]) for i in range(3)))
    print("  BBOX (Blender Z-up)", tuple(round(c, 3) for c in mn), tuple(round(c, 3) for c in mx))
